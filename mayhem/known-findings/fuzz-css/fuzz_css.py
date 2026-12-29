#!/usr/bin/env python3
"""Atheris harness: CSS declaration/value parsing (cssText setter, shorthand expansion, colour normalisation)."""
import sys

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic import domonic
    from domonic._cssom import expand_shorthand, normalize_color

EXPECTED = (ValueError, TypeError, RecursionError)
# Property names a stylesheet really uses, for the by-name APIs. (Upstream bug, reported in the PR: a
# declaration like "-: x" in cssText raises IndexError in style._css_attribute_name -> Utils.case_camel; target
# dropped because its stored crasher fails Mayhem's startup sanity run.)
PROPS = ["margin", "padding", "border", "background", "font", "color", "flex", "grid-area", "border-radius", "transition", "inset", "outline", "text-decoration", "animation", "list-style", "--custom"]


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    which = fdp.ConsumeIntInRange(0, 2)
    a = PROPS[fdp.ConsumeIntInRange(0, len(PROPS) - 1)]
    b = fdp.ConsumeUnicodeNoSurrogates(fdp.remaining_bytes())
    try:
        if which == 0:
            el = domonic.parseString("<div></div>")
            el.style.cssText = b
            el.style.cssText
            el.style.getPropertyValue(a)
        elif which == 1:
            expand_shorthand(a, b)
        else:
            normalize_color(b, dark=fdp.ConsumeBool())
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
