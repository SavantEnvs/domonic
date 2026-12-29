#!/usr/bin/env python3
"""Atheris harness (ported from the legacy integration, target domonic_fuzz): domonic.parseString on a text input."""
import sys
from xml.parsers.expat import ExpatError

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic import domonic
    from domonic.dom import DOMException

EXPECTED = (ValueError, TypeError, ExpatError, DOMException, RecursionError)


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    in_string = fdp.ConsumeUnicodeNoSurrogates(len(data))
    try:
        domonic.parseString(in_string)
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
