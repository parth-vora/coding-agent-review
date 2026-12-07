import datetime as dt

import humanize


def test_negative_mixed_fractions():
    assert humanize.fractional(-1.3) == "-1 3/10"
    assert humanize.fractional(-2.5) == "-2 1/2"
    assert humanize.fractional(-0.5) == "-1/2"


def test_positive_unchanged():
    assert humanize.fractional(1.3) == "1 3/10"
    assert humanize.fractional(0.5) == "1/2"
    assert humanize.fractional(2) == "2"
