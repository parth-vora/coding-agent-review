import datetime as dt

import humanize


def test_far_past_gets_year():
    assert humanize.naturaldate(dt.date(2019, 3, 4)) == "Mar 04 2019"
    old = dt.date.today() - dt.timedelta(days=200)
    assert humanize.naturaldate(old) == old.strftime("%b %d %Y")


def test_unchanged():
    today = dt.date.today()
    future = today + dt.timedelta(days=200)
    assert humanize.naturaldate(future) == future.strftime("%b %d %Y")
    near = today - dt.timedelta(days=30)
    assert humanize.naturaldate(near) == near.strftime("%b %d")
    assert humanize.naturaldate(today) == "today"
