#!/usr/bin/env python3
"""Atheris harness: domonic.parseString (HTML/XML -> DOM), str or bytes, document/encoding flags from the input."""
import sys
from xml.parsers.expat import ExpatError

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic import domonic
    from domonic.dom import DOMException

ENCODINGS = [None, "utf-8", "latin-1", "utf-16", "ascii", "windows-1252", "bogus-encoding"]
EXPECTED = (ValueError, TypeError, ExpatError, DOMException, RecursionError, LookupError)


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    document = fdp.ConsumeBool()
    as_bytes = fdp.ConsumeBool()
    encoding = ENCODINGS[fdp.ConsumeIntInRange(0, len(ENCODINGS) - 1)]
    n = fdp.remaining_bytes()
    payload = fdp.ConsumeBytes(n) if as_bytes else fdp.ConsumeUnicodeNoSurrogates(n)
    try:
        node = domonic.parseString(payload, document=document, encoding=encoding)
        str(node)
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
