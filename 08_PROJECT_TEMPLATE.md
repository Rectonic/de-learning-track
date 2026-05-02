# Retail 360 Project Template

Это шаблон проекта, в который должны складываться результаты уроков. Его можно использовать как структуру GitHub repo.

## Repository tree

```text
retail-360-data-platform/
  README.md
  CHANGELOG.md
  Makefile
  pyproject.toml
  .gitignore
  .dockerignore
  Dockerfile
  compose.yml
  .github/
    workflows/
      ci.yml
  data/
    raw/
      api/
      files/
    bronze/
    silver/
    gold/
    quarantine/
  dbt/
    dbt_project.yml
    models/
      sources.yml
      staging/
      intermediate/
      marts/
    snapshots/
    tests/
    macros/
  dags/
    retail360_daily.py
  infra/
    terraform/
      main.tf
      variables.tf
      outputs.tf
      providers.tf
  spark/
    jobs/
    tests/
  streaming/
    producer.py
    consumer.py
    schemas/
  src/
    retail360/
      ingestion/
      quality/
      transforms/
      utils/
  tests/
    unit/
    integration/
    fixtures/
  docs/
    adr/
    capstone/
    forms/
    postmortems/
    performance/
    reviews/
    runbooks/
```

## README skeleton

```markdown
# Retail 360 Data Platform

## Business problem

<What decisions does this platform support?>

## Architecture

<Diagram or short description>

## Data sources

| Source | Type | Frequency | Owner | Quality risks |
|---|---|---:|---|---|
| orders | OLTP/API/file | daily | learning project | duplicates, late updates |

## Quickstart

```bash
make setup
make test
make run
```

## Pipelines

- Batch ingestion:
- dbt transformations:
- Orchestration:
- Streaming:
- Quality:

## Data quality

<Checks, severity, where reports live>

## Backfill and recovery

<How to rerun safely>

## Cost and security

<Cloud/IAM/cost notes>

## Portfolio evidence

- Tests:
- CI:
- dbt docs:
- Airflow/Dagster screenshot:
- Data quality report:
- Incident postmortem:
```

## Issue template: lesson

```markdown
## Lesson

Module:
Lesson:

## Resource

Primary:
Official reference:

## Learning target

By the end I can:

-

## Tasks

- [ ] Read/watch resource section
- [ ] Reproduce minimal example
- [ ] Apply to Retail 360
- [ ] Add failure case
- [ ] Add tests/checks
- [ ] Update docs
- [ ] Create retrieval cards
- [ ] Run review

## Evidence

Commands run:
Outputs:
Screenshots/logs:

## Review

Findings:
Fixes:
Open gaps:
```

## Issue template: bug or incident

```markdown
## Symptom

## Impact

Data affected:
Consumers affected:
Severity:

## Timeline

Detected:
Started:
Resolved:

## Root cause

## Fix

## Prevention

Tests added:
Checks added:
Runbook updated:
```

## ADR template for project decisions

```markdown
# ADR-XXXX: <decision>

## Context

## Decision

## Alternatives

1.
2.
3.

## Consequences

Good:
Bad:
Unknown:

## Operational story

Backfill:
Replay:
Monitoring:
Cost:
Security:
Failure modes:
```

## Lesson artifact checklist

Every lesson must leave at least one artifact:

| Lesson type | Artifact |
|---|---|
| SQL | SQL file + query result evidence + test/check |
| Python | Python module + pytest |
| Docker/CI | config file + passing command/CI run |
| dbt | model/test/docs + `dbt build` evidence |
| Airflow/Dagster | DAG/asset + runbook + failed-run scenario |
| Spark | job + explain/performance note |
| Kafka | producer/consumer + replay/duplicate case |
| Cloud/IaC | Terraform code + plan evidence + cleanup note |
| Quality | checks + failing example + severity decision |
| Capstone | architecture + demo + review notes |

## Makefile target shape

```makefile
setup:
	python -m pip install -e ".[dev]"

test:
	pytest

lint:
	ruff check src tests

run-ingest:
	python -m retail360.ingestion.run

dbt-build:
	cd dbt && dbt build

compose-up:
	docker compose up -d

compose-down:
	docker compose down
```

Use this as a target structure, not as guaranteed final code. Add targets only when the underlying tool exists.

