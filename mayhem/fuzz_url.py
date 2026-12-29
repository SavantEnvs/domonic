#!/usr/bin/env python3
"""Atheris harness: URL and URLSearchParams (parsing, getters, search-param methods).

URLPattern is in fuzz_urlpattern: it compiles caller-supplied regex groups with `re`, which can backtrack
exponentially, and that made this target run at about 1 exec/s.
"""
import sys

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic.webapi.url import URL, URLSearchParams

EXPECTED = (ValueError, TypeError, RecursionError)
PROPS = ["href", "protocol", "host", "hostname", "port", "pathname", "search", "hash", "username", "password"]


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    which = fdp.ConsumeIntInRange(0, 1)
    a = fdp.ConsumeUnicodeNoSurrogates(fdp.ConsumeIntInRange(0, 200))
    b = fdp.ConsumeUnicodeNoSurrogates(fdp.remaining_bytes())
    try:
        if which == 0:
            u = URL(a, b) if b else URL(a)
            for p in PROPS:
                getattr(u, p)
            str(u)
        else:
            sp = URLSearchParams(a)
            sp.append(b, a)
            sp.get(b)
            sp.getAll(a)
            sp.has(b)
            sp.sort()
            str(sp)
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
