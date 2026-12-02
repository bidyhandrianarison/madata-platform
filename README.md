# MaData Platform — Madagascar Data Platform

A hands-on data engineering platform built around public datasets about Madagascar. The goal is to implement a complete, reproducible pipeline using professional engineering practices.

> This is an independent technical project. It is not paid client work or employment experience.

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
├── logs/                 # local only
├── src/
│   ├── ingestion/
│   └── utils/
├── tests/
├── .env.example
├── .gitignore
├── pyproject.toml        # project metadata and dependencies
├── uv.lock               # reproducible dependency lockfile
└── README.md
```

## Local development

Install uv using the [official installation instructions](https://docs.astral.sh/uv/getting-started/installation/), then from the repository root:

```bash
# Initialize the package project (once, if pyproject.toml does not exist)
uv init --package

# Add the runtime dependency needed for the World Bank API
uv add requests

# Add development tools
uv add --dev pytest ruff

# Create/synchronize the environment from the lockfile
uv sync

# Run tests in the managed environment
uv run pytest
```

Add dependencies only when a project ticket requires them. For example, data-processing or storage libraries will be introduced in the relevant sprint, not pre-installed in the initial environment.

Copy `.env.example` to `.env` when configuration is introduced. Never commit `.env`, credentials, logs, local datasets or the `.venv/` directory.

## Engineering workflow
- Work from a GitHub issue in a dedicated branch.
- Keep commits focused and use clear commit messages.
- Open a pull request and link the issue with `Closes #N`.
- Add tests and update documentation with each feature.
- Never commit credentials, `.env`, logs, or downloaded raw datasets.

## Project management
See the [GitHub Project Board](https://github.com/users/bidyhandrianarison/projects/2) for epics, sprint milestones and tickets.

## Status
Planning and repository setup. Implementation begins with Sprint 1: foundations and World Bank ingestion.

## License
To be selected once reuse and distribution requirements for the code and data are confirmed. Public datasets retain their own source licenses and terms.
