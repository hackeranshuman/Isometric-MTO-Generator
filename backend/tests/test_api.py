"""Backend tests for MTO generator."""

import io
import json
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app
from app.models.mto import ComponentCategory
from app.services.postprocess import postprocess_mto
from app.services.preprocess import (
    PreprocessError,
    preprocess_file,
    resize_image,
    sanitize_filename,
    validate_file,
)
from app.config import Settings, get_settings


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def settings():
    return Settings(
        GEMINI_API_KEY="",
        MAX_FILE_SIZE=10_485_760,
        MAX_IMAGE_DIMENSION=4096,
    )


@pytest.fixture
def sample_png_bytes():
    img = Image.new("RGB", (800, 600), color=(255, 255, 255))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


class TestHealth:
    def test_health_endpoint(self, client):
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data


class TestPreprocess:
    def test_sanitize_filename(self):
        assert sanitize_filename("../../etc/passwd") == "passwd"
        assert sanitize_filename("drawing.pdf") == "drawing.pdf"

    def test_validate_file_type(self, settings):
        with pytest.raises(PreprocessError, match="Unsupported"):
            validate_file("test.txt", 100, settings)

    def test_validate_file_size(self, settings):
        with pytest.raises(PreprocessError, match="exceeds"):
            validate_file("test.png", settings.MAX_FILE_SIZE + 1, settings)

    def test_preprocess_png(self, settings, sample_png_bytes):
        result_bytes, mime = preprocess_file(sample_png_bytes, "test.png", settings)
        assert mime == "image/jpeg"
        assert len(result_bytes) > 0

    def test_resize_image(self):
        img = Image.new("RGB", (5000, 3000))
        resized = resize_image(img, 4096)
        assert max(resized.size) <= 4096


class TestPostprocess:
    def test_adds_computed_flange_items(self):
        raw = {
            "project_info": {},
            "components": [
                {
                    "category": "flange",
                    "type": "WN Flange",
                    "size": '4"',
                    "quantity": 2,
                }
            ],
            "line_items": [
                {
                    "item_number": 1,
                    "description": '4" WN Flange',
                    "category": "flange",
                    "quantity": 2,
                    "unit": "EA",
                }
            ],
            "summary": {},
        }
        result = postprocess_mto(raw)
        categories = [item.category for item in result.line_items]
        assert ComponentCategory.GASKET in categories
        assert ComponentCategory.BOLT_SET in categories

    def test_calculates_summary(self):
        raw = {
            "project_info": {"project_name": "Test"},
            "components": [],
            "line_items": [
                {
                    "item_number": 1,
                    "description": "Pipe",
                    "category": "pipe",
                    "quantity": 1,
                    "unit": "M",
                    "length_m": 10.0,
                },
                {
                    "item_number": 2,
                    "description": "Elbow",
                    "category": "fitting",
                    "quantity": 3,
                    "unit": "EA",
                },
            ],
            "summary": {},
        }
        result = postprocess_mto(raw)
        assert result.summary.total_items == 2
        assert result.summary.total_pipe_length_m == 10.0
        assert result.summary.fitting_count == 3


class TestExtractAPI:
    def test_extract_returns_mto(self, client, sample_png_bytes, monkeypatch):
        """Extract endpoint returns a complete MTO (uses mock when API key absent)."""
        monkeypatch.setenv("GEMINI_API_KEY", "")
        get_settings.cache_clear()

        response = client.post(
            "/api/extract",
            files={"file": ("isometric.png", sample_png_bytes, "image/png")},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "complete"
        assert "job_id" in data
        assert data["mto"]["project_info"]["project_name"] is not None
        assert len(data["mto"]["line_items"]) > 0

    def test_extract_invalid_file_type(self, client):
        response = client.post(
            "/api/extract",
            files={"file": ("test.txt", b"hello", "text/plain")},
        )
        assert response.status_code == 400

    def test_csv_download(self, client, sample_png_bytes, monkeypatch):
        monkeypatch.setenv("GEMINI_API_KEY", "")
        get_settings.cache_clear()

        extract_resp = client.post(
            "/api/extract",
            files={"file": ("isometric.png", sample_png_bytes, "image/png")},
        )
        job_id = extract_resp.json()["job_id"]

        csv_resp = client.get(f"/api/mto/{job_id}/csv")
        assert csv_resp.status_code == 200
        assert "text/csv" in csv_resp.headers["content-type"]
        assert "Item #" in csv_resp.text

    def test_csv_not_found(self, client):
        response = client.get("/api/mto/nonexistent-id/csv")
        assert response.status_code == 404
