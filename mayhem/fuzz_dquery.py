#!/usr/bin/env python3
"""Atheris harness: dQuery selectors, find, html() and the Element.innerHTML setter on a fresh document per input."""
import sys
from xml.parsers.expat import ExpatError

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic import domonic
    from domonic.dom import DOMException
    from domonic.dQuery import º

EXPECTED = (ValueError, TypeError, ExpatError, DOMException, RecursionError)
HTML = (
    "<html><head><title>t</title></head><body><div id='a' class='b c'><p lang='en'>x<b>y</b></p>"
    "<ul><li>1</li><li class='k'>2</li></ul></div></body></html>"
)


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    which = fdp.ConsumeIntInRange(0, 2)
    text = fdp.ConsumeUnicodeNoSurrogates(fdp.remaining_bytes())
    try:
        doc = domonic.parseString(HTML, document=True)  # fresh per input: nothing is kept between inputs
        º(doc)
        if which == 0:
            º("#a").find(text)  # selector against the dQuery set
            º("#a").html()
        elif which == 1:
            º("#a").html(text)
            str(doc)
        else:
            doc.querySelector("li.k").innerHTML = text
            str(doc)
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
