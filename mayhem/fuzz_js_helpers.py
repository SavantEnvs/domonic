#!/usr/bin/env python3
"""Atheris harness: JSON helpers and JS-compat parsers (RegExp, parseInt/Float, Date.parse, decodeURI, atob)."""
import re
import sys

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic.JSON import flatten, is_json
    from domonic.JSON import parse as json_parse
    from domonic.javascript import JSON, Date, RegExp, atob, decodeURIComponent, parseFloat, parseInt

# ArithmeticError: dateutil (behind Date.parse) raises decimal.InvalidOperation on huge fields. SyntaxError is how javascript.JSON.parse reports malformed JSON (JS semantics); re.error: bad RegExp source.
EXPECTED = (ValueError, TypeError, RecursionError, ArithmeticError, SyntaxError, re.error)


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    which = fdp.ConsumeIntInRange(0, 6)
    a = fdp.ConsumeUnicodeNoSurrogates(fdp.ConsumeIntInRange(0, 40))
    b = fdp.ConsumeUnicodeNoSurrogates(fdp.remaining_bytes())
    try:
        if which == 0:
            JSON.parse(b)
        elif which == 1:
            is_json(b)
            v = json_parse(b)
            if isinstance(v, dict):
                flatten(v)
        elif which == 2:
            RegExp(a, "g").test(b)
        elif which == 3:
            parseInt(b)
            parseFloat(b)
        elif which == 4:
            Date.parse(b)
        elif which == 5:
            decodeURIComponent(b)
        else:
            atob(b)
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
