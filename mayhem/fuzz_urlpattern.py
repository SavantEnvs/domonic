#!/usr/bin/env python3
"""Atheris harness: URLPattern (pattern compilation, test() and exec() matching).

Split from fuzz_url. A pattern's `(...)` groups are user regexes that URLPattern hands to `re.compile`
unchanged, so a nested quantifier such as `/:x((a+)+)` backtracks exponentially against a long input
(26 chars take about 3 s). That is how the pattern API works, so there is no guard here; Mayhem's
per-exec timeout bounds it.
"""
import re
import sys

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic.webapi.urlpattern import URLPattern

# re.error: URLPattern compiles the caller-supplied pattern to a regex and does not wrap a bad one.
EXPECTED = (ValueError, TypeError, RecursionError, re.error)


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    a = fdp.ConsumeUnicodeNoSurrogates(fdp.ConsumeIntInRange(0, 200))
    b = fdp.ConsumeUnicodeNoSurrogates(fdp.remaining_bytes())
    try:
        pat = URLPattern(a)
        pat.test(b)
        pat.exec(b)
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
