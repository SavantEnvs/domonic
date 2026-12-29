#!/usr/bin/env python3
"""Atheris harness: domonic.parsers text cleaners (regex based, raw strings) and the render()/str() round trip."""
import sys
from xml.parsers.expat import ExpatError

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic import domonic
    from domonic import parsers as P

EXPECTED = (ValueError, TypeError, ExpatError, RecursionError)
SIMPLE = [
    P.remove_extra_whitespace, P.remove_doctype, P.remove_xml_header, P.remove_html_tags,
    P.remove_content_between_brackets, P.remove_content_between_parenthesis, P.remove_content_between_braces,
    P.remove_whitespace, P.remove_newlines, P.remove_tabs, P.replace_special_quotes, P.replace_special_chars,
    P.replace_punctuation, P.replace_newlines, P.clean_junk,
]
TAGS = ["script", "style", "b", "p"]


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    which = fdp.ConsumeIntInRange(0, len(SIMPLE) + 3)
    s = fdp.ConsumeUnicodeNoSurrogates(fdp.remaining_bytes())
    try:
        if which < len(SIMPLE):
            SIMPLE[which](s)
        elif which == len(SIMPLE):
            P.remove_tags(s, TAGS)
        elif which == len(SIMPLE) + 1:
            P.remove_html_tag_by_name(s, "p")
        elif which == len(SIMPLE) + 2:
            P.dent(s)
            P.dent(s, use_tabs=True)
        else:
            str(domonic.parseString(s, document=True))  # str()/render round trip of whatever parsed
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
