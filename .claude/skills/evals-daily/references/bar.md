# The bar

**Scope test, first.** Does this change how someone would evaluate a model, or read a
benchmark result? If the honest answer needs a stretch ("it shows labs should secure their
test servers", "score whole operations, not single requests"), it is out. The `why` line must
follow from an evaluation, a benchmark or a model's tested behaviour, not from a lesson drawn
out of a breach.

| In | Out |
|---|---|
| New benchmarks, datasets and leaderboards | Breaches and thefts, including of a lab's model code or weights |
| Benchmarks shown saturated, contaminated, broken or badly scored | Malware, malicious packages or skills, and attack campaigns, even when run with AI agents |
| New ways to test models: methods, judges, statistics, eval tools | Exploited flaws and CVEs, including in AI products and agent tools |
| New models: what they were tested on and how they did | General security controls, architecture and hardening advice |
| New or changed safeguards that could move benchmark results (refusals, classifiers, fallback models, access tiers) | Policy, legal or business news with no evaluation content |

The out column belongs to the owner's separate AI security architecture feed. Log such a lead
under *turned down* as "out of scope: incident" or "out of scope: control" and move on.

**The narrow exception.** A real-world event is in only when the published finding is itself
about an evaluation or a model's behaviour under test: a benchmark whose answers leaked, a
model that broke out of or cheated in an evaluation, a lab's report on how its own model
behaved. File it as `research` or `vetting`. The `incident` kind is closed to new items, and
the lint rejects it.

**In:** something published in the window that changes how a reader would vet a model or
run an AI security evaluation: a system card's evaluation results, a pre-deployment report, a
new benchmark, evidence a benchmark is saturated or unreliable, guidance on method, a tool
release that adds a capability, a safeguard change that could move benchmark results.

**Always in:** every new frontier model and top open-weight model released in the window,
with what it was evaluated on and how it did, or, when nothing was published, a `brief` item
saying so ([model-releases.md](model-releases.md)). A missing safety evaluation for such a
model is itself something a reader vetting it needs to know.

**Out:** everything in the out column above; general AI news with no evaluation angle; product launches with no published
evaluation, other than the model releases above; opinion pieces with no evidence; a paper that only proposes an attack or a defence
with no reusable benchmark or measurement lesson (file it only if its evaluation finding is
the point); anything first released before the window (an arXiv v2 of an older paper, a repo
whose first release is older); a lead you could not open.

**One event, one item.** A system card and the press release about it are one item with two
sources. Follow-ups join a `story`.

**Kind.** `vetting` names a specific model or a lab's pre-release process; `benchmark` is
something you could run; `research` is a finding; `guidance` is how-to; `tool` is software;
`incident` is closed: older items keep it, new ones never use it.

**Weight.** `headline`: a reader running evaluations would be poorly served not knowing it
today (a frontier system card with new risk ratings, a government evaluator's major finding,
a widely used benchmark shown saturated or broken). At most three a day. `notable`: worth
reading this week. `brief`: worth a line.

**Text.** Plain past tense. Attribute claims to whoever made them ("the authors reported",
"AISI said"). Keep the source's hedges; never turn "may" into "does". Numbers exactly as the
source gives them. Vendor-reported results say so. The site is read by people, not by this
repo's tooling: write names, never ids, keys, file paths or flags ("the guardrail benchmark",
"a second-judge agreement check", not `gate-benchmark`, `judge_check` or `--epochs`). The lint
rejects snake_case, file paths and flags in titles, summaries, why and repo notes.

**Repo suggestions.** Add `repo` only when the item gives a concrete reason to change this
repository: a benchmark to catalogue (name the skill and pack), a saturation status to
update, a threat to add to a threat model because an evaluation
showed it, a method rule for `docs/design.md`.
