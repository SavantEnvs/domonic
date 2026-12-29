#!/usr/bin/env python3
"""Atheris harness: domonic.parse (HTML -> pyml source text). The result is never evaluated."""
import sys

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic import domonic

EXPECTED = (ValueError, TypeError, RecursionError)


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    flags = fdp.ConsumeIntInRange(0, 31)
    page = fdp.ConsumeUnicodeNoSurrogates(fdp.remaining_bytes())
    try:
        domonic.parse(
            page,
            script_tags=bool(flags & 1),
            style_tags=bool(flags & 2),
            parse_svg=bool(flags & 4),
            minify=bool(flags & 8),
            remove_broken_lines=bool(flags & 16),
        )
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
