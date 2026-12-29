#!/usr/bin/env python3
"""Atheris harness: webapi.encoding (TextDecoder/TextEncoder), _input_types.parse (Decimal) and the xml dialect builders."""
import sys
from xml.parsers.expat import ExpatError

import atheris

with atheris.instrument_imports(include=["domonic"]):
    from domonic import _input_types as IT
    from domonic.webapi.encoding import TextDecoder, TextEncoder
    from domonic.xml import atom, rss, sitemap

EXPECTED = (ValueError, TypeError, ExpatError, RecursionError, LookupError, UnicodeError, OverflowError)
LABELS = ["utf-8", "utf-16le", "utf-16be", "windows-1252", "iso-8859-2", "shift_jis", "gbk", "big5", "euc-kr",
          "replacement", "x-user-defined", "ibm866"]
TYPES = sorted(IT.NUMBER_TYPES) + ["date", "month", "week", "time", "datetime-local"]


def TestOneInput(data):
    fdp = atheris.FuzzedDataProvider(data)
    which = fdp.ConsumeIntInRange(0, 4)
    n = fdp.ConsumeIntInRange(0, 1 << 16)
    raw = fdp.ConsumeBytes(fdp.remaining_bytes())
    text = raw.decode("utf-8", "replace")
    try:
        if which == 0:
            dec = TextDecoder(LABELS[n % len(LABELS)], fatal=bool(n & 0x1000), ignoreBOM=bool(n & 0x2000))
            dec.decode(raw)
            half = len(raw) // 2
            dec = TextDecoder(LABELS[n % len(LABELS)])
            dec.decode(raw[:half], stream=True)
            dec.decode(raw[half:])
        elif which == 1:
            TextDecoder(text)  # label lookup
            buf = bytearray(n % 64)
            TextEncoder().encodeInto(text, buf)
            TextEncoder().encode(text)
        elif which == 2:
            t = TYPES[n % len(TYPES)]
            v = IT.parse(t, text)
            if v is not None:
                IT.serialize(t, v)
        elif which == 3:
            str(rss.create_element(text, text))
            str(atom.create_element(text, text))
        else:
            sitemap.sitemap_from_urls([text, text[: n % 20]])
            str(sitemap.sitemapindex_from_urls([text]))
    except EXPECTED:
        pass


atheris.Setup(sys.argv, TestOneInput)
atheris.Fuzz()
