"""Set up Power Savings and its tariffs."""

from __future__ import annotations

from abc import abstractmethod
from collections.abc import Mapping
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    SOURCE_RECONFIGURE,
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryData,
    ConfigSubentryFlow,
    SubentryFlowResult,
)
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowHandler
from homeassistant.helpers.selector import (
    DateSelector,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    TimeSelector,
)

from .const import (
    CONF_END_DATE,
    CONF_OFF_PEAK_PRICE,
    CONF_PEAK_PRICE,
    CONF_PRICE,
    CONF_PRICING,
    CONF_START_DATE,
    DOMAIN,
    OFF_PEAK_SLOTS,
    PRICING_PEAK_OFF_PEAK,
    PRICING_SINGLE,
    SUBENTRY_TARIFF,
)
from .coordinator import async_get_sources
from .tariff import Tariff, find_conflict

PERIOD_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_START_DATE): DateSelector(),
        vol.Optional(CONF_END_DATE): DateSelector(),
        vol.Required(CONF_PRICING, default=PRICING_SINGLE): SelectSelector(
            SelectSelectorConfig(
                options=[PRICING_SINGLE, PRICING_PEAK_OFF_PEAK], translation_key=CONF_PRICING
            )
        ),
    }
)


def _slot_errors(data: Mapping[str, Any]) -> dict[str, str]:
    """Check that each off-peak slot has both of its ends, and lasts."""
    errors = {}
    for start, end in OFF_PEAK_SLOTS:
        if bool(data.get(start)) != bool(data.get(end)):
            errors[end if data.get(start) else start] = "incomplete_slot"
        elif data.get(start) and data[start][:5] == data[end][:5]:
            errors[end] = "empty_slot"
    return errors


def _title(data: Mapping[str, Any], currency: str) -> str:
    """Name a tariff by its dates and prices. The dates come first so that a list sorts."""
    if data[CONF_PRICING] == PRICING_SINGLE:
        prices = f"{data[CONF_PRICE]:g}"
    else:
        prices = f"{data[CONF_PEAK_PRICE]:g} / {data[CONF_OFF_PEAK_PRICE]:g}"
    return f"{data[CONF_START_DATE]} → {data.get(CONF_END_DATE) or '…'} · {prices} {currency}/kWh"


class TariffSteps(FlowHandler):
    """The forms of a tariff, for the first one as for the next."""

    _period: dict[str, Any]

    @abstractmethod
    def _finish(self, title: str, data: dict[str, Any]) -> Any:
        """Save the tariff."""

    def _other_tariffs(self) -> list[Tariff]:
        """Return the tariffs the new one must not overlap."""
        return []

    def _current(self) -> Mapping[str, Any]:
        """Return the tariff being changed."""
        return {}

    def _async_step_period(self, step_id: str, user_input: dict[str, Any] | None) -> Any:
        """Ask for the dates and the kind of tariff."""
        errors: dict[str, str] = {}
        if user_input is not None:
            dates = Tariff.from_data({**user_input, CONF_PRICING: PRICING_SINGLE, CONF_PRICE: 0.0})
            if error := find_conflict(dates, self._other_tariffs()):
                errors[CONF_END_DATE if error == "end_before_start" else "base"] = error
            else:
                self._period = user_input
                return self._show_prices(user_input[CONF_PRICING])
        return self.async_show_form(
            step_id=step_id,
            data_schema=self.add_suggested_values_to_schema(
                PERIOD_SCHEMA, user_input or self._current()
            ),
            errors=errors,
            last_step=False,
        )

    def _show_prices(
        self,
        pricing: str,
        user_input: dict[str, Any] | None = None,
        errors: dict[str, str] | None = None,
    ) -> Any:
        price = NumberSelector(
            NumberSelectorConfig(
                min=0,
                step="any",
                mode=NumberSelectorMode.BOX,
                unit_of_measurement=f"{self.hass.config.currency}/kWh",
            )
        )
        fields: dict[Any, Any]
        if pricing == PRICING_SINGLE:
            fields = {vol.Required(CONF_PRICE): price}
        else:
            fields = {
                vol.Required(CONF_PEAK_PRICE): price,
                vol.Required(CONF_OFF_PEAK_PRICE): price,
            }
            for index, slot in enumerate(OFF_PEAK_SLOTS):
                for key in slot:
                    marker = vol.Optional(key) if index else vol.Required(key)
                    fields[marker] = TimeSelector()
        return self.async_show_form(
            step_id=pricing,
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(fields), user_input or self._current()
            ),
            errors=errors or {},
            last_step=True,
        )

    async def async_step_single(self, user_input: dict[str, Any]) -> Any:
        """Take the price of a single-price tariff."""
        return self._save(user_input)

    async def async_step_peak_off_peak(self, user_input: dict[str, Any]) -> Any:
        """Take the prices and the off-peak slots."""
        if errors := _slot_errors(user_input):
            return self._show_prices(PRICING_PEAK_OFF_PEAK, user_input, errors)
        return self._save(user_input)

    def _save(self, prices: dict[str, Any]) -> Any:
        data = self._period | prices
        return self._finish(_title(data, self.hass.config.currency), data)


class PowerSavingsConfigFlow(TariffSteps, ConfigFlow, domain=DOMAIN):
    """Set up the integration with a first tariff."""

    VERSION = 1

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        """Return the kinds of subentry."""
        return {SUBENTRY_TARIFF: TariffSubentryFlow}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Check the Energy dashboard, then ask for the first tariff."""
        if not (await async_get_sources(self.hass)).solar:
            return self.async_abort(reason="no_solar")
        return self._async_step_period("user", user_input)

    def _finish(self, title: str, data: dict[str, Any]) -> ConfigFlowResult:
        return self.async_create_entry(
            title="Power Savings",
            data={},
            subentries=[
                ConfigSubentryData(
                    data=data, subentry_type=SUBENTRY_TARIFF, title=title, unique_id=None
                )
            ],
        )


class TariffSubentryFlow(TariffSteps, ConfigSubentryFlow):
    """Add or change a tariff."""

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """Add a tariff."""
        return self._async_step_period("user", user_input)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Change a tariff."""
        return self._async_step_period("reconfigure", user_input)

    def _other_tariffs(self) -> list[Tariff]:
        changed = self._reconfigure_subentry_id if self.source == SOURCE_RECONFIGURE else None
        return [
            Tariff.from_data(subentry.data)
            for subentry in self._get_entry().subentries.values()
            if subentry.subentry_type == SUBENTRY_TARIFF and subentry.subentry_id != changed
        ]

    def _current(self) -> Mapping[str, Any]:
        if self.source == SOURCE_RECONFIGURE:
            return self._get_reconfigure_subentry().data
        return {}

    def _finish(self, title: str, data: dict[str, Any]) -> SubentryFlowResult:
        if self.source == SOURCE_RECONFIGURE:
            return self.async_update_and_abort(
                self._get_entry(), self._get_reconfigure_subentry(), title=title, data=data
            )
        return self.async_create_entry(title=title, data=data)
