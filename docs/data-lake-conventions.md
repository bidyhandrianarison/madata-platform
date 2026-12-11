# Conventions du data lake

Ce document fixe les conventions locales de stockage pour les extractions
World Bank. Les fichiers de données sont des artefacts de travail : ils restent
dans `data/` et ne sont jamais versionnés dans Git.

## Zones et responsabilités

| Zone | Contenu | Règles |
|---|---|---|
| `raw/` | Réponses source reçues, avec manifeste d’ingestion | Append-only : une exécution crée un nouveau snapshot. Ne pas corriger ni remplacer les réponses. |
| `cleaned/` | Observations validées et normalisées depuis `raw/` | Données typées avec schéma stable. Toute sortie peut être reconstruite depuis raw. |
| `curated/` | Jeux de données prêts pour les usages analytiques ou le chargement en base | Contrats orientés usage, avec transformations explicites et traçables vers cleaned. |

Une transformation ne modifie jamais une zone amont. En particulier, raw est la
référence de reprise si une étape de nettoyage ou de modélisation change.

## Chemins et noms

Les chemins suivent le modèle suivant :

```text
data/<zone>/<source>/<pays>/<jeu-de-donnees>/<run_id>/
```

Pour la source World Bank, le jeu de données est le code indicateur. Le chemin
raw déjà produit par le code reste donc :

```text
data/raw/worldbank/MDG/SP.POP.TOTL/<run_id>/
```

Les sorties cleaned et curated reprennent le même identifiant de source, pays et
indicateur :

```text
data/cleaned/worldbank/MDG/SP.POP.TOTL/<run_id>/
data/curated/worldbank/MDG/SP.POP.TOTL/<run_id>/
```

`run_id` identifie une exécution et ne doit pas être réutilisé. Les noms de
fichiers sont minuscules, descriptifs, et utilisent des tirets. Les valeurs
utilisées dans les chemins doivent être validées avant écriture. Chaque sortie
dérivée devra inclure un manifeste donnant son schéma/version, la source raw,
les paramètres de transformation, l’heure UTC et le nombre de lignes.

## Manifeste d’ingestion raw

Chaque snapshot raw inclut un `manifest.json` avec les champs communs suivants :
`source`, `run_id`, `ingested_at` (heure UTC), `status`, `row_count`,
`parameters` (paramètres des requêtes) et `response_files` (chemins relatifs au
snapshot). Les champs propres à la source complètent ces métadonnées : pour
World Bank, `country` et `indicator` identifient le jeu de données. Les sorties
`cleaned` et `curated` suivent le manifeste décrit dans la section précédente,
avec les informations de schéma et de transformation.

## Formats

- **Raw** conserve les corps JSON reçus sans ré-encodage, ainsi que le
  `manifest.json` d’ingestion. C’est le format source et d’audit.
- **Cleaned** utilise Parquet avec types explicites pour les observations
  normalisées. Le JSON brut ne sert pas de format d’échange entre étapes
  analytiques.
- **Curated** utilise Parquet pour les jeux de fichiers analytiques. Un chargement
  en PostgreSQL pourra appliquer le même contrat de données, sans faire de la
  base l’unique copie reproductible.

Les conversions vers Parquet doivent préserver les champs de provenance
nécessaires pour remonter à la source (au minimum source, pays, indicateur et
période observée).

## Partitionnement

Les premières extractions World Bank sont petites : ne pas partitionner les
fichiers par pays ou indicateur au-delà de la structure de répertoires, et ne
pas créer une partition par exécution ou par ligne. Cela évite de multiplier
les petits fichiers.

À l’intérieur d’un jeu de données plus volumineux, utiliser une partition
`year=<année>` dérivée de la période observée, uniquement si le volume rend le
filtrage temporel utile. Garder la même stratégie entre cleaned et curated pour
un même contrat. Une partition ne doit jamais être basée sur l’heure
d’ingestion : les données historiques seraient alors difficiles à interroger
par période métier.

## Immutabilité et rétention

Chaque exécution écrit dans un nouveau répertoire temporaire puis publie un
nouveau snapshot complet. Les sorties existantes ne sont pas écrasées. Les
manifeste(s) doivent permettre d’identifier les entrées et transformations qui
ont produit une sortie, afin de la reconstruire.

En développement local, aucune suppression automatique n’est configurée : raw
est conservé pour permettre les reprises, et les couches dérivées sont
reproductibles mais gardées jusqu’à suppression manuelle. Une politique de
rétention datée sera décidée quand le stockage de production et ses contraintes
de coût seront choisis. Ne supprimer un snapshot raw que si une autre copie
source fiable existe et que les sorties dépendantes sont comprises.

## Justification et évolution

Ces choix privilégient la simplicité et la reproductibilité pour un petit
pipeline local : JSON garde la réponse source intacte, Parquet fournit un format
typé pour les traitements, et l’absence de partitionnement initial évite les
petits fichiers. Le partitionnement temporel est une évolution guidée par le
volume réel. Les conventions pourront être révisées avec un changement de
version de schéma documenté, sans réécrire les snapshots raw.
