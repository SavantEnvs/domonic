#!/usr/bin/env python3
"""Atheris harness: CSS selector parsing/matching (querySelector[All], matches, closest) on a fixed document."""
import sys
from xml.parsers.expat import ExpatError

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic import domonic
    from domonic.dom import DOMException

EXPECTED = (ValueError, TypeError, ExpatError, DOMException, RecursionError)
HTML = (
    "<html><head><title>t</title></head><body><div id='a' class='b c' data-x='1'><p lang='en'>x<b>y</b></p>"
    "<ul><li>1</li><li class='k'>2</li><li>3</li></ul><input type='checkbox' checked><a href='/z'>l</a></div></body></html>"
)
DOC = domonic.parseString(HTML, document=True)  # read-only: nothing below mutates it


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    which = fdp.ConsumeIntInRange(0, 3)
    sel = fdp.ConsumeUnicodeNoSurrogates(fdp.remaining_bytes())
    try:
        if which == 0:
            DOC.querySelectorAll(sel)
        elif which == 1:
            DOC.querySelector(sel)
        elif which == 2:
            DOC.querySelector("li.k").matches(sel)
        else:
            DOC.querySelector("li.k").closest(sel)
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
