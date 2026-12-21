"""Value the solar energy of the Energy dashboard."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
from typing import Any, Literal

from homeassistant.components.energy.data import async_get_manager
from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder.statistics import statistics_during_period
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfEnergy
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import DOMAIN, SUBENTRY_TARIFF
from .tariff import Tariff, Totals

_LOGGER = logging.getLogger(__name__)

HOUR = 3600
EPOCH = dt_util.utc_from_timestamp(0)

type PowerSavingsConfigEntry = ConfigEntry[PowerSavingsCoordinator]


@dataclass(frozen=True, slots=True)
class EnergySources:
    """The statistics of the Energy dashboard this integration reads."""

    solar: frozenset[str]
    export: frozenset[str]


async def async_get_sources(hass: HomeAssistant) -> EnergySources:
    """Read the solar production and grid return meters of the Energy dashboard."""
    manager = await async_get_manager(hass)
    sources: list[Any] = list((manager.data or {}).get("energy_sources", []))
    solar = {source["stat_energy_from"] for source in sources if source["type"] == "solar"}
    export: set[str] = set()
    for source in sources:
        if source["type"] != "grid":
            continue
        # One meter per grid connection, or a list of them in older Home Assistant versions.
        for flow in source.get("flow_to", [source]):
            if stat := flow.get("stat_energy_to"):
                export.add(stat)
    return EnergySources(frozenset(solar), frozenset(export))


class PowerSavingsCoordinator(DataUpdateCoordinator[Totals]):
    """Add up the value of the solar energy, from the long-term statistics.

    Everything is worked out again from the statistics rather than accumulated, so the past
    is covered from the first day and a corrected tariff applies to the days it concerns.
    """

    config_entry: PowerSavingsConfigEntry

    def __init__(self, hass: HomeAssistant, entry: PowerSavingsConfigEntry) -> None:
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN)
        self._tariffs = [
            Tariff.from_data(subentry.data)
            for subentry in entry.subentries.values()
            if subentry.subentry_type == SUBENTRY_TARIFF
        ]
        # The days before yesterday, read once a day: (what it was computed for, totals).
        self._past: tuple[tuple[EnergySources, datetime], Totals] | None = None

    async def _async_update_data(self) -> Totals:
        sources = await async_get_sources(self.hass)
        if not sources.solar:
            raise UpdateFailed("No solar production in the Energy dashboard")
        totals = await get_instance(self.hass).async_add_executor_job(
            self._compute, sources, dt_util.utcnow()
        )
        if totals is None:
            raise UpdateFailed(f"No statistics yet for {', '.join(sorted(sources.solar))}")
        return totals

    def _compute(self, sources: EnergySources, now: datetime) -> Totals | None:
        """Return the totals up to now, None without any production statistics."""
        yesterday = dt_util.as_utc(dt_util.start_of_local_day(now) - timedelta(days=1))
        key = (sources, yesterday)
        if self._past is None or self._past[0] != key:
            solar = self._read(sources.solar, EPOCH, yesterday, "hour")
            export = self._read(sources.export, EPOCH, yesterday, "hour")
            if solar:
                self._past = (key, self._value(solar, export, now))
            else:
                self._past = None
        past = self._past[1] if self._past else None

        # The hourly statistics stop at the last full hour: the five-minute ones fill the rest.
        this_hour = now.replace(minute=0, second=0, microsecond=0)
        recent = []
        for statistic_ids in (sources.solar, sources.export):
            latest = self._read(statistic_ids, this_hour - timedelta(hours=1), None, "5minute")
            recent.append(latest | self._read(statistic_ids, yesterday, None, "hour"))
        solar, export = recent
        if past is None and not solar:
            return None
        return (past or Totals()) + self._value(solar, export, now)

    def _read(
        self,
        statistic_ids: frozenset[str],
        start: datetime,
        end: datetime | None,
        period: Literal["5minute", "hour"],
    ) -> dict[int, float]:
        """Return the kWh of each hour, all the statistics together."""
        hours: defaultdict[int, float] = defaultdict(float)
        if statistic_ids:
            rows = statistics_during_period(
                self.hass,
                start,
                end,
                set(statistic_ids),
                period,
                {"energy": UnitOfEnergy.KILO_WATT_HOUR},
                {"change"},
            )
            for statistic in rows.values():
                for row in statistic:
                    if (change := row.get("change")) is not None:
                        hours[int(row["start"] // HOUR * HOUR)] += change
        return dict(hours)

    def _value(self, solar: dict[int, float], export: dict[int, float], now: datetime) -> Totals:
        totals = Totals()
        for hour, produced in solar.items():
            start = dt_util.utc_from_timestamp(hour)
            # In the current hour, only the elapsed minutes count towards the mean price.
            elapsed = int((now - start).total_seconds() // 60)
            totals.add(
                self._tariffs,
                dt_util.as_local(start),
                min(max(elapsed, 1), 60),
                produced,
                export.get(hour, 0.0),
            )
        return totals
