"""Constants for Power Savings."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "power_savings"

SUBENTRY_TARIFF: Final = "tariff"

CONF_START_DATE: Final = "start_date"
CONF_END_DATE: Final = "end_date"
CONF_PRICING: Final = "pricing"
CONF_PRICE: Final = "price"
CONF_PEAK_PRICE: Final = "peak_price"
CONF_OFF_PEAK_PRICE: Final = "off_peak_price"

PRICING_SINGLE: Final = "single"
PRICING_PEAK_OFF_PEAK: Final = "peak_off_peak"

# The off-peak time slots of the form, as (start key, end key). Only the first is required.
OFF_PEAK_SLOTS: Final = tuple((f"off_peak_start_{n}", f"off_peak_end_{n}") for n in range(1, 4))
