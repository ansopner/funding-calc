import pytest

from funding import analyze, apr, funding_payment


def test_long_pays_when_rate_is_positive():
    # 3 periods of 0.01% on $10,000 = $3
    assert funding_payment(10_000, 0.01, 3, "long") == pytest.approx(3.0)


def test_short_receives_when_rate_is_positive():
    assert funding_payment(10_000, 0.01, 3, "short") == pytest.approx(-3.0)


def test_negative_rate_reverses_who_pays():
    assert funding_payment(10_000, -0.01, 3, "long") == pytest.approx(-3.0)
    assert funding_payment(10_000, -0.01, 3, "short") == pytest.approx(3.0)


def test_apr_for_a_typical_rate():
    # 0.01% every 8 hours = 3 payments a day * 365 = 10.95% a year
    assert apr(0.01, 8) == pytest.approx(10.95)
    assert apr(0.01, 1) == pytest.approx(87.6)


def test_analyze_over_72_hours():
    r = analyze(10_000, 0.01, 8, 72, "long", leverage=10)
    assert r["periods"] == pytest.approx(9.0)
    assert r["payment"] == pytest.approx(9.0)
    assert r["percent_of_notional"] == pytest.approx(0.09)
    assert r["margin"] == pytest.approx(1000.0)
    assert r["percent_of_margin"] == pytest.approx(0.9)


def test_short_apr_is_negative_cost():
    assert analyze(1000, 0.01, 8, 24, "short")["apr"] == pytest.approx(-10.95)


def test_rejects_invalid_input():
    with pytest.raises(ValueError):
        funding_payment(0, 0.01, 1)
    with pytest.raises(ValueError):
        funding_payment(100, 0.01, 1, "sideways")
    with pytest.raises(ValueError):
        apr(0.01, 0)
    with pytest.raises(ValueError):
        analyze(100, 0.01, 8, -1)
    with pytest.raises(ValueError):
        analyze(100, 0.01, 8, 8, leverage=0)
