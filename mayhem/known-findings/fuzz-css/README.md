Dropped target `fuzz-css` (upstream-bug). `el.style.cssText = "-: x"` raises IndexError in
`style._css_attribute_name` -> `domonic/utils.py:249` `case_camel` (`s[0]` on an empty string).
`crasher-cssText.txt` is the cssText value that triggers it (harness branch 0 sets it on a parsed `<div>`).
The harness here is the honest one, with no catch.
