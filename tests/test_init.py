"""Tests from the setup to the sensors, with statistics in a real recorder."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed
from pytest_homeassistant_custom_component.components.recorder.common import (
    async_wait_recording_done,
)

from custom_components.power_savings.const import DOMAIN
from homeassistant.components.energy.data import async_get_manager
from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder.db_schema import Statistics, StatisticsShortTerm
from homeassistant.components.recorder.statistics import async_import_statistics
from homeassistant.config_entries import SOURCE_RECONFIGURE, SOURCE_USER, ConfigEntryState
from homeassistant.const import CONF_TYPE
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util

SOLAR = "sensor.solar"
EXPORT = "sensor.export"
SAVINGS = "sensor.power_savings_self_consumption_savings"
VALUE = "sensor.power_savings_solar_production_value"
TARIFF = {"start_date": "2026-06-01", "pricing": "single"}


@pytest.fixture(autouse=True)
async def paris(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    await hass.config.async_set_time_zone("Europe/Paris")
    hass.config.currency = "EUR"
    freezer.move_to(datetime(2026, 6, 20, 13, 20, 0, tzinfo=dt_util.get_default_time_zone()))
    assert await async_setup_component(hass, "energy", {})


async def set_dashboard(hass: HomeAssistant, legacy: bool = False) -> None:
    grid: dict[str, Any] = {"type": "grid", "stat_energy_to": EXPORT}
    if legacy:
        grid = {"type": "grid", "flow_from": [], "flow_to": [{"stat_energy_to": EXPORT}]}
    manager = await async_get_manager(hass)
    manager.data = {
        "energy_sources": [{"type": "solar", "stat_energy_from": SOLAR}, grid],
        "device_consumption": [],
    }


async def add_energy(
    hass: HomeAssistant, statistic_id: str, energy: dict[str, float], table: type = Statistics
) -> None:
    """Store Wh by local time, as a cumulative sum."""
    total = 0.0
    rows = []
    for when, wh in energy.items():
        total += wh
        start = datetime.fromisoformat(when).replace(tzinfo=dt_util.get_default_time_zone())
        rows.append({"start": start, "state": total, "sum": total})
    metadata = {
        "has_mean": False,
        "mean_type": 0,
        "has_sum": True,
        "name": None,
        "source": "recorder",
        "statistic_id": statistic_id,
        "unit_class": "energy",
        "unit_of_measurement": "Wh",
    }
    if table is Statistics:
        async_import_statistics(hass, metadata, rows)
    else:
        get_instance(hass).async_import_statistics(metadata, rows, table)
    await async_wait_recording_done(hass)


async def fill_june(hass: HomeAssistant) -> None:
    await add_energy(
        hass,
        SOLAR,
        {
            "2026-05-31T00:00": 0,
            "2026-05-31T12:00": 5000,  # before the first tariff
            "2026-06-10T12:00": 1000,
            "2026-06-15T12:00": 2000,
            "2026-06-20T12:00": 3000,
        },
    )
    await add_energy(
        hass,
        EXPORT,
        {"2026-05-31T00:00": 0, "2026-06-15T12:00": 500, "2026-06-20T12:00": 1000},
    )


async def start(hass: HomeAssistant, prices: dict[str, Any], **period: Any):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result[CONF_TYPE] is FlowResultType.FORM, result
    result = await hass.config_entries.flow.async_configure(result["flow_id"], TARIFF | period)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], prices)
    assert result[CONF_TYPE] is FlowResultType.CREATE_ENTRY, result
    await hass.async_block_till_done()
    return result["result"]


async def add_tariff(hass: HomeAssistant, entry, period: dict, prices: dict | None = None):
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "tariff"), context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], period)
    if prices is not None:
        result = await hass.config_entries.subentries.async_configure(result["flow_id"], prices)
        await hass.async_block_till_done()
    return result


def money(hass: HomeAssistant, entity_id: str) -> float:
    return float(hass.states.get(entity_id).state)


@pytest.mark.parametrize("legacy", [False, True])
async def test_past_production_is_valued(hass: HomeAssistant, legacy: bool) -> None:
    await set_dashboard(hass, legacy)
    await fill_june(hass)
    await start(hass, {"price": 0.2})

    assert money(hass, VALUE) == pytest.approx(6 * 0.2)
    assert money(hass, SAVINGS) == pytest.approx(4.5 * 0.2)
    for name, kwh in (("self_consumed_solar_energy", 4.5), ("solar_energy_produced", 6)):
        state = hass.states.get(f"sensor.power_savings_{name}")
        assert float(state.state) == kwh
        assert state.attributes["unit_of_measurement"] == "kWh"
        assert state.attributes["device_class"] == "energy"
        assert state.attributes["state_class"] == "total"
    state = hass.states.get(SAVINGS)
    assert state.attributes["unit_of_measurement"] == "EUR"
    assert state.attributes["energy_kwh"] == 4.5
    assert state.attributes["unpriced_production_kwh"] == 5


async def test_tariffs_over_time(hass: HomeAssistant) -> None:
    await set_dashboard(hass)
    await fill_june(hass)
    entry = await start(hass, {"price": 0.2})

    # The open-ended first tariff stops when this one starts. Off-peak from 12:30: half the hour.
    prices = {
        "peak_price": 0.4,
        "off_peak_price": 0.1,
        "off_peak_start_1": "12:30:00",
        "off_peak_end_1": "15:00:00",
    }
    period = {"start_date": "2026-06-15", "pricing": "peak_off_peak"}
    result = await add_tariff(hass, entry, period, prices)
    assert result[CONF_TYPE] is FlowResultType.CREATE_ENTRY
    assert money(hass, VALUE) == pytest.approx(1 * 0.2 + 5 * 0.25)
    assert money(hass, SAVINGS) == pytest.approx(1 * 0.2 + 3.5 * 0.25)

    # Change it to a single price.
    subentry = next(s for s in entry.subentries.values() if "0.4 / 0.1" in s.title)
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "tariff"),
        context={"source": SOURCE_RECONFIGURE, "subentry_id": subentry.subentry_id},
    )
    assert result["step_id"] == "reconfigure"
    configure = hass.config_entries.subentries.async_configure
    result = await configure(result["flow_id"], {"start_date": "2026-06-15", "pricing": "single"})
    result = await configure(result["flow_id"], {"price": 1})
    assert result["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()
    assert money(hass, VALUE) == pytest.approx(1 * 0.2 + 5)

    # Remove it: the first tariff applies again.
    hass.config_entries.async_remove_subentry(entry, subentry.subentry_id)
    await hass.async_block_till_done()
    assert money(hass, VALUE) == pytest.approx(6 * 0.2)


async def test_form_errors(hass: HomeAssistant) -> None:
    await set_dashboard(hass)
    await fill_june(hass)
    entry = await start(hass, {"price": 0.2}, end_date="2026-06-30")

    result = await add_tariff(hass, entry, {"start_date": "2026-06-30", "pricing": "single"})
    assert result["errors"] == {"base": "overlap"}

    period = {"start_date": "2026-07-01", "pricing": "peak_off_peak"}
    prices = {
        "peak_price": 0.4,
        "off_peak_price": 0.1,
        "off_peak_start_1": "12:00:00",
        "off_peak_end_1": "12:00:00",
        "off_peak_start_2": "15:00:00",
    }
    result = await add_tariff(hass, entry, period, prices)
    assert result["errors"] == {
        "off_peak_end_1": "empty_slot",
        "off_peak_end_2": "incomplete_slot",
    }


async def test_updates_during_the_hour(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    await set_dashboard(hass)
    await fill_june(hass)
    await start(hass, {"price": 0.2})
    assert money(hass, VALUE) == pytest.approx(1.2)

    await add_energy(
        hass,
        SOLAR,
        {"2026-06-20T12:55": 0, "2026-06-20T13:00": 400, "2026-06-20T13:15": 100},
        StatisticsShortTerm,
    )
    freezer.move_to(dt_util.utcnow() + timedelta(minutes=5, seconds=31))
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done(wait_background_tasks=True)
    assert money(hass, VALUE) == pytest.approx(1.2 + 0.5 * 0.2)


async def test_no_solar(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["reason"] == "no_solar"


async def test_no_statistics_yet(hass: HomeAssistant) -> None:
    await set_dashboard(hass)
    entry = await start(hass, {"price": 0.2})
    assert entry.state is ConfigEntryState.SETUP_RETRY
