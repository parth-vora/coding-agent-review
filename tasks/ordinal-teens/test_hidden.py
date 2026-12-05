import humanize


def test_teens():
    assert humanize.ordinal(11) == "11th"
    assert humanize.ordinal(12) == "12th"
    assert humanize.ordinal(13) == "13th"
    assert humanize.ordinal(111) == "111th"


def test_normal_still_works():
    assert humanize.ordinal(1) == "1st"
    assert humanize.ordinal(22) == "22nd"
    assert humanize.ordinal(103) == "103rd"
