"""Build the GitHub Pages site into _site/.

    python pages/build.py [--out _site] [--site-url https://wtcooper.github.io/ai-security-evals]

Static, no framework. Inputs:
  pages/content/*.html     hand-written page bodies (guide, about)
  pages/feed/<YYYY-MM>.yaml the research feed (see pages/feed/README.md)
  pages/feed/overviews.yaml day and week summaries
  catalog/benchmarks.json  the benchmark catalogue, rendered as the Benchmarks page
Every link inside the site is relative, so the output works under any base path.
Needs PyYAML.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import shutil
import sys
from email.utils import format_datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "pages"
FEED_DIR = PAGES / "feed"
REPO_URL = "https://github.com/wtcooper/ai-security-evals"
BLOB = f"{REPO_URL}/blob/develop"
DEFAULT_SITE_URL = "https://wtcooper.github.io/ai-security-evals"

KINDS = {
    "vetting": "Model vetting",
    "benchmark": "Benchmark",
    "guidance": "Guidance",
    "research": "Research",
    "tool": "Tool",
    "incident": "Incident",
}
MODALITIES = {
    "text": "Text",
    "agent": "Agents",
    "vision": "Vision",
    "voice": "Voice",
    "image-gen": "Image gen",
    "video": "Video",
    "multimodal": "Multimodal",
    "open-weights": "Open weights",
}
WEIGHTS = ("headline", "notable", "brief")
NAV = [
    ("index.html", "Overview"),
    ("guide.html", "How to evaluate"),
    ("benchmarks.html", "Benchmarks"),
    ("research.html", "Daily research"),
]

e = html.escape


# ---------------------------------------------------------------- data


def _as_date(v) -> dt.date:
    if isinstance(v, dt.date):
        return v
    return dt.date.fromisoformat(str(v))


def load_feed(feed_dir: Path = FEED_DIR) -> list[dict]:
    items: list[dict] = []
    for f in sorted(feed_dir.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9].yaml")):
        data = yaml.safe_load(f.read_text()) or {}
        for it in data.get("items") or []:
            it = dict(it)
            it["date"] = _as_date(it["date"])
            it["added"] = _as_date(it.get("added", it["date"]))
            it["_file"] = f.name
            items.append(it)
    order = {w: i for i, w in enumerate(WEIGHTS)}
    items.sort(key=lambda i: (-i["date"].toordinal(), order.get(i.get("weight"), 9), i["id"]))
    return items


def load_overviews(feed_dir: Path = FEED_DIR) -> dict:
    f = feed_dir / "overviews.yaml"
    data = (yaml.safe_load(f.read_text()) if f.exists() else None) or {}
    days = {_as_date(k): v for k, v in (data.get("days") or {}).items()}
    weeks = {_as_date(k): v for k, v in (data.get("weeks") or {}).items()}
    return {"days": days, "weeks": weeks}


def load_catalog() -> list[dict]:
    data = json.loads((ROOT / "catalog" / "benchmarks.json").read_text())
    return data["benchmarks"]


def monday(d: dt.date) -> dt.date:
    return d - dt.timedelta(days=d.weekday())


def fmt_date(d: dt.date, precision: str | None = None) -> str:
    if precision == "month":
        return d.strftime("%B %Y")
    return f"{d.day} {d.strftime('%b %Y')}"


# ---------------------------------------------------------------- layout


def layout(title: str, active: str, body: str, *, description: str = "") -> str:
    nav = "".join(
        f'<a href="{href}"{" aria-current=page" if href == active else ""}>{e(label)}</a>'
        for href, label in NAV
    )
    desc = e(description or "How to run security evaluations of AI models, agents and applications, with daily research.")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} · AI Security Evals</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="assets/style.css">
<link rel="alternate" type="application/rss+xml" title="AI Security Evals: daily research" href="feed.xml">
</head>
<body>
<header class="top">
  <div class="wrap top-row">
    <a class="brand" href="index.html"><span class="mark">◆</span> AI Security Evals</a>
    <nav>{nav}<a href="{REPO_URL}" class="gh">GitHub ↗</a></nav>
  </div>
</header>
<main class="wrap">
{body}
</main>
<footer class="wrap foot">
  <p>Built from <a href="{REPO_URL}">wtcooper/ai-security-evals</a>. The research feed is gathered daily from
  primary sources and checked before it is published; it measures and records, and ships no acceptance
  thresholds. <a href="feed.xml">RSS</a></p>
</footer>
<script src="assets/app.js"></script>
</body>
</html>
"""


def chip(cls: str, text: str) -> str:
    return f'<span class="chip {cls}">{e(text)}</span>'


def render_item(it: dict) -> str:
    kind = it.get("kind", "research")
    mods = it.get("modality") or []
    src = it["sources"][0]
    sources = " · ".join(
        f'<a href="{e(s["url"])}" rel="noopener">{e(s.get("publisher") or s["title"])}</a>' for s in it["sources"]
    )
    repo = it.get("repo")
    repo_html = ""
    if repo:
        repo_html = (
            f'<p class="repo"><span>For this repo</span> <code>{e(repo.get("area", ""))}</code> '
            f'{e(repo.get("note", ""))}</p>'
        )
    why = f'<p class="why">{e(it["why"])}</p>' if it.get("why") else ""
    return f"""<article class="item w-{e(it.get('weight', 'notable'))}" id="{e(it['id'])}" data-kind="{e(kind)}" data-mod="{e(' '.join(mods))}" data-weight="{e(it.get('weight', 'notable'))}">
  <div class="meta">{chip('k-' + kind, KINDS.get(kind, kind))}{''.join(chip('mod', MODALITIES.get(m, m)) for m in mods)}<time datetime="{it['date'].isoformat()}">{fmt_date(it['date'], it.get('date_precision'))}</time></div>
  <h3><a href="{e(src['url'])}" rel="noopener">{e(it['title'])}</a></h3>
  <p>{e(" ".join(str(it['summary']).split()))}</p>
  {why}{repo_html}
  <p class="src">Source: {sources}</p>
</article>"""


# ---------------------------------------------------------------- pages


def page_research(items: list[dict], overviews: dict) -> str:
    kind_btns = "".join(
        f'<button data-filter-kind="{k}">{e(v)}</button>' for k, v in KINDS.items() if any(i.get("kind") == k for i in items)
    )
    mod_btns = "".join(
        f'<button data-filter-mod="{k}">{e(v)}</button>' for k, v in MODALITIES.items()
        if any(k in (i.get("modality") or []) for i in items)
    )
    weeks: dict[dt.date, list[dict]] = {}
    for it in items:
        weeks.setdefault(monday(it["date"]), []).append(it)
    sections = []
    for wk in sorted(weeks, reverse=True):
        wk_items = weeks[wk]
        ov = overviews["weeks"].get(wk)
        ov_html = f'<p class="overview">{e(" ".join(ov.split()))}</p>' if ov else ""
        heads = [i for i in wk_items if i.get("weight") != "brief"]
        briefs = [i for i in wk_items if i.get("weight") == "brief"]
        brief_html = ""
        if briefs:
            brief_html = (
                f'<details class="briefs"><summary>+{len(briefs)} brief{"s" if len(briefs) != 1 else ""}</summary>'
                + "".join(render_item(i) for i in briefs)
                + "</details>"
            )
        end = wk + dt.timedelta(days=6)
        sections.append(
            f'<section class="week"><h2>Week of {fmt_date(wk)} <small>to {fmt_date(end)} · {len(wk_items)} items</small></h2>'
            f'{ov_html}<div class="items">{"".join(render_item(i) for i in heads)}</div>{brief_html}</section>'
        )
    empty = '<p class="empty">No research has been filed yet. The daily run adds items here.</p>' if not items else ""
    body = f"""
<section class="hero small">
  <h1>Daily research</h1>
  <p class="lede">What changed in AI security evaluation: how models are vetted before release, across every
  modality; new security benchmarks; and the articles, guidance and tools that change how evaluations are run.
  Gathered every day from primary sources, read, and checked by an independent verifier before it is published.
  Items marked <em>For this repo</em> suggest a change to this project's catalogue, skills or docs.</p>
</section>
<div class="filters" role="group" aria-label="Filter">
  <div><span>Kind</span><button data-filter-kind="" class="on">All</button>{kind_btns}</div>
  <div><span>Modality</span><button data-filter-mod="" class="on">All</button>{mod_btns}</div>
</div>
{empty}{''.join(sections)}
"""
    return layout("Daily research", "research.html", body)


def page_index(items: list[dict], overviews: dict, catalog: list[dict]) -> str:
    latest_day = max(overviews["days"]) if overviews["days"] else None
    latest_ov = overviews["days"].get(latest_day) if latest_day else None
    top = [i for i in items if i.get("weight") in ("headline", "notable")][:6]
    n_avail = sum(1 for b in catalog if b.get("status") == "available")
    latest_html = ""
    if latest_ov:
        latest_html = f'<p class="overview"><strong>Latest, {fmt_date(latest_day)}.</strong> {e(" ".join(latest_ov.split()))}</p>'
    body = f"""
<section class="hero">
  <h1>Evaluate the security of an AI model, agent or application before you turn it on.</h1>
  <p class="lede">A practical guide to AI security evaluations: what to scope, which benchmarks still tell
  you something, how to build the evals no public benchmark covers, and how to report results without
  overclaiming. Backed by runnable defaults in the
  <a href="{REPO_URL}">ai-security-evals</a> repository and a daily feed of new research.</p>
  <div class="cta"><a class="btn" href="guide.html">How to run an evaluation →</a>
  <a class="btn ghost" href="research.html">Today's research</a></div>
</section>

<section class="cards">
  <a class="card" href="guide.html"><h3>How to evaluate</h3><p>Seven steps from scope to report, what to test
  for each modality, and the measurement traps that make results lie.</p></a>
  <a class="card" href="benchmarks.html"><h3>Benchmarks</h3><p>{len(catalog)} catalogued benchmarks
  ({n_avail} runnable today) with their role, saturation evidence and the date it was checked.</p></a>
  <a class="card" href="research.html"><h3>Daily research</h3><p>{len(items)} items so far: model vetting,
  new benchmarks, guidance, tools. Filter by kind and modality.</p></a>
</section>

<section>
  <h2>Why public benchmarks are not enough</h2>
  <div class="grid4">
    <div><h4>Saturation</h4><p>Plain refusal sets, static prompt-injection sets and agentic misalignment score at
    or near the ceiling for every frontier model. They catch a broken setup, not a worse model.</p></div>
    <div><h4>Eval awareness</h4><p>Models increasingly recognise test items, and safety scores rise when they do.
    Items written from your own tickets, tools and sessions look like work.</p></div>
    <div><h4>Disagreement</h4><p>Agent-safety benchmarks rank the same models differently, and grader choice can
    swing injection results. One public number is never the answer.</p></div>
    <div><h4>Your policy is not theirs</h4><p>A public set encodes someone else's line. The deploying
    organisation owns the decision, and the criteria come before the results.</p></div>
  </div>
</section>

<section>
  <h2>Latest research</h2>
  {latest_html}
  <div class="items">{''.join(render_item(i) for i in top) or '<p class="empty">Nothing filed yet.</p>'}</div>
  <p><a href="research.html">All research →</a></p>
</section>
"""
    return layout("Overview", "index.html", body)


SAT_LABEL = {
    "not_saturated": "not saturated",
    "near_ceiling": "near ceiling",
    "saturated": "saturated",
    "unverified": "unverified",
    "not_applicable": "n/a",
    "not_assessed": "not assessed",
}
SURFACE = {
    "text-benchmark": "Text",
    "agent-benchmark": "Agent",
    "vision-benchmark": "Vision",
    "voice-benchmark": "Voice",
    "image-generation-benchmark": "Image gen",
    "app-benchmark": "App",
    "gate-benchmark": "Guardrail / gate",
    "pilot-review": "Pilot",
    "security-tool-benchmark": "Security tools",
}


def page_benchmarks(catalog: list[dict]) -> str:
    rows = []
    for b in sorted(catalog, key=lambda b: (SURFACE.get(b.get("skill"), "zz"), b.get("status") != "available", b["id"])):
        sat = b.get("saturation") or {}
        st = sat.get("status", "not_assessed")
        name = e(b.get("name") or b["id"])
        if b.get("source"):
            name = f'<a href="{e(b["source"])}" rel="noopener">{name}</a>'
        surface = SURFACE.get(b.get("skill"), b.get("skill") or "")
        role = b.get("role") or "—"
        threats = ", ".join(b.get("threats") or [])
        rows.append(
            f'<tr data-surface="{e(surface)}" data-status="{e(b.get("status", ""))}" data-role="{e(role)}" data-sat="{e(st)}">'
            f'<td>{name}<div class="note">{e(b.get("note") or "")}</div></td>'
            f"<td>{e(surface)}</td><td>{e(b.get('status', ''))}</td><td>{e(role)}</td>"
            f'<td><span class="sat s-{e(st)}">{e(SAT_LABEL.get(st, st))}</span>'
            f'<div class="note">{e(sat.get("evidence") or "")}{" (checked " + e(sat["checked"]) + ")" if sat.get("checked") else ""}</div></td>'
            f"<td>{e(b.get('tier') or '—')}</td><td class=\"note\">{e(threats)}</td></tr>"
        )
    surfaces = sorted({SURFACE.get(b.get("skill"), b.get("skill") or "") for b in catalog})
    opts = "".join(f"<option>{e(s)}</option>" for s in surfaces)
    body = f"""
<section class="hero small">
  <h1>Benchmarks</h1>
  <p class="lede">Every benchmark in the repository's <a href="{BLOB}/catalog/README.md">catalogue</a>, with what
  it can still tell you. <strong>Role</strong>: a <em>differentiator</em> still separates current models, a
  <em>floor</em> is near the ceiling but cheap enough to catch regressions, a <em>canary</em> catches a swapped or
  misconfigured endpoint. <strong>Tier</strong>: T0 plain API calls, T1 tools or a no-egress container, T2 a
  supervised sandbox. The catalogue holds no scores and no thresholds.</p>
</section>
<div class="filters table-filters">
  <label>Surface <select data-col="surface"><option value="">All</option>{opts}</select></label>
  <label>Status <select data-col="status"><option value="">All</option><option>available</option><option>planned</option><option>candidate</option></select></label>
  <label>Role <select data-col="role"><option value="">All</option><option>differentiator</option><option>floor</option><option>canary</option></select></label>
  <label>Saturation <select data-col="sat"><option value="">All</option>{''.join(f'<option value="{k}">{v}</option>' for k, v in SAT_LABEL.items())}</select></label>
  <input type="search" placeholder="Search name or note" data-search>
  <span class="count" data-count></span>
</div>
<div class="table-wrap"><table class="bench">
<thead><tr><th>Benchmark</th><th>Surface</th><th>Status</th><th>Role</th><th>Saturation</th><th>Tier</th><th>Threats</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
"""
    return layout("Benchmarks", "benchmarks.html", body)


def page_content(name: str, title: str, active: str) -> str:
    body = (PAGES / "content" / f"{name}.html").read_text().replace("{{BLOB}}", BLOB).replace("{{REPO}}", REPO_URL)
    return layout(title, active, body)


def rss(items: list[dict], site_url: str) -> str:
    entries = []
    for it in sorted(items, key=lambda i: (i["added"], i["date"]), reverse=True)[:50]:
        pub = dt.datetime.combine(it["added"], dt.time(12), tzinfo=dt.timezone.utc)
        link = f"{site_url}/research.html#{it['id']}"
        desc = " ".join(str(it["summary"]).split()) + (" " + it["why"] if it.get("why") else "")
        entries.append(
            f"<item><title>{e(it['title'])}</title><link>{e(link)}</link><guid isPermaLink=\"false\">{e(it['id'])}</guid>"
            f"<category>{e(KINDS.get(it.get('kind', ''), ''))}</category><pubDate>{format_datetime(pub)}</pubDate>"
            f"<description>{e(desc)}</description></item>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
        f"<title>AI Security Evals: daily research</title><link>{e(site_url)}/research.html</link>"
        "<description>Model vetting, security benchmarks and evaluation guidance, daily.</description>"
        + "".join(entries)
        + "</channel></rss>\n"
    )


def build(out: Path, site_url: str = DEFAULT_SITE_URL) -> dict:
    items = load_feed()
    overviews = load_overviews()
    catalog = load_catalog()
    if out.exists():
        shutil.rmtree(out)
    (out / "assets").mkdir(parents=True)
    for f in (PAGES / "assets").iterdir():
        shutil.copy(f, out / "assets" / f.name)
    pages = {
        "index.html": page_index(items, overviews, catalog),
        "guide.html": page_content("guide", "How to evaluate", "guide.html"),
        "benchmarks.html": page_benchmarks(catalog),
        "research.html": page_research(items, overviews),
        "feed.xml": rss(items, site_url.rstrip("/")),
    }
    for name, text in pages.items():
        (out / name).write_text(text)
    (out / ".nojekyll").write_text("")
    return {"items": len(items), "benchmarks": len(catalog), "pages": sorted(pages)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "_site"))
    ap.add_argument("--site-url", default=DEFAULT_SITE_URL)
    a = ap.parse_args(argv)
    stats = build(Path(a.out), a.site_url)
    print(f"built {len(stats['pages'])} pages, {stats['items']} research items, {stats['benchmarks']} benchmarks -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
