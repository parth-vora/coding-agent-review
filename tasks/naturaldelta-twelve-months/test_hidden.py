import datetime as dt

import humanize


def test_twelve_months_is_a_year():
    assert humanize.naturaldelta(dt.timedelta(days=360)) == "a year"
    assert humanize.naturaltime(dt.timedelta(days=360)) == "a year ago"


def test_one_year_twelve_months_is_two_years():
    assert humanize.naturaldelta(dt.timedelta(days=725)) == "2 years"


def test_unchanged():
    assert humanize.naturaldelta(dt.timedelta(days=300)) == "10 months"
    assert humanize.naturaldelta(dt.timedelta(days=365 + 60)) == "1 year, 2 months"
