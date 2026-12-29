#!/usr/bin/env bash
#
# mayhem/build.sh — build domonic's Atheris fuzz targets (+ standalone reproducers) and the pytest runner.
# Runs in the commit image as `mayhem` in /mayhem. Idempotent and air-gapped on re-run (SPEC §6.5):
#   1. fill (first, online build) or reuse a wheelhouse under /opt/toolchains/python, and install the
#      dependencies OFFLINE from it into a fixed site dir that the image puts on PYTHONPATH;
#   2. compile mayhem/launcher.c once per harness into /mayhem/<target> (an ELF: Mayhem needs a binary cmd, and
#      the gate checks DWARF <= 3). Atheris instruments domonic at import time; the C launcher only execs
#      python, so $SANITIZER_FLAGS would sanitize nothing of interest and is not applied to it.
#   3. compile the same launcher as /mayhem/<target>-standalone (libFuzzer runs a single file once when given one);
#   4. compile mayhem/run_tests.c -> /mayhem/domonic_run_tests, the ELF through which test.sh runs pytest.
set -euo pipefail

[ -n "${SOURCE_DATE_EPOCH:-}" ] || unset SOURCE_DATE_EPOCH
: "${DEBUG_FLAGS:=-g -gdwarf-3}"
: "${CC:=clang}"
: "${MAYHEM_JOBS:=$(nproc)}"
export DEBUG_FLAGS CC MAYHEM_JOBS

SRC="${SRC:-/mayhem}"
cd "$SRC"

PY_PREFIX=/opt/toolchains/python
WHEELHOUSE="$PY_PREFIX/wheelhouse"
SITE="$PY_PREFIX/site"
mkdir -p "$WHEELHOUSE" "$SITE"
PY="$(command -v python3)"

# domonic's own requirements (requirements.txt) + the fuzzer + the test runner (and its bs4 dependency).
PKGS=(-r "$SRC/mayhem/requirements.lock")
# turbohtml is the parser backend upstream's suite is written against (it heads the auto cascade). It goes in a
# separate site dir that only test.sh puts on PYTHONPATH, so the fuzz targets keep the default cascade.
SITE_TEST="$PY_PREFIX/site-test"
TEST_PKGS=(-r "$SRC/mayhem/requirements-test.lock")

if ! "$PY" -c "import glob,sys; sys.exit(0 if glob.glob('$WHEELHOUSE/atheris-*') and glob.glob('$WHEELHOUSE/elementpath-*') and glob.glob('$WHEELHOUSE/pytest-*') else 1)"; then
  echo ">> populating wheelhouse (online) at $WHEELHOUSE"
  "$PY" -m pip download --dest "$WHEELHOUSE" "${PKGS[@]}"
else
  echo ">> wheelhouse already populated — reusing $WHEELHOUSE"
fi

if ! "$PY" -c "import glob,sys; sys.exit(0 if glob.glob('$SITE/atheris') and glob.glob('$SITE/elementpath') and glob.glob('$SITE/pytest') else 1)"; then
  echo ">> installing dependencies (offline) into $SITE"
  "$PY" -m pip install --no-index --find-links="$WHEELHOUSE" --target "$SITE" "${PKGS[@]}"
else
  echo ">> dependencies already installed in $SITE"
fi

if ! "$PY" -c "import glob,sys; sys.exit(0 if glob.glob('$WHEELHOUSE/turbohtml-*') else 1)"; then
  "$PY" -m pip download --dest "$WHEELHOUSE" --no-deps "${TEST_PKGS[@]}"
fi
if ! "$PY" -c "import glob,sys; sys.exit(0 if glob.glob('$SITE_TEST/turbohtml') else 1)"; then
  mkdir -p "$SITE_TEST"
  "$PY" -m pip install --no-index --no-deps --find-links="$WHEELHOUSE" --target "$SITE_TEST" "${TEST_PKGS[@]}"
fi

# domonic itself is the source tree (/mayhem on PYTHONPATH): an agent's edits take effect without reinstalling.
PYTHONPATH="$SITE:$SRC" "$PY" -c 'import atheris, domonic, elementpath, pytest; from domonic import domonic as d; print("imports OK")'

TARGETS=(domonic_fuzz fuzz_parse_string fuzz_html_to_pyml fuzz_expat fuzz_sanitizer fuzz_selector fuzz_xpath fuzz_url fuzz_urlpattern fuzz_cssom fuzz_js_helpers fuzz_dquery fuzz_parsers_text fuzz_xml_encoding)
for t in "${TARGETS[@]}"; do
  for out in "$SRC/$t" "$SRC/$t-standalone"; do
    $CC $DEBUG_FLAGS -DPYTHON="\"$PY\"" -DHARNESS="\"$SRC/mayhem/$t.py\"" "$SRC/mayhem/launcher.c" -o "$out"
  done
done
$CC $DEBUG_FLAGS -DPYTHON="\"$PY\"" "$SRC/mayhem/run_tests.c" -o "$SRC/domonic_run_tests"

echo ">> build.sh complete"
ls -la "$SRC"/domonic_fuzz "$SRC"/fuzz_* "$SRC/domonic_run_tests"
