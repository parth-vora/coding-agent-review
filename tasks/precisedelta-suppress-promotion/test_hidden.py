import datetime as dt

import humanize


def test_suppressed_units_never_appear():
    assert humanize.precisedelta(7199.9, suppress=["hours"], format="%.0f") == "120 minutes"
    long = dt.timedelta(hours=47, minutes=59, seconds=59.9)
    assert humanize.precisedelta(long, suppress=["days"], format="%.0f") == "48 hours"
    assert humanize.precisedelta(119.9, suppress=["minutes"], format="%.0f") == "120 seconds"


def test_unchanged():
    assert humanize.precisedelta(7199.9, format="%.0f") == "2 hours"
    assert humanize.precisedelta(3725, suppress=["hours"]) == "62 minutes and 5 seconds"
