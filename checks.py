"""Limit checks for sensor readings."""

from typing import NamedTuple


class Limit(NamedTuple):
    name: str  # key in the server reply, for example "bmp_t"
    low: float
    high: float


class CheckResult(NamedTuple):
    name: str  # key in the server reply, for example "bmp_t"
    is_passed: bool
    value: float | None
    low: float
    high: float


def check_limit(readings: dict[str, float], limit: Limit) -> CheckResult:
    """Check one reading against its limit, both ends included.

    A missing reading gives a failed result with value None.
    """
    value = readings.get(limit.name)
    if value is not None:
        return CheckResult(
            limit.name,
            (limit.low <= value <= limit.high),
            value,
            limit.low,
            limit.high,
        )
    return CheckResult(limit.name, False, value, limit.low, limit.high)
