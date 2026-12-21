# Power Savings for Home Assistant

🇫🇷 [Lire en français](https://github.com/Patafoin/ha-power-savings/blob/main/README.fr.md) · 🇩🇪 [Auf Deutsch lesen](https://github.com/Patafoin/ha-power-savings/blob/main/README.de.md) · 🇪🇸 [Leer en español](https://github.com/Patafoin/ha-power-savings/blob/main/README.es.md)

[![Marketplace (HACS)](https://img.shields.io/badge/Marketplace%20%28HACS%29-custom-41BDF5.svg)](https://hacs.xyz/)
[![GitHub release](https://img.shields.io/github/v/release/Patafoin/ha-power-savings)](https://github.com/Patafoin/ha-power-savings/releases)
[![Validate](https://github.com/Patafoin/ha-power-savings/actions/workflows/validate.yml/badge.svg)](https://github.com/Patafoin/ha-power-savings/actions/workflows/validate.yml)
[![Tests](https://github.com/Patafoin/ha-power-savings/actions/workflows/tests.yml/badge.svg)](https://github.com/Patafoin/ha-power-savings/actions/workflows/tests.yml)

**How much money do your solar panels save?** Power Savings values your solar production at the price you would have paid for the same energy from the grid.

It reads the meters you already set in the **Energy dashboard**. All you enter is the price of a kWh, period by period.

![The four sensors](https://raw.githubusercontent.com/Patafoin/ha-power-savings/main/docs/images/en/sensors.png)

## Features

- **Two amounts of money**, in the currency of Home Assistant, and the kWh behind each of them.
- **Tariffs over time**: enter every price change with its dates.
- **Single price or peak and off-peak hours**, tariff by tariff, with up to three off-peak slots a day.
- **Your past production counts**: it is valued from the long-term statistics of Home Assistant, at the price of its time, not from the day you install the integration.
- Runs locally: no account, no cloud, no other dependency.
- Interface in English, French, German and Spanish.

## Sensors

| Sensor | What it is |
|---|---|
| **Self-consumption savings** | What the solar energy **your home used** would have cost from the grid |
| **Solar production value** | What **all** your solar energy, used or sent to the grid, would have cost from the grid |
| **Self-consumed solar energy** | The kWh produced and used by your home |
| **Solar energy produced** | All the kWh produced, used or not |

They are totals since the start of your first tariff. For a day, a month or a year, use a *Statistic* card or a *Utility meter* helper.

The attribute `unpriced_production_kwh` is what was produced on days no tariff covers. Those days are left out of all four sensors, so that energy and money match.

> Do not add the energy sensors to the Energy dashboard: your panels would be counted twice.

## Requirements

- Home Assistant **2026.2 or later**.
- A solar production in the Energy dashboard (*Settings → Dashboards → Energy*), and a meter of the energy returned to the grid to tell what your home used.

## Installation

[![HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Patafoin&repository=ha-power-savings&category=integration)

1. Settings → **Marketplace** → **Add from link** → `https://github.com/Patafoin/ha-power-savings`, then install **Power Savings**. Before Home Assistant 2026.11, in **HACS**: ⋮ → **Custom repositories** → the same URL, type **Integration**.
2. Restart Home Assistant if it asks you to.
3. **Settings → Devices & services → Add integration → Power Savings**.

[![Config flow](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=power_savings)

## Your tariffs

![The tariffs](https://raw.githubusercontent.com/Patafoin/ha-power-savings/main/docs/images/en/tariffs.png)

Enter the **oldest tariff** first, during setup. Then use **Add a tariff** on the page of the integration for each price change. A tariff has:

- a **start date** and an optional **end date**. Without an end date, it applies until the next one starts;
- a **single price**, or a **peak price, an off-peak price and one to three off-peak slots**. A slot may cross midnight, such as 22:30 to 06:30. Everything outside the slots is peak.

Give the price of a kWh with all taxes, without the subscription. A tariff can be changed or removed at any time: the totals follow.

## Good to know

- **Self-consumption** is the production less the energy returned to the grid, hour by hour. Without a grid return meter, all the production counts as self-consumed.
- **Prices apply by the hour**, like the statistics. When a slot starts in the middle of an hour, that hour is priced in proportion.
- The sensors are updated **every five minutes**.
- The income from the energy you **sell** is not counted.
- With a **battery**, solar energy counts when it is stored, at the price of that hour. Energy the battery sends to the grid is taken off self-consumption.
- **Changing a tariff** changes the totals at once: the history graph shows a step on that day.
- If you **replace the solar meter** in the Energy dashboard, only the meters listed there are counted.

## How it works

The integration reads the list of solar and grid return meters of the Energy dashboard, then their hourly statistics in the recorder, and multiplies each hour by the price in force. Nothing is accumulated or written: the totals are worked out again from the statistics.

## Support

Report a problem or suggest an idea in the [issues](https://github.com/Patafoin/ha-power-savings/issues).

## License

[MIT](https://github.com/Patafoin/ha-power-savings/blob/main/LICENSE)
