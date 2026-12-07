import datetime as dt

import humanize


UNITS = ["thousand", "million", "billion", "trillion", "quadrillion", "quintillion",
         "sextillion", "septillion", "octillion", "nonillion", "decillion"]


def test_rolls_over_to_next_unit():
    for i, exponent in enumerate(range(6, 34, 3), start=1):
        value = 10**exponent - 1
        assert humanize.intword(value) == f"1.0 {UNITS[i]}"
        assert humanize.intword(value, "%.0f") == f"1 {UNITS[i]}"
        assert humanize.intword(-value) == f"-1.0 {UNITS[i]}"


def test_no_mantissa_at_or_above_1000():
    for exponent in range(6, 34, 3):
        for value in (10**exponent - 1, 10**exponent - 10**(exponent - 4)):
            number = humanize.intword(value).split()[0]
            assert float(number) < 1000


def test_normal_values_unchanged():
    assert humanize.intword(1_234_567) == "1.2 million"
    assert humanize.intword(999_949_999) == "999.9 million"
    assert humanize.intword(10**100) == "1.0 googol"
