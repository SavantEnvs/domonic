#!/usr/bin/env python3
"""Atheris harness: Sanitizer API (sanitize_html_fragment, parse_html_document, Element.setHTML/setHTMLUnsafe)."""
import sys
from xml.parsers.expat import ExpatError

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic import domonic
    from domonic.dom import DOMException
    from domonic.webapi import sanitizer

EXPECTED = (ValueError, TypeError, ExpatError, DOMException, RecursionError)
NAMES = ["a", "b", "div", "p", "script", "img", "style", "svg", "my-el", "iframe", "span", "*"]
ATTRS = ["href", "src", "onclick", "style", "id", "class", "data-x", "title"]


def pick(fdp, names):
    return [n for n in names if fdp.ConsumeBool()]


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    mode = fdp.ConsumeIntInRange(0, 3)
    options = None
    if fdp.ConsumeBool():
        options = {}
        for key in ("allowElements", "blockElements", "dropElements"):
            if fdp.ConsumeBool():
                options[key] = pick(fdp, NAMES)
        for key in ("allowAttributes", "dropAttributes"):
            if fdp.ConsumeBool():
                options[key] = {a: ["*"] for a in pick(fdp, ATTRS)}
        options["comments"] = fdp.ConsumeBool()
        options["dataAttributes"] = fdp.ConsumeBool()
    safe = fdp.ConsumeBool()
    html = fdp.ConsumeUnicodeNoSurrogates(fdp.remaining_bytes())
    try:
        if mode == 0:
            str(sanitizer.sanitize_html_fragment(html, options, safe=safe))
        elif mode == 1:
            str(sanitizer.parse_html_document(html, options, safe=safe))
        else:
            host = domonic.parseString("<div><p>x</p></div>")
            if mode == 2:
                host.setHTML(html, options) if options is not None else host.setHTML(html)
            else:
                host.setHTMLUnsafe(html)
            str(host)
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
