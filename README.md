<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <img src="docs/assets/banner-light.svg" width="100%" alt="TechStock AI">
</picture>

[![CI](https://github.com/yousefsassy/TechAI/actions/workflows/ci.yml/badge.svg)](https://github.com/yousefsassy/TechAI/actions/workflows/ci.yml)

**[Agent workflow](#agent-workflow) · [Requirements](#requirements) · [Setup](#setup) · [Use](#use) · [Configuration](#configuration) · [Project structure](#project-structure)**

> **My role:** Team project. My contribution: the conversational shopping assistant enhancements.

An AI shopping assistant for technology products in Tunisia. Search retailer offers, compare specifications and prices in TND, and manage a personal cart through an English, French or Arabic interface.

**Stack:** React + Vite · FastAPI · LangChain · Ollama/Qwen2.5 · SQLite/SQLAlchemy · Scrapling.

The assistant checks saved offers first and can collect fresh listings from Spacenet and Scoop. Purchases are completed on retailer websites; adding an item to the cart does not place an order.

## Agent workflow

The diagram shows how retailer data reaches the product catalog and how user requests flow through the React interface, FastAPI, the planner and shopping tools.

[![TechAI agent workflow: retailer data collection, product catalog, request planning, shopping tools and cart responses](docs/images/techai-agent-workflow.png)](docs/images/techai-agent-workflow.png)

Click the diagram to view it at full size.

## Requirements

- Git and Python 3.11.
- Node.js 22.12+ or a newer supported LTS, with npm.
- [Ollama](https://ollama.com/download), installed and running.
- An authenticator app for account setup.

The default model is `qwen2.5:3b` (approximately 1.9 GB). No paid API key or Gmail account is needed.

## Setup

### Windows PowerShell

```powershell
git clone https://github.com/yousefsassy/TechAI.git
cd TechAI
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm --prefix frontend ci
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
ollama pull qwen2.5:3b
.\.venv\Scripts\python.exe scripts/run.py
```

### Linux / macOS

```sh
git clone https://github.com/yousefsassy/TechAI.git
cd TechAI
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm --prefix frontend ci
test -f .env || cp .env.example .env
ollama pull qwen2.5:3b
.venv/bin/python scripts/run.py
```

Start the Ollama application/service first. If it is not running, use `ollama serve` in another terminal. The launcher starts React, FastAPI and local email capture; **Ctrl+C** stops them together.

## Use

1. Open **http://127.0.0.1:5173**.
2. Select **Use an authenticator app instead**, then **Create an account**.
3. Use a password of at least 12 characters, add the displayed setup key to your authenticator, and enter its code. Save the recovery codes.
4. Try: **“Find Lenovo laptops under 3000 TND.”** Compare the results and add products to your cart.

A new installation starts with an empty catalog. Live searches may take longer while collecting offers, and retailer availability can limit results. Prices and stock are timestamped observations; verify them at the retailer.

API documentation: **http://127.0.0.1:8000/docs**.

## Configuration

`.env.example` defaults to local Ollama and sandbox email. For an existing `.env`, check:

```dotenv
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://127.0.0.1:11434/v1
OLLAMA_MODEL=qwen2.5:3b
SHOPPING_MODEL_TIMEOUT_SECONDS=60
EMAIL_MODE=sandbox
```

Restart after changing configuration. Email login codes require separately configured real SMTP; authenticator login works without it. Keep `.env`, databases and `data/*.auth.key` private, and preserve the key with any database backup.

## Project structure

- `frontend/` — React interface, translations and cart.
- `backend/` — FastAPI, accounts, shopping services and database.
- `scraping/` — retailer discovery and catalog updates.
- `agent/`, `mcp_server/` — retained LangGraph/MCP sandbox procurement workflow, separate from the React cart.
- `tests/`, `eval/` — automated tests and evaluation scenarios.

Run Python checks with your virtual environment's Python: `python -m pytest -q`. Frontend checks: `npm --prefix frontend test` and `npm --prefix frontend run build`.

## Documentation

[Threat model](docs/threat_model.md) · [Verification](docs/verification.md) · [Error analysis](docs/errors.md) · [Postmortem](docs/postmortem.md) · [Conversational comparison](docs/conversational-comparison.md) · [Report](docs/report.md)

## Limitations and next steps

- A new installation starts with an empty catalog; live search depends on retailer sites staying reachable and structurally unchanged.
- `backend/services/shopping.py` has grown large and is the first candidate for splitting.
