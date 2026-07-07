# Full Setup Guide

Complete step-by-step instructions to install, configure, and run the Isometric MTO Generator on your machine.

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Clone / Open the Project](#2-clone--open-the-project)
3. [Backend Setup](#3-backend-setup)
4. [Frontend Setup](#4-frontend-setup)
5. [Configure Environment (Optional)](#5-configure-environment-optional)
6. [Start the Application](#6-start-the-application)
7. [Verify Everything Works](#7-verify-everything-works)
8. [Run Tests](#8-run-tests)
9. [Using the Application](#9-using-the-application)
10. [API Usage (Without Frontend)](#10-api-usage-without-frontend)
11. [Docker (Backend Only)](#11-docker-backend-only)
12. [Troubleshooting](#12-troubleshooting)

---
## Quick Reference — All Commands

```bash
# ── Backend ──────────────────────────────────────────
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000

# ── Frontend (separate terminal) ─────────────────────
cd frontend
npm install
npm run dev

# ── Tests ────────────────────────────────────────────
cd backend && source venv/bin/activate && pytest -v

# ── Health check ─────────────────────────────────────
curl http://localhost:8000/api/health
```

---

## Stopping the Application

- Press `Ctrl + C` in each terminal (backend and frontend)
- Deactivate the Python venv: `deactivate`

---

## 1. Prerequisites

Install the following before starting:

### Required

| Tool | Minimum Version | Check Command | Install |
|------|-----------------|---------------|---------|
| **Python** | 3.10 | `python3 --version` | [python.org](https://www.python.org/downloads/) |
| **pip** | latest | `pip --version` | Bundled with Python |
| **Node.js** | 18 | `node --version` | [nodejs.org](https://nodejs.org/) |
| **npm** | 9+ | `npm --version` | Bundled with Node.js |

### Optional

| Tool | Purpose |
|------|---------|
| **Google AI Studio API key** | Real AI extraction (without it, mock data is used) |
| **Docker** | Run backend in a container |
| **Git** | Version control |

### Get a Gemini API Key (Optional)

1. Go to https://aistudio.google.com/apikey
2. Sign in with a Google account
3. Click **Create API key**
4. Copy the key — you will add it to `backend/.env` later

> The free tier does not require a credit card. Rate limits: ~15 requests/minute.

---

## 2. Clone / Open the Project

If you received this as a folder, navigate to it:

```bash
cd /path/to/isometric-mto-generator
```

If using Git:

```bash
git clone <repository-url>
cd isometric-mto-generator
```

You should see this structure:

```
isometric-mto-generator/
├── backend/
├── frontend/
├── samples/
├── README.md
└── SETUP.md
```

---

## 3. Backend Setup

All backend commands run from the `backend/` directory.

### Step 3.1 — Create a Python Virtual Environment

```bash
cd backend
python3 -m venv venv
```

This creates an isolated Python environment in `backend/venv/`.

### Step 3.2 — Activate the Virtual Environment

**Linux / macOS:**

```bash
source venv/bin/activate
```

**Windows (Command Prompt):**

```cmd
venv\Scripts\activate.bat
```

**Windows (PowerShell):**

```powershell
venv\Scripts\Activate.ps1
```

Your terminal prompt should now show `(venv)`.

### Step 3.3 — Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:

- FastAPI, Uvicorn (API server)
- Pydantic (data validation)
- Pillow, PyMuPDF (image/PDF processing)
- google-generativeai (Gemini integration)
- pytest (testing)

Expected install time: 30–60 seconds depending on your connection.

### Step 3.4 — Create Environment File

```bash
cp .env.example .env
```

The default `.env` works out of the box in **mock mode** (no API key needed).

To enable real AI extraction, edit `.env` and set:

```bash
GEMINI_API_KEY=your_api_key_here
```

---

## 4. Frontend Setup

Open a terminal (you can keep the backend venv active or use a fresh terminal).

### Step 4.1 — Install Node Dependencies

```bash
cd frontend
npm install
```

This installs Next.js, React, and TypeScript.

Expected install time: 30–90 seconds.

### Step 4.2 — (Optional) Configure API URL

By default, the frontend connects to `http://localhost:8000`.

To change this, create `frontend/.env.local`:

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Only change this if your backend runs on a different host or port.

---

## 5. Configure Environment (Optional)

### Backend — `backend/.env`

| Variable | Default | What to Set |
|----------|---------|-------------|
| `GEMINI_API_KEY` | *(empty)* | Your Google AI Studio key, or leave empty for mock mode |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Usually leave as-is |
| `MAX_FILE_SIZE` | `10485760` | Max upload size (10 MB). Increase if needed. |
| `ALLOWED_ORIGINS` | `http://localhost:3000` | Add your frontend URL if different |
| `LOG_LEVEL` | `INFO` | Set to `DEBUG` for verbose logs |

**Example `.env` for development with real extraction:**

```env
GEMINI_API_KEY=AIzaSy...your_key_here
GEMINI_MODEL=gemini-2.5-flash
MAX_FILE_SIZE=10485760
ALLOWED_ORIGINS=http://localhost:3000
LOG_LEVEL=INFO
```

**Example `.env` for mock mode (no API key):**

```env
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash
MAX_FILE_SIZE=10485760
ALLOWED_ORIGINS=http://localhost:3000
LOG_LEVEL=INFO
```

---

## 6. Start the Application

You need **two terminals** — one for backend, one for frontend.

### Terminal 1 — Backend

```bash
cd backend
source venv/bin/activate          # Skip if already active
uvicorn app.main:app --reload --port 8000
```

You should see:

```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

If no API key is set, you will also see:

```
WARNING: No API key configured, using mock provider
```

**Keep this terminal running.**

### Terminal 2 — Frontend

```bash
cd frontend
npm run dev
```

You should see:

```
▲ Next.js 14.x.x
- Local: http://localhost:3000
```

**Keep this terminal running.**

### Access URLs

| Service | URL |
|---------|-----|
| **Web App** | http://localhost:3000 |
| **Backend API** | http://localhost:8000 |
| **Interactive API Docs** | http://localhost:8000/docs |
| **Health Check** | http://localhost:8000/api/health |

---

## 7. Verify Everything Works

### Check Backend Health

```bash
curl http://localhost:8000/api/health
```

Expected response:

```json
{
  "status": "healthy",
  "timestamp": "2026-07-07T09:35:00Z"
}
```

### Check Frontend

1. Open http://localhost:3000 in your browser
2. The header should show **API Online** (green dot)
3. You should see the upload zone

### Test Extraction (curl)

Create a small test image or use any PNG/JPG:

```bash
curl -X POST http://localhost:8000/api/extract \
  -F "file=@/path/to/your/image.png" \
  | python3 -m json.tool
```

Expected: JSON response with `"status": "complete"` and an `"mto"` object containing line items.

---

## 8. Run Tests

From the `backend/` directory with the virtual environment active:

```bash
cd backend
source venv/bin/activate
pytest -v
```

Expected output:

```
12 passed
```

Tests cover:

- Health endpoint
- File validation and pre-processing
- Post-processing (computed flange items, summary)
- Full extract API flow (mock provider)
- CSV download
- Error handling (invalid file type, missing job)

---

## 9. Using the Application

### Web UI Workflow

1. **Open** http://localhost:3000
2. **Upload** a piping isometric drawing:
   - Supported formats: PDF, PNG, JPG, JPEG
   - Maximum size: 10 MB
   - Drag-and-drop or click **Browse Files**
3. **Wait** for processing (typically 5–30 seconds in mock mode; up to 60 seconds with Gemini)
4. **Review** the MTO report:
   - Project information from the title block
   - Summary cards (pipe length, fitting/valve/flange counts)
   - Sortable, filterable line items table
5. **Export** by clicking **Download CSV**
6. **Upload another** drawing with **New Upload**

### What Gets Extracted

| Category | Examples |
|----------|----------|
| Pipe runs | Diameter (NPS), length (meters), material grade |
| Fittings | Elbows, tees, reducers, caps |
| Valves | Gate, ball, check — with size, rating, actuator |
| Flanges | Weld neck, slip-on — plus auto-generated gaskets and bolt sets |
| Supports | Hangers, guides, anchors, pipe shoes |

---

## 10. API Usage (Without Frontend)

### Extract MTO from a Drawing

```bash
curl -X POST http://localhost:8000/api/extract \
  -F "file=@drawing.pdf" \
  -o response.json
```

### Download CSV

Use the `job_id` from the extract response:

```bash
curl -O -J http://localhost:8000/api/mto/<job_id>/csv
```

### Interactive Docs

Open http://localhost:8000/docs to try all endpoints in the browser with Swagger UI.

---

## 11. Docker (Backend Only)

To run the backend in Docker:

```bash
cd backend
docker build -t mto-backend .
docker run -p 8000:8000 \
  -e GEMINI_API_KEY=your_key_here \
  -e ALLOWED_ORIGINS=http://localhost:3000 \
  mto-backend
```

Then start the frontend separately with `npm run dev` pointing to `http://localhost:8000`.

---

## 12. Troubleshooting

### Backend won't start

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: No module named 'app'` | Run uvicorn from the `backend/` directory, not the project root |
| `Address already in use` | Another process is on port 8000. Kill it: `lsof -i :8000` then `kill <PID>`, or use `--port 8001` |
| `pip install` fails | Ensure Python 3.10+ is active: `python3 --version` |
| PyMuPDF install error | On Linux: `sudo apt install libmupdf-dev` then retry `pip install` |

### Frontend won't start

| Problem | Solution |
|---------|----------|
| `npm: command not found` | Install Node.js 18+ from https://nodejs.org/ |
| `npm install` fails | Delete `node_modules/` and `package-lock.json`, then run `npm install` again |
| Port 3000 in use | Run `npm run dev -- -p 3001` and update `ALLOWED_ORIGINS` in backend `.env` |

### Frontend shows "API Offline"

| Problem | Solution |
|---------|----------|
| Red status dot | Backend is not running. Start it with `uvicorn app.main:app --reload --port 8000` |
| CORS error in browser console | Check `ALLOWED_ORIGINS` in `backend/.env` matches your frontend URL |
| Wrong API URL | Set `NEXT_PUBLIC_API_URL` in `frontend/.env.local` |

### Extraction fails

| Problem | Solution |
|---------|----------|
| `Unsupported file type` | Only PDF, PNG, JPG, JPEG are accepted |
| `File exceeds maximum size` | Reduce file below 10 MB or increase `MAX_FILE_SIZE` in `.env` |
| `Extraction failed` with API key | Verify key at https://aistudio.google.com/apikey; check rate limits |
| Request times out | Large/complex drawings may exceed 60s. Try a smaller or clearer image |
| Empty or wrong results | Hand-drawn or low-quality scans are harder for the LLM. Use CAD-generated drawings for best results |

### Tests fail

| Problem | Solution |
|---------|----------|
| `No module named 'app'` | Run pytest from `backend/` with venv active. `pytest.ini` sets `pythonpath = .` |
| Import errors | Reinstall deps: `pip install -r requirements.txt` |

### Mock mode when you expected real extraction

- Confirm `GEMINI_API_KEY` is set in `backend/.env` (not `.env.example`)
- Restart the backend after changing `.env` (uvicorn `--reload` should pick it up)
- Check logs for: `Using Gemini provider for extraction`

---

For project overview, architecture, and technology details, see **[README.md](./README.md)**.
