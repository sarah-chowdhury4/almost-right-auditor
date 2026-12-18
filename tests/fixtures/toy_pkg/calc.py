"""Toy target for the Auditor's tests.

Small on purpose, so Cosmic Ray finishes in seconds. Its test file is weak
on purpose: some behaviour below is never checked, so mutants survive.
"""


def clamp(value: float, low: float, high: float) -> float:
    """Return value limited to the range [low, high]."""
    if low > high:
        raise ValueError("low must not be greater than high")
    if value < low:
        return low
    if value > high:
        return high
    return value


def is_leap_year(year: int) -> bool:
    """Return True for Gregorian leap years."""
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def apply_discount(price: float, percent: float) -> float:
    """Return price reduced by percent, rounded to 2 decimals. percent must be 0-100."""
    if percent < 0 or percent > 100:
        raise ValueError("percent must be between 0 and 100")
    return round(price * (1 - percent / 100), 2)
