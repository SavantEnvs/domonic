#!/usr/bin/env python3
"""Atheris harness: XPath expression parsing/evaluation (XPathExpression.evaluate) on a fixed document."""
import sys
from xml.parsers.expat import ExpatError

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic import domonic
    from domonic.dom import DOMException
    from domonic.webapi.xpath import XPathException, XPathExpression

EXPECTED = (ValueError, TypeError, ExpatError, DOMException, RecursionError, XPathException)
HTML = "<html><body><div id='a' class='b'><p>one</p><p>two<b>x</b></p><ul><li>1</li><li>2</li></ul></div></body></html>"
DOC = domonic.parseString(HTML, document=True)


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    rtype = fdp.ConsumeIntInRange(0, 9)
    expr = fdp.ConsumeUnicodeNoSurrogates(fdp.remaining_bytes())
    try:
        XPathExpression(expr).evaluate(DOC, rtype)
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
