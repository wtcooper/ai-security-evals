"""Tests for the GitHub Pages build and the feed lint. Run: pytest pages/tests -q"""

import re
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import build  # noqa: E402
import feed_lint  # noqa: E402


def test_build_writes_every_page(tmp_path):
    stats = build.build(tmp_path / "site")
    for name in ("index.html", "guide.html", "benchmarks.html", "research.html", "feed.xml", ".nojekyll"):
        assert (tmp_path / "site" / name).exists(), name
    assert stats["items"] > 0 and stats["benchmarks"] > 0


def test_every_item_and_benchmark_is_rendered(tmp_path):
    build.build(tmp_path / "site")
    research = (tmp_path / "site" / "research.html").read_text()
    for it in build.load_feed():
        assert f'id="{it["id"]}"' in research
    bench = (tmp_path / "site" / "benchmarks.html").read_text()
    assert bench.count("<tr data-surface") == len(build.load_catalog())


def test_internal_links_resolve(tmp_path):
    out = tmp_path / "site"
    build.build(out)
    for page in out.glob("*.html"):
        for href in re.findall(r'(?:href|src)="([^"]+)"', page.read_text()):
            if href.startswith(("http", "#", "mailto:")):
                continue
            target = href.split("#")[0].split("?")[0]
            assert (out / target).exists(), f"{page.name} links to missing {href}"


def test_every_page_has_the_nav_shield_as_its_tab_icon(tmp_path):
    out = tmp_path / "site"
    build.build(out)
    for page in out.glob("*.html"):
        text = page.read_text()
        for name in ("favicon.svg", "favicon-48.png", "apple-touch-icon.png"):
            assert f'href="assets/{name}"' in text, f"{page.name} lacks {name}"
    shape = re.search(r' d="([^"]+)"', build.SHIELD).group(1)
    assert shape in (out / "assets" / "favicon.svg").read_text()


def test_the_guide_is_one_plain_link_in_both_menus(tmp_path):
    out = tmp_path / "site"
    build.build(out)
    for page in out.glob("*.html"):
        navs = re.findall(r'<nav class="(?:nav|mobile-nav)".*?</nav>', page.read_text(), flags=re.S)
        assert len(navs) == 2, page.name
        for nav in navs:
            assert re.findall(r'href="(guide\.html[^"]*)"', nav) == ["guide.html"], page.name


def test_real_feed_is_lint_clean():
    errors, _ = feed_lint.lint()
    assert errors == []


def _feed(tmp_path, body, overviews="days: {}\nweeks: {}\n"):
    d = tmp_path / "feed"
    d.mkdir()
    (d / "2026-12.yaml").write_text(textwrap.dedent(body))
    (d / "overviews.yaml").write_text(overviews)
    return d


GOOD = """
  - id: a-thing
    kind: benchmark
    weight: notable
    date: 2026-12-02
    added: 2026-12-03
    modality: [agent]
    title: "A new agent benchmark"
    summary: "It measures things."
    sources:
      - {title: T, url: "https://example.org/a", publisher: P, date: 2026-12-02}
"""


def test_lint_accepts_a_good_item(tmp_path):
    d = _feed(tmp_path, "items:" + GOOD, "days:\n  2026-12-03: x\nweeks: {}\n")
    errors, _ = feed_lint.lint(d, today=build._as_date("2026-12-03"))
    assert errors == []


def test_lint_catches_bad_items(tmp_path):
    bad = GOOD.replace("kind: benchmark", "kind: rumour").replace("https://example.org/a", "https://news.ycombinator.com/item?id=1")
    dup = GOOD.replace("https://example.org/a", "https://example.org/b")
    early = GOOD.replace("id: a-thing", "id: b-thing").replace("added: 2026-12-03", "added: 2026-12-01").replace(
        "A new agent benchmark", "Something else entirely").replace("https://example.org/a", "https://example.org/c")
    d = _feed(tmp_path, "items:" + bad + dup + early)
    errors, _ = feed_lint.lint(d, today=build._as_date("2026-12-03"))
    text = "\n".join(errors)
    assert "kind must be" in text
    assert "is a lead, not a source" in text
    assert "used 2 times" in text
    assert "is before date" in text
    assert "no day overview" in text


def test_lint_rejects_new_security_incidents(tmp_path):
    old = GOOD.replace("kind: benchmark", "kind: incident")
    new = old.replace("a-thing", "b-thing").replace("added: 2026-12-03", "added: 2026-12-31").replace(
        "A new agent benchmark", "Something else entirely").replace("https://example.org/a", "https://example.org/b")
    errors, _ = feed_lint.lint(_feed(tmp_path, "items:" + old + new))
    assert [e for e in errors if "out of scope" in e] and all("b-thing" in e for e in errors)


def test_lint_caps_headlines(tmp_path):
    items = ""
    for n in range(4):
        items += GOOD.replace("a-thing", f"thing-{n}").replace("notable", "headline").replace(
            "https://example.org/a", f"https://example.org/{n}").replace("A new agent benchmark", f"Headline number {n} about {'x' * n * 9}")
    d = _feed(tmp_path, "items:" + items, "days:\n  2026-12-03: x\nweeks: {}\n")
    errors, _ = feed_lint.lint(d)
    assert any("4 headlines" in e for e in errors)


def _visible_text(page: Path) -> str:
    """What a reader sees: tags, scripts, styles and copy-paste command blocks removed."""
    import html as _html
    t = re.sub(r"<script.*?</script>|<style.*?</style>|<pre.*?</pre>", " ", page.read_text(), flags=re.S)
    return _html.unescape(re.sub(r"<[^>]+>", " ", t))


def test_site_shows_names_not_ids(tmp_path):
    """The site is for people: no catalogue ids, threat ids, skill folders or snake_case keys on any page."""
    out = tmp_path / "site"
    build.build(out)
    catalog = build.load_catalog()
    for b in catalog:
        assert "_" not in b["name"] and "inspect_evals" not in b["name"], f"catalogue name is a code name: {b['name']}"
    threat_ids = {t for b in catalog for t in b.get("threats") or []}
    skill_ids = set(build.SKILL_NAMES)
    for page in out.glob("*.html"):
        text = _visible_text(page)
        snake = sorted(set(re.findall(r"\b[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+\b", text)))
        assert snake == [], f"{page.name} shows code names: {snake[:10]}"
        words = set(re.findall(r"(?<![\w/.-])[a-z0-9]+(?:-[a-z0-9]+)+(?![\w-])", text))
        assert not (words & skill_ids), f"{page.name} shows skill ids: {sorted(words & skill_ids)}"
        chips = set(re.findall(r'<span class="chip">([^<]*)</span>', page.read_text()))   # prose may say "over-refusal"
        assert not (chips & threat_ids), f"{page.name} shows threat ids: {sorted(chips & threat_ids)}"


def test_lint_rejects_code_names(tmp_path):
    bad = GOOD.replace('summary: "It measures things."', 'summary: "It sets judge_check and --epochs in docs/design.md."')
    d = _feed(tmp_path, "items:" + bad, "days:\n  2026-12-03: x\nweeks: {}\n")
    errors, _ = feed_lint.lint(d, today=build._as_date("2026-12-03"))
    text = "\n".join(errors)
    assert "`judge_check`" in text and "`--epochs`" in text and "`docs/design.md`" in text
