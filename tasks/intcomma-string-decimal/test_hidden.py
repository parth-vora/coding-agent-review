import datetime as dt

import humanize


def test_decimal_strings_keep_decimals():
    assert humanize.intcomma("1234.5") == "1,234.5"
    assert humanize.intcomma("1234567.1234567") == "1,234,567.1234567"
    assert humanize.intcomma("1234.567", 2) == "1,234.57"
    assert humanize.intcomma("-1234.5") == "-1,234.5"


def test_unchanged():
    assert humanize.intcomma("1000") == "1,000"
    assert humanize.intcomma(1234.5) == "1,234.5"
    assert humanize.intcomma(1_000_000) == "1,000,000"
