# Backend

FastAPI service for the Isometric MTO Generator.

## Quick Start

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

## Documentation

- **Full setup guide:** [../SETUP.md](../SETUP.md)
- **Project overview:** [../README.md](../README.md)
- **API docs (when running):** http://localhost:8000/docs

## Tests

```bash
pytest -v
```

## Mock Mode

Without `GEMINI_API_KEY` in `.env`, the app returns realistic sample MTO data.
