import datetime as dt

import humanize


def test_rounds_up_to_next_suffix():
    assert humanize.naturalsize(999_999) == "1.0 MB"
    assert humanize.naturalsize(999_999_999) == "1.0 GB"
    assert humanize.naturalsize(-999_999) == "-1.0 MB"
    assert humanize.naturalsize(1024**2 - 1, binary=True) == "1.0 MiB"
    assert humanize.naturalsize(1024**3 - 1, binary=True) == "1.0 GiB"
    assert humanize.naturalsize(1024**2 - 1, gnu=True) == "1.0M"


def test_normal_values_unchanged():
    assert humanize.naturalsize(999_900) == "999.9 kB"
    assert humanize.naturalsize(3_000_000) == "3.0 MB"
    assert humanize.naturalsize(1024, binary=True) == "1.0 KiB"
