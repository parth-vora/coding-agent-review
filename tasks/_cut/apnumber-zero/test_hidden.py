import datetime as dt

import humanize


def test_all_single_digits():
    words = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    for n, word in enumerate(words):
        assert humanize.apnumber(n) == word
    assert humanize.apnumber("0") == "zero"
    assert humanize.apnumber(10) == "10"
    assert humanize.apnumber(-1) == "-1"
