# Power Savings für Home Assistant

🇬🇧 [Read in English](https://github.com/Patafoin/ha-power-savings/blob/main/README.md) · 🇫🇷 [Lire en français](https://github.com/Patafoin/ha-power-savings/blob/main/README.fr.md) · 🇪🇸 [Leer en español](https://github.com/Patafoin/ha-power-savings/blob/main/README.es.md)

[![Marketplace (HACS)](https://img.shields.io/badge/Marketplace%20%28HACS%29-custom-41BDF5.svg)](https://hacs.xyz/)
[![GitHub release](https://img.shields.io/github/v/release/Patafoin/ha-power-savings)](https://github.com/Patafoin/ha-power-savings/releases)
[![Validate](https://github.com/Patafoin/ha-power-savings/actions/workflows/validate.yml/badge.svg)](https://github.com/Patafoin/ha-power-savings/actions/workflows/validate.yml)
[![Tests](https://github.com/Patafoin/ha-power-savings/actions/workflows/tests.yml/badge.svg)](https://github.com/Patafoin/ha-power-savings/actions/workflows/tests.yml)

**Wie viel Geld sparen Ihre Solarmodule?** Power Savings bewertet Ihre Solarerzeugung mit dem Preis, den Sie für dieselbe Energie aus dem Netz bezahlt hätten.

Die Integration liest die Zähler, die Sie bereits im **Energie-Dashboard** eingerichtet haben. Sie geben nur den Preis pro kWh ein, Zeitraum für Zeitraum.

![Die vier Sensoren](https://raw.githubusercontent.com/Patafoin/ha-power-savings/main/docs/images/de/sensors.png)

## Funktionen

- **Zwei Geldbeträge** in der Währung von Home Assistant, und die zugehörigen kWh.
- **Tarife im Zeitverlauf**: Geben Sie jede Preisänderung mit ihrem Datum ein.
- **Einheitspreis oder Haupt- und Nebenzeit**, für jeden Tarif wählbar, mit bis zu drei Nebenzeit-Zeitfenstern pro Tag.
- **Die vergangene Erzeugung zählt**: Sie wird aus den Langzeitstatistiken von Home Assistant zum damaligen Preis bewertet, nicht erst ab dem Tag der Installation.
- Alles läuft lokal: kein Konto, keine Cloud, keine weitere Abhängigkeit.
- Oberfläche auf Deutsch, Englisch, Französisch und Spanisch.

## Sensoren

| Sensor | Bedeutung |
|---|---|
| **Ersparnis durch Eigenverbrauch** | Was die **im Haus verbrauchte** Solarenergie aus dem Netz gekostet hätte |
| **Wert der Solarerzeugung** | Was die **gesamte** Solarenergie, verbraucht oder eingespeist, aus dem Netz gekostet hätte |
| **Selbst verbrauchte Solarenergie** | Die erzeugten und im Haus verbrauchten kWh |
| **Erzeugte Solarenergie** | Alle erzeugten kWh, verbraucht oder nicht |

Es sind Summen seit Beginn Ihres ersten Tarifs. Für einen Tag, einen Monat oder ein Jahr verwenden Sie eine *Statistik*-Karte oder einen *Verbrauchszähler*-Helfer.

Das Attribut `unpriced_production_kwh` zeigt, was an Tagen ohne Tarif erzeugt wurde. Diese Tage fehlen in allen vier Sensoren, damit Energie und Geld zusammenpassen.

> Fügen Sie die Energiesensoren nicht dem Energie-Dashboard hinzu: Ihre Module würden doppelt gezählt.

## Voraussetzungen

- Home Assistant **2026.2 oder neuer**.
- Eine Solarerzeugung im Energie-Dashboard (*Einstellungen → Dashboards → Energie*) und ein Zähler für die Netzeinspeisung, um den Eigenverbrauch zu bestimmen.

## Installation

[![HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Patafoin&repository=ha-power-savings&category=integration)

1. Einstellungen → **Marketplace** → das Repository über seinen Link hinzufügen, `https://github.com/Patafoin/ha-power-savings`, dann **Power Savings** installieren. Vor Home Assistant 2026.11 in **HACS**: ⋮ → **Benutzerdefinierte Repositories** → dieselbe URL, Typ **Integration**.
2. Starten Sie Home Assistant neu, wenn Sie dazu aufgefordert werden.
3. **Einstellungen → Geräte & Dienste → Integration hinzufügen → Power Savings**.

[![Config flow](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=power_savings)

## Ihre Tarife

![Die Tarife](https://raw.githubusercontent.com/Patafoin/ha-power-savings/main/docs/images/de/tariffs.png)

Geben Sie bei der Einrichtung zuerst den **ältesten Tarif** ein. Danach verwenden Sie für jede Preisänderung **Tarif hinzufügen** auf der Seite der Integration. Ein Tarif hat:

- ein **Startdatum** und ein optionales **Enddatum**. Ohne Enddatum gilt er, bis der nächste beginnt;
- einen **Einheitspreis** oder einen **Preis für die Hauptzeit, einen Preis für die Nebenzeit und ein bis drei Nebenzeit-Zeitfenster**. Ein Zeitfenster darf über Mitternacht gehen, zum Beispiel von 22:30 bis 06:30. Alles andere ist Hauptzeit.

Geben Sie den Preis pro kWh inklusive aller Steuern an, ohne Grundgebühr. Ein Tarif lässt sich jederzeit ändern oder entfernen: Die Summen passen sich an.

## Gut zu wissen

- **Eigenverbrauch** ist die Erzeugung abzüglich der Netzeinspeisung, Stunde für Stunde. Ohne Einspeisezähler gilt die gesamte Erzeugung als selbst verbraucht.
- **Preise gelten stundenweise**, wie die Statistiken. Beginnt ein Zeitfenster mitten in einer Stunde, wird diese Stunde anteilig bewertet.
- Die Sensoren werden **alle fünf Minuten** aktualisiert.
- Die **Einspeisevergütung** wird nicht gezählt.
- Mit einer **Batterie** zählt die Solarenergie zum Zeitpunkt der Speicherung, zum Preis dieser Stunde. Energie, die die Batterie ins Netz einspeist, wird vom Eigenverbrauch abgezogen.
- **Eine Tarifänderung** wirkt sich sofort auf die Summen aus: Der Verlauf zeigt an diesem Tag eine Stufe.
- Wenn Sie den **Solarzähler** im Energie-Dashboard **ersetzen**, zählen nur die dort eingetragenen Zähler.

## So funktioniert es

Die Integration liest die Liste der Solar- und Einspeisezähler aus dem Energie-Dashboard, dann deren stündliche Statistiken im Recorder, und multipliziert jede Stunde mit dem gültigen Preis. Es wird nichts aufsummiert gespeichert oder geschrieben: Die Summen werden aus den Statistiken neu berechnet.

## Hilfe

Melden Sie ein Problem oder schlagen Sie eine Idee in den [Issues](https://github.com/Patafoin/ha-power-savings/issues) vor.

## Lizenz

[MIT](https://github.com/Patafoin/ha-power-savings/blob/main/LICENSE)
