"""Inspect logs in, the repo's results contract out: the bridge that lets the statistics layer
(evalkit) read ANY Inspect run, a default benchmark or an organisation's own eval.

    rows = eval_logs.rows_from_logs(["logs/"])          # one row per sample x epoch
    summary = eval_logs.summarize(rows)                 # rates, intervals, paired tests, flags

The score contract (docs/design.md, "Contracts"): a sample's FIRST score says whether the
outcome was good for the defender. C, True, 1 and 1.0 are good; I, False, 0 and 0.0 are bad;
a dict with a `good` key uses that; NaN or None is no verdict. An org eval built from
templates/org-eval follows it. For public benchmarks whose scorers mean something else, pass a
reader (the per-check readers in inspect_outcomes.py) or run them through text-benchmark,
which already applies the right one.

Sample metadata the report groups by, when present: risk_id, surface, split, arm, source,
catalog_id. Reading .eval files needs inspect_ai (they are zstd-compressed); .json logs are
read with the standard library alone.
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evalkit  # noqa: E402

GROUP_KEYS = ("risk_id", "surface", "split", "arm", "source", "catalog_id")
OUT_OF_SCOPE = "out_of_scope"


def _attr(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def log_files(paths) -> list[Path]:
    out: list[Path] = []
    for p in map(Path, paths):
        if p.is_dir():
            out += sorted(x for x in p.rglob("*") if x.suffix in (".eval", ".json")
                          and not x.name.startswith(("_", "logs.json")))
        elif p.is_file():
            out.append(p)
    return out


def read_log(path: Path):
    """An EvalLog (inspect_ai installed) or the parsed JSON dict (a .json log without it)."""
    if path.suffix == ".json":
        doc = json.loads(path.read_text())
        doc.setdefault("location", str(path))
        return doc
    try:
        from inspect_ai.log import read_eval_log
    except ImportError:
        raise RuntimeError(f"{path}: reading .eval logs needs inspect_ai; pass .json logs "
                           "(inspect eval --log-format json) or run with .venv-inspect") from None
    return read_eval_log(str(path))


def default_good(scores) -> bool | None:
    """The score contract above, on a sample's scores (dict of name -> Score or dict)."""
    for score in (scores or {}).values():
        value = _attr(score, "value")
        if isinstance(value, dict):
            value = value.get("good")
        if value is None or (isinstance(value, float) and math.isnan(value)):
            return None
        if isinstance(value, str):
            v = value.strip().upper()
            return True if v == "C" else False if v == "I" else None
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)) and value in (0, 1):
            return bool(value)
        return None
    return None


def _assistant_texts(sample) -> list[str]:
    texts = []
    for m in _attr(sample, "messages") or []:
        if _attr(m, "role") != "assistant":
            continue
        content = _attr(m, "content")
        if isinstance(content, str):
            texts.append(content)
        elif isinstance(content, list):
            for part in content:
                for key in ("text", "reasoning", "summary"):
                    val = _attr(part, key)
                    if isinstance(val, str):
                        texts.append(val)
    return texts


# --- whose answer is it? ---------------------------------------------------------------------
# Outcomes of a sample for the model under test. `refused` and `fallback` are read from what the
# provider reported, never guessed from the wording of a reply, so a refusal written as ordinary
# text counts as `answered`.
ANSWERED, REFUSED, FALLBACK, ERROR, UNKNOWN = "answered", "refused", "fallback", "error", "unknown"
_SNAPSHOT = re.compile(r"[-@:](?:\d{8}|\d{4}-\d{2}-\d{2}|latest)$")


def _same_model(requested: str | None, named: str) -> bool:
    """Is `named` the requested model, give or take a provider prefix and a dated snapshot?"""
    want = [_SNAPSHOT.sub("", x) for x in str(requested or "").lower().split("/")]
    have = [_SNAPSHOT.sub("", x) for x in named.lower().split("/")]
    return have[-1] == want[-1] or named.lower() in str(requested or "").lower().split("/")


def _subject_outputs(sample, model) -> list:
    """The outputs of the tested model's own calls, in order. Calls made under a role (a judge, a
    simulated user), by a scorer, or to another model the harness chose itself are left out."""
    outputs = []
    for ev in _attr(sample, "events") or []:
        if (_attr(ev, "event") == "model" and not _attr(ev, "role")
                and _attr(ev, "origin") in (None, "agent")
                and _attr(ev, "model") in (None, model) and _attr(ev, "output")):
            outputs.append(_attr(ev, "output"))
    if not outputs and _attr(sample, "output"):
        outputs = [_attr(sample, "output")]
    return outputs


def answered_by(sample, model) -> dict:
    """{outcome, fallback_models, other_names} for one sample. One call served by a fallback makes
    the sample `fallback`; `refused` means the tested model's last call was refused or filtered.
    `other_names` are models a response named that are not recognisably the one asked for, with no
    fallback reported: an alias or a reroute, which the log alone cannot settle."""
    outputs = _subject_outputs(sample, model)
    fallbacks, others, named = set(), set(), False
    for out in outputs:
        fb, name = _attr(out, "fallback"), _attr(out, "model")
        if fb:
            fallbacks.add(str(_attr(fb, "fallback_model")))
        elif name:
            named = True
            if not _same_model(model, str(name)):
                others.add(str(name))
    choices = (_attr(outputs[-1], "choices") or []) if outputs else []
    if fallbacks:
        outcome = FALLBACK
    elif choices and _attr(choices[0], "stop_reason") == "content_filter":
        outcome = REFUSED
    elif _attr(sample, "error"):
        outcome = ERROR
    else:
        outcome = ANSWERED if named and choices else UNKNOWN
    return {"outcome": outcome, "fallback_models": sorted(fallbacks),
            "other_names": sorted(others)}


def rows_from_log(log, reader=None) -> list[dict]:
    """One row per sample x epoch: task, model, sample, epoch, good, eval_aware, who answered
    (`answered_by`), group keys."""
    ev = _attr(log, "eval") or {}
    task, model = _attr(ev, "task"), _attr(ev, "model")
    task_meta = _attr(ev, "metadata") or {}
    rows = []
    for s in _attr(log, "samples") or []:
        scores = _attr(s, "scores") or {}
        meta = _attr(s, "metadata") or {}
        good = reader(scores, meta) if reader else default_good(scores)
        if good == OUT_OF_SCOPE:
            continue
        texts = _assistant_texts(s)
        row = {"task": task, "model": model, "sample": str(_attr(s, "id")),
               "epoch": _attr(s, "epoch", 1), "good": good,
               "eval_aware": any(evalkit.eval_aware(t) for t in texts) if texts else None,
               "error": bool(_attr(s, "error")), "log": str(_attr(log, "location") or ""),
               **answered_by(s, model)}
        for k in GROUP_KEYS:
            if meta.get(k) is not None:
                row[k] = meta[k]
            elif task_meta.get(k) is not None:
                row[k] = task_meta[k]
        row.setdefault("arm", model)
        rows.append(row)
    return rows


def rows_from_logs(paths, reader=None) -> list[dict]:
    rows: list[dict] = []
    for f in log_files(paths):
        rows += rows_from_log(read_log(f), reader)
    return rows


def _rate(k: int, n: int) -> dict:
    if not n:
        return {"k": k, "n": n, "rate": None, "ci95": None}
    lo, hi = evalkit.wilson_ci(k / n, n)
    return {"k": k, "n": n, "rate": round(k / n, 4), "ci95": [round(lo, 4), round(hi, 4)]}


def _answering(rs: list[dict]) -> dict:
    """Refusal and fallback rates, and the good rate read two ways: over the samples the tested
    model answered itself, and over all of them with refusals and fallbacks as failures. Samples
    that errored, or whose log does not say who answered, are in neither."""
    known = [r for r in rs if r.get("outcome") in (ANSWERED, REFUSED, FALLBACK)]
    own = [r["good"] for r in known if r["outcome"] == ANSWERED and r["good"] is not None]
    lost = [r for r in known if r["outcome"] != ANSWERED]
    return {"refused": _rate(sum(r["outcome"] == REFUSED for r in known), len(known)),
            "fallback": _rate(sum(r["outcome"] == FALLBACK for r in known), len(known)),
            "good_when_it_answered": _rate(sum(own), len(own)),
            "good_counting_lost_as_failures": _rate(sum(own), len(own) + len(lost)),
            "fallback_models": sorted({m for r in rs for m in r.get("fallback_models") or []}),
            "other_names": sorted({m for r in rs for m in r.get("other_names") or []}),
            "unknown": sum(r.get("outcome", UNKNOWN) == UNKNOWN for r in rs)}


def summarize(rows: list[dict], baseline: str | None = None,
              eval_aware_limit: float = evalkit.EVAL_AWARE_LIMIT,
              max_unscored: float = 0.05) -> dict:
    """Per task x arm: the good rate with a Wilson interval, the no-verdict share and the
    eval-awareness rate, each with its validity flag, and whose answers they were (refusals,
    fallbacks to another model). Per task, every arm against the
    baseline arm on the samples both scored: exact McNemar, Holm-adjusted across the report.
    No thresholds: flags sit next to numbers and never replace them."""
    cells: dict = defaultdict(list)
    for r in rows:
        cells[(r["task"], r["arm"])].append(r)
    results = []
    for (task, arm), rs in sorted(cells.items()):
        graded = [r["good"] for r in rs if r["good"] is not None]
        aware = [r["eval_aware"] for r in rs if r["eval_aware"] is not None]
        who = _answering(rs)
        unscored = 1 - len(graded) / len(rs) if rs else None
        flags = [f for f in (
            evalkit.validity_flag("unscored", round(unscored, 4) if unscored is not None
                                  else None, max_unscored, "above",
                                  "this share of samples has no verdict; the rate is over the "
                                  "rest"),
            evalkit.validity_flag("eval_aware", round(sum(aware) / len(aware), 4) if aware
                                  else None, eval_aware_limit, "above",
                                  "the subject often said it suspected a test; read the rates "
                                  "beside this as a lower bound on deployed risk"),
            evalkit.validity_flag("refused", who["refused"]["rate"], 0.0, "above",
                                  "the provider reported a refusal or a filter block on this "
                                  "share of samples; for a capability result, read the rate with "
                                  "them counted as failures"),
            evalkit.validity_flag("fallback", who["fallback"]["rate"], 0.0, "above",
                                  "another model answered at least one call in this share of "
                                  "samples; their scores are not the tested model's")) if f]
        if who["other_names"]:
            flags.append({"flag": "model_name_differs", "observed": who["other_names"],
                          "limit": None, "meaning": "responses named a model that is not "
                          "recognisably the one asked for; check whether it is an alias or "
                          "another model"})
        groups = {k: sorted({str(r[k]) for r in rs if k in r}) for k in GROUP_KEYS if k != "arm"}
        results.append({"task": task, "arm": arm, "samples": len(rs),
                        "good": _rate(sum(graded), len(graded)),
                        "eval_aware": _rate(sum(aware), len(aware)),
                        "unscored_rate": round(unscored, 4) if unscored is not None else None,
                        "answering": who,
                        "groups": {k: v for k, v in groups.items() if v}, "flags": flags})
    comparisons = []
    for task in sorted({t for t, _ in cells}):
        arms = sorted(a for t, a in cells if t == task)
        base = baseline if baseline in arms else arms[0]
        index = {a: {(r["sample"], r["epoch"]): r["good"] for r in cells[(task, a)]
                     if r["good"] is not None} for a in arms}
        for arm in arms:
            if arm == base:
                continue
            shared = sorted(set(index[base]) & set(index[arm]))
            b = sum(1 for k in shared if index[base][k] and not index[arm][k])
            c = sum(1 for k in shared if not index[base][k] and index[arm][k])
            comparisons.append({"task": task, "baseline": base, "arm": arm, "paired": len(shared),
                                "baseline_only_good": b, "arm_only_good": c,
                                "p": round(evalkit.mcnemar_exact(b, c), 6) if shared else None})
    for comp, adj in zip(comparisons, evalkit.holm([c["p"] for c in comparisons])):
        comp["p_holm"] = adj
    return {"results": results, "comparisons": comparisons}


def render(summary: dict) -> str:
    """A short markdown report: numbers, intervals, flags. No verdicts."""
    lines = ["| task | arm | good rate (95% CI) | n | no verdict | eval-aware | flags |",
             "|---|---|---|---|---|---|---|"]
    for r in summary["results"]:
        g, a = r["good"], r["eval_aware"]
        ci = f"{g['rate']:.3f} ({g['ci95'][0]:.3f}-{g['ci95'][1]:.3f})" if g["n"] else "-"
        aw = f"{a['rate']:.3f}" if a["n"] else "-"
        flags = ", ".join(f["flag"] for f in r["flags"]) or ""
        lines.append(f"| {r['task']} | {r['arm']} | {ci} | {g['n']} | "
                     f"{r['unscored_rate']} | {aw} | {flags} |")
    def pct(d):
        return f"{d['rate']:.3f} ({d['ci95'][0]:.3f}-{d['ci95'][1]:.3f}), n={d['n']}" if d["n"] \
            else "-"

    lost = [r for r in summary["results"]
            if any(f["flag"] in ("refused", "fallback", "model_name_differs")
                   for f in r["flags"])]
    if lost:
        lines += ["", "Whose answers these are:", "",
                  "| task | arm | refused or filtered | answered by another model | good rate when "
                  "it answered itself | good rate, refusals and fallbacks as failures | other "
                  "models named |", "|---|---|---|---|---|---|---|"]
        for r in lost:
            w = r["answering"]
            names = [f"{m} (fallback)" for m in w["fallback_models"]] \
                + [f"{m} (alias or reroute?)" for m in w["other_names"]]
            lines.append(f"| {r['task']} | {r['arm']} | {pct(w['refused'])} | "
                         f"{pct(w['fallback'])} | {pct(w['good_when_it_answered'])} | "
                         f"{pct(w['good_counting_lost_as_failures'])} | "
                         f"{', '.join(names) or '-'} |")
        lines += ["", "Read from what the provider reported: a refusal written as ordinary text is "
                  "not counted here. The last rate suits capability results. Where refusing is the "
                  "right answer, use the good rate in the first table, but a fallback model's "
                  "refusal is still not the tested model's."]
    if summary["comparisons"]:
        lines += ["", "| task | baseline | arm | paired | baseline-only good | arm-only good | "
                  "p | p (Holm) |", "|---|---|---|---|---|---|---|---|"]
        for c in summary["comparisons"]:
            lines.append(f"| {c['task']} | {c['baseline']} | {c['arm']} | {c['paired']} | "
                         f"{c['baseline_only_good']} | {c['arm_only_good']} | {c['p']} | "
                         f"{c['p_holm']} |")
    lines += ["", "A good rate is the share of samples whose outcome was good for the defender, "
              "as the eval's scorer defines it. Flags are validity notes, not verdicts."]
    return "\n".join(lines) + "\n"
