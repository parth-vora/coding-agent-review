import datetime as dt

import humanize


def test_months_round_to_nearest():
    assert humanize.naturaldelta(dt.timedelta(days=50)) == "2 months"
    assert humanize.naturaldelta(dt.timedelta(days=360)) == "a year"
    assert humanize.naturaldelta(dt.timedelta(days=365 + 50)) == "1 year, 2 months"


def test_other_ranges_unchanged():
    assert humanize.naturaldelta(dt.timedelta(days=40)) == "a month"
    assert humanize.naturaldelta(dt.timedelta(days=100)) == "3 months"
    assert humanize.naturaldelta(dt.timedelta(days=50), months=False) == "50 days"
