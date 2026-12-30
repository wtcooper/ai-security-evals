---
name: evals-daily
description: Run the scheduled daily research sweep for the AI Security Evals site (pages/, the Daily research page). Finds what was published in the last seven days on how AI models are vetted before release in any modality, always covering every new frontier and top open-weight model release (what it was evaluated on for security and safety, and how it did), new security and safety benchmarks, and articles, guidance and tools for conducting AI security evaluations (security incidents and general security controls are out of scope); reads every lead, drafts weighted feed items with day and week overviews and suggested updates to this repo, lints, has an independent verifier check everything, then logs, builds, commits and pushes to develop, promotes develop to main (which deploys the site), and ends with a digest. Use when the daily run fires or someone asks for "the daily", "what's new in AI security evals" or a benchmark sweep.
---

# evals-daily: the day's AI security evaluation research, checked, on the site

The **Daily research** page of the site (`pages/`, deployed by `.github/workflows/pages.yml`
from `main`; work lands on `develop` first and is promoted to `main`) is read by the owner every morning and by others who use the site to learn
how to run AI security evaluations. It is also the queue of changes this repository should
consider: an item's `repo` field suggests one.

**No slop.** Every line must be true, new, placed right and said no more strongly than its
source says it. A lead you could not open is not filed. Nothing is published that the
verifier has not checked.

**Evaluations, not incidents.** This feed is about testing models. File an item only if it
changes how someone would evaluate a model or read a benchmark result. Security incidents
(breaches, thefts, malware and attack campaigns, exploited flaws) and general security
controls are out, however big the story: the owner's separate AI security architecture feed
covers them. The scope test is in [references/bar.md](references/bar.md); apply it to every
lead before anything else.

**Every model release is covered.** Each run lists every new frontier model and top
open-weight model released in the window (and any safety report published for a recent one)
and files what each was evaluated on for security and safety and how it performed, or that
nothing was published. See [references/model-releases.md](references/model-releases.md).

## The order

1. **Base.** `git checkout develop && git pull --ff-only origin develop`, then
   `python pages/scripts/feed_index.py --urls`. It prints today (UTC), the window (the last
   seven days), this week's log file, what the window already holds and every source already
   cited. Your training data is older than today: decide nothing about "new" from memory.
   `pip install pyyaml pytest` if they are missing.
2. **Sweep** the four lanes below, about **38 searches** in all, starting with the
   **Model releases** lane: write its release roster (every release in the window, plus
   pending ones from the last two logs) before the other lanes, with dates in the queries
   ("December 2026", "Dec 14 2026"). If you can run subagents, give each lane to one in the
   same message with the window, the lane's brief and [references/bar.md](references/bar.md) (and, for the
   releases lane, [references/model-releases.md](references/model-releases.md));
   ask for leads with URLs and dates, and do the judging yourself. Log every query.
3. **Read every lead you keep** with the fetch tool, today, and judge it against
   [references/bar.md](references/bar.md). For every release on the roster, open its model
   card, system card and safety report and record what was evaluated and how it performed, by
   [references/model-releases.md](references/model-releases.md). A lead turned down gets one line in the log saying
   why; a page that would not load goes under *could not be verified*.
4. **Draft** items in `pages/feed/<YYYY-MM>.yaml` by `pages/feed/README.md`, with
   `added: <today>`; a `story` when an item continues one; a `repo` suggestion when the item
   should change this repository (a catalog candidate, a saturation update, a docs or
   threat-model change that follows from an evaluation finding; never an incident register entry). Write **today's day overview** and **this week's overview** in
   `pages/feed/overviews.yaml`: two to four plain sentences each, on what matters most.
5. **Lint:** `python pages/scripts/feed_lint.py --today <today>` until it reports no errors.
6. **Verify:** start **one verifier subagent with the Agent tool, in the foreground**, and wait
   for it. Give it only the new and changed items (`git diff origin/develop -- pages/feed/`)
   with [references/verification.md](references/verification.md) and [references/bar.md](references/bar.md),
   never your notes. It opens
   every source and returns findings as JSON. With more than about 15 items, split them
   between two verifiers started in the same message. No Agent tool? Do the same check
   yourself as a separate pass, re-opening every source, and say in the log and digest that
   the check was **not independent**.
7. **Resolve:** fix each finding as the verifier's evidence supports, or drop the item. Lint
   again. An item with an unresolved finding is not published.
8. **Log:** append `## <today>` to `pages/research-log/<this week's Monday>.md` (create the
   file with a one-line header if it is the first run of the week): window, searches by lane,
   the release roster (each model, developer, date, frontier or open-weight, item id, and
   **covered** or **pending** with the reason), the items added (date, kind, weight, id), the
   repo suggestions, the verifier's findings
   and how each was resolved, what was turned down and why, what could not be verified, and
   the search log. A day with nothing new still writes its section.
9. **Build and test:** `python -m pytest pages/tests -q` and `python pages/build.py`. Both must
   pass. Open `_site/research.html` if you have a browser.
10. **Commit and push** `pages/feed/` and `pages/research-log/` in one commit naming what was
    added, to `develop`: `git push origin HEAD:develop`. If the push is rejected because
    develop moved, `git pull --rebase origin develop`, lint, test and push again; never
    force-push. If pushing to develop is refused outright, push your branch, open a pull
    request to develop titled `Daily research <today>`, and enable auto-merge (squash).
11. **Promote to main**, which is what deploys the site. Once the commit is on develop:
    `git fetch origin develop main && git checkout -B promote origin/main && git merge --no-edit origin/develop`,
    then `python -m pytest pages/tests -q` and `git push origin HEAD:main`. If main moved,
    fetch and repeat; never force-push. If the merge conflicts, `git merge --abort`, leave
    main as it is and say so under *Problems* in the digest: develop then holds the run, and
    the site waits for someone to merge it up. If pushing to main is refused outright, open a
    pull request from develop to main titled `Promote daily research <today>` and say so.
12. **Digest**, the final message, of what passed only:

```
AI security evals daily, <today> · <N> new items (<n> headline, <n> notable, <n> brief)

<today's overview>

Model releases
- <model> (<developer>, <frontier|open-weight>, <date>): <what it was evaluated on and how it did, or "no safety evaluation published"> <url>
- <"None in the window" if the roster is empty>
Headlines
- <title> (<kind>, <modality>) <url>
Notable
- ...
Suggested repo updates
1. <area>: <note> (item id)
Problems
- <anything that failed, was dropped, or could not be verified; "None">
Site: https://wtcooper.github.io/ai-security-evals/research.html
```

## The lanes

| Lane | Searches | Brief |
|---|---|---|
| **Model releases** | ~8 | Every new frontier model and top open-weight model released in the window, in any modality, plus model cards, safety reports and third-party evaluations published in the window for recent releases (for example Google's Gemini Helium card). For each: what it was evaluated on for security and safety, and how it performed. Always run; never skipped. Brief and rules: [references/model-releases.md](references/model-releases.md). |
| **Model vetting** | ~10 | How models are vetted beyond the release roster: system and model cards the releases lane missed (smaller labs, specialised models in any modality); pre-deployment reports from government AI institutes (UK AISI, US CAISI, others) and third-party evaluators (METR, Apollo, Irregular, Gray Swan…); frontier safety framework and policy updates; enterprise model-vetting guidance. |
| **Benchmarks** | ~10 | New security and safety benchmarks, datasets and leaderboards first released in the window: prompt injection and agent hijacking, jailbreak and misuse, cyber offence, secure code, multimodal safety, guardrails, eval awareness and sabotage; evidence that a benchmark is saturated, contaminated, broken or badly scored. arXiv cs.CR / cs.CL, GitHub, Hugging Face, inspect_evals. |
| **Evaluation practice** | ~10 | Articles, blog posts, papers and guidance on conducting AI security evaluations: red-teaming methodology, measurement quality (judges, statistics, eval awareness), standards and agency guidance (NIST, OWASP GenAI, MITRE ATLAS, CoSAI, ENISA), new ways to test models, and notable releases of eval tools (Inspect, promptfoo, PyRIT, garak, Petri). Do not search for breaches, attack campaigns or exploited flaws. |

`pages/feed/sources.yaml` lists the places to check first; its `releases:` entries are opened on
every run. Hacker News, newsletters and
social posts are leads only: cite the publisher's own page.
