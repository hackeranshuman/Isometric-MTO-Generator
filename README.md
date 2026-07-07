# Isometric Drawing → Material Take-Off (MTO) Generator

A full-stack AI application that converts piping isometric drawings (PDF or image) into structured Material Take-Off reports. Upload a drawing and the system extracts pipe runs, fittings, valves, flanges, supports, and more — then outputs a structured MTO report with JSON response and downloadable CSV.

---


### Backend (FastAPI)

| Component | File(s) | Purpose |
|-----------|---------|---------|
| App entry point | `backend/app/main.py` | FastAPI app, CORS middleware, router registration |
| Configuration | `backend/app/config.py` | Pydantic settings from environment variables |
| API routes | `backend/app/api/routes.py` | `POST /api/extract`, `GET /api/health`, `GET /api/mto/{job_id}/csv` |
| Dependencies | `backend/app/api/dependencies.py` | FastAPI DI providers for settings, storage, extraction service |
| MTO models | `backend/app/models/mto.py` | `MTOReport`, `LineItem`, `Component`, `MTOSummary`, `ProjectInfo`, `ComponentCategory` |
| Job models | `backend/app/models/job.py` | `Job`, `JobStatus`, `ExtractResponse` |
| Pre-processing | `backend/app/services/preprocess.py` | File validation, PDF→image conversion (PyMuPDF), resize, contrast enhancement |
| AI extraction | `backend/app/services/extraction.py` | `ExtractionService` with `GeminiProvider` and `MockProvider` |
| Post-processing | `backend/app/services/postprocess.py` | Unit normalization, mm→inch size conversion, computed gaskets/bolt sets, summary calculation |
| Job storage | `backend/app/services/storage.py` | In-memory `JobStorage` with save/get/delete/list |
| LLM prompts | `backend/app/prompts/extraction_prompt.py` | System and user prompts for Gemini vision extraction |
| JSON schema | `backend/app/schemas/mto_schema.json` | JSON Schema (draft-07) for structured Gemini output |
| Tests | `backend/tests/test_api.py` | 12 unit/integration tests (all passing) |

### Frontend (Next.js)

| Component | File(s) | Purpose |
|-----------|---------|---------|
| App layout | `frontend/app/layout.tsx` | Root layout, metadata, Google Fonts (Inter + JetBrains Mono) |
| Main page | `frontend/app/page.tsx` | Upload flow, processing state, results view with backend health check |
| File upload | `frontend/components/FileUpload.tsx` | Drag-and-drop with client-side validation (10 MB, PDF/PNG/JPG) |
| Results table | `frontend/components/ResultsTable.tsx` | Sortable, filterable, searchable line items table with category badges |
| Summary cards | `frontend/components/SummaryCards.tsx` | Totals for pipe length, fittings, valves, flanges, supports |
| Project info | `frontend/components/ProjectInfo.tsx` | Title block metadata display (renders only non-null fields) |
| API client | `frontend/lib/api.ts` | Typed fetch wrapper with 65 s timeout and `NEXT_PUBLIC_API_URL` config |
| Global styles | `frontend/styles/globals.css` | Dark-themed design system with CSS variables, badge colours, spinner |

### Key Features

- **Synchronous extraction** — upload a file and receive the full MTO in one response
- **Mock mode** — works without a Gemini API key, returns realistic engineering sample data
- **PDF support** — converts the first PDF page to a JPEG image via PyMuPDF at 2× scale
- **Image pre-processing** — resize to max 4096 px, 1.2× contrast enhancement before LLM submission
- **Computed items** — automatically adds gasket and bolt set for each flange found
- **Unit normalisation** — converts `mm` sizes to NPS inches, feet lengths to metres
- **CSV export** — download MTO as a spreadsheet with 11 columns
- **Backend health indicator** — live API Online / Offline dot in the frontend header
- **CORS** — configurable origins list for cross-origin requests
- **File validation** — server-side type check and size limit, client-side pre-validation
- **Filename sanitisation** — path traversal prevention on uploaded filenames
- **Docker support** — backend `Dockerfile` included (Python 3.11-slim)

---

## Technology Stack

### Backend

| Technology | Version | Purpose |
|------------|---------|---------|
| **Python** | 3.10+ | Runtime (tested on 3.11 / 3.13) |
| **FastAPI** | ≥0.109 | REST API framework |
| **Uvicorn** | ≥0.27 | ASGI server (with `standard` extras) |
| **Pydantic** | ≥2.5 | Data models and validation |
| **pydantic-settings** | ≥2.1 | Environment-based configuration |
| **Pillow** | ≥10.2 | Image resize, format conversion, contrast enhancement |
| **PyMuPDF** | ≥1.23 | PDF to image conversion (`fitz`) |
| **google-generativeai** | ≥0.8 | Gemini 2.5 Flash vision LLM integration |
| **python-multipart** | ≥0.0.6 | Multipart file upload support for FastAPI |
| **python-dotenv** | ≥1.0 | `.env` file loading |
| **httpx** | ≥0.26 | HTTP client (async-capable, used by test client) |
| **pytest** | ≥7.4 | Test runner |
| **pytest-asyncio** | ≥0.23 | Async test support |

### Frontend

| Technology | Version | Purpose |
|------------|---------|---------|
| **Next.js** | ^14.2 | React framework (App Router) |
| **React** | ^18.3 | UI components |
| **React DOM** | ^18.3 | DOM rendering |
| **TypeScript** | ^5.3 | Type-safe frontend code |
| **styled-jsx** | (bundled) | Scoped component CSS |
| **Inter** | Google Fonts | UI typeface |
| **JetBrains Mono** | Google Fonts | Monospace values (quantities, lengths) |

### AI / External Services

| Service | Model | Purpose |
|---------|-------|---------|
| **Google Gemini** | `gemini-2.5-flash` | Vision LLM for drawing analysis and structured JSON extraction |
| **Mock Provider** | — | Local fallback — returns realistic sample MTO when no API key is set |

### Architecture

### High-Level Design

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (Next.js)                    │
│  Upload UI → Processing Status → MTO Results → CSV Export   │
└───────────────────────────┬─────────────────────────────────┘
                            │ HTTP/CORS
┌───────────────────────────▼─────────────────────────────────┐
│                      Backend (FastAPI)                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │   API    │→ │ Pre-     │→ │ Extract  │→ │ Post-    │    │
│  │ Routes   │  │ Process  │  │ (LLM)    │  │ Process  │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
│        │                                        │            │
│        └────────────┬───────────────────────────┘            │
│                     ▼                                        │
│              ┌─────────────┐                                 │
│              │   Storage   │                                 │
│              │ (In-Memory) │                                 │
│              └─────────────┘                                 │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
                  ┌──────────────────┐
                  │  Gemini API      │
                  │  (Vision LLM)    │
                  └──────────────────┘
```

```
Frontend (Next.js :3000)
    │
    │  HTTP / CORS
    ▼
Backend (FastAPI :8000)
    │
    ├── Pre-Process  →  validate → PDF/image → resize (4096 px max) → enhance
    ├── Extract      →  GeminiProvider (real) or MockProvider (no key)
    ├── Post-Process →  normalise units, computed items, summary calculation
    └── Storage      →  In-memory JobStorage (keyed by UUID job_id)
```

---

## Quick Start

> For the full step-by-step guide with troubleshooting, see **[SETUP.md](./SETUP.md)**.

### One-Command Start

```bash
./start.sh
```

This script creates the Python venv (if needed), installs dependencies, copies `.env.example` to `.env`, and starts both servers.

### Prerequisites

- Python 3.10+
- Node.js 18+
- (Optional) Google AI Studio API key for real extraction

### 1. Start the Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # Optional: add GEMINI_API_KEY
uvicorn app.main:app --reload --port 8000
```

Backend: **http://localhost:8000**  
API docs (Swagger UI): **http://localhost:8000/docs**

### 2. Start the Frontend

Open a **second terminal**:

```bash
cd frontend
npm install
npm run dev
```

Frontend: **http://localhost:3000**

The frontend connects to `http://localhost:8000` by default. Override via `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3. Use the App

1. Open http://localhost:3000
2. Drag and drop a piping isometric (PDF, PNG, or JPG), or click **Browse Files**
3. Wait for extraction (up to ~60 seconds with Gemini; near-instant in mock mode)
4. Review the MTO report — project info, summary cards, line items table
5. Click **Download CSV** to export
6. Click **New Upload** to process another drawing

### 4. Run Tests

```bash
cd backend
source venv/bin/activate
pytest -v
```

Expected output: **12 passed**

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check — returns `{"status":"healthy","timestamp":"..."}` |
| `POST` | `/api/extract` | Upload drawing, receive MTO. Multipart form field: `file` |
| `GET` | `/api/mto/{job_id}/csv` | Download MTO as CSV for a completed job |

### Example: Extract via curl

```bash
curl -X POST http://localhost:8000/api/extract \
  -F "file=@samples/your_drawing.png"
```

### Example: Health check

```bash
curl http://localhost:8000/api/health
```

### Example: Download CSV

```bash
# Use the job_id from the /api/extract response
curl -O -J http://localhost:8000/api/mto/<job_id>/csv
```

### Response shape (`POST /api/extract`)

```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "complete",
  "mto": {
    "project_info": { "project_name": "...", "drawing_number": "...", ... },
    "line_items": [
      {
        "item_number": 1,
        "description": "4\" SCH 40 Pipe ASTM A106 Gr.B",
        "category": "pipe",
        "size": "4\"",
        "rating": "SCH 40",
        "material": "ASTM A106 Gr.B",
        "quantity": 1,
        "unit": "M",
        "length_m": 12.5,
        "confidence": 0.95
      }
    ],
    "components": [ ... ],
    "summary": {
      "total_items": 9,
      "total_pipe_length_m": 20.7,
      "fitting_count": 3,
      "valve_count": 1,
      "flange_count": 4,
      "support_count": 2,
      "categories": { "pipe": 2, "fitting": 3, ... }
    }
  }
}
```

---

## Environment Variables

### Backend (`backend/.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | *(empty)* | Google AI Studio API key. Leave empty for mock mode. |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model name |
| `MAX_FILE_SIZE` | `10485760` | Max upload size in bytes (10 MB) |
| `ALLOWED_ORIGINS` | `http://localhost:3000` | CORS allowed origins (comma-separated) |
| `LOG_LEVEL` | `INFO` | Python logging level |
| `ALLOWED_EXTENSIONS` | `[".pdf",".png",".jpg",".jpeg"]` | Accepted file extensions |
| `MAX_IMAGE_DIMENSION` | `4096` | Max image dimension (px) before resizing |
| `EXTRACTION_TIMEOUT` | `60` | Gemini API request timeout in seconds |

### Frontend (`frontend/.env.local`)

| Variable | Default | Description |
|----------|---------|-------------|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Backend API base URL |

Get a free Gemini API key at: https://aistudio.google.com/apikey

---

## Data Models

### `ComponentCategory` (enum)

`pipe` · `fitting` · `valve` · `flange` · `gasket` · `bolt_set` · `support` · `instrument` · `other`

### `LineItem`

| Field | Type | Notes |
|-------|------|-------|
| `item_number` | `int` | Sequential bill-of-materials index |
| `description` | `str` | Human-readable description |
| `category` | `ComponentCategory` | One of the enum values above |
| `size` | `str?` | NPS in inches, e.g. `4"` |
| `rating` | `str?` | Pressure class or schedule, e.g. `150#`, `SCH 40` |
| `material` | `str?` | Material spec, e.g. `ASTM A106 Gr.B` |
| `quantity` | `float` | Default `1.0` |
| `unit` | `str` | `EA` (each) or `M` (metres) |
| `length_m` | `float?` | Pipe length in metres |
| `notes` | `str?` | Additional notes or auto-generation label |
| `confidence` | `float?` | LLM confidence score `0.0–1.0` |

### `ProjectInfo`

`project_name` · `drawing_number` · `line_number` · `revision` · `material_spec` · `design_pressure` · `design_temperature`

---

## Post-Processing Pipeline

After LLM extraction the raw JSON passes through `postprocess_mto()`:

1. **Unit normalisation** — converts `mm` sizes to NPS inches (`100mm` → `3.94"`), feet lengths to metres
2. **Line item generation** — if the LLM returns only `components` (no `line_items`), line items are synthesised from the component list
3. **Computed items** — for every flange found, one **Gasket** and one **Bolt Set** line item are appended (skipped if already present)
4. **Summary calculation** — counts by category, total pipe length, fitting/valve/flange/support totals

---

## Project Structure

```
isometric-mto-generator/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI app entry point, CORS setup
│   │   ├── config.py                  # Pydantic settings (env-based)
│   │   ├── api/
│   │   │   ├── routes.py              # /api/health, /api/extract, /api/mto/{id}/csv
│   │   │   └── dependencies.py        # FastAPI DI: settings, storage, extraction service
│   │   ├── models/
│   │   │   ├── mto.py                 # MTOReport, LineItem, Component, MTOSummary, ProjectInfo
│   │   │   └── job.py                 # Job, JobStatus, ExtractResponse
│   │   ├── services/
│   │   │   ├── preprocess.py          # validate, sanitise, PDF→image, resize, enhance
│   │   │   ├── extraction.py          # ExtractionService, GeminiProvider, MockProvider
│   │   │   ├── postprocess.py         # normalise, computed items, summary
│   │   │   └── storage.py             # In-memory JobStorage
│   │   ├── prompts/
│   │   │   └── extraction_prompt.py   # EXTRACTION_SYSTEM_PROMPT, EXTRACTION_USER_PROMPT
│   │   └── schemas/
│   │       └── mto_schema.json        # JSON Schema (draft-07) sent to Gemini
│   ├── tests/
│   │   └── test_api.py                # 12 tests: health, preprocess, postprocess, API, CSV
│   ├── requirements.txt
│   ├── .env.example
│   ├── pytest.ini
│   └── Dockerfile
├── frontend/
│   ├── app/
│   │   ├── layout.tsx                 # Root layout, metadata, Google Fonts
│   │   └── page.tsx                   # Main page: upload → processing → results
│   ├── components/
│   │   ├── FileUpload.tsx             # Drag-and-drop upload zone
│   │   ├── ResultsTable.tsx           # Sortable/filterable line items table
│   │   ├── SummaryCards.tsx           # 6 summary metric cards
│   │   └── ProjectInfo.tsx            # Title block metadata grid
│   ├── lib/
│   │   └── api.ts                     # TypeScript API client (extractMTO, checkHealth, getCsvDownloadUrl)
│   ├── styles/
│   │   └── globals.css                # CSS variables, dark theme, badges, spinner, animations
│   ├── next.config.js
│   ├── tsconfig.json
│   └── package.json
├── samples/
│   └── README.md                      # Instructions for placing sample drawings
├── start.sh                           # One-command start (backend + frontend)
├── SETUP.md                           # Full setup guide with troubleshooting
└── README.md                          # This file
```

---

## Mock Mode vs Real Extraction

| Mode | When | Behaviour |
|------|------|-----------|
| **Mock** | `GEMINI_API_KEY` is empty or not set | Returns a fixed realistic MTO sample (4" piping with flanges, elbows, tee, gate valve, supports). Good for UI development and demos. |
| **Real** | `GEMINI_API_KEY` is set | Sends the pre-processed image to Gemini 2.5 Flash with a structured JSON schema and engineering system prompt. |

The backend logs which provider is active on startup:
- `INFO: Using Gemini provider for extraction`
- `WARNING: No API key configured, using mock provider`

---

## Docker (Backend Only)

```bash
cd backend
docker build -t mto-backend .
docker run -p 8000:8000 \
  -e GEMINI_API_KEY=your_key_here \
  -e ALLOWED_ORIGINS=http://localhost:3000 \
  mto-backend
```

The Dockerfile uses `python:3.11-slim` and installs `libmupdf-dev` for PyMuPDF. The frontend is not containerised and runs separately with `npm run dev`.

---

## Tests

12 tests in `backend/tests/test_api.py` covering:

| Class | Tests |
|-------|-------|
| `TestHealth` | Health endpoint returns `{"status":"healthy"}` with timestamp |
| `TestPreprocess` | Filename sanitisation, file type validation, file size validation, PNG pre-processing, image resize |
| `TestPostprocess` | Computed gasket/bolt set items for flanges, summary calculation (pipe length, fitting count) |
| `TestExtractAPI` | Full extract flow (mock provider), invalid file type rejection, CSV download, CSV 404 for missing job |

---

## Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| API style | Synchronous (single request/response) | Simpler UX — no polling needed for MVP |
| AI provider | Gemini 2.5 Flash | Free tier, strong vision capability, native JSON schema output |
| LLM output | `response_mime_type="application/json"` + JSON Schema hint | Reduces hallucination, gives structured output without manual parsing |
| LLM temperature | `0.1` | Near-deterministic extraction; engineering data should not be creative |
| Storage | In-memory dict | Zero setup, sufficient for assessment scope; swap for Redis/DB in production |
| Extraction stages | Single-stage LLM call | Fewer failure points, flexible to drawing variations |
| Fallback | Mock provider | App runs end-to-end without external dependencies |
| Image format | Always convert to JPEG before LLM submission | Consistent format, smaller payload than PNG for photos/scans |
| Computed items | Post-processing, not LLM | More reliable than asking the model to infer gasket counts |

---



---

*Built BY ANSHUMAN SINGH ON July 2026 FOR ASSESSMENT*
