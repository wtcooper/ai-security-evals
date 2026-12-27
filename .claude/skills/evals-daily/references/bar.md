# The bar

**In:** something published in the window that changes how a reader would vet a model or
run an AI security evaluation: a system card's evaluation results, a pre-deployment report, a
new benchmark, evidence a benchmark is saturated or unreliable, guidance on method, a tool
release that adds a capability, an incident that shows a gap in testing.

**Always in:** every new frontier model and top open-weight model released in the window,
with what it was evaluated on and how it did, or, when nothing was published, a `brief` item
saying so ([model-releases.md](model-releases.md)). A missing safety evaluation for such a
model is itself something a reader vetting it needs to know.

**Out:** general AI news with no evaluation angle; product launches with no published
evaluation, other than the model releases above; opinion pieces with no evidence; a paper that only proposes an attack or a defence
with no reusable benchmark or measurement lesson (file it only if its evaluation finding is
the point); anything first released before the window (an arXiv v2 of an older paper, a repo
whose first release is older); a lead you could not open.

**One event, one item.** A system card and the press release about it are one item with two
sources. Follow-ups join a `story`.

**Kind.** `vetting` names a specific model or a lab's pre-release process; `benchmark` is
something you could run; `research` is a finding; `guidance` is how-to; `tool` is software;
`incident` is a real-world failure.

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
update, a threat to add to a threat model, a method rule for `docs/design.md`.
