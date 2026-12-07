import datetime as dt

import humanize


def test_exact_fractions():
    assert humanize.fractional(0.123) == "123/1000"
    assert humanize.fractional(0.333) == "333/1000"
    assert humanize.fractional(2.017) == "2 17/1000"


def test_simple_unchanged():
    assert humanize.fractional(0.5) == "1/2"
    assert humanize.fractional(1.25) == "1 1/4"
    assert humanize.fractional(1 / 3) == "1/3"
