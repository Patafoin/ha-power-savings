"""Power Savings: what the solar panels save, in money."""

from __future__ import annotations

from datetime import datetime

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_track_time_change

from .coordinator import PowerSavingsConfigEntry, PowerSavingsCoordinator

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: PowerSavingsConfigEntry) -> bool:
    """Set up Power Savings."""
    coordinator = PowerSavingsCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    async def _refresh(_now: datetime) -> None:
        await coordinator.async_refresh()

    # The recorder writes its statistics every five minutes, on the minute.
    entry.async_on_unload(
        async_track_time_change(hass, _refresh, minute=range(0, 60, 5), second=30)
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: PowerSavingsConfigEntry) -> None:
    """Start again when a tariff is added, changed or removed."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: PowerSavingsConfigEntry) -> bool:
    """Unload Power Savings."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
