"""Weak tests on purpose: boundaries and error paths are never checked."""

from calc import apply_discount, clamp, is_leap_year


def test_clamp_inside_range():
    assert clamp(5, 0, 10) == 5


def test_leap_year_basic():
    assert is_leap_year(2024)


def test_discount_basic():
    assert apply_discount(100, 10) == 90
