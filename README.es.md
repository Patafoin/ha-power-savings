# Power Savings para Home Assistant

🇬🇧 [Read in English](https://github.com/Patafoin/ha-power-savings/blob/main/README.md) · 🇫🇷 [Lire en français](https://github.com/Patafoin/ha-power-savings/blob/main/README.fr.md) · 🇩🇪 [Auf Deutsch lesen](https://github.com/Patafoin/ha-power-savings/blob/main/README.de.md)

[![Marketplace (HACS)](https://img.shields.io/badge/Marketplace%20%28HACS%29-custom-41BDF5.svg)](https://hacs.xyz/)
[![GitHub release](https://img.shields.io/github/v/release/Patafoin/ha-power-savings)](https://github.com/Patafoin/ha-power-savings/releases)
[![Validate](https://github.com/Patafoin/ha-power-savings/actions/workflows/validate.yml/badge.svg)](https://github.com/Patafoin/ha-power-savings/actions/workflows/validate.yml)
[![Tests](https://github.com/Patafoin/ha-power-savings/actions/workflows/tests.yml/badge.svg)](https://github.com/Patafoin/ha-power-savings/actions/workflows/tests.yml)

**¿Cuánto dinero le ahorran sus placas solares?** Power Savings valora su producción solar al precio que habría pagado por la misma energía de la red.

Lee los contadores que ya tiene en el **panel de Energía**. Usted solo introduce el precio del kWh, periodo por periodo.

![Los cuatro sensores](https://raw.githubusercontent.com/Patafoin/ha-power-savings/main/docs/images/es/sensors.png)

## Funciones

- **Dos importes**, en la moneda de Home Assistant, y los kWh correspondientes.
- **Tarifas a lo largo del tiempo**: introduzca cada cambio de precio con sus fechas.
- **Precio único u horas punta y valle**, a elegir en cada tarifa, con hasta tres franjas valle al día.
- **La producción pasada cuenta**: se valora a partir de las estadísticas a largo plazo de Home Assistant, al precio de su época, y no desde el día de la instalación.
- Todo es local: sin cuenta, sin nube y sin otras dependencias.
- Interfaz en español, inglés, francés y alemán.

## Sensores

| Sensor | Qué es |
|---|---|
| **Ahorro por autoconsumo** | Lo que habría costado en la red la energía solar **consumida en casa** |
| **Valor de la producción solar** | Lo que habría costado en la red **toda** la energía solar, consumida o vertida |
| **Energía solar autoconsumida** | Los kWh producidos y consumidos en casa |
| **Energía solar producida** | Todos los kWh producidos, consumidos o no |

Son totales desde el inicio de la primera tarifa. Para un día, un mes o un año, use una tarjeta *Estadística* o un ayudante de *contador de servicios*.

El atributo `unpriced_production_kwh` indica lo producido en los días sin tarifa. Esos días quedan fuera de los cuatro sensores, para que la energía y los importes coincidan.

> No añada los sensores de energía al panel de Energía: sus placas se contarían dos veces.

## Requisitos

- Home Assistant **2026.2 o posterior**.
- Una producción solar en el panel de Energía (*Ajustes → Paneles de control → Energía*) y un contador de la energía devuelta a la red, para saber qué parte se consume en casa.

## Instalación

[![HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Patafoin&repository=ha-power-savings&category=integration)

1. Ajustes → **Marketplace** → añada el repositorio con su enlace, `https://github.com/Patafoin/ha-power-savings`, e instale **Power Savings**. Antes de Home Assistant 2026.11, en **HACS**: ⋮ → **Repositorios personalizados** → la misma URL, tipo **Integración**.
2. Reinicie Home Assistant si se lo pide.
3. **Ajustes → Dispositivos y servicios → Añadir integración → Power Savings**.

[![Config flow](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=power_savings)

## Sus tarifas

![Las tarifas](https://raw.githubusercontent.com/Patafoin/ha-power-savings/main/docs/images/es/tariffs.png)

Introduzca primero la **tarifa más antigua**, durante la configuración. Después use **Añadir una tarifa** en la página de la integración para cada cambio de precio. Una tarifa tiene:

- una **fecha de inicio** y una **fecha de fin** opcional. Sin fecha de fin, se aplica hasta que empieza la siguiente;
- un **precio único**, o bien un **precio en horas punta, un precio en horas valle y de una a tres franjas valle**. Una franja puede pasar de medianoche, por ejemplo de 22:30 a 06:30. Todo lo demás son horas punta.

Indique el precio del kWh con todos los impuestos, sin el término fijo. Una tarifa se puede modificar o eliminar en cualquier momento: los totales se actualizan.

## Conviene saber

- **El autoconsumo** es la producción menos la energía devuelta a la red, hora a hora. Sin contador de energía devuelta, toda la producción se considera autoconsumida.
- **Los precios se aplican por horas**, como las estadísticas. Si una franja empieza a mitad de una hora, esa hora se valora en proporción.
- Los sensores se actualizan **cada cinco minutos**.
- Los ingresos por la energía **vendida** no se cuentan.
- Con una **batería**, la energía solar cuenta cuando se almacena, al precio de esa hora. La energía que la batería devuelve a la red se resta del autoconsumo.
- **Modificar una tarifa** cambia los totales al instante: el gráfico del historial muestra un escalón ese día.
- Si **sustituye el contador solar** en el panel de Energía, solo se cuentan los contadores que figuran allí.

## Cómo funciona

La integración lee la lista de contadores solares y de energía devuelta del panel de Energía, después sus estadísticas horarias en el recorder, y multiplica cada hora por el precio vigente. No acumula ni escribe nada: los totales se recalculan a partir de las estadísticas.

## Ayuda

Comunique un problema o proponga una idea en las [incidencias](https://github.com/Patafoin/ha-power-savings/issues).

## Licencia

[MIT](https://github.com/Patafoin/ha-power-savings/blob/main/LICENSE)
