# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

**Claude Code Ecosystem Hub** (package/repo name `claude-ecosystem-hub`, product name **AutoBoros.ai**) is a Python/FastAPI multi-agent AI business-orchestration platform. It centers on an async orchestrator that manages AI agents and workflows, a Redis-backed message bus for inter-agent communication, and two FastAPI web surfaces (a primary app and a "unified dashboard" meant to front several sibling systems). Business-logic automation (content campaigns, monetization) lives in `engines/`. There is no JS/TS build — this is a pure-Python backend plus a Chrome extension and static Jinja2 templates.

## Commands

There is no installed test suite in this repo (`Makefile`/CI reference a `tests/` directory that does not exist — treat `make test` / `make ci-test` as aspirational, not runnable as-is).

```bash
# Setup
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in real values — never commit .env

# Run the main web app + API (FastAPI, port 8000)
python run_autoboros.py                       # full launcher, creates logs/data dirs
python simple_test.py                         # same, but skips Redis-dependent setup
python -m uvicorn web.app:app --reload         # direct uvicorn invocation

# Run the unified dashboard (separate FastAPI app, port 8010 per docs)
cd unified-dashboard && python app.py

# System startup with health checks / quick start
python scripts/start_system.py
python scripts/quick_start.py

# Docker Compose stacks (full infra: Postgres, Redis, Nginx, Prometheus, Grafana, ELK)
make dev            # docker-compose.dev.yml, hot-reload + admin UIs
make prod           # docker-compose.yml, production stack
make build           # build main + worker images

# Kubernetes (manifests in k8s/)
make k8s-deploy

# Lint / format / security (tools are in requirements.txt but no config files are checked in)
make lint            # flake8 . / black --check . / mypy .
make format          # black . / isort .
make security         # bandit -r . / safety check
```

`Dockerfile.worker` runs `uvicorn core.worker:app`, but `core/worker.py` does not exist in this repo — the worker image is currently non-functional as configured.

## Architecture

### Entry points
- `run_autoboros.py` / `simple_test.py` — dev launchers that boot `web.app:app` via uvicorn on port 8000.
- `web/app.py` (~1400 lines) — the main FastAPI app. Wires together `core.orchestrator`, `core.message_bus`, `core.mcp_integration`, and the two `engines/` modules; exposes REST endpoints for agent registration, workflow execution, and campaign/monetization requests, plus WebSocket push for real-time updates.
- `unified-dashboard/app.py` — a **separate** FastAPI app (its own Jinja2 templates/static dir) intended as a central control surface that proxies to sibling systems over HTTP using the hardcoded `SYSTEM_ENDPOINTS` map (ports 8000–8006: autoboros-ai, aria-system, ouroboros-foundation, ai-film-studio, grant-engineering, creator-systems, ecosystem-orchestrator). Most of those sibling systems are **not** part of this repo — this app is a dashboard shell for an ecosystem described in `docs/SYSTEM_ARCHITECTURE.md`, only part of which is actually implemented here.
- `core/ecosystem_orchestrator.py` — a third, distinct FastAPI app for cross-system coordination (agent/system registries, revenue aggregation); overlaps conceptually with `core/orchestrator.py` but is a separate class hierarchy.

### `core/` — orchestration primitives
- `orchestrator.py` (`AutoBorosOrchestrator`) — the primary agent/workflow engine. Dataclass model: `AgentInstance` (with `AgentRole`: MAIN/SUBAGENT/ORCHESTRATOR/SUPERVISOR) → runs `Task`s (state machine via `TaskStatus`) grouped into `Workflow`s (`WorkflowStatus`). Supports dynamic subagent spawning and parallel/sequential task execution.
- `message_bus.py` (`AutoBorosMessageBus`) — Redis pub/sub-backed messaging with `MessageType`/`MessagePriority`, priority queues, circuit breakers, and agent-hierarchy-aware routing.
- `mcp_integration.py` (`MCPIntegration`) — manages Model Context Protocol servers by reading Claude Code's local `.claude/mcp.json` and `.claude/settings.local.json` (path is hardcoded to a Windows dev machine path by default — override `claude_code_path` before using outside that environment).
- `ecosystem_orchestrator.py` — higher-level system/agent registry (`SystemComponent`, `Agent` dataclasses) for coordinating the multi-system "ecosystem" described in the architecture doc; talks to sibling systems over `aiohttp`/`aioredis`.

### `engines/` — business automation, imported directly by `web/app.py`
- `engines/campaign/content_engine.py` — `CampaignContentEngine`; content generation across `Platform`s with `ContentType`/`ToneType` enums.
- `engines/monetization/revenue_engine.py` — `MonetizationEngine`; `RevenueStream`/`PricingStrategy` modeling.
(The README also describes `engines/business/` and `engines/compliance/` engines — these are not present in the current tree; only `campaign/` and `monetization/` exist.)

### Supporting/optional subsystems (mostly standalone, not wired into `web/app.py`)
- `frameworks/crewai_integration.py` — optional CrewAI-based agent collaboration layer (soft dependency; imports `crewai` in a try/except).
- `integrations/` — one-off integrations: `agentops_integration.py`, `enhanced_mcp_integration.py`, `github_tools_integration.py`, `telegram_voice.py`, `best_of_platforms_connector.py`.
- `llm_fallback/free_llm_system.py` — automatic fallback to free/local LLMs when Claude's usage limits are hit; persists usage/cost tracking to SQLite.
- `telegram_integration/` — standalone Telegram bot (`telegram_llm_bot.py`) that drives the `llm_fallback` system via `/chat`, `/quick`, `/deep`, `/status`, `/costs`, etc. Has its own `README.md`.
- `chrome-extension/` — Manifest V3 browser extension (`background.js`/`popup.*`) that talks to the unified dashboard on `localhost:8010` and to the OpenAI/Anthropic APIs directly.
- `strategic_analysis/swot_analysis.py` — generates timestamped SWOT JSON/Markdown reports (sample outputs already committed under `strategic_analysis/`).
- `audits/comprehensive_system_audit.py` — standalone security/performance/architecture audit script producing `AuditFinding` records.

### Deployment surface
- `Dockerfile` (main app, port 8000) and `Dockerfile.worker` (port 8001, worker — see caveat above), plus `.dev` variants for hot-reload.
- `docker-compose.yml` / `docker-compose.dev.yml` — full stack: API, worker, Postgres, Redis, Nginx, Prometheus, Grafana, ElasticSearch/Kibana.
- `k8s/` — namespace/configmap/secrets/deployment/services/ingress/hpa manifests, driven by `make k8s-*`.
- `deployment/` — supporting configs (`nginx.conf`, `prometheus.yml`, `redis.conf`, `init.sql`) used by the Docker/K8s deployments.
- `.github/workflows/ci-cd.yml` — Trivy + Bandit security scans, a Python 3.11/3.12 test+lint matrix (against the non-existent `tests/`), multi-arch Docker build/push to GHCR, and SSH-based staging/production deploy jobs gated on `develop`/`main` branches respectively.

## Key conventions from existing docs

- Config is entirely via environment variables — copy `.env.example` to `.env`; never commit `.env`. Keys span app secrets, Postgres/Redis connection info, `ANTHROPIC_API_KEY`/`OPENAI_API_KEY`/`STRIPE_*`/`TELEGRAM_BOT_TOKEN`, and monitoring/security settings (see `.env.example` for the full list).
- Business/legal context baked into config: `BUSINESS_ENTITY_TYPE`, `TAX_JURISDICTION=australia`, `R_AND_D_ENABLED` — this platform models an Australian business entity.
- `docs/SYSTEM_ARCHITECTURE.md` and `docs/ENTERPRISE_SCALING.md` describe the intended full multi-system ecosystem (AutoBoros.ai, ARIA, Ouroboros Foundation, AI Film Studio, Grant Engineering, Creator Systems on ports 8001–8006) — most of those systems live outside this repo; treat that document as an aspirational map, not a description of what's checked in here.
