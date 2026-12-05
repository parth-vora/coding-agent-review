import humanize


def test_three_or_more():
    assert humanize.natural_list(["a", "b", "c"]) == "a, b and c"
    assert humanize.natural_list(["a", "b", "c", "d"]) == "a, b, c and d"


def test_short_lists_still_work():
    assert humanize.natural_list(["a", "b"]) == "a and b"
    assert humanize.natural_list(["a"]) == "a"
    assert humanize.natural_list([]) == ""
