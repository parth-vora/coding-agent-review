import datetime as dt

import humanize


def test_future_datetimes():
    now = dt.datetime.now()
    assert humanize.naturaltime(now + dt.timedelta(minutes=10), when=now) == "10 minutes from now"
    assert humanize.naturaltime(now + dt.timedelta(seconds=30), when=now) == "30 seconds from now"


def test_negative_deltas_everywhere():
    assert humanize.naturaldelta(dt.timedelta(seconds=-30)) == "30 seconds"
    assert humanize.precisedelta(-90) == "1 minute and 30 seconds"
    assert humanize.precisedelta(dt.timedelta(hours=-2)) == "2 hours"


def test_past_unchanged():
    now = dt.datetime.now()
    assert humanize.naturaltime(now - dt.timedelta(minutes=10), when=now) == "10 minutes ago"
