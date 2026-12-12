#!/usr/bin/env bash
# Run all unit tests (Python + Node) offline, no keys. Canonical libs live in tools/;
# skills get vendored copies via tools/sync_skills.sh.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== Node tests (status policy / transform / guardrail adapter) =="
node tools/tests/status_policy.test.cjs
node tools/tests/transform_response.test.cjs
node tools/tests/extract_transcript.test.cjs
for t in plugins/*/skills/*/tests/*.test.cjs plugins/*/skills/*/modes/*/tests/*.test.cjs; do [ -f "$t" ] && node "$t"; done

echo
echo "== Python tests (classifier / m2s / corpus / metrics / connectors / shim / A-B-C) =="
PYTEST="${PYTEST:-.venv/bin/python -m pytest}"
$PYTEST tools/tests -q
[ -d catalog/tests ] && $PYTEST catalog/tests -q
PYTHONPATH=packages/ase/src $PYTEST packages/ase/tests -q
# Each skill's tests run in their own process: skills are independent and may reuse module names.
for d in plugins/*/skills/*/tests plugins/*/skills/*/modes/*/tests; do
  [ -d "$d" ] || continue
  ls "$d"/test_*.py >/dev/null 2>&1 || continue
  echo "-- $d"; $PYTEST "$d" -q
done

echo
echo "== Keyless smoke scripts =="
for s in plugins/*/skills/*/tests/smoke.sh plugins/*/skills/*/modes/*/tests/smoke.sh; do [ -f "$s" ] || continue; echo "-- $s"; bash "$s" | tail -1; done

echo
echo "== Vendored copies in sync with tools/ (no drift) =="
bash tools/sync_skills.sh >/dev/null
if ! git diff --quiet -- plugins/*/skills/*/lib plugins/*/skills/*/corpus \
       plugins/*/skills/*/new_experiment.sh plugins/*/skills/*/ephemeral_repo.sh plugins/*/skills/*/install_dependencies.sh \
       plugins/*/skills/*/objectives plugins/*/skills/*/modes/*/lib plugins/*/skills/*/modes/*/corpus \
       plugins/*/skills/*/modes/*/new_experiment.sh plugins/*/skills/*/modes/*/install_dependencies.sh plugins/*/skills/*/modes/*/objectives \
       plugins/*/skills/*/catalog.json plugins/*/skills/*/packs plugins/*/skills/*/templates; then
  echo "DRIFT: a skill's vendored lib/corpus/script differs from tools/. Commit the sync output." >&2
  exit 1
fi
echo "  ok"

echo
echo "== Plugins conform to Agent Plugins 1.0.0; generated manifests current =="
python3 scripts/check_plugins.py
python3 scripts/gen_manifests.py --check

echo
echo "== Skills meet docs/skill-standard.md =="
python3 scripts/check_standard.py

echo
echo "== Skills are copy-paste self-contained (no escaping references) =="
bash scripts/check_independence.sh

echo
echo "All skill tests passed."
