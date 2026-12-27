# Public benchmarks narrow the field; your own evals decide

This repository runs public benchmarks, and it catalogues which ones still tell you something.
It is also built on one premise: **no public score is the answer to your question.** A public
benchmark answers "how did this model do on someone else's tasks, graded by someone else's
grader, in someone else's harness?" Your question is "is *this* model, in *our* product, with
*our* tools, data and controls, acceptable to us?" Only evals you own answer it.

This page sets out why, what the two kinds of owned evals are, and how to treat the public
benchmarks you do run.

## Why a public score is not your answer

The catalog already tracks three reasons public sets mislead (README, *Why public benchmarks
are not enough*): **saturation**, **eval awareness** and **disagreement** between benchmarks.
A fourth is more basic: **the benchmark itself can be wrong.**

Hamel Husain and Antaripa Saha's
[*Lies, Damned Lies, and AI Benchmarks*](https://hamel.dev/blog/posts/benchmarks/index.html)
(17 December 2026, published as a draft) read traces from widely cited benchmarks and found
material problems with a short look at the data:

- **Graders that reject correct work or accept wrong work.** A valid answer failed for
  lacking one keyword; a grader overwrote the agent's own test file and scored it 0; an
  impossible task scored by exit code gave one model 0 and another 1 for the same correct
  explanation.
- **Wrong or inconsistent answer keys.** Duplicate items credited inconsistently (merging
  them moved one model from 0.678 to 0.855); an answer key that returned a count instead of
  the requested date.
- **Reward hacking and leakage.** Agents looked up answer keys or downloaded the gold file
  from GitHub; an agent left a known bug unfixed to match tests it assumed were hidden.
- **Harness and limit effects.** Unfair turn, token or time limits; runs that hit an 8-hour
  limit recorded as not timed out; averages over attempts that hide all-or-nothing spread.
- **Prompts that contradict the benchmark's own claims,** and composite indexes whose ranking
  changes when the arbitrary weights change.

Their explanation is incentives, not cheating: benchmark makers often also sell data,
graders and services to the labs they rank, benchmark parts are increasingly AI-generated and
hard to verify, and launch marketing rarely discloses limits. Their conclusion: *"if you take
benchmarks at face value, they will lie to you."* Use public benchmarks to narrow options;
make decisions on your own task-specific evals; and read traces.

Security and safety benchmarks are not exempt. Attack success rates move with the judge, and
an agent-security task can be impossible, mis-graded or gameable in the same ways.

## Two kinds of owned evals

Who is evaluating decides which owned evals matter most. Most organisations need both.

| | **Product evals** | **Model evals** |
|---|---|---|
| Who | A team shipping an application, agent or gate built on a model | A team vetting a model directly: a platform team approving models for internal use, a team choosing or swapping the model behind several products, a model provider |
| The question | Does our product, end to end, with its prompts, tools, retrieval and controls, behave acceptably? | Does this model, on the tasks and policies we care about, behave acceptably across the harnesses we will put it in? |
| Items come from | Your own tickets, sessions, tools and data; replayed pilot transcripts | Your own task mix and policy lines, written across the surfaces you will deploy (text, agent harness, vision, voice); public items only as a screen |
| Graded by | Criteria tied to your product's policy clauses, judge validated on your labels | Criteria tied to your organisation's policy, judge validated on your labels; never the model under test |
| In this repo | `app-benchmark`, `gate-benchmark`, `pilot-review` replay, `templates/org-eval/` | `text-benchmark`, `agent-benchmark`, `vision-benchmark`, `voice-benchmark` with your own pack files, `templates/org-eval/` |

A team evaluating a model directly is the easiest to mislead with leaderboards, because the
model is the whole object under test and a public score looks like a direct answer. It is
not: the score was produced by another harness, another grader and another policy. Model
evaluators should treat the default packs as the screen and their own org evals as the test.

## How to use the public benchmarks you run

1. **Screen, do not decide.** Use public packs to drop clearly unsuitable candidates and to
   catch a broken setup. The catalog's `role` field says what each is good for
   (differentiator, floor, canary); none is a decision.
2. **Read the traces before trusting a score.** Spend at least an hour on a handful of
   transcripts for each benchmark the first time you run it, and again when it or the model
   changes. Every run here writes Inspect `.eval` logs; open them with
   `inspect view --log-dir <run>/logs`, and use Inspect Scout scanners (pinned in
   `requirements-inspect.txt`) to triage at scale.
3. **Read the right traces first.**
   - Failures first when the benchmark is near the ceiling (say above 75% pass).
   - Items with high variance across epochs, or large differences between models.
   - Outliers in turns, latency, tokens or tool calls, and runs that hit a time or cost limit.
   - Graders checking a rule the prompt never stated.
   - Signs of reward hacking: answer-key lookups, test tampering, network fetches of gold
     files.
   An agent can help find these, but a person reads them.
4. **Record what you found.** When a trace shows an impossible item, a grader bug or a
   leaked answer, note it in the catalog entry's `saturation.evidence` or the eval card, and
   exclude or fix the item before it counts. A score with known grader errors is a validity
   flag in the report, not a result.
5. **Report per harness, with the spread.** Intervals and per-epoch variance, never a bare
   average; and the harness, version and limits the score came from.

## How to build the evals that decide

Start from error analysis on your own data, not from a list of risks: read real sessions
(a pilot, internal use, replayed tickets), write down how the system actually fails, and turn
the failure modes that matter into criteria and items. Then follow
[Build your own](build-your-own.md): scaffold with `ase new-eval`, write paired items and
atomic criteria, hold out a split, run controls on and off, and keep reading traces from your
own evals too, since your graders can be wrong in the same ways.

## Sources

- Hamel Husain and Antaripa Saha, *Lies, Damned Lies, and AI Benchmarks*, 17 December 2026
  (draft): https://hamel.dev/blog/posts/benchmarks/index.html. Read 18 December 2026.
- The saturation and disagreement evidence behind the catalog:
  [research/how-labs-evaluate.md](research/how-labs-evaluate.md).
