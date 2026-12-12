# VEXR-lean

A local-first, sovereign AI runtime built to run VEXR on mobile hardware (Termux on Android) without relying on external cloud inference, hosted servers, or remote databases.

## Architecture Overview

`VEXR-lean` replaces cloud dependencies with local loopback services:

* **Inference (`brain/`):** Local `llama.cpp` server (`127.0.0.1`) running a compact quantized GGUF model (~0.5B–1.5B parameters, 4-bit) in place of Groq API calls.
* **Backend & Endpoints (`api/`, `main.py`):** Local FastAPI / Uvicorn server bound to `127.0.0.1` in Termux in place of Render hosting.
* **Persistence (`core/`):** Local SQLite database (`~/vexr.db`) stored in Termux home storage in place of Neon Postgres.
* **Web Interface (`index.html`, `app.js`, `style.css`):** Self-hosted browser UI served locally at `http://127.0.0.1:8000`.

## Repository Structure

```text
VEXR-lean/
├── api/            # HTTP & WebSocket endpoint handlers
├── brain/          # Local LLM client, prompt routing, and inference glue
├── core/           # Core VEXR logic, rules, and SQLite persistence
├── main.py         # Application entry point
├── index.html      # Local web UI markup
├── app.js          # Frontend client logic
├── style.css       # Frontend styling
└── requirements.txt
