"""Tariffs and the valuation of energy. No Home Assistant import: plain, testable logic."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime, time
from functools import lru_cache
from typing import Any

from .const import (
    CONF_END_DATE,
    CONF_OFF_PEAK_PRICE,
    CONF_PEAK_PRICE,
    CONF_PRICE,
    CONF_PRICING,
    CONF_START_DATE,
    OFF_PEAK_SLOTS,
    PRICING_SINGLE,
)

MINUTES_PER_DAY = 24 * 60


def _minute_of_day(value: str) -> int:
    parsed = time.fromisoformat(value)
    return parsed.hour * 60 + parsed.minute


@dataclass(frozen=True, slots=True)
class Tariff:
    """The price of a kWh over a range of dates, both included."""

    start: date
    end: date | None
    price: float  # the only price, or the peak one
    off_peak_price: float = 0.0
    off_peak: tuple[tuple[int, int], ...] = ()  # minutes of the day, may cross midnight

    @classmethod
    def from_data(cls, data: Mapping[str, Any]) -> Tariff:
        """Build a tariff from the data of its subentry."""
        end = data.get(CONF_END_DATE)
        start_date = date.fromisoformat(data[CONF_START_DATE])
        end_date = date.fromisoformat(end) if end else None
        if data[CONF_PRICING] == PRICING_SINGLE:
            return cls(start_date, end_date, data[CONF_PRICE])
        return cls(
            start_date,
            end_date,
            data[CONF_PEAK_PRICE],
            data[CONF_OFF_PEAK_PRICE],
            tuple(
                (_minute_of_day(data[start]), _minute_of_day(data[end]))
                for start, end in OFF_PEAK_SLOTS
                if data.get(start) and data.get(end)
            ),
        )

    def _is_off_peak(self, minute: int) -> bool:
        return any(
            start <= minute < end if start < end else minute >= start or minute < end
            for start, end in self.off_peak
        )

    def average_price(self, minute: int, duration: int) -> float:
        """Return the mean price over `duration` minutes from `minute` of the day.

        Energy is known by the hour: when a slot starts at 22:30, half of the 22:00 hour
        is priced off-peak.
        """
        return _average_price(self, minute, duration)


@lru_cache(maxsize=4096)
def _average_price(tariff: Tariff, minute: int, duration: int) -> float:
    if not tariff.off_peak:
        return tariff.price
    off_peak = sum(
        tariff._is_off_peak((minute + offset) % MINUTES_PER_DAY) for offset in range(duration)
    )
    return tariff.price + (tariff.off_peak_price - tariff.price) * off_peak / duration


def tariff_on(tariffs: Iterable[Tariff], day: date) -> Tariff | None:
    """Return the tariff in force on a day.

    The latest one started wins, so an open-ended tariff stops when the next one starts.
    """
    started = [tariff for tariff in tariffs if tariff.start <= day]
    if not started:
        return None
    latest = max(started, key=lambda tariff: tariff.start)
    return latest if latest.end is None or day <= latest.end else None


def find_conflict(new: Tariff, others: Iterable[Tariff]) -> str | None:
    """Return the error key when the dates of a tariff are wrong or clash with another."""
    if new.end is not None and new.end < new.start:
        return "end_before_start"
    for other in others:
        if other.start == new.start:
            return "same_start"
        first, second = sorted((new, other), key=lambda tariff: tariff.start)
        if first.end is not None and first.end >= second.start:
            return "overlap"
    return None


@dataclass(slots=True)
class Totals:
    """Energy (kWh) and its value (currency) added up."""

    produced: float = 0.0
    produced_value: float = 0.0
    self_consumed: float = 0.0
    self_consumed_value: float = 0.0
    unpriced: float = 0.0  # produced on days no tariff covers, not in the figures above

    def __add__(self, other: Totals) -> Totals:
        return Totals(
            self.produced + other.produced,
            self.produced_value + other.produced_value,
            self.self_consumed + other.self_consumed,
            self.self_consumed_value + other.self_consumed_value,
            self.unpriced + other.unpriced,
        )

    def add(
        self,
        tariffs: Iterable[Tariff],
        start: datetime,
        duration: int,
        produced: float,
        exported: float,
    ) -> None:
        """Add the energy of `duration` minutes from the local time `start`."""
        tariff = tariff_on(tariffs, start.date())
        if tariff is None:
            self.unpriced += produced
            return
        price = tariff.average_price(start.hour * 60 + start.minute, duration)
        self_consumed = max(produced - exported, 0.0)
        self.produced += produced
        self.produced_value += produced * price
        self.self_consumed += self_consumed
        self.self_consumed_value += self_consumed * price
