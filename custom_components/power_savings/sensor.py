"""The money and energy sensors."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfEnergy
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import PowerSavingsConfigEntry, PowerSavingsCoordinator
from .tariff import Totals


@dataclass(frozen=True, kw_only=True)
class PowerSavingsSensorDescription(SensorEntityDescription):
    """Describe a sensor. With `energy`, it is money: the energy behind it is an attribute."""

    value: Callable[[Totals], float]
    energy: Callable[[Totals], float] | None = None


SENSORS = (
    PowerSavingsSensorDescription(
        key="self_consumption_savings",
        value=lambda totals: totals.self_consumed_value,
        energy=lambda totals: totals.self_consumed,
    ),
    PowerSavingsSensorDescription(
        key="production_value",
        value=lambda totals: totals.produced_value,
        energy=lambda totals: totals.produced,
    ),
    PowerSavingsSensorDescription(
        key="self_consumed_energy",
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        value=lambda totals: totals.self_consumed,
    ),
    PowerSavingsSensorDescription(
        key="produced_energy",
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        value=lambda totals: totals.produced,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PowerSavingsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors."""
    async_add_entities(PowerSavingsSensor(entry, description) for description in SENSORS)


class PowerSavingsSensor(CoordinatorEntity[PowerSavingsCoordinator], SensorEntity):
    """The solar energy since the first tariff, or its value."""

    entity_description: PowerSavingsSensorDescription
    _attr_has_entity_name = True
    _attr_state_class = SensorStateClass.TOTAL
    _attr_suggested_display_precision = 2

    def __init__(
        self, entry: PowerSavingsConfigEntry, description: PowerSavingsSensorDescription
    ) -> None:
        super().__init__(entry.runtime_data)
        self.entity_description = description
        self._attr_translation_key = description.key
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        if description.energy:
            self._attr_device_class = SensorDeviceClass.MONETARY
            self._attr_native_unit_of_measurement = entry.runtime_data.hass.config.currency
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def native_value(self) -> float:
        """Return the money or the energy."""
        return round(self.entity_description.value(self.coordinator.data), 4)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the energy behind the money, and the production no tariff covers."""
        data = self.coordinator.data
        attributes = {"unpriced_production_kwh": round(data.unpriced, 3)}
        if energy := self.entity_description.energy:
            attributes["energy_kwh"] = round(energy(data), 3)
        return attributes
