#!/usr/bin/env python3
"""Atheris harness: CSS value parsing in domonic._cssom (shorthand expansion, colours, declaration validity).

Replaces the dropped fuzz-css target: these functions parse untrusted CSS text directly and never reach
`case_camel`, the upstream IndexError that made the `style.cssText` route impossible to run. Nothing is
caught beyond the usual input-type errors.
"""
import sys

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic._cssom import SHORTHANDS, _SINGLE_KEYWORD_PROPERTIES, expand_shorthand, is_invalid_declaration, normalize_color

EXPECTED = (ValueError, TypeError, RecursionError)
# Property names is_invalid_declaration special-cases by hand.
CHECKED = ["display", "overflow", "white-space", "justify-content", "align-items", "grid-auto-flow", "font-style", "text-transform", "opacity", "z-index", "order", "flex-grow", "flex-shrink", "border-spacing", "flex"]
NAMES = sorted(SHORTHANDS) + sorted(_SINGLE_KEYWORD_PROPERTIES) + CHECKED


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    which = fdp.ConsumeIntInRange(0, 2)
    name = NAMES[fdp.ConsumeIntInRange(0, len(NAMES) - 1)]
    dark = fdp.ConsumeBool()
    value = fdp.ConsumeUnicodeNoSurrogates(fdp.remaining_bytes())
    try:
        if which == 0:
            expand_shorthand(name, value)
        elif which == 1:
            normalize_color(value, dark=dark)
        else:
            is_invalid_declaration(name, value)
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
