import datetime as dt

import humanize


def test_exponent_format():
    assert humanize.scientific(500) == "5.00 x 10²"
    assert humanize.scientific(5.5) == "5.50 x 10⁰"
    assert humanize.scientific(0.3) == "3.00 x 10⁻¹"
    assert humanize.scientific(-1000) == "-1.00 x 10³"
    assert humanize.scientific(5.78e10, precision=1) == "5.8 x 10¹⁰"
