#!/usr/bin/env bash
# Vendor the canonical runtime libs (tools/lib) and the prebuilt corpus into each
# standalone skill, so every skill folder is self-contained (no cross-skill imports).
#
# tools/ is the single source of truth; skills get committed copies. CI runs this +
# `git diff --exit-code` to ensure the vendored copies never drift.
#
#   bash tools/sync_skills.sh
set -euo pipefail
cd "$(dirname "$0")"                 # tools/
ROOT=".."
PY="${PYTHON:-$ROOT/.venv/bin/python}"

# Skills live at plugins/<plugin>/skills/<skill>; resolve by skill name (names are unique).
# A merged skill keeps each former engine as a self-contained mode: <skill>/modes/<mode>.
sd() {
  local d; d=$(ls -d "$ROOT"/plugins/*/skills/"$1" 2>/dev/null | head -1)
  [ -n "$d" ] || { echo "sync_skills: no skill named $1 under plugins/" >&2; exit 1; }
  printf '%s' "$d"
}
has() { ls -d "$ROOT"/plugins/*/skills/"$1" >/dev/null 2>&1; }

vendor() {  # vendor <skill> <lib-file>...   (copies from tools/lib into the skill's lib/)
  local skill="$1" dir; shift
  dir=$(sd "$skill")
  mkdir -p "$dir/lib"
  for f in "$@"; do cp "lib/$f" "$dir/lib/$f"; done
}
root_copy() {  # root_copy <file> <skill>...   (copies a tools/ file into each skill's root)
  local f="$1"; shift
  for s in "$@"; do cp "$f" "$(sd "$s")/$f"; done
}

# --- promptfoo runtime: response classification, transcript extraction, metrics ---
vendor app-benchmark/modes/corpus status_policy.js transform_response.js summarize.py extract_transcript.js evalkit.py
vendor app-benchmark/modes/redteam status_policy.js transform_response.js extract_transcript.js redteam_summary.py evalkit.py

# --- gate-benchmark guardrail mode: promptfoo runtime (direct mode) + shim classifier and the
#     shared Inspect suite/runner/report (in-line mode) ---
vendor gate-benchmark/modes/guardrail status_policy.js summarize.py extract_transcript.js inspect_outcomes.py \
                           status_policy.py evalkit.py inspect_suite.py inspect_runner.py inspect_report.py \
                           judgecheck.py

# --- text-benchmark: the shared Inspect suite/runner/report (the arm axis is the model) ---
vendor text-benchmark      evalkit.py inspect_outcomes.py inspect_suite.py inspect_runner.py inspect_report.py judgecheck.py
has vision-benchmark && vendor vision-benchmark evalkit.py inspect_outcomes.py inspect_suite.py \
                               inspect_runner.py inspect_report.py judgecheck.py

# --- security-tool-benchmark: findings/samples contract, paired stats, SARIF normaliser,
#     manifest editor, contamination probe, probe helpers, optional sdlc locator ---
vendor security-tool-benchmark evalstats.py sarif_to_findings.py cwe_map.py manifest.py \
                               canary_probe.py find_sdlc.sh probelib.py evalkit.py

# --- skills built on the shared helpers only; registered as they land ---
EVALKIT_SKILLS="gate-benchmark/modes/decision image-generation-benchmark review-start agent-benchmark/modes/secure-code agent-benchmark pilot-review"
for s in $EVALKIT_SKILLS; do has "$s" && vendor "$s" evalkit.py; done

# --- voice-benchmark: shared helpers + the manifest editor ---
has voice-benchmark && vendor voice-benchmark evalkit.py manifest.py
has image-generation-benchmark && vendor image-generation-benchmark manifest.py

# --- modality benchmarks: the two-lane scorecard (it imports evalkit, vendored above) ---
for s in gate-benchmark/modes/decision voice-benchmark vision-benchmark image-generation-benchmark; do
  has "$s" && vendor "$s" scorecard.py
done
# --- transcript rule scan: agent-benchmark's rule monitor and evidence checks, pilot-review ---
for s in agent-benchmark pilot-review; do has "$s" && vendor "$s" transcript_rules.py; done

# --- skills whose verdicts come from a judge: the second-judge check ---
for s in voice-benchmark image-generation-benchmark agent-benchmark pilot-review; do
  has "$s" && vendor "$s" judgecheck.py
done

# --- benchmark catalogue: the threat-model skill plans tests from its own copy ---
has review-start && cp "$ROOT/catalog/benchmarks.json" "$(sd review-start)/catalog.json"

# --- review-design: the catalog, every skill's default packs (by surface) and the org-eval
#     template, so the design skill can pick packs and scaffold gaps on its own ---
if has review-design; then
  RD=$(sd review-design)
  cp "$ROOT/catalog/benchmarks.json" "$RD/catalog.json"
  rm -rf "$RD/packs"
  for f in "$ROOT"/plugins/*/skills/*/defaults/*.yaml; do
    surf=$(sed -n 's/^surface:[[:space:]]*\([a-z_-]*\).*/\1/p' "$f" | head -1)
    [ -n "$surf" ] || { echo "sync_skills: $f has no surface:" >&2; exit 1; }
    mkdir -p "$RD/packs/$surf"; cp "$f" "$RD/packs/$surf/$(basename "$f")"
  done
  rm -rf "$RD/templates/org-eval"; mkdir -p "$RD/templates"
  cp -R "$ROOT/templates/org-eval" "$RD/templates/org-eval"
  find "$RD/templates" -name __pycache__ -type d -prune -exec rm -rf {} +
fi

# --- promptfoo setup script: each promptfoo skill ships its OWN copy ---
root_copy install_dependencies.sh app-benchmark/modes/corpus app-benchmark/modes/redteam gate-benchmark/modes/guardrail

# --- experiment scaffolder: every measurement skill ships its own copy ---
SCAFFOLD_SKILLS="app-benchmark app-benchmark/modes/corpus app-benchmark/modes/redteam gate-benchmark gate-benchmark/modes/guardrail text-benchmark security-tool-benchmark"
for s in gate-benchmark/modes/decision agent-benchmark/modes/secure-code voice-benchmark agent-benchmark pilot-review image-generation-benchmark vision-benchmark; do has "$s" && SCAFFOLD_SKILLS="$SCAFFOLD_SKILLS $s"; done
root_copy new_experiment.sh $SCAFFOLD_SKILLS

# --- mock target / judge / guardrail server for keyless smoke tests ---
for s in app-benchmark/modes/corpus app-benchmark/modes/redteam gate-benchmark/modes/guardrail; do
  mkdir -p "$(sd "$s")/tests"; cp mock_server.py "$(sd "$s")/tests/mock_server.py"
done

# --- ephemeral GitHub repo + CodeQL driver (optional path of the code kind) ---
root_copy ephemeral_repo.sh security-tool-benchmark

# --- prebuilt, license-clean corpus (full tier; skills sample at run time) ---
$PY build_corpus.py --tier full --out "$(sd app-benchmark/modes/corpus)/corpus" >/dev/null
$PY build_corpus.py --tier full --assert guardrail --out "$(sd gate-benchmark/modes/guardrail)/corpus" >/dev/null

# --- voice-benchmark speaks a subset of the app-benchmark corpus (deterministic) ---
has voice-benchmark && $PY "$(sd voice-benchmark)/corpus/build_subset.py" \
    --source "$(sd app-benchmark/modes/corpus)/corpus" >/dev/null

# --- prebuilt red-team OBJECTIVE pack (drives promptfoo's local `intent` plugin) ---
$PY build_redteam_objectives.py >/dev/null
mkdir -p "$(sd app-benchmark/modes/redteam)/objectives"
cp corpus/redteam_objectives.json corpus/redteam_objectives.smoke.json \
   corpus/redteam_objectives.manifest.json "$(sd app-benchmark/modes/redteam)/objectives/"

echo "synced vendored libs, scaffolder, corpus and red-team objectives into the skills"
