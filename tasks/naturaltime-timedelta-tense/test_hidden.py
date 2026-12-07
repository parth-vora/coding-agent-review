import datetime as dt

import humanize


def test_timedelta_tense():
    assert humanize.naturaltime(dt.timedelta(minutes=30)) == "30 minutes ago"
    assert humanize.naturaltime(dt.timedelta(minutes=-30)) == "30 minutes from now"
    assert humanize.naturaltime(dt.timedelta(days=3)) == "3 days ago"


def test_datetime_unchanged():
    now = dt.datetime.now()
    assert humanize.naturaltime(now - dt.timedelta(minutes=30), when=now) == "30 minutes ago"
    assert humanize.naturaltime(now + dt.timedelta(minutes=30), when=now) == "30 minutes from now"
