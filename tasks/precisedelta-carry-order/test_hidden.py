import datetime as dt

import humanize


def test_rounding_carries_all_the_way_up():
    assert humanize.precisedelta(3599.9, format="%.0f") == "1 hour"
    assert humanize.precisedelta(86399.9, format="%.0f") == "1 day"
    almost_a_day = dt.timedelta(hours=23, minutes=59, seconds=59, microseconds=999900)
    assert humanize.precisedelta(almost_a_day, minimum_unit="milliseconds", format="%.0f") == "1 day"
    assert humanize.precisedelta(59.99, minimum_unit="seconds", format="%.0f") == "1 minute"


def test_unchanged():
    assert humanize.precisedelta(3725) == "1 hour, 2 minutes and 5 seconds"
    assert humanize.precisedelta(3599.9, format="%.0f", suppress=["hours"]) == "60 minutes"
