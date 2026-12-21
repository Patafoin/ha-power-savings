# Power Savings pour Home Assistant

🇬🇧 [Read in English](https://github.com/Patafoin/ha-power-savings/blob/main/README.md) · 🇩🇪 [Auf Deutsch lesen](https://github.com/Patafoin/ha-power-savings/blob/main/README.de.md) · 🇪🇸 [Leer en español](https://github.com/Patafoin/ha-power-savings/blob/main/README.es.md)

[![Marketplace (HACS)](https://img.shields.io/badge/Marketplace%20%28HACS%29-custom-41BDF5.svg)](https://hacs.xyz/)
[![GitHub release](https://img.shields.io/github/v/release/Patafoin/ha-power-savings)](https://github.com/Patafoin/ha-power-savings/releases)
[![Validate](https://github.com/Patafoin/ha-power-savings/actions/workflows/validate.yml/badge.svg)](https://github.com/Patafoin/ha-power-savings/actions/workflows/validate.yml)
[![Tests](https://github.com/Patafoin/ha-power-savings/actions/workflows/tests.yml/badge.svg)](https://github.com/Patafoin/ha-power-savings/actions/workflows/tests.yml)

**Combien vos panneaux solaires vous font-ils économiser ?** Power Savings valorise votre production solaire au prix que vous auriez payé pour acheter la même énergie au réseau.

Elle lit les compteurs déjà déclarés dans le **tableau de bord Énergie**. Vous ne saisissez que le prix du kWh, période par période.

![Les quatre capteurs](https://raw.githubusercontent.com/Patafoin/ha-power-savings/main/docs/images/fr/sensors.png)

## Fonctionnalités

- **Deux montants**, dans la devise de Home Assistant, et les kWh correspondants.
- **Des tarifs dans le temps** : saisissez chaque changement de prix avec ses dates.
- **Tarif unique ou heures pleines / heures creuses**, au choix pour chaque tarif, avec jusqu'à trois plages creuses par jour.
- **La production passée compte** : elle est valorisée à partir des statistiques à long terme de Home Assistant, au prix de son époque, et non à partir du jour d'installation.
- Tout est local : ni compte, ni cloud, ni autre dépendance.
- Interface en français, anglais, allemand et espagnol.

## Capteurs

| Capteur | Ce que c'est |
|---|---|
| **Économies d'autoconsommation** | Ce qu'aurait coûté au réseau l'énergie solaire **consommée par la maison** |
| **Valeur de la production solaire** | Ce qu'aurait coûté au réseau **toute** l'énergie solaire, consommée ou injectée |
| **Énergie solaire autoconsommée** | Les kWh produits et consommés par la maison |
| **Énergie solaire produite** | Tous les kWh produits, consommés ou non |

Ce sont des cumuls depuis le début du premier tarif. Pour un jour, un mois ou une année, utilisez une carte *Statistique* ou une entrée *Compteur de services publics*.

L'attribut `unpriced_production_kwh` donne ce qui a été produit les jours sans tarif. Ces jours sont exclus des quatre capteurs, pour que kWh et montants se correspondent.

> N'ajoutez pas les capteurs d'énergie au tableau de bord Énergie : vos panneaux seraient comptés deux fois.

## Prérequis

- Home Assistant **2026.2 ou plus récent**.
- Une production solaire dans le tableau de bord Énergie (*Paramètres → Tableaux de bord → Énergie*), et un compteur de l'énergie renvoyée au réseau pour connaître la part consommée par la maison.

## Installation

[![HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Patafoin&repository=ha-power-savings&category=integration)

1. Paramètres → **Marketplace** → ajoutez le dépôt par son lien, `https://github.com/Patafoin/ha-power-savings`, puis installez **Power Savings**. Avant Home Assistant 2026.11, dans **HACS** : ⋮ → **Dépôts personnalisés** → la même URL, type **Intégration**.
2. Redémarrez Home Assistant s'il le demande.
3. **Paramètres → Appareils et services → Ajouter une intégration → Power Savings**.

[![Config flow](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=power_savings)

## Vos tarifs

![Les tarifs](https://raw.githubusercontent.com/Patafoin/ha-power-savings/main/docs/images/fr/tariffs.png)

Saisissez d'abord le **tarif le plus ancien**, pendant la configuration. Utilisez ensuite **Ajouter un tarif** sur la page de l'intégration pour chaque changement de prix. Un tarif comporte :

- une **date de début** et une **date de fin** facultative. Sans date de fin, il s'applique jusqu'au début du suivant ;
- un **prix unique**, ou bien un **prix en heures pleines, un prix en heures creuses et une à trois plages creuses**. Une plage peut passer minuit, par exemple de 22:30 à 06:30. Tout le reste est en heures pleines.

Indiquez le prix du kWh toutes taxes comprises, hors abonnement. Un tarif peut être modifié ou supprimé à tout moment : les totaux suivent.

## Bon à savoir

- **L'autoconsommation** est la production moins l'énergie renvoyée au réseau, heure par heure. Sans compteur de retour au réseau, toute la production est considérée comme autoconsommée.
- **Les prix s'appliquent à l'heure**, comme les statistiques. Quand une plage commence au milieu d'une heure, cette heure est valorisée au prorata.
- Les capteurs sont mis à jour **toutes les cinq minutes**.
- Le revenu de la **revente** n'est pas compté.
- Avec une **batterie**, l'énergie solaire compte au moment où elle est stockée, au prix de cette heure. L'énergie que la batterie renvoie au réseau est retirée de l'autoconsommation.
- **Modifier un tarif** change les totaux aussitôt : le graphique d'historique montre une marche ce jour-là.
- Si vous **remplacez le compteur solaire** dans le tableau Énergie, seuls les compteurs qui y figurent sont comptés.

## Comment ça marche

L'intégration lit la liste des compteurs solaires et de retour au réseau du tableau de bord Énergie, puis leurs statistiques horaires dans le recorder, et multiplie chaque heure par le prix en vigueur. Rien n'est accumulé ni écrit : les totaux sont recalculés depuis les statistiques.

## Aide

Signalez un problème ou proposez une idée dans les [tickets](https://github.com/Patafoin/ha-power-savings/issues).

## Licence

[MIT](https://github.com/Patafoin/ha-power-savings/blob/main/LICENSE)
