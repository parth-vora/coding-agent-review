import datetime as dt

import humanize


def test_minutes_roll_over_to_an_hour():
    assert humanize.naturaldelta(3590) == "an hour"
    assert humanize.naturaltime(dt.timedelta(seconds=3590)) == "an hour ago"


def test_hours_roll_over_to_a_day():
    assert humanize.naturaldelta(86000) == "a day"
    assert humanize.naturaldelta(dt.timedelta(hours=23, minutes=50)) == "a day"
    assert humanize.naturaltime(dt.timedelta(hours=23, minutes=50)) == "a day ago"


def test_unchanged():
    assert humanize.naturaldelta(3000) == "50 minutes"
    assert humanize.naturaldelta(7200) == "2 hours"
