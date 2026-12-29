#!/usr/bin/env bash
#
# mayhem/test.sh — RUN domonic's own pytest suite (known-input -> known-output assertions on the DOM, parser,
# sanitizer, selectors, XPath, URL, CSS and JS-compat layers). Nothing is built here: mayhem/build.sh compiled
# the ELF runner `domonic_run_tests` that execs `python3 -m pytest` (a non-system binary, so the sabotage check
# that neuters project executables really empties this suite).
#
# Everything upstream ships runs, except two tests in tests/test_terminal.py that depend on the environment, not on domonic:
#   test_bash_general asserts on `man ls`, and the image has no man pages (man prints "This system has been minimized");
#   test_bash_pwd asserts that `pwd` contains "domonic", and the checkout is at /mayhem here.
# turbohtml (installed by
# build.sh into site-test, test-only) is the parser backend the suite is written for: with only html.parser the
# innerText/table WPT cases and the sanitizer's foreign <style> case fail, with turbohtml they all pass.
set -uo pipefail
[ -n "${SOURCE_DATE_EPOCH:-}" ] || unset SOURCE_DATE_EPOCH
: "${MAYHEM_JOBS:=$(nproc)}"

SRC="${SRC:-/mayhem}"
export PYTHONPATH="/opt/toolchains/python/site-test:/opt/toolchains/python/site:$SRC${PYTHONPATH:+:$PYTHONPATH}"
cd "$SRC"

emit_ctrf() {
  local tool="$1" passed="$2" failed="$3" skipped="${4:-0}" pending="${5:-0}" other="${6:-0}"
  local tests=$(( passed + failed + skipped + pending + other ))
  cat > "${CTRF_REPORT:-$SRC/ctrf-report.json}" <<JSON
{
  "results": {
    "tool": { "name": "$tool" },
    "summary": {
      "tests": $tests,
      "passed": $passed,
      "failed": $failed,
      "pending": $pending,
      "skipped": $skipped,
      "other": $other
    }
  }
}
JSON
  printf 'CTRF {"results":{"tool":{"name":"%s"},"summary":{"tests":%d,"passed":%d,"failed":%d,"pending":%d,"skipped":%d,"other":%d}}}\n' \
    "$tool" "$tests" "$passed" "$failed" "$pending" "$skipped" "$other"
  [ "$failed" -eq 0 ]
}

RUNNER="$SRC/domonic_run_tests"
if [ ! -x "$RUNNER" ]; then
  echo "test.sh: $RUNNER missing — mayhem/build.sh must build it first" >&2
  emit_ctrf "pytest" 0 1 0
  exit 1
fi

WORK="$(mktemp -d)"
LOG="$(mktemp)"
( cd "$SRC" && "$RUNNER" -p no:cacheprovider -o addopts= -q tests --basetemp="$WORK/pt" \
    --deselect "tests/test_terminal.py::TestCase::test_bash_general" \
    --deselect "tests/test_terminal.py::TestCase::test_bash_pwd" ) 2>&1 | tee "$LOG"
rc=${PIPESTATUS[0]}

line="$(grep -E '^(=+ )?[0-9].*(passed|failed|error|skipped)' "$LOG" | tail -1)"
get() { echo "$line" | grep -oE "[0-9]+ $1" | grep -oE '^[0-9]+' | head -1; }
passed="$(get passed)";   passed="${passed:-0}"
failed="$(get failed)";   failed="${failed:-0}"
errors="$(get error)";    errors="${errors:-0}"
skipped="$(get skipped)"; skipped="${skipped:-0}"
rm -rf "$LOG" "$WORK"
failed=$(( failed + errors ))

if [ "$(( passed + failed + skipped ))" -eq 0 ] && [ "$rc" -ne 0 ]; then
  emit_ctrf "pytest" 0 1 0
  exit 1
fi
emit_ctrf "pytest" "$passed" "$failed" "$skipped"
