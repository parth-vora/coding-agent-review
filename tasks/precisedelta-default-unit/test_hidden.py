import datetime as dt

import humanize


def test_default_is_seconds():
    assert humanize.precisedelta(3.5) == "3.50 seconds"
    assert humanize.precisedelta(dt.timedelta(seconds=3725.25)) == "1 hour, 2 minutes and 5.25 seconds"


def test_explicit_units_unchanged():
    assert humanize.precisedelta(3.5, minimum_unit="milliseconds") == "3 seconds and 500 milliseconds"
    assert humanize.precisedelta(3725, minimum_unit="minutes") == "1 hour and 2.08 minutes"
