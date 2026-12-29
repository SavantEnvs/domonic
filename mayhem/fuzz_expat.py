#!/usr/bin/env python3
"""Atheris harness: domonic.parsers.expatbuilder (vendored expat XML DOM builder), document and fragment parsing."""
import sys
from xml.parsers.expat import ExpatError

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic.dom import DOMException
    from domonic.parsers import expatbuilder

EXPECTED = (ValueError, TypeError, ExpatError, DOMException, RecursionError)


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    namespaces = fdp.ConsumeBool()
    fragment = fdp.ConsumeBool()
    text = fdp.ConsumeUnicodeNoSurrogates(fdp.remaining_bytes())
    try:
        if fragment:
            doc = expatbuilder.parseString("<root xmlns:x='urn:x'/>", namespaces=namespaces)
            expatbuilder.parseFragmentString(text, doc.documentElement, namespaces=namespaces)
        else:
            expatbuilder.parseString(text, namespaces=namespaces)
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
