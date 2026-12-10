# MaData Platform — Execution Plan

This document is the single reference for the order in which to execute the GitHub backlog. Follow it from top to bottom. Do not choose tickets by their issue number: issue numbers are creation identifiers, not execution order.

- Repository: https://github.com/bidyhandrianarison/madata-platform
- Project board: https://github.com/users/bidyhandrianarison/projects/2
- Workload assumption: approximately 6–8 hours per week. The six sprints are roadmap phases; adjust calendar duration to actual availability.
- Python standard: **uv**. Use `pyproject.toml` and commit `uv.lock`; do not use `requirements.txt` as the primary dependency manifest.
- Dependency discipline: add packages only when a ticket requires them.

## How to use this plan

1. Start at the first unchecked item in the current sprint.
2. Open its linked GitHub issue and follow its scope and acceptance criteria.
3. Work on one ticket at a time, unless this plan explicitly says two tasks can be parallelized.
4. Do not start a ticket while one of its prerequisites is incomplete.
5. When the acceptance criteria are met, open a pull request, link it with `Closes #N`, and move to the next ticket only after review/validation.
6. If a ticket is blocked, stop and resolve the blocker rather than skipping ahead.

**Important status check:** GitHub currently reports issue #12 as closed. Before proceeding, verify that the project setup is genuinely complete (package structure, uv setup, `pyproject.toml`, `uv.lock`, tests/dev tools and ignore rules). If it was closed without the work being completed, reopen #12 and finish it. If it is complete, continue with #11.

## Execution order

### Sprint 1 — Foundations & World Bank ingestion

Goal: a reproducible Python project and a tested first extraction from the World Bank API.

| Order | Issue | Task | Prerequisite / exit condition |
|---:|---|---|---|
| 0 | [#12](https://github.com/bidyhandrianarison/madata-platform/issues/12) | Python project structure and environment with uv | First: verify completion because GitHub currently marks it closed. |
| 1 | [#11](https://github.com/bidyhandrianarison/madata-platform/issues/11) | Configuration, structured logging and error conventions | #12 complete. Establish shared configuration/logging patterns before ingestion code. |
| 2 | [#10](https://github.com/bidyhandrianarison/madata-platform/issues/10) | World Bank API contract and indicator metadata | #12 complete; document endpoints, pagination/response shape and selected indicators before implementing extraction. |
| 3 | [#13](https://github.com/bidyhandrianarison/madata-platform/issues/13) | Reusable World Bank indicator extraction | #10 and #11 complete. Implement the reusable API client/extractor. |
| 4 | [#17](https://github.com/bidyhandrianarison/madata-platform/issues/17) | Immutable raw JSON and ingestion manifests ([plan et guide en français](plan-guide-issue-17.md)) | #13 complete. Persist the API response and metadata reproducibly. |
| 5 | [#16](https://github.com/bidyhandrianarison/madata-platform/issues/16) | Ingestion tests, CLI and first live run | #13 and #17 complete. Validate the end-to-end first ingestion. |

**Sprint 1 exit gate:** a clean environment can be recreated with `uv sync`; tests pass; the World Bank extraction runs; raw JSON and an ingestion manifest are saved locally; documentation explains how to reproduce the run.

### Sprint 2 — Data Lake & storage

Goal: define storage conventions and persist normalized data in reusable formats.

| Order | Issue | Task | Prerequisite / exit condition |
|---:|---|---|---|
| 6 | [#15](https://github.com/bidyhandrianarison/madata-platform/issues/15) | Raw, cleaned and curated data lake conventions ([conventions](data-lake-conventions.md)) | Sprint 1 complete. Decide paths, naming, partitioning and zone responsibilities before implementing storage. |
| 7 | [#14](https://github.com/bidyhandrianarison/madata-platform/issues/14) | Storage adapter and standard ingestion manifest | #15 and Sprint 1 ingestion outputs complete. |
| 8 | [#21](https://github.com/bidyhandrianarison/madata-platform/issues/21) | Typed Parquet observations | Normalized observations and storage conventions available. |
| 9 | [#20](https://github.com/bidyhandrianarison/madata-platform/issues/20) | Load curated observations into PostgreSQL | Normalized data contract and storage conventions available. |

**Sprint 2 exit gate:** data is organized in documented zones, Parquet output is typed and readable, and curated observations can be queried in PostgreSQL.

### Sprint 3 — Transformations & dbt

Goal: build tested analytical models on top of the persisted data.

| Order | Issue | Task | Prerequisite / exit condition |
|---:|---|---|---|
| 10 | [#18](https://github.com/bidyhandrianarison/madata-platform/issues/18) | Initialize dbt project and warehouse connection | Sprint 2 PostgreSQL target and data contract available. |
| 11 | [#19](https://github.com/bidyhandrianarison/madata-platform/issues/19) | dbt staging models | #18 complete and source tables accessible. |
| 12 | [#25](https://github.com/bidyhandrianarison/madata-platform/issues/25) | Intermediate models and analytical marts | #19 complete. |
| 13 | [#22](https://github.com/bidyhandrianarison/madata-platform/issues/22) | dbt tests, documentation and build validation | #19 and #25 complete; validate the full model graph. |

**Sprint 3 exit gate:** `dbt build` succeeds, key models have tests and documentation, and analytical marts answer defined questions about Madagascar.

### Sprint 4 — Orchestration & quality

Goal: run the working pipeline in a repeatable local environment and detect failures.

| Order | Issue | Task | Prerequisite / exit condition |
|---:|---|---|---|
| 14 | [#24](https://github.com/bidyhandrianarison/madata-platform/issues/24) | Docker Compose for local services | Core ingestion, storage and dbt components are working; containerize the required local services. |
| 15 | [#23](https://github.com/bidyhandrianarison/madata-platform/issues/23) | Airflow and first DAG | Understandable, runnable pipeline steps and local service setup available. |
| 16 | [#27](https://github.com/bidyhandrianarison/madata-platform/issues/27) | Orchestrate ingestion, storage and dbt | #23 and #24 complete; orchestrate the real pipeline stages. |
| 17 | [#26](https://github.com/bidyhandrianarison/madata-platform/issues/26) | Observability and data quality gates | #27 complete; add checks and useful execution signals to the orchestrated flow. |

**Sprint 4 exit gate:** one orchestration run executes the pipeline end to end, failures are visible, and data-quality checks can prevent bad outputs from being promoted.

### Sprint 5 — Distributed processing & streaming (advanced extension)

Goal: demonstrate selected distributed and event-driven patterns after the core batch pipeline works.

| Order | Issue | Task | Prerequisite / exit condition |
|---:|---|---|---|
| 18 | [#29](https://github.com/bidyhandrianarison/madata-platform/issues/29) | PySpark batch transformation over Parquet | Sprint 2 Parquet data (#21) available. This is an extension, not a prerequisite for the core pipeline. |
| 19 | [#28](https://github.com/bidyhandrianarison/madata-platform/issues/28) | Kafka broker and event contract | Core pipeline stable; define the event schema before implementing producer/consumer. |
| 20 | [#32](https://github.com/bidyhandrianarison/madata-platform/issues/32) | Kafka producer, consumer and validation | #28 complete. |

**Sprint 5 exit gate:** PySpark processes the Parquet dataset and a small Kafka flow publishes, consumes and validates events. Keep this scope small; do not let it delay the core pipeline.

### Sprint 6 — Cloud & production readiness (optional deployment)

Goal: document a safe deployment target, automate checks and publish operational documentation.

| Order | Issue | Task | Prerequisite / exit condition |
|---:|---|---|---|
| 21 | [#31](https://github.com/bidyhandrianarison/madata-platform/issues/31) | GitHub Actions CI for linting and tests | Stable local commands and tests available. |
| 22 | [#30](https://github.com/bidyhandrianarison/madata-platform/issues/30) | AWS architecture and cost evaluation | Pipeline architecture understood; produce an architecture and cost estimate before any deployment. |
| 23 | [#33](https://github.com/bidyhandrianarison/madata-platform/issues/33) | Minimal cloud deployment or validated target | #30 reviewed and deployment approach approved. No paid resources without explicit budget approval; a documented, validated target is acceptable. |
| 24 | [#34](https://github.com/bidyhandrianarison/madata-platform/issues/34) | Architecture, runbook and final review | Core deliverables complete; publish setup, operations, limitations and lessons learned. |

**Sprint 6 exit gate:** CI checks run automatically, the deployment decision is documented and cost-aware, and the project has a reproducible runbook and architecture overview.

## Dependency map (high level)

```text
#12 → #11 ─┐
      #10 ─┴→ #13 → #17 → #16
                         ↓
#15 → #14 → #21 ─────────┐
             #20 ────────┴→ #18 → #19 → #25 → #22
                                      ↓
                         #24 → #23 → #27 → #26

#21 → #29                 (advanced batch extension)
core pipeline → #28 → #32 (advanced streaming extension)
core pipeline → #31 → #30 → #33 → #34
```

This is a practical execution order, not a claim that every ticket in one sprint depends on every other ticket. Dependencies are the explicit prerequisites in the tables. In particular, Sprint 5 is an advanced extension; it must not block completion of the core ingestion, storage, dbt and orchestration pipeline.

## What to do next

- First verify the completion of [#12](https://github.com/bidyhandrianarison/madata-platform/issues/12), because its current GitHub state is closed.
- If #12 is genuinely complete, the next ticket is [#11 — Configuration, structured logging and error conventions](https://github.com/bidyhandrianarison/madata-platform/issues/11).
- If #12 is not complete, reopen it and finish it before #11.

When in doubt, consult this file rather than choosing a ticket by its number or starting an arbitrary issue.
