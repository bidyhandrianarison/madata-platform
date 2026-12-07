# Contrat de l’API World Bank

## Source et requêtes

L’API utilisée est la version 2 de l’API des indicateurs de la Banque mondiale.
Les exemples interrogent Madagascar (`MDG`) et les données de 2010 à 2024.

```bash
curl -fsS 'https://api.worldbank.org/v2/country/MDG/indicator/SP.POP.TOTL?format=json&per_page=100&date=2010:2024'
curl -fsS 'https://api.worldbank.org/v2/country/MDG/indicator/NY.GDP.MKTP.CD?format=json&per_page=100&date=2010:2024'
curl -fsS 'https://api.worldbank.org/v2/country/MDG/indicator/SL.UEM.TOTL.ZS?format=json&per_page=100&date=2010:2024'
```

`format=json` demande une réponse JSON. `date` délimite la période et `per_page`
fixe le nombre maximal d’observations par page. La réponse contient d’abord les
métadonnées de pagination (`page`, `pages`, `per_page`, `total`, `lastupdated`),
puis le tableau des observations. Si `pages` est supérieur à 1, il faut demander
les pages suivantes avec le paramètre `page`.

## Utilisation depuis Python

`fetch_indicator` renvoie les observations de toutes les pages sous forme de
liste de dictionnaires. La taille de page est fixée à 100; le délai d’attente
utilise `MADATA_HTTP_TIMEOUT` (30 secondes par défaut).

```python
from madata_platform.worldbank import fetch_indicator


observations = fetch_indicator("MDG", "SP.POP.TOTL")

for observation in observations:
    print(observation["date"], observation["value"])
```

La fonction lève `HttpError` en cas d’erreur réseau ou de statut HTTP, et
`ResponseParsingError` si la réponse est invalide. Les observations sont
renvoyées en mémoire; leur persistance est traitée séparément.

## Indicateurs

| Code | Libellé World Bank | Unité et interprétation |
|---|---|---|
| `SP.POP.TOTL` | Population, total | Nombre d’habitants; estimations de mi-année. |
| `NY.GDP.MKTP.CD` | GDP (current US$) | PIB en dollars US courants, sans ajustement de l’inflation. |
| `SL.UEM.TOTL.ZS` | Unemployment, total (% of total labor force) (modeled ILO estimate) | Part de la population active sans emploi, disponible et en recherche d’emploi; estimation modélisée de l’OIT. |

Le champ `unit` est vide dans les réponses observées. Pour connaître l’unité et
la définition, consulter les métadonnées de l’indicateur.

## Réponse et valeurs manquantes

Chaque observation contient notamment `indicator`, `country`, `countryiso3code`,
`date`, `value`, `unit`, `obs_status` et `decimal`. La période testée renvoie
15 observations par indicateur, de 2010 à 2024. Dans l’extrait testé, aucune
valeur n’est manquante.

Une valeur `null` représente une valeur manquante : elle ne doit pas être
remplacée par zéro. L’absence d’une observation dans la réponse signifie qu’aucun
enregistrement n’a été renvoyé pour cette période; elle ne doit pas non plus
être interprétée comme zéro.

## Attribution et références

Source : Banque mondiale, World Development Indicators (source ID `2`). Citer
la Banque mondiale, le jeu de données et, lorsque les métadonnées le précisent,
la source statistique sous-jacente. Les valeurs et dates de mise à jour peuvent
évoluer. Les conditions peuvent dépendre du jeu de données et de ses métadonnées;
consulter les conditions officielles avant toute redistribution.

- [Documentation des requêtes API v2](https://datahelpdesk.worldbank.org/knowledgebase/articles/898581-api-basic-call-structures)
- [Métadonnées population](https://api.worldbank.org/v2/indicator/SP.POP.TOTL?format=json)
- [Métadonnées PIB](https://api.worldbank.org/v2/indicator/NY.GDP.MKTP.CD?format=json)
- [Métadonnées chômage](https://api.worldbank.org/v2/indicator/SL.UEM.TOTL.ZS?format=json)
- [Conditions d’utilisation des jeux de données](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets)
- [Résumé des conditions de réutilisation des données](https://data.worldbank.org/summary-terms-of-use)
