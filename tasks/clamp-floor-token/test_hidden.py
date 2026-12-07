import datetime as dt

import humanize


def test_floor_token():
    assert humanize.clamp(0.001, format="{:.0%}", floor=0.01) == "<1%"
    assert humanize.clamp(0.0001, floor=0.01) == "<0.01"
    assert humanize.clamp(1, format=humanize.intword, floor=1e6, floor_token="under ") == "under 1.0 million"


def test_ceil_unchanged():
    assert humanize.clamp(0.999, format="{:.0%}", ceil=0.99) == ">99%"
    assert humanize.clamp(0.5, format="{:.0%}", floor=0.01, ceil=0.99) == "50%"
