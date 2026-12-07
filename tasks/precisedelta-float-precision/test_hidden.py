import datetime as dt

import humanize


def test_precisedelta_keeps_fraction():
    assert humanize.precisedelta(90.123) == "1 minute and 30.12 seconds"
    assert humanize.precisedelta(0.5) == "0.50 seconds"
    assert humanize.precisedelta(90.5, minimum_unit="milliseconds") == "1 minute, 30 seconds and 500 milliseconds"


def test_naturaltime_still_rounds():
    assert humanize.naturaltime(23.5) == "24 seconds ago"
