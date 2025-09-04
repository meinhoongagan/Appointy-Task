# Appointy URL Shortener (Phase 1: Modular Monolith)

## Setup

1. Create venv and install deps:
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Run the app:
```bash
uvicorn app.main:app --reload
```

## Modules
- auth: registration, login, JWT
- link_manager: CRUD for links
- redirector: fast redirect + background analytics
- analytics: record clicks and expose metrics

Database: SQLite (local file `app.db`).
