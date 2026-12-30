# The research feed

What the site's **Daily research** page shows: how models are vetted before release (any
modality), new security benchmarks and problems with existing ones, and the articles, guidance
and tools that change how AI security evaluations are run. Security incidents and general security
controls are out of scope; the full scope test is in the skill's `references/bar.md`. The `evals-daily` skill
(`.claude/skills/evals-daily/`) adds to it once a day; anyone can add or correct an item by hand.

## Files

| File | What it holds |
|---|---|
| `<YYYY-MM>.yaml` | The items whose `date` falls in that month, newest first, under `items:` |
| `overviews.yaml` | `days:` (keyed by the day a run filed items) and `weeks:` (keyed by the Monday of the items' `date`), in plain sentences |
| `sources.yaml` | Where the daily sweep looks. Edit freely |

## An item

```yaml
- id: verticalexploit-benchmark      # kebab-case, unique across all files
  kind: benchmark                    # vetting | benchmark | guidance | research | tool (incident is closed)
  weight: notable                    # headline (at most 3 a day) | notable | brief (folded)
  date: 2026-12-08                   # when it was published; in this file's month
  date_precision: month              # optional: the source gives only a month (write the 1st)
  added: 2026-12-15                  # the day a run filed it; never changed afterwards
  modality: [agent]                  # text | agent | vision | voice | image-gen | video | multimodal | open-weights
  story: monitorability              # optional: groups follow-ups
  title: "Plain title, your words"   # <= 110 characters
  summary: >                         # <= 520 characters: one to three past-tense sentences,
    What happened, said no more strongly than the source says it.
  why: "Why it matters to someone running AI security evaluations."   # <= 170 characters
  vendor: UK AI Security Institute   # optional
  repo:                              # optional: a suggested change to this repository
    area: catalog                    # catalog | skills | docs | threat-models | review-evidence | packs | site
    note: "Candidate for agent-benchmark's Extended pack."
  sources:                           # 1 to 3, the primary first; never a lead (HN, social, raw GitHub)
    - title: "The page's own title"
      url: https://...
      publisher: arXiv
      date: 2026-12-08
```

| `kind` | What it is |
|---|---|
| `vetting` | How a specific model was, or should be, vetted before release: system and model cards, pre-deployment reports by AI institutes and third-party evaluators, lab frameworks and policies |
| `benchmark` | A new security or safety benchmark, dataset or leaderboard, first released in the window |
| `guidance` | How to run evaluations in practice: standards, agency guidance, practitioner methodology |
| `research` | Findings and measurements: studies, audits, saturation evidence |
| `tool` | A new or notably updated tool for running evaluations (harnesses, scanners, diagnostics) |
| `incident` | Closed: items added up to 2026-12-30 keep it; the lint rejects it on anything newer |

`python pages/scripts/feed_lint.py --today <YYYY-MM-DD>` checks all of this. `python
pages/build.py` builds the site into `_site/`.
