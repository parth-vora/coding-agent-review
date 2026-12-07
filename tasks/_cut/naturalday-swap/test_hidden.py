import datetime as dt

import humanize


def test_tomorrow_and_yesterday():
    today = dt.date.today()
    assert humanize.naturalday(today + dt.timedelta(days=1)) == "tomorrow"
    assert humanize.naturalday(today - dt.timedelta(days=1)) == "yesterday"


def test_other_days_unchanged():
    today = dt.date.today()
    assert humanize.naturalday(today) == "today"
    two_days = today + dt.timedelta(days=2)
    assert humanize.naturalday(two_days) == two_days.strftime("%b %d")
    assert humanize.naturaldate(today + dt.timedelta(days=1)) == "tomorrow"
