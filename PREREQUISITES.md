# Prerequisites — Software to Use This Course

> Этот vault — Obsidian-курс с runnable sandbox-окружениями. Установи всё ниже до начала Phase 00.

## Tier 1 — Mandatory (нужно с Day 1)

### Obsidian (knowledge graph + Dataview)
- **Install:** https://obsidian.md (free for personal use, all platforms).
- **Configure:**
  1. Open vault → "Open folder as vault" → выбери `DE_Track_Obsidian/`.
  2. Settings → Community plugins → Turn on community plugins.
  3. Browse → install **Dataview** + **Excalidraw**.
  4. Enable both.
- **Why:** Lesson index uses Dataview queries; диаграммы в Excalidraw-формате.

### Git
- **macOS:** `brew install git` (Xcode CLI tools also work).
- **Linux:** `sudo apt install git` / `sudo dnf install git`.
- **Windows:** https://git-scm.com/download/win.
- **Verify:** `git --version` ≥ 2.30.

### Python 3.11+
- **macOS:** `brew install python@3.11` или `pyenv install 3.11.9`.
- **Linux:** `sudo apt install python3.11 python3.11-venv`.
- **Windows:** https://www.python.org/downloads/.
- **Verify:** `python3 --version` ≥ 3.11.
- **Why:** Validator + Anki builder + ingestion sandboxes.

### Docker Desktop
- **All platforms:** https://www.docker.com/products/docker-desktop/.
- **Verify:** `docker --version` ≥ 24, `docker compose version` ≥ v2.20.
- **Resource allocation:** allocate ≥ 8 GB RAM, ≥ 4 CPUs (Settings → Resources).
- **Why:** Phase 03+ sandboxes (Postgres / MinIO / Kafka / LocalStack / Airflow / Spark).

### A code editor
- Cursor / VS Code / Zed / JetBrains DataSpell / IntelliJ IDEA — любой.
- **VS Code recommended extensions:**
  - Python (Microsoft)
  - Docker (Microsoft)
  - SQLTools + SQLTools Postgres
  - dbt Power User (для Phase 05+)
  - HashiCorp Terraform (для Phase 09+)

### Make
- **macOS:** ships with Xcode CLT. `make --version`.
- **Linux:** `sudo apt install build-essential`.
- **Windows:** WSL2 рекомендуется; либо `choco install make`.
- **Why:** Каждый sandbox имеет `Makefile` с `up / seed / run / test / down / clean`.

## Tier 2 — Phase-specific (установишь когда дойдёшь)

| Tool | First needed | Install |
|---|---|---|
| **DuckDB CLI** | Phase 00 (L00-03) | `brew install duckdb` / https://duckdb.org/docs/installation/ |
| **PostgreSQL client (psql)** | Phase 00 | `brew install libpq` + symlink, или используй контейнер из compose |
| **dbt-core + dbt-postgres** | Phase 05 | `pip install dbt-core dbt-postgres dbt-duckdb` (в venv проекта) |
| **Astro CLI (Airflow)** | Phase 06 | `brew install astro` / https://www.astronomer.io/docs/astro/cli/install-cli |
| **Apache Spark** | Phase 07 | Через Docker compose (рекомендуется); local `brew install apache-spark` опционально |
| **AWS CLI v2** | Phase 09 | `brew install awscli` / https://aws.amazon.com/cli/ |
| **Terraform** | Phase 09 | `brew install hashicorp/tap/terraform` / https://developer.hashicorp.com/terraform/install |
| **LocalStack** | Phase 09 | `pip install localstack` или Docker image (compose-based) |
| **Anki Desktop** | как только начнёшь повторять карточки | https://apps.ankiweb.net/ |

## Tier 3 — Accounts (free)

| Service | Why | Sign up |
|---|---|---|
| **GitHub** | Hosting проектов, GitHub Actions CI | https://github.com |
| **AWS account** | Phase 09 — реальный cloud (LocalStack для большинства; реальный AWS только для 1-2 уроков) | https://aws.amazon.com/free |
| **Astronomer Cloud** | Phase 06 — managed Airflow free tier | https://www.astronomer.io |
| **Confluent Cloud** | Phase 08 — managed Kafka free tier (опционально, всё работает локально) | https://confluent.cloud |
| **dbt Cloud** | Phase 05 — free developer tier (опционально) | https://www.getdbt.com/signup |

## Tier 4 — Recommended (quality of life)

- **direnv** (`brew install direnv`) — auto-load `.envrc` per project.
- **jq** (`brew install jq`) — JSON pretty-print в shell.
- **htop / btop** — monitor Docker container resources.
- **gh CLI** (`brew install gh`) — GitHub from terminal.
- **pre-commit** (`pip install pre-commit`) — Phase 03+.

## System requirements

| Resource | Minimum | Recommended |
|---|---|---|
| RAM | 16 GB | 32 GB (Spark/Kafka phases) |
| Disk | 50 GB free | 100 GB (Iceberg/dbt artifacts grow) |
| CPU | 4 cores | 8 cores (Spark local mode) |
| Internet | broadband | broadband (для Free Tier AWS uploads) |
| OS | macOS 13+ / Linux / Windows 11 + WSL2 | macOS 14+ / Ubuntu 22.04+ |

## Verify your setup

После установки Tier 1 запусти:

```bash
git --version            # ≥ 2.30
python3 --version        # ≥ 3.11
docker --version         # ≥ 24
docker compose version   # ≥ v2.20
make --version           # any
```

Затем клонируй repo, открой vault в Obsidian, перейди в `lessons/00_LESSON_INDEX.md`. Если Dataview-таблицы рендерятся — ты готов к Phase 00.

## Troubleshooting

- **Docker не стартует на Mac M1/M2:** убедись что Docker Desktop ≥ 4.25 и enabled "Use Rosetta for x86/amd64 emulation".
- **Python venv не активируется в zsh:** `source .venv/bin/activate` (а не `activate.fish`).
- **Obsidian не видит Dataview queries:** Settings → Community plugins → Restricted mode OFF.
- **Make missing on Windows:** используй WSL2 + Ubuntu, не PowerShell.
