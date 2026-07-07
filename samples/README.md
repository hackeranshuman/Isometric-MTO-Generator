# Sample Isometric Drawings

Place sample piping isometric drawings here for testing:

- `sample_iso.pdf` — CAD-generated isometric with BOM table
- `sample_iso.png` — Scanned isometric drawing

## Usage

Upload any sample file through the web UI at http://localhost:3000 or via the API:

```bash
curl -X POST http://localhost:8000/api/extract \
  -F "file=@samples/sample_iso.png"
```

Without a `GEMINI_API_KEY`, the API returns mock MTO data for development.
