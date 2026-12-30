# Model releases: every run covers them

The owner wants every new **frontier model** and every **top open-weight model** released in
the window covered on the Daily research page, with what it was evaluated on for security and
safety and how it did. A release is never skipped because it looks like product news: the
question for a reader vetting models is always "what did they test, and what did it show?"

## What counts

- **Frontier:** a new model, or a new version or tier of one (including "Flash", "mini",
  "Pro" variants and point releases), from OpenAI, Anthropic, Google DeepMind, xAI or Meta,
  and any other model its developer presents as at or near the state of the art.
- **Top open-weight:** new open-weight releases from DeepSeek, Alibaba Qwen, Moonshot (Kimi),
  Zhipu (GLM), MiniMax, Mistral, Meta (Llama), Google (Gemma), OpenAI (gpt-oss), NVIDIA
  (Nemotron), Microsoft (Phi) and others, when the model is a lab's flagship or lands near the
  top of the open-weight rankings (LMArena, Artificial Analysis, Hugging Face trending).
- **Any modality:** text, agents and coding models, vision, voice, image and video generation.
- A model card or safety report published in the window for a model released earlier counts
  too, and so does a third-party or government evaluation of a recent model (UK AISI, US CAISI,
  METR, Apollo, Irregular, Gray Swan and others).

## How to find them (about 8 searches, plus the release sources)

1. Open each entry under `releases:` in `pages/feed/sources.yaml` (lab news pages, model card
   indexes, Hugging Face org pages) and note every model whose release date is in the window.
2. Search with dates: "new AI model release December 2026", "<lab> model released Dec 2026",
   "open-weight model release this week", "model card" / "system card" / "safety report"
   with the month.
3. Check the last two research logs (`pages/research-log/`) for releases marked **pending**
   (a card or safety report promised "coming soon", or no card yet) and look for each again.

Write the list as a **release roster** before judging anything: model, developer, release
date, frontier or open-weight, release page URL.

## What to read for each release

Open the release page and every safety document the developer links: model card, system
card, safety or preparedness report, frontier safety framework assessment, Hugging Face model
card. Record:

- **What was evaluated:** the risk areas (cyber offence, CBRN/bio, autonomy and AI R&D,
  deception, sabotage and eval awareness, prompt injection and agent hijacking, jailbreak
  robustness, harmful content, child safety, privacy, bias, over-refusal) and the named
  benchmarks or test suites.
- **How it performed:** the results and threshold or risk-level calls (capability levels,
  ASL, Preparedness categories), exactly as stated, labelled vendor-reported, with the
  comparison model the developer used.
- **What changed in the safeguards:** new or altered refusals, classifiers, fallback to another
  model, access tiers or default settings compared with the previous version, and whether they
  could move benchmark results (refused tasks scored as failures, a guarded model compared
  with an unguarded one). Say which safeguards were active for the reported scores, or that
  the developer does not say.
- **Which benchmarks changed:** suites added, dropped or replaced since the previous version's
  card, and any the developer calls saturated.
- **What was not done or not published:** skipped suites, evaluations deferred to a later
  report, no external testing, no safety section at all. For open weights, whether the card
  addresses fine-tuning or safeguard removal.
- **Who else tested it:** pre-deployment access for AISI, CAISI or third parties, and their
  findings if published.

## How to file

- **One release, one `vetting` item** (`modality` names the model's modalities; add
  `open-weights` for open models). The card, release post and any safety report are its
  sources, the safety document first. Third-party evaluations of the same model join it as a
  `story` named after the model.
- **Weight:** a frontier release with new risk ratings or a notable gap is a `headline`
  candidate (the three-a-day cap still applies); other frontier and top open-weight releases
  are at least `notable`; a minor variant with an unchanged card is `brief`.
- **No published safety evaluation:** still file a `brief` `vetting` item saying so, citing
  the release page and, when one exists, the model card that lacks the section: "<Model> was
  released on <date>; as of <today> <developer> had published no safety or security evaluation
  for it." State only what the pages show, and mark it **pending** in the log.
- **Promised report:** when a card says a fuller safety report is coming, say so in the item
  and mark the release **pending** in the log so later runs pick it up; when it arrives, file a
  follow-up item in the same `story`.
- An earlier item already covering the release and its card: do not file it again. File
  only what is new (a later report, a third-party evaluation).
