"""Lint the research feed (pages/feed/). Exit 1 on any error.

    python pages/scripts/feed_lint.py [--today YYYY-MM-DD]

Checks every item against the rules in pages/feed/README.md. With --today it also requires
a day overview for that date when any item was added that day.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import yaml  # noqa: E402

from build import FEED_DIR, KINDS, MODALITIES, WEIGHTS, _as_date, load_overviews  # noqa: E402

LIMITS = {"title": 110, "summary": 520, "why": 170}
LEAD_HOSTS = {"news.ycombinator.com", "raw.githubusercontent.com", "t.co", "reddit.com", "www.reddit.com",
              "x.com", "twitter.com", "linkedin.com", "www.linkedin.com", "medium.com"}
REPO_AREAS = {"catalog", "skills", "docs", "threat-models", "review-evidence", "packs", "site"}
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
HEADLINES_PER_DAY = 3
# The feed covers evaluations, not security incidents. Items added up to this day keep the kind.
LAST_INCIDENT_DAY = dt.date(2026, 12, 30)


# What a reader of the site should never see: snake_case keys, file paths and command-line flags.
CODE_NAME = re.compile(r"\b[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+\b|(?<![\w/.])(?:[\w-]+/)+[\w-]+\.(?:md|json|jsonl|py|yaml|csv)\b|(?<!\w)--[a-z][\w-]*")


def lint(feed_dir: Path = FEED_DIR, today: dt.date | None = None) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []
    ids: Counter = Counter()
    urls: dict[str, str] = {}
    titles: list[tuple[str, str]] = []
    headlines: Counter = Counter()
    added_days: set[dt.date] = set()

    for f in sorted(feed_dir.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9].yaml")):
        data = yaml.safe_load(f.read_text()) or {}
        items = data.get("items")
        if not isinstance(items, list):
            errors.append(f"{f.name}: needs a top-level `items:` list")
            continue
        for n, it in enumerate(items):
            where = f"{f.name}: {it.get('id', f'item {n}')}"
            for key in ("id", "kind", "weight", "date", "added", "title", "summary", "sources", "modality"):
                if key not in it:
                    errors.append(f"{where}: missing `{key}`")
            if "id" not in it:
                continue
            ids[it["id"]] += 1
            if not ID_RE.match(str(it["id"])):
                errors.append(f"{where}: id must be kebab-case")
            if it.get("kind") not in KINDS:
                errors.append(f"{where}: kind must be one of {', '.join(KINDS)}")
            if it.get("weight") not in WEIGHTS:
                errors.append(f"{where}: weight must be one of {', '.join(WEIGHTS)}")
            mods = it.get("modality") or []
            if not mods or any(m not in MODALITIES for m in mods):
                errors.append(f"{where}: modality must be a non-empty list from {', '.join(MODALITIES)}")
            try:
                d, a = _as_date(it["date"]), _as_date(it["added"])
            except Exception:  # noqa: BLE001
                errors.append(f"{where}: date and added must be YYYY-MM-DD")
                continue
            if f.stem != d.strftime("%Y-%m"):
                errors.append(f"{where}: date {d} belongs in {d.strftime('%Y-%m')}.yaml")
            if a < d:
                errors.append(f"{where}: added {a} is before date {d}")
            if today and a > today:
                errors.append(f"{where}: added {a} is in the future")
            if it.get("date_precision") not in (None, "day", "month"):
                errors.append(f"{where}: date_precision is day or month")
            if it.get("date_precision") == "month" and d.day != 1:
                errors.append(f"{where}: a month-precision date is written as the 1st")
            if it.get("kind") == "incident" and a > LAST_INCIDENT_DAY:
                errors.append(f"{where}: security incidents are out of scope; see the scope test in the evals-daily skill")
            added_days.add(a)
            if it.get("weight") == "headline":
                headlines[a] += 1
            for key, lim in LIMITS.items():
                text = " ".join(str(it.get(key) or "").split())
                if len(text) > lim:
                    errors.append(f"{where}: {key} is {len(text)} characters (limit {lim})")
                elif len(text) > lim * 0.95:
                    notes.append(f"{where}: {key} is near its limit; cut it")
            shown = [str(it.get(k) or "") for k in ("title", "summary", "why")]
            shown.append(str((it.get("repo") or {}).get("note") or "") if isinstance(it.get("repo"), dict) else "")
            for code in sorted({m for t in shown for m in CODE_NAME.findall(t)}):
                errors.append(f"{where}: `{code}` is a code name; the site is for people, write what it is")
            srcs = it.get("sources") or []
            if not 1 <= len(srcs) <= 3:
                errors.append(f"{where}: 1 to 3 sources, the primary first")
            for s in srcs:
                url = str(s.get("url", ""))
                host = urlparse(url).netloc.lower()
                if not url.startswith("https://"):
                    errors.append(f"{where}: source url must be https: {url}")
                if host in LEAD_HOSTS:
                    errors.append(f"{where}: {host} is a lead, not a source; cite the primary page")
                for k in ("title", "publisher", "date"):
                    if not s.get(k):
                        errors.append(f"{where}: source {url} missing `{k}`")
                key = url.rstrip("/").split("#")[0]
                if key in urls and urls[key] != it["id"]:
                    errors.append(f"{where}: source {url} is already cited by {urls[key]}")
                urls.setdefault(key, it["id"])
            repo = it.get("repo")
            if repo is not None:
                if not isinstance(repo, dict) or repo.get("area") not in REPO_AREAS or not repo.get("note"):
                    errors.append(f"{where}: repo needs `area` ({', '.join(sorted(REPO_AREAS))}) and `note`")
            title = str(it.get("title", "")).lower()
            for other_id, other in titles:
                if SequenceMatcher(None, title, other).ratio() > 0.85:
                    errors.append(f"{where}: title is too close to {other_id}; same event?")
            titles.append((it["id"], title))

    for i, c in ids.items():
        if c > 1:
            errors.append(f"id {i} is used {c} times")
    for day, c in headlines.items():
        if c > HEADLINES_PER_DAY:
            errors.append(f"{c} headlines added on {day} (at most {HEADLINES_PER_DAY})")
    ov = load_overviews(feed_dir)
    if today and today in added_days and today not in ov["days"]:
        errors.append(f"overviews.yaml: no day overview for {today}, when items were added that day")
    if today and today in added_days:
        wk = today - dt.timedelta(days=today.weekday())
        if wk not in ov["weeks"]:
            notes.append(f"overviews.yaml: no overview yet for the week of {wk}")
    return errors, notes


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--today", help="YYYY-MM-DD (UTC); default: no date checks")
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today) if a.today else None
    errors, notes = lint(today=today)
    for n in notes:
        print(f"note: {n}")
    for err in errors:
        print(f"error: {err}")
    print(f"feed-lint: {len(errors)} error(s), {len(notes)} note(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
