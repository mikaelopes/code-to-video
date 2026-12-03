#!/usr/bin/env bash
# Kit check: (1) every mock screen passes the accessibility audit in every theme;
# (2) the audit still catches each rule on known-bad screens (a test of the test).
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=${OUT:-kit/preview/out}
DATA=${1:-/projects/01-metapsi-bia/mock/screens.js}
rm -rf "$OUT/audit" "$OUT/bad"
node tools/snap.mjs --data "$DATA" --out "$OUT/audit" --audit
python3 tools/audit_screens.py "$OUT/audit" --report "$OUT/audit-report.md"
node tools/snap.mjs --data /kit/tests/bad_screens.js --out "$OUT/bad" --audit --themes grainbook-warm
report=$(python3 tools/audit_screens.py "$OUT/bad" || true)
fail=0
for pair in bad-contrast:contrast bad-collision:collision bad-size:size bad-safe:safe bad-face:collision; do
  sid=${pair%%:*}; rule=${pair##*:}
  if grep -q "| $sid | $rule |" <<<"$report"; then echo "ok   audit flags $rule on $sid"
  else echo "FAIL audit did not flag $rule on $sid"; fail=1; fi
done
exit $fail
