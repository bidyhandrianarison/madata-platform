# Plan et guide en français — Issue #17

Issue : [#17 — Persist immutable raw JSON and ingestion manifests](https://github.com/bidyhandrianarison/madata-platform/issues/17)
Prérequis dans le plan d’exécution : issue #13 terminée.
Objectif : conserver chaque réponse JSON de l’API World Bank et un manifeste pour chaque exécution, sans remplacer les snapshots précédents.

## Plan de réalisation

1. **Capturer les réponses de l’extracteur** : garder les observations consolidées pour les traitements existants et exposer en plus le corps JSON brut de chaque page, avec les paramètres de requête.
2. **Écrire un snapshot unique** sous `data/raw/worldbank/<pays>/<indicateur>/<run_id>/`, avec un fichier JSON par page et un `manifest.json`.
3. **Rendre la publication atomique** : écrire les fichiers dans un dossier temporaire, puis renommer ce dossier seulement quand les réponses et le manifeste sont prêts.
4. **Tester le système de fichiers** avec `tmp_path` : contenu des réponses et du manifeste, nouvelle exécution sans écrasement, préservation d’un succès quand une écriture échoue, et rejet des chemins invalides.
5. **Documenter et vérifier** le format dans `docs/world-bank-api.md`, puis exécuter les tests et Ruff avant la PR liée avec `Closes #17`.

## Format produit

```text
data/raw/worldbank/MDG/SP.POP.TOTL/<run_id>/
├── responses/
│   ├── page-001.json
│   └── page-002.json
└── manifest.json
```

Les fichiers `page-NNN.json` contiennent les corps de réponse JSON reçus pour les pages. Le manifeste enregistre la source, le pays, l’indicateur, les paramètres de chaque page, l’identifiant et l’heure UTC de l’exécution, son statut, le nombre d’observations et les chemins des réponses.

## Guide de reprise

À partir de la racine du dépôt, l’extraction et la sauvegarde suivent ce flux :

```python
extraction = fetch_indicator_with_raw_responses("MDG", "SP.POP.TOTL")
run_dir = save_snapshot(
    extraction.observations,
    raw_responses=extraction.raw_responses,
    request_parameters=extraction.request_parameters,
    data_dir=settings.data_dir,
    country_code="MDG",
    indicator_code="SP.POP.TOTL",
)
```

Chaque exécution écrit dans un nouveau dossier. Pour consulter une extraction, ouvrir le `manifest.json`, puis lire les fichiers listés dans `response_files`. Ne pas ajouter les données locales sous `data/` à Git.

Vérifications à lancer avant livraison :

```bash
uv run pytest
uv run ruff check .
```
