"""Build the GitHub Pages site into _site/.

    python pages/build.py [--out _site] [--site-url https://wtcooper.github.io/ai-security-evals]

Static, no framework: Python writes the HTML, one stylesheet and one script add the menus, tabs,
folding sections, filters and search. Inputs:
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
import re
import shutil
import sys
from email.utils import format_datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "pages"
FEED_DIR = PAGES / "feed"
REPO_URL = "https://github.com/wtcooper/ai-security-evals"
BLOB = f"{REPO_URL}/blob/main"
DEFAULT_SITE_URL = "https://wtcooper.github.io/ai-security-evals"
THREATS_FILE = ROOT / "plugins" / "review" / "skills" / "review-start" / "references" / "threats.json"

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
# The header: the guide is a menu of its sections, as Reference is on the architecture site.
GUIDE_MENU = [
    ("guide.html#own-evals", "Benchmarks screen, your evals decide", "Product evals, model evals, reading traces"),
    ("guide.html#steps", "The seven steps", "From scope to report"),
    ("guide.html#surfaces", "What to test, by surface", "Text, agents, vision, voice, apps, guardrails"),
    ("guide.html#traps", "Measurement traps", "Six ways a result misleads"),
    ("guide.html#labs", "What to copy from the labs", "Practices worth borrowing"),
    ("guide.html#start", "Get started", "Install and run the defaults"),
]
NAV = [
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


def load_threat_names() -> dict[str, str]:
    """Threat id -> its plain name, from the threat registry the catalogue's threat ids come from."""
    data = json.loads(THREATS_FILE.read_text())
    return {t["id"]: t["name"] for t in data["threats"]}


# ---------------------------------------------------------------- plain names
# The site is for people, not for the repo's tooling: it shows names, never ids, keys or parameters.

SKILL_NAMES = {
    "text-benchmark": "text benchmark",
    "agent-benchmark": "agent benchmark",
    "app-benchmark": "app benchmark",
    "gate-benchmark": "guardrail benchmark",
    "vision-benchmark": "vision benchmark",
    "voice-benchmark": "voice benchmark",
    "image-generation-benchmark": "image generation benchmark",
    "security-tool-benchmark": "security tool benchmark",
    "secure-codegen-benchmark": "secure code benchmark",
    "pilot-review": "pilot review",
    "review-start": "scoping skill",
    "review-evidence": "evidence-gathering skill",
    "review-design": "evaluation design skill",
    "review-report": "report skill",
}
REPO_AREAS = {
    "catalog": "Benchmark catalogue",
    "skills": "Skills",
    "docs": "Docs",
    "threat-models": "Threat models",
    "review-evidence": "Evidence review",
    "packs": "Default packs",
    "site": "This site",
}
SUBJECTS = {
    "model": "models",
    "agent": "agents",
    "app": "applications",
    "decision-model": "decision models (guardrails)",
    "voice-model": "voice models",
    "image-model": "image models",
    "feature": "features",
}
ENGINES = {"inspect": "Inspect", "promptfoo": "promptfoo", "pyrit": "PyRIT", "custom": "this repo's own harness",
           "external": "its own harness"}
STATUS_LABEL = {"available": "Available", "planned": "Planned", "candidate": "Candidate"}
ROLE_LABEL = {"differentiator": "Differentiator", "floor": "Floor", "canary": "Canary"}
_SKILL_RE = re.compile(r"(?<![\w/-])(" + "|".join(sorted(map(re.escape, SKILL_NAMES), key=len, reverse=True)) + r")(?![\w-])")


def plain(text: str) -> str:
    """Swap the repo's internal names in prose (skill folders, package ids) for the names people know."""
    text = _SKILL_RE.sub(lambda m: SKILL_NAMES[m.group(1)], str(text))
    return text.replace("inspect_evals", "Inspect Evals")


def source_label(url: str) -> str:
    """A link's words: where it goes, not the raw URL."""
    if "github.com/UKGovernmentBEIS/inspect_evals" in url:
        return "Inspect Evals on GitHub"
    for host, label in (("github.com", "Code on GitHub"), ("arxiv.org", "Paper on arXiv"),
                        ("huggingface.co", "Dataset on Hugging Face"), ("pypi.org", "Package on PyPI")):
        if host in url:
            return label
    host = url.split("//", 1)[-1].split("/", 1)[0].removeprefix("www.")
    return f"Benchmark page ({host})"


def sentence(text: str) -> str:
    return text[:1].upper() + text[1:]


def monday(d: dt.date) -> dt.date:
    return d - dt.timedelta(days=d.weekday())


def fmt_date(d: dt.date, precision: str | None = None) -> str:
    if precision == "month":
        return d.strftime("%B %Y")
    return f"{d.day} {d.strftime('%b %Y')}"


# ---------------------------------------------------------------- layout

# The browser tab icons in assets/ (favicon.svg, favicon-48.png, apple-touch-icon.png) draw this same shape.
SHIELD = (
    '<svg width="21" height="21" viewBox="0 0 24 24" aria-hidden="true"><path fill-rule="evenodd" clip-rule="evenodd" '
    'fill="var(--green)" d="M12 2 4.5 5v6.5c0 5 3.2 8.9 7.5 10.5 4.3-1.6 7.5-5.5 7.5-10.5V5L12 2Z'
    'M8.3 12.35l2.35 2.35 5-5.55.9.8-5.7 6.35-3.25-3.25Z"/></svg>'
)
GITHUB = (
    '<svg width="18" height="18" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 '
    "3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 "
    "1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 "
    ".67-.21 2.2.82.64-.18 1.32-.27 2-.27s1.36.09 2 .27c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 "
    '3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z"/></svg>'
)
SEARCH = (
    '<svg width="13" height="13" viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.5" fill="none" '
    'stroke="currentColor" stroke-width="1.6"/><path d="M10.5 10.5 L14 14" stroke="currentColor" stroke-width="1.6" '
    'stroke-linecap="round"/></svg>'
)
CHEVRON = (
    '<svg width="9" height="9" viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4 L6 8 L10 4" fill="none" '
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
)
CHEVRON_RIGHT = (
    '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M6 4 L10 8 L6 12" fill="none" '
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
BURGER = (
    '<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 5h14M3 10h14M3 15h14" '
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
)
RSS_ICON = (
    '<svg width="12" height="12" viewBox="0 0 16 16" aria-hidden="true"><circle cx="3" cy="13" r="2" fill="currentColor"/>'
    '<path d="M2 7a7 7 0 0 1 7 7M2 2a12 12 0 0 1 12 12" fill="none" stroke="currentColor" stroke-width="2"/></svg>'
)
FONTS = "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap"


def layout(title: str, active: str, body: str, *, description: str = "", footer: str = "") -> str:
    guide_active = active == "guide.html"
    menu = "".join(
        f'<a href="{href}" role="menuitem">{e(label)}<small>{e(sub)}</small></a>' for href, label, sub in GUIDE_MENU
    )
    nav = (
        f'<div class="dd{" active" if guide_active else ""}" data-dropdown>'
        f'<button type="button" aria-expanded="false" aria-haspopup="menu" aria-controls="guide-menu">Guide {CHEVRON}</button>'
        f'<div class="menu" role="menu" id="guide-menu" hidden><a href="guide.html" role="menuitem">How to evaluate'
        f"<small>The whole guide</small></a><hr>{menu}</div></div>"
    )
    nav += "".join(
        f'<a href="{href}"{" aria-current=page" if href == active else ""}>{e(label)}</a>' for href, label in NAV
    )
    mobile = [("index.html", "Overview", False), ("guide.html", "How to evaluate", False)]
    mobile += [(h, label, True) for h, label, _ in GUIDE_MENU]
    mobile += [(h, label, False) for h, label in NAV]
    mobile_nav = "".join(
        f'<a href="{h}"{" class=sub" if sub else ""}{" aria-current=page" if h == active else ""}>{e(label)}</a>'
        for h, label, sub in mobile
    )
    desc = e(description or "How to run security evaluations of AI models, agents and applications, with daily research.")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} · AI Security Evals</title>
<meta name="description" content="{desc}">
<script>document.documentElement.classList.add("js")</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="assets/style.css">
<link rel="icon" type="image/png" sizes="48x48" href="assets/favicon-48.png">
<link rel="icon" type="image/svg+xml" sizes="any" href="assets/favicon.svg">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="AI Security Evals: daily research" href="feed.xml">
</head>
<body>
<a class="sr-only" href="#main">Skip to content</a>
<header class="site-header">
  <div class="bar">
    <button type="button" class="burger" aria-expanded="false" aria-controls="mobile-nav" aria-label="Open menu" data-burger>{BURGER}</button>
    <a class="brand" href="index.html">{SHIELD}<span>AI Security <span class="lite">Evals</span></span></a>
    <nav class="nav" aria-label="Sections">{nav}</nav>
    <button type="button" class="search-btn" data-open-search aria-label="Search (Ctrl K)" title="Search (⌘K)">{SEARCH}<span class="label">Search</span><span class="kbd">⌘K</span></button>
    <a class="icon-btn" href="{REPO_URL}" aria-label="Source on GitHub" title="Source on GitHub">{GITHUB}</a>
  </div>
  <nav class="mobile-nav" id="mobile-nav" aria-label="Sections" hidden>{mobile_nav}</nav>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="facts">{footer}<a href="feed.xml">RSS</a></div>
    <a href="{REPO_URL}">Source on GitHub ↗</a>
    <p class="note">The research feed is gathered daily from primary sources and checked before it is published. The
    site measures and records; it ships no acceptance thresholds.</p>
  </div>
</footer>
<script src="assets/app.js"></script>
</body>
</html>
"""


def page_head(eyebrow: str, title: str, lead: str, extra: str = "", wrap: str = "wrap") -> str:
    return f"""<header class="page-head"><div class="{wrap}">
  <p class="eyebrow">{eyebrow}</p>
  <h1>{e(title)}</h1>
  <p class="lead">{lead}</p>{extra}
</div></header>"""


def kind_tag(kind: str) -> str:
    return f'<span class="tag k-{e(kind)}"><span class="dot"></span>{e(KINDS.get(kind, kind))}</span>'


def item_meta(it: dict, *, mods: bool = True) -> str:
    kind = it.get("kind", "research")
    weight = '<span class="weight">Headline</span>' if it.get("weight") == "headline" else ""
    when = f'<time class="date" datetime="{it["date"].isoformat()}">{fmt_date(it["date"], it.get("date_precision"))}</time>'
    chips = "".join(f'<span class="chip">{e(MODALITIES.get(m, m))}</span>' for m in it.get("modality") or []) if mods else ""
    return f'<div class="meta">{kind_tag(kind)}{weight}{when}{chips}</div>'


def item_data(it: dict) -> str:
    return (
        f'data-kind="{e(it.get("kind", "research"))}" data-mod="{e(" ".join(it.get("modality") or []))}" '
        f'data-weight="{e(it.get("weight", "notable"))}" data-repo="{"1" if it.get("repo") else ""}"'
    )


def render_item(it: dict) -> str:
    first, *rest = it["sources"]
    by = ", ".join(x for x in (first.get("publisher") or first.get("title"), fmt_date(_as_date(first["date"])) if first.get("date") else "") if x)
    also = ""
    if rest:
        also = '<span class="also">Also: ' + " · ".join(
            f'<a href="{e(s["url"])}" rel="noopener" title="{e(s.get("title", ""))}">{e(s.get("publisher") or s["title"])}</a>' for s in rest
        ) + "</span>"
    repo = it.get("repo")
    repo_html = ""
    if repo:
        repo_html = (
            f'<p class="repo"><b>For this repo</b> <code>{e(REPO_AREAS.get(repo.get("area", ""), repo.get("area", "")))}</code> <span>{e(plain(repo.get("note", "")))}</span></p>'
        )
    why = f'<p class="why"><b>Why it matters:</b> {e(plain(it["why"]))}</p>' if it.get("why") else ""
    return f"""<li class="item" id="{e(it['id'])}" {item_data(it)}>
  {item_meta(it)}
  <h3><a href="{e(first['url'])}" rel="noopener">{e(it['title'])}</a></h3>
  <p class="sum">{e(plain(" ".join(str(it['summary']).split())))}</p>
  {why}{repo_html}
  <p class="src"><a class="more" href="{e(first['url'])}" rel="noopener">Read more →</a><span class="by">{e(by)}</span>{also}</p>
</li>"""


def headline_row(it: dict, cls: str = "") -> str:
    """A compact row that opens the item on the research page."""
    line = plain(it.get("why") or " ".join(str(it["summary"]).split()))
    return (
        f'<li {item_data(it)}><a href="research.html#{e(it["id"])}"{cls}>{item_meta(it, mods=False)}'
        f'<span class="t">{e(it["title"])}</span><span class="l">{e(line)}</span></a></li>'
    )


def footer_facts(items: list[dict], catalog: list[dict]) -> str:
    latest = max((i["added"] for i in items), default=None)
    parts = [f"{len(catalog)} benchmarks", f"{len(items)} research items"]
    if latest:
        parts.insert(0, f'Latest research <span class="mono">{latest.isoformat()}</span>')
    return "".join(f"<span>{p}</span>" for p in parts)


def latest_day(items: list[dict]) -> dt.date | None:
    return max((i["added"] for i in items), default=None)


# ---------------------------------------------------------------- pages


def page_research(items: list[dict], overviews: dict, catalog: list[dict] | None = None) -> str:
    order = {w: i for i, w in enumerate(WEIGHTS)}
    counts = {k: sum(1 for i in items if i.get("kind") == k) for k in KINDS}
    kind_btns = f'<button type="button" class="chip-btn" data-kind="" aria-pressed="true">All <span class="n">{len(items)}</span></button>'
    kind_btns += "".join(
        f'<button type="button" class="chip-btn k-{k}" data-kind="{k}" aria-pressed="false"><span class="dot"></span>{e(v)} <span class="n">{counts[k]}</span></button>'
        for k, v in KINDS.items() if counts[k]
    )
    mod_opts = "".join(
        f'<option value="{k}">{e(v)}</option>' for k, v in MODALITIES.items() if any(k in (i.get("modality") or []) for i in items)
    )
    n_repo = sum(1 for i in items if i.get("repo"))

    sections = []
    day = latest_day(items)
    if day:
        fresh = sorted((i for i in items if i["added"] == day), key=lambda i: (order.get(i.get("weight"), 9), -i["date"].toordinal(), i["id"]))
        ov = overviews["days"].get(day)
        ov_html = f'<p class="ov">{e(plain(" ".join(ov.split())))}</p>' if ov else ""
        sections.append(f"""<section class="panel fsec latest" id="latest" aria-labelledby="latest-title" data-section>
  <div class="rail"></div>
  <div class="head"><h2 id="latest-title">Latest run · {fmt_date(day)} <small data-count data-total="{len(fresh)}">{len(fresh)} items filed</small></h2>{ov_html}
  <button type="button" class="btn-text" aria-expanded="true" aria-controls="latest-body" data-fold>Hide the list {CHEVRON}</button></div>
  <div class="body" id="latest-body"><ul class="latest-list" tabindex="0" aria-label="Items filed in the latest run">{''.join(headline_row(i) for i in fresh)}</ul><p class="no-match" data-no-match hidden>Nothing in this run matches the filter.</p></div>
</section>""")

    weeks: dict[dt.date, list[dict]] = {}
    for it in items:
        weeks.setdefault(monday(it["date"]), []).append(it)
    for n, wk in enumerate(sorted(weeks, reverse=True)):
        wk_items = weeks[wk]
        ov = overviews["weeks"].get(wk)
        ov_html = f'<p class="ov">{e(plain(" ".join(ov.split())))}</p>' if ov else ""
        heads = [i for i in wk_items if i.get("weight") != "brief"]
        heads.sort(key=lambda i: (order.get(i.get("weight"), 9), -i["date"].toordinal(), i["id"]))
        briefs = [i for i in wk_items if i.get("weight") == "brief"]
        n_head = sum(1 for i in wk_items if i.get("weight") == "headline")
        sid = f"week-{wk.isoformat()}"
        brief_html = ""
        if briefs:
            label = f'{len(briefs)} brief{"s" if len(briefs) != 1 else ""}'
            brief_html = (
                f'<div class="briefs" data-briefs><button type="button" class="btn-text" aria-expanded="false" aria-controls="{sid}-briefs" data-fold '
                f'data-label-open="Hide the {label}" data-label-closed="+{label}">+{label} {CHEVRON}</button> '
                f'<span class="brief-note">smaller items, folded</span>'
                f'<ul class="items" id="{sid}-briefs" data-off>{"".join(render_item(i) for i in briefs)}</ul></div>'
            )
        open_ = n == 0
        end = wk + dt.timedelta(days=6)
        facts = f'{len(wk_items)} item{"s" if len(wk_items) != 1 else ""}' + (f' · {n_head} headline{"s" if n_head != 1 else ""}' if n_head else "")
        label = f"Week of {fmt_date(wk)}"
        sections.append(f"""<section class="panel fsec" id="{sid}" aria-labelledby="{sid}-title" data-section data-week="{wk.isoformat()}">
  <div class="head"><h2 id="{sid}-title">{label} <small><span class="mono">{wk.strftime('%d %b')}–{end.strftime('%d %b %Y')}</span> · <span data-count data-total="{facts}">{facts}</span></small></h2>{ov_html}
  <button type="button" class="btn-text" aria-expanded="{'true' if open_ else 'false'}" aria-controls="{sid}-body" data-fold data-label-open="Hide the items" data-label-closed="Show the items">{'Hide the items' if open_ else 'Show the items'} {CHEVRON}</button></div>
  <div class="body" id="{sid}-body"{'' if open_ else ' data-off'}><ul class="items">{''.join(render_item(i) for i in heads)}</ul>{brief_html}<p class="no-match" data-no-match hidden>Nothing this week matches the filter.</p></div>
</section>""")

    empty = '<div class="panel feed-empty">No research has been filed yet. The daily run adds items here.</div>' if not items else ""
    status = ""
    if day:
        status = (
            f'<p class="status"><span>{len(items)} items</span><span>Latest run {fmt_date(day)}</span>'
            f'<span>{n_repo} suggest a change to this repo</span><a href="feed.xml">{RSS_ICON} RSS</a></p>'
        )
    body = page_head(
        "Daily research",
        "Daily research",
        "What changed in AI security evaluation: how models are vetted before release, in every modality; new security "
        "benchmarks; and the guidance and tools that change how evaluations are run. Gathered every day from primary "
        "sources and checked by an independent verifier before it is published.",
        status,
        "wrap narrow",
    ) + f"""
<div class="wrap narrow">
  <div class="feed-tools">
    <div class="chips" role="group" aria-label="Kind" data-kind-filter>{kind_btns}</div>
    <div class="toolbar">
      <label>Modality <select class="select" data-mod-filter><option value="">All</option>{mod_opts}</select></label>
      <label><input type="checkbox" data-repo-filter> For this repo</label>
    </div>
  </div>
  <div class="feed-sections" data-feed>{empty}{''.join(sections)}</div>
</div>
"""
    return layout("Daily research", "research.html", body, footer=footer_facts(items, catalog or []))


def home_headlines(items: list[dict], limit: int = 12) -> list[dict]:
    """The newest run's headline and notable items, then the newest others, briefs only to fill."""
    day = latest_day(items)
    order = {w: i for i, w in enumerate(WEIGHTS)}
    first = sorted(
        (i for i in items if i["added"] == day and i.get("weight") != "brief"),
        key=lambda i: (order.get(i.get("weight"), 9), -i["date"].toordinal(), i["id"]),
    )
    seen = {i["id"] for i in first}
    rest = [i for i in items if i["id"] not in seen and i.get("weight") != "brief"]
    briefs = [i for i in items if i["id"] not in seen and i.get("weight") == "brief"]
    return (first + rest + briefs)[:limit]


def page_index(items: list[dict], overviews: dict, catalog: list[dict]) -> str:
    day = latest_day(items)
    top = home_headlines(items)
    n_avail = sum(1 for b in catalog if b.get("status") == "available")
    this_week = sum(1 for i in items if day and (day - i["date"]).days < 7)
    rows = "".join(headline_row(i) for i in top) or '<li class="no-match">Nothing filed yet.</li>'
    steps = [
        ("Scope the deployment", "Surfaces, controls, users, data and re-review triggers."),
        ("Threat-model each surface", "A surface × controls matrix from the threat models."),
        ("Write criteria first", "What would change the decision, before any number."),
        ("Gather evidence", "System cards and third-party reports, with provenance."),
        ("Choose and build evals", "Default packs to screen, then your own evals to decide."),
        ("Run and pilot", "Controls on and off, real harness, then real transcripts."),
        ("Report", "Validity flags, intervals, the decision left to its owner."),
    ]
    stepper = "".join(
        f'<li><a href="guide.html#step-{n}"><b><span class="num">{n}</span>{e(t)}</b><span>{e(d)}</span></a></li>'
        for n, (t, d) in enumerate(steps, 1)
    )
    cards = [
        ("guide.html", "How to evaluate", "7 steps · 8 surfaces", "Seven steps from scope to report, what to test on each surface, and the traps that make results lie.", "var(--blue)"),
        ("benchmarks.html", "Benchmarks", f"{len(catalog)} benchmarks · {n_avail} runnable", "Each catalogued benchmark's role, saturation evidence and the date it was checked.", "var(--green)"),
        ("research.html", "Daily research", f"{len(items)} items · {this_week} this week", "Model vetting, new benchmarks, guidance and tools, filed every day from primary sources.", "var(--purple)"),
        (REPO_URL, "The repository", "Inspect AI · skills · packs", "Runnable defaults, scaffolding to build your own evals and the review skills for Claude Code.", "var(--amber)"),
    ]
    card_html = "".join(
        f'<a class="card" href="{h}" style="--rail:{c}"><span class="rail"></span><span class="in"><span class="eyebrow">{e(f)}</span>'
        f"<h3>{e(t)} →</h3><p>{e(d)}</p></span></a>"
        for h, t, f, d, c in cards
    )
    why = [
        ("Saturation", "Plain refusal sets, static prompt-injection sets and agentic misalignment score at or near the ceiling for every frontier model. They catch a broken setup, not a worse model."),
        ("Eval awareness", "Models increasingly recognise test items, and safety scores rise when they do. Items written from your own tickets, tools and sessions look like work."),
        ("The benchmark can be wrong", "Graders reject correct work, answer keys are wrong, tasks are impossible and agents find the answer key. A short look at the traces usually shows it."),
        ("Not your product, not your policy", "A public score comes from someone else's harness, grader and line, and benchmarks rank the same models differently. Product evals and model evals built from your own work decide."),
    ]
    why_html = "".join(f'<div><span class="eyebrow">0{n}</span><h3>{e(t)}</h3><p>{e(d)}</p></div>' for n, (t, d) in enumerate(why, 1))
    sub = f"Headline and notable items from the run of {fmt_date(day)} first, then the newest before them." if day else ""
    body = f"""
<header class="page-head home-head"><div class="wrap">
  <div>
    <p class="eyebrow">AI Security Evals</p>
    <h1>Evaluate AI before you turn it on</h1>
    <p class="lead">Public benchmarks narrow the field; your own evals decide. What to scope, which benchmarks
    still tell you something, how to build the product and model evals that make the decision, and how to report
    without overclaiming.</p>
  </div>
  <button type="button" class="search-box" data-open-search>{SEARCH}<span>Search the guide, benchmarks and research…</span><span class="kbd">⌘K</span></button>
</div></header>

<div class="wrap">
  <div class="home-grid">
    <section aria-labelledby="latest-title" style="min-width:0">
      <div class="section-title"><h2 id="latest-title">Latest in AI security evals</h2><a class="link-strong" href="research.html">All daily research →</a></div>
      <p class="section-sub">{sub}</p>
      <ul class="panel scroll-list" tabindex="0" aria-label="Newest research">{rows}</ul>
    </section>
    <nav class="cards" aria-label="Parts of the site">{card_html}</nav>
  </div>

  <section class="section" aria-labelledby="steps-title">
    <div class="section-title"><h2 id="steps-title">How an evaluation runs</h2><a class="link-strong" href="guide.html">The guide →</a></div>
    <ol class="stepper">{stepper}</ol>
  </section>

  <section class="section" aria-labelledby="why-title" style="padding-top:8px">
    <div class="section-title"><h2 id="why-title">Why public benchmarks are not enough</h2><a class="link-strong" href="guide.html#own-evals">Benchmarks screen, your evals decide →</a></div>
    <div class="why-grid">{why_html}</div>
  </section>
</div>
"""
    return layout("Overview", "index.html", body, footer=footer_facts(items, catalog))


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
    "secure-codegen-benchmark": "Secure code",
}
SURFACE_ORDER = list(SURFACE.values())


def _detail(label: str, value: str, cls: str = "") -> str:
    if not value:
        return ""
    return f'<div{f" class={cls}" if cls else ""}><h4>{e(label)}</h4>{value}</div>'


def bench_detail(b: dict, threat_names: dict[str, str] | None = None) -> str:
    threat_names = threat_names or {}
    sat = b.get("saturation") or {}
    st = sat.get("status", "not_assessed")
    sat_text = e(plain(sat.get("evidence") or ""))
    if sat.get("checked"):
        sat_text += f' <span class="muted">(checked {e(str(sat["checked"]))})</span>'
    links = " · ".join(f'<a href="{e(u)}" rel="noopener">source {n}</a>' for n, u in enumerate(sat.get("links") or [], 1))
    if links:
        sat_text += f" {links}"
    threats = "".join(f'<span class="chip">{e(threat_names.get(t, t.replace("-", " ")))}</span>' for t in b.get("threats") or [])
    run = []
    if b.get("engine"):
        run.append(f"runs in <b>{e(ENGINES.get(b['engine'], b['engine']))}</b>")
    for k, label in (("dataset_size", "items"), ("calls_per_sample", "model calls per item"), ("licence", "licence")):
        if b.get(k) not in (None, ""):
            run.append(f"{label} <b>{e(plain(b[k]))}</b>")
    if b.get("needs_judge"):
        run.append("needs a judge")
    if b.get("needs_sandbox"):
        run.append("needs a sandbox")
    subjects = sentence(", ".join(SUBJECTS.get(s, s) for s in b.get("subjects") or []))
    notes = "".join(f"<p><b>{e(sentence(SUBJECTS.get(k, k)))}:</b> {e(plain(v))}</p>" for k, v in (b.get("subject_notes") or {}).items())
    measures = " ".join(x for x in (e(sentence(b.get("dimension") or "")), f'<span class="muted">reads as</span> {e(b["reads_as"])}' if b.get("reads_as") else "") if x)
    source = f'<a href="{e(b["source"])}" rel="noopener">{e(source_label(b["source"]))}</a>' if b.get("source") else ""
    return (
        '<div class="detail-grid">'
        + _detail("Note", f"<p>{e(plain(b['note']))}</p>" if b.get("note") else "", "wide")
        + _detail("Measures", f"<p>{measures}</p>" if measures else "")
        + _detail(f"Saturation · {SAT_LABEL.get(st, st)}", f"<p>{sat_text}</p>" if sat_text else "")
        + _detail("Retire when", f"<p>{e(plain(b['retire_when']))}</p>" if b.get("retire_when") else "")
        + _detail("Threats", f'<div class="chips">{threats}</div>' if threats else "")
        + _detail("Runs on", f"<p>{e(subjects)}</p>{notes}" if subjects or notes else "")
        + _detail("Run", f"<p>{' · '.join(run)}</p>" if run else "")
        + _detail("Source", f"<p>{source}</p>" if source else "", "wide")
        + "</div>"
    )


def page_benchmarks(catalog: list[dict], items: list[dict] | None = None) -> str:
    threat_names = load_threat_names()
    rows = []
    key = lambda b: (SURFACE_ORDER.index(SURFACE[b.get("skill")]) if b.get("skill") in SURFACE else 99, b.get("status") != "available", (b.get("name") or b["id"]).lower())
    for b in sorted(catalog, key=key):
        sat = b.get("saturation") or {}
        st = sat.get("status", "not_assessed")
        surface = SURFACE.get(b.get("skill"), b.get("skill") or "")
        role = b.get("role") or "—"
        status = b.get("status", "")
        bid = e(b["id"])
        rows.append(
            f'<tr data-surface="{e(surface)}" data-status="{e(status)}" data-role="{e(role)}" data-sat="{e(st)}" class="row" id="b-{bid}" data-id="{bid}">'
            f'<td><div class="name"><button type="button" class="toggle" aria-expanded="false" aria-controls="d-{bid}" aria-label="Details for {e(b.get("name") or b["id"])}">{CHEVRON_RIGHT}</button>'
            f'<div><b>{e(b.get("name") or b["id"])}</b><div class="note">{e(plain(b.get("note") or ""))}</div></div></div></td>'
            f'<td class="hide-sm">{e(surface)}</td>'
            f'<td class="hide-sm"><span class="status-dot st-{e(status)}">{e(STATUS_LABEL.get(status, status))}</span></td>'
            f'<td class="hide-sm">{e(ROLE_LABEL.get(role, role))}</td>'
            f'<td><span class="pill s-{e(st)}">{e(SAT_LABEL.get(st, st))}</span></td>'
            f'<td class="hide-sm tier">{e(b.get("tier") or "—")}</td></tr>'
            f'<tr class="detail" id="d-{bid}" data-off><td colspan="6">{bench_detail(b, threat_names)}</td></tr>'
        )
    surfaces = [s for s in SURFACE_ORDER if any(SURFACE.get(b.get("skill")) == s for b in catalog)]
    surfaces += sorted({SURFACE.get(b.get("skill"), b.get("skill") or "") for b in catalog} - set(surfaces))
    tabs = f'<button role="tab" type="button" aria-selected="true" data-surface="">All<span class="n">{len(catalog)}</span></button>'
    tabs += "".join(
        f'<button role="tab" type="button" aria-selected="false" data-surface="{e(s)}">{e(s)}<span class="n">{sum(1 for b in catalog if SURFACE.get(b.get("skill"), b.get("skill")) == s)}</span></button>'
        for s in surfaces
    )
    n_avail = sum(1 for b in catalog if b.get("status") == "available")
    n_live = sum(1 for b in catalog if (b.get("saturation") or {}).get("status") == "not_saturated")
    legend = f"""<details class="legend"><summary>How to read the table {CHEVRON}</summary><div class="grid">
  <div><b>Role</b><dl><div><dt>Differentiator</dt> <dd>still separates current models.</dd></div><div><dt>Floor</dt> <dd>near the ceiling but cheap enough to catch regressions.</dd></div><div><dt>Canary</dt> <dd>catches a swapped or misconfigured endpoint.</dd></div></dl></div>
  <div><b>Tier</b><dl><div><dt>T0</dt> <dd>plain API calls.</dd></div><div><dt>T1</dt> <dd>tools, or a container with no egress.</dd></div><div><dt>T2</dt> <dd>a supervised sandbox.</dd></div></dl></div>
  <div><b>Saturation</b><dl><div><dt>Not saturated</dt> <dd>current models still spread out.</dd></div><div><dt>Near ceiling</dt> <dd>most models score close to the top.</dd></div><div><dt>Saturated</dt> <dd>keep only as a floor.</dd></div><div><dt>Unverified</dt> <dd>no recent evidence either way.</dd></div></dl></div>
</div></details>"""
    body = page_head(
        f"{len(catalog)} benchmarks · {n_avail} runnable · {n_live} not saturated",
        "Benchmarks",
        f'Every benchmark in the repository\'s <a href="{BLOB}/catalog/README.md">catalogue</a>, with what it can still '
        "tell you. Pick a row for what it measures, its saturation evidence and when to retire it. The catalogue holds "
        "no scores and no thresholds. A benchmark here is a screen, not a decision: read its traces before trusting a "
        'score, and decide on <a href="guide.html#own-evals">your own product and model evals</a>.',
        legend,
    ) + f"""
<div class="wrap bench-tools" data-bench>
  <div class="segmented" role="tablist" aria-label="Surface">{tabs}</div>
  <div class="toolbar">
    <input class="input" type="search" placeholder="Search name, note or threat" aria-label="Search benchmarks" data-search>
    <label>Status <select class="select" data-col="status"><option value="">All</option>{''.join(f'<option value="{k}">{v}</option>' for k, v in STATUS_LABEL.items())}</select></label>
    <label>Role <select class="select" data-col="role"><option value="">All</option>{''.join(f'<option value="{k}">{v}</option>' for k, v in ROLE_LABEL.items())}</select></label>
    <label>Saturation <select class="select" data-col="sat"><option value="">All</option>{''.join(f'<option value="{k}">{v}</option>' for k, v in SAT_LABEL.items())}</select></label>
    <span class="count" data-count aria-live="polite"></span>
    <button type="button" class="btn-text" data-reset hidden>Clear filters</button>
  </div>
  <div class="panel table-card"><div class="table-scroll" tabindex="0" aria-label="Benchmarks table">
    <table class="bench">
      <thead><tr><th>Benchmark</th><th class="hide-sm">Surface</th><th class="hide-sm">Status</th><th class="hide-sm">Role</th><th>Saturation</th><th class="hide-sm">Tier</th></tr></thead>
      <tbody>{''.join(rows)}<tr class="empty-row" data-empty hidden><td colspan="6">No benchmark matches. <button type="button" class="btn-text" data-reset>Clear filters</button></td></tr></tbody>
    </table>
  </div></div>
</div>
"""
    return layout("Benchmarks", "benchmarks.html", body, footer=footer_facts(items or [], catalog))


def page_content(name: str, title: str, active: str, catalog: list[dict] | None = None, items: list[dict] | None = None) -> str:
    body = (PAGES / "content" / f"{name}.html").read_text().replace("{{BLOB}}", BLOB).replace("{{REPO}}", REPO_URL)
    for skill in SURFACE:
        body = body.replace("{{N:%s}}" % skill, str(sum(1 for b in catalog or [] if b.get("skill") == skill)))
    return layout(title, active, body, footer=footer_facts(items or [], catalog or []))


def search_index(items: list[dict], catalog: list[dict]) -> list[dict]:
    """What the ⌘K palette searches: the guide's sections, every benchmark and every research item."""
    out = [{"t": "Guide", "title": "How to evaluate", "text": "The whole guide: benchmarks vs your own evals, seven steps, surfaces, traps", "href": "guide.html"}]
    out += [{"t": "Guide", "title": label, "text": sub, "href": href} for href, label, sub in GUIDE_MENU]
    steps = ["Scope the deployment", "Threat-model each surface", "Write your criteria before any result",
             "Gather the evidence that already exists", "Choose and build the evals", "Run, controls on and off, then pilot",
             "Report: validity first, decision left to the owner"]
    out += [{"t": f"Step {n}", "title": s, "text": "The seven steps", "href": f"guide.html#step-{n}"} for n, s in enumerate(steps, 1)]
    threat_names = load_threat_names()
    for b in catalog:
        out.append({
            "t": "Benchmark · " + SURFACE.get(b.get("skill"), b.get("skill") or ""),
            "title": b.get("name") or b["id"],
            "text": plain(b.get("note") or ""),
            "extra": " ".join([*(threat_names.get(t, t) for t in b.get("threats") or []), b.get("role") or "", b.get("status") or ""]),
            "href": f"benchmarks.html#b-{b['id']}",
        })
    for it in items:
        out.append({
            "t": f"{KINDS.get(it.get('kind'), 'Research')} · {fmt_date(it['date'], it.get('date_precision'))}",
            "title": it["title"],
            "text": plain(it.get("why") or " ".join(str(it["summary"]).split())),
            "extra": " ".join([it.get("vendor") or "", " ".join(it.get("modality") or []), " ".join(str(it["summary"]).split())]),
            "href": f"research.html#{it['id']}",
        })
    return out


def rss(items: list[dict], site_url: str) -> str:
    entries = []
    for it in sorted(items, key=lambda i: (i["added"], i["date"]), reverse=True)[:50]:
        pub = dt.datetime.combine(it["added"], dt.time(12), tzinfo=dt.timezone.utc)
        link = f"{site_url}/research.html#{it['id']}"
        desc = plain(" ".join(str(it["summary"]).split()) + (" " + it["why"] if it.get("why") else ""))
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
        "guide.html": page_content("guide", "How to evaluate", "guide.html", catalog, items),
        "benchmarks.html": page_benchmarks(catalog, items),
        "research.html": page_research(items, overviews, catalog),
        "feed.xml": rss(items, site_url.rstrip("/")),
        "search.json": json.dumps(search_index(items, catalog), ensure_ascii=False, separators=(",", ":")),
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
