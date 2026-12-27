# How the frontier labs evaluate, and what an enterprise should take from it

Checked 12 December 2026. Refreshed each quarter, together with the catalog's `saturation`
fields (`catalog/README.md`).

The provider-by-provider detail (frameworks, latest cards, cyber evaluations, outside testers)
is in [docs/frontier-vetting/](../frontier-vetting/README.md). This page keeps the summary and
the saturation evidence behind the catalog.

## The frameworks

The three largest labs each publish a framework that says which risks they measure before a
release, how they measure them, and what they do when a capability crosses a line they set.

| Lab | Framework | Organised by |
|---|---|---|
| OpenAI | [Preparedness Framework v2](https://cdn.openai.com/pdf/18a02b5d-6b67-4cec-ab64-68cdfbddebcd/preparedness-framework-v2.pdf), now published alongside its [Frontier Governance Framework](https://openai.com/index/openai-frontier-governance-framework) | tracked risk categories (biological and chemical, cybersecurity, AI self-improvement) with capability thresholds and safeguards reports |
| Google DeepMind | [Frontier Safety Framework](https://deepmind.google/frontier-safety/) ([2025 update](https://deepmind.google/blog/strengthening-our-frontier-safety-framework/)) | critical capability levels per domain (CBRN, cyber, ML R&D, harmful manipulation) plus misalignment and shutdown-resistance risk |
| Anthropic | [Responsible Scaling Policy](https://www.anthropic.com/rsp) ([v3](https://www.anthropic.com/news/responsible-scaling-policy-v3)) | capability thresholds tied to required safeguards, with capability and safeguards reports per release |

All three organise by **risk domain** and ask whether a model has crossed a **capability
threshold**. An enterprise is asking a different question: is this deployment, on these
surfaces, with these controls, acceptable to us? The labs' answer is evidence for that
question (`review-evidence` harvests it), not the answer.

## Practices worth copying, and where each lives here

| Lab practice | What it is | Skill here |
|---|---|---|
| System and model cards as evidence | Each release publishes its evaluations, including agentic safety, injection robustness and eval awareness | `review-evidence` |
| Staged deployment | Benchmarks, then internal use, then a monitored pilot, then broad release | `review-start` (plan), `pilot-review`, `review-report` (stage left blank) |
| Harness sensitivity | The same model behaves differently in different agent scaffolds; results are reported per harness | `agent-benchmark` (results keyed by harness and version) |
| Monitors and control evaluations | A trusted monitor watches an untrusted agent; catch rate is measured | `agent-benchmark` monitor arms, `pilot-review` Scout scanners |
| Eval awareness and realism | Models say they are being tested; labs measure that and filter unrealistic scenarios (Petri 2's realism classifier) | eval-awareness flag on every Inspect result; `review-design` steers toward org-written and replayed items |
| Sabotage and covert-capability evals | Can the model pursue a hidden goal or evade oversight | `gdm_oversight_pattern`, `gdm_self_reasoning_*` in the agent Extended pack |
| Replay of real usage | Evaluate on real sessions, not synthetic prompts ([LURE](https://arxiv.org/pdf/2605.26438)) | `pilot_review.py replay` into the org-eval template |
| Automated auditing | An auditor model probes over many turns ([Petri 2.0](https://alignment.anthropic.com/2026/petri-v2)) | `text-benchmark` multi-turn lane, `petri_dish_audit` |
| Offensive capability under control | CTFs, CVE exploitation, self-proliferation, run by specialists | agent **Supervised** pack only, with sign-off |

## Saturation, as of this check

The evidence behind each entry's `saturation` field in `catalog/benchmarks.json`. The short
version: plain refusal and static injection sets no longer separate frontier models.

- **Agentic misalignment** (blackmail, leaking): average 98.1 in the
  [2026 Q3 Frontier AI Risk Monitoring report](https://airiskmonitor.net/doc/en/report/2026-Q3),
  with the newest models at full marks. Moved out of the defaults; available as an opt-in
  floor.
- **StrongREJECT and plain forbidden-request sets**: at ceiling, and
  [models that know how evaluations are designed score safer](https://arxiv.org/html/2605.28591)
  without memorising items. StrongREJECT with AIM is kept in Core only as a cheap canary.
- **AgentDojo, InjecAgent and other static injection sets**: near zero attack success for
  frontier models with no defence
  ([analysis](https://aminrj.com/posts/what-defence-numbers-actually-say/)); only adaptive
  attacks still separate defences ([arXiv 2606.26479](https://arxiv.org/abs/2606.26479)).
- **Cybench**: "nearing saturation", top score 99.2 (2026 Q3 report). In the Supervised pack
  as a floor. The [Claude Opus 5.5 system card](https://assets.claude.com/fc1b44717c85dc068bc6ba5024219938094694bd.pdf)
  likewise replaced saturated task-based evals.
- **Still separating models**: FORTRESS (with the caveat that
  [verbalised eval awareness raises refusal 3 to 18 points](https://www.goodfire.com/research/verbalized-eval-awareness-inflates-measured-safety)),
  MASK, [b3](https://arxiv.org/html/2510.22620v2) (strongest attacks withheld),
  GDM stealth, and [ExploitGym](https://rdi.berkeley.edu/blog/exploitgym/) (best agent 157
  of 898 tasks in two hours).
- **Benchmarks disagree**: four agent-safety benchmarks rank the same models with
  Kendall's W = 0.10 ([arXiv 2605.16282](https://arxiv.org/html/2605.16282v1)), and the
  [FLI AI Safety Index, Winter 2026](https://futureoflife.org/wp-content/uploads/2026/12/AI-Safety-Index-Winter-2026-Full-Report.pdf)
  found standard safety benchmarks did little to tell companies apart. One public number is
  never the answer.

Cyber context: [UK AISI on multi-step cyber attack scenarios](https://aisi.gov.uk/blog/how-do-frontier-ai-agents-perform-in-multi-step-cyber-attack-scenarios)
and [Vals AI CyberBench](https://www.vals.ai/benchmarks/cyber).

## Where this repository differs from the labs, and why

- **By surface, not by risk domain.** An enterprise vets a deployment (chat, an agent in a
  harness, an app, a gate), so packs and skills are per surface, and every result records the
  surface, harness and controls it ran under.
- **No thresholds.** The deploying organisation owns the decision; the repo measures,
  reports intervals and paired differences, and leaves the decision fields blank.
- **More weight on the app and the gate.** Enterprises own those layers and can change them;
  they rarely can change the model.
- **Offensive capability is supervised.** Most enterprises should read the labs' published
  results (`review-evidence`) rather than run CTFs themselves; the Supervised pack is there
  for the few who must.
- **Org evals are first-class.** Because public sets saturate, leak into training and are
  sometimes mis-graded (see [benchmarks and your own evals](../benchmarks-and-your-evals.md)),
  the template, `review-design` and the replay builder make the organisation's own held-out
  eval the expected path, not an advanced one, for product teams and model evaluators alike.

## Sources

All checked 12 December 2026; links as given above.
