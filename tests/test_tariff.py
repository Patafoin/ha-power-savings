"""Tests of the valuation."""

from __future__ import annotations

from datetime import date, datetime

import pytest

from custom_components.power_savings.tariff import Tariff, Totals, find_conflict, tariff_on

PEAK = Tariff.from_data(
    {
        "start_date": "2026-01-01",
        "pricing": "peak_off_peak",
        "peak_price": 0.30,
        "off_peak_price": 0.20,
        "off_peak_start_1": "22:30:00",
        "off_peak_end_1": "06:30:00",
        "off_peak_start_2": "12:00",
        "off_peak_end_2": "14:00",
    }
)


@pytest.mark.parametrize(
    ("hour", "duration", "price"),
    [
        (10, 60, 0.30),
        (12, 60, 0.20),
        (14, 60, 0.30),
        (23, 60, 0.20),
        (0, 60, 0.20),
        (22, 60, 0.25),
        (22, 30, 0.30),
        (6, 60, 0.25),
    ],
)
def test_peak_off_peak_price(hour: int, duration: int, price: float) -> None:
    assert PEAK.average_price(hour * 60, duration) == pytest.approx(price)


def test_slot_until_midnight() -> None:
    tariff = Tariff(date(2026, 1, 1), None, 0.3, 0.2, ((22 * 60, 0),))
    assert tariff.average_price(23 * 60, 60) == pytest.approx(0.2)
    assert tariff.average_price(0, 60) == pytest.approx(0.3)


def test_tariff_on() -> None:
    first = Tariff(date(2025, 1, 1), None, 0.1)
    second = Tariff(date(2025, 6, 1), date(2025, 6, 30), 0.2)
    tariffs = [second, first]
    assert tariff_on(tariffs, date(2024, 12, 31)) is None
    assert tariff_on(tariffs, date(2025, 5, 31)) is first
    assert tariff_on(tariffs, date(2025, 6, 1)) is second
    assert tariff_on(tariffs, date(2025, 6, 30)) is second
    # The second one has an end: the first does not come back.
    assert tariff_on(tariffs, date(2025, 7, 1)) is None


def test_find_conflict() -> None:
    bounded = Tariff(date(2025, 1, 1), date(2025, 6, 30), 0.1)
    assert find_conflict(Tariff(date(2025, 2, 1), date(2025, 1, 1), 0), []) == "end_before_start"
    assert find_conflict(Tariff(date(2025, 1, 1), None, 0), [bounded]) == "same_start"
    assert find_conflict(Tariff(date(2025, 6, 30), None, 0), [bounded]) == "overlap"
    assert find_conflict(Tariff(date(2024, 1, 1), date(2025, 1, 1), 0), [bounded]) == "overlap"
    assert find_conflict(Tariff(date(2025, 7, 1), None, 0), [bounded]) is None
    assert find_conflict(Tariff(date(2024, 1, 1), None, 0), [bounded]) is None


def test_totals() -> None:
    totals = Totals()
    totals.add([PEAK], datetime(2026, 1, 1, 10), 60, 2.0, 0.5)
    totals.add([PEAK], datetime(2026, 1, 1, 12), 60, 1.0, 1.2)  # never below zero
    totals.add([PEAK], datetime(2025, 12, 31, 12), 60, 4.0, 1.0)
    assert totals.produced == 3
    assert totals.produced_value == pytest.approx(0.8)
    assert totals.self_consumed == 1.5
    assert totals.self_consumed_value == pytest.approx(0.45)
    assert totals.unpriced == 4
