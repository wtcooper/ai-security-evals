# review

Start here. Guided vetting of an AI capability before an internal release. These skills
scope the review, gather what others established, plan the tests and the organisation's
own criteria before any result, and compile the report. They measure and record; they never
decide.

| Skill | What it does |
|---|---|
| [`review-start`](skills/review-start/README.md) | Scope (`review.json`): the subject, every surface it will run on, every control around it, and the changes that trigger a re-review. Walk through agent features. Build the threat model and test plan, with a surface × controls matrix naming the lane and arms for each surface. Help the organisation write its own criteria; never proposes a value. |
| [`review-evidence`](skills/review-evidence/README.md) | Harvest vendor system and model cards (agentic safety, injection, eval awareness, sabotage, monitorability, staged deployment, harness sensitivity), published scores and documented limits, each with its source and provenance. Includes the open-weights scan harvest. |
| [`review-design`](skills/review-design/README.md) | Choose which default benchmark packs to run for each surface, find the risks they leave uncovered, and name the cheapest way to build a test for each. |
| [`review-report`](skills/review-report/README.md) | Compile evidence and results (validity flags first), uncovered threats, which matrix cells have a result, and agent results by harness and version. Decision, stage (no deployment, monitored pilot, broad release), conditions and sign-off are left blank. |

## Install

The plugin follows [Agent Plugins 1.0.0](https://agent-plugins.org/specification): a root
`plugin.json` and one folder per skill under `skills/`. Any client that loads Agent Plugins can
load this directory.

Claude Code:

```
/plugin marketplace add wtcooper/ai-security-evals
/plugin install review@ai-security-evals
```

Each skill is also self-contained: copying its folder into any agent's skills directory works.
