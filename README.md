# MaData Platform — Madagascar Data Platform

A hands-on data engineering platform built around public datasets about Madagascar. The goal is to implement a complete, reproducible pipeline using professional engineering practices.

> This is an independent technical project. It is not paid client work or employment experience.

## Start here — execution plan

**Follow the ticket order in the [Execution Plan](docs/EXECUTION_PLAN.md).** It lists the exact issue sequence, prerequisites, sprint goals and exit criteria. Do not choose tickets by issue number.

- [Execution Plan — ticket order and dependencies](docs/EXECUTION_PLAN.md)
- [Data lake conventions — zones, formats and retention](docs/data-lake-conventions.md)
- [GitHub Project Board](https://github.com/users/bidyhandrianarison/projects/2)
- [Sprint 1 — first ticket: verify #12](https://github.com/bidyhandrianarison/madata-platform/issues/12)

## Objectives
- Ingest public data from reliable APIs.
- Preserve immutable raw data with ingestion metadata.
- Build clean, tested analytical models.
- Orchestrate pipelines and monitor their execution.
- Explore batch processing, streaming and cloud deployment.

## Initial data sources
World Bank API — country `MDG`:
- Population: `SP.POP.TOTL`
- GDP, current US$: `NY.GDP.MKTP.CD`
- Unemployment (% of labor force): `SL.UEM.TOTL.ZS`

See the [World Bank API contract](docs/world-bank-api.md) for reproducible
requests, response fields, indicator metadata, pagination and attribution.

## Planned stack
Python, uv, SQL, PostgreSQL, Parquet, dbt, Airflow, Docker, PySpark, Kafka and AWS (cloud choices to be validated during implementation).

**Python environment and dependency management:** [uv](https://docs.astral.sh/uv/) is the project standard. Dependencies are declared in `pyproject.toml` and exact resolved versions are tracked in `uv.lock`. We do not use `requirements.txt` as the primary dependency manifest.

## Architecture roadmap
`Sources → Ingestion → Raw zone → Cleaned zone → dbt marts → Orchestration / Quality → Analytics`

Streaming and cloud deployment are later-stage extensions, not prerequisites for the first working pipeline.

## Repository layout (evolving)
```text
madata-platform/
├── config/
├── data/                 # local only; never commit datasets/secrets
├── docs/
│   └── EXECUTION_PLAN.md # ticket order, prerequisites and sprint exit gates
├── logs/                 # local only
├── scripts/              # vérifications manuelles ponctuelles
├── src/
│   └── madata_platform/
├── tests/
├── .env.example
├── .gitignore
├── pyproject.toml        # project metadata and dependencies
├── uv.lock               # reproducible dependency lockfile
└── README.md
```

## Local development
Install [uv](https://docs.astral.sh/uv/getting-started/installation/) if it is not already available, then from the repository root synchronize the project environment:

```bash
uv sync
```

Run the test suite and Ruff checks with:

```bash
uv run pytest
uv run ruff check .
```

### Configuration et logs

La configuration runtime est chargée par `madata_platform.config` depuis les
variables d’environnement `MADATA_*`. En développement, copiez le modèle puis
modifiez uniquement les valeurs locales nécessaires :

```bash
cp .env.example .env
```

Le logging est configuré explicitement par le code de démarrage :

```python
import logging

from madata_platform.config import load_settings
from madata_platform.logging_config import configure_logging


settings = load_settings()
configure_logging(settings)

logger = logging.getLogger("madata_platform")
logger.info("Application démarrée", extra={"event": "application_started"})
```

Pour effectuer une vérification manuelle du logging structuré, exécutez :

```bash
uv run python scripts/check_loggin.py
```

Ce script est une démonstration ponctuelle. Les vérifications automatisées
doivent être placées dans `tests/` et exécutées avec `uv run pytest`.

### Première ingestion World Bank

Après avoir synchronisé l’environnement, lancez les trois indicateurs de
Madagascar (`MDG`) avec :

```bash
uv run madata-platform
```

La commande interroge l’API World Bank et écrit un snapshot distinct avec les
réponses JSON brutes et `manifest.json` sous
`$MADATA_DATA_DIR/raw/worldbank/MDG/<indicateur>/<run_id>/`. Par défaut,
`MADATA_DATA_DIR` vaut `data/`. Les fichiers de données restent locaux et ne
doivent pas être commités. La commande affiche le chemin de chaque snapshot;
elle termine avec un code non nul si au moins un indicateur échoue.

Pour configurer le répertoire de données, le délai HTTP ou l’URL de l’API,
définissez `MADATA_DATA_DIR`, `MADATA_HTTP_TIMEOUT` ou
`MADATA_WORLDBANK_BASE_URL` (voir `.env.example`). Les tests automatisés
simulent les appels réseau et ne contactent pas l’API.

Add dependencies only when a project ticket requires them. Copy `.env.example` to `.env` when configuration is introduced. Never commit `.env`, credentials, downloaded datasets, local data, logs, or the `.venv/` directory.

## Engineering workflow
- Work from a GitHub issue in a dedicated branch.
- Keep commits focused and use clear commit messages.
- Open a pull request and link the issue with `Closes #N`.
- Add tests and update documentation with each feature.
- Never commit credentials, `.env`, logs, or downloaded raw datasets.

## Status
Planning and repository setup. Implementation begins with Sprint 1: foundations and World Bank ingestion.

## License
To be selected once reuse and distribution requirements for the code and data are confirmed. Public datasets retain their own source licenses and terms.
