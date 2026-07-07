"""AI extraction pipeline with provider abstraction."""

import json
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict

from app.config import Settings, get_settings
from app.models.mto import (
    Component,
    ComponentCategory,
    LineItem,
    MTOReport,
    MTOSummary,
    ProjectInfo,
)
from app.prompts.extraction_prompt import EXTRACTION_SYSTEM_PROMPT, EXTRACTION_USER_PROMPT
from app.services.postprocess import postprocess_mto

logger = logging.getLogger(__name__)

SCHEMA_PATH = Path(__file__).parent.parent / "schemas" / "mto_schema.json"


class ExtractionProvider(ABC):
    @abstractmethod
    def extract_mto(self, image_bytes: bytes, mime_type: str) -> Dict[str, Any]:
        pass


class MockProvider(ExtractionProvider):
    """Returns realistic sample MTO when no API key is configured."""

    def extract_mto(self, image_bytes: bytes, mime_type: str) -> Dict[str, Any]:
        logger.info("Using mock provider for MTO extraction")
        return {
            "project_info": {
                "project_name": "Sample Refinery Expansion",
                "drawing_number": "ISO-P-101-A",
                "line_number": "P-101-A",
                "revision": "B",
                "material_spec": "ASTM A106 Gr.B",
                "design_pressure": "150 PSI",
                "design_temperature": "200°F",
            },
            "components": [
                {
                    "category": "pipe",
                    "type": "Pipe",
                    "size": '4"',
                    "rating": "SCH 40",
                    "material": "ASTM A106 Gr.B",
                    "quantity": 1,
                    "length_m": 12.5,
                    "confidence": 0.95,
                },
                {
                    "category": "pipe",
                    "type": "Pipe",
                    "size": '4"',
                    "rating": "SCH 40",
                    "material": "ASTM A106 Gr.B",
                    "quantity": 1,
                    "length_m": 8.2,
                    "confidence": 0.92,
                },
                {
                    "category": "fitting",
                    "type": "90° Elbow LR",
                    "size": '4"',
                    "rating": "150#",
                    "material": "ASTM A234 WPB",
                    "quantity": 2,
                    "confidence": 0.88,
                },
                {
                    "category": "fitting",
                    "type": "Tee Equal",
                    "size": '4"',
                    "rating": "150#",
                    "material": "ASTM A234 WPB",
                    "quantity": 1,
                    "confidence": 0.85,
                },
                {
                    "category": "valve",
                    "type": "Gate Valve",
                    "size": '4"',
                    "rating": "150#",
                    "material": "CS",
                    "quantity": 1,
                    "actuator_type": "Handwheel",
                    "confidence": 0.90,
                },
                {
                    "category": "flange",
                    "type": "Weld Neck Flange",
                    "size": '4"',
                    "rating": "150#",
                    "material": "ASTM A105",
                    "quantity": 4,
                    "confidence": 0.87,
                },
                {
                    "category": "support",
                    "type": "Pipe Shoe",
                    "size": '4"',
                    "quantity": 2,
                    "confidence": 0.75,
                },
            ],
            "line_items": [
                {
                    "item_number": 1,
                    "description": '4" SCH 40 Pipe ASTM A106 Gr.B',
                    "category": "pipe",
                    "size": '4"',
                    "rating": "SCH 40",
                    "material": "ASTM A106 Gr.B",
                    "quantity": 1,
                    "unit": "M",
                    "length_m": 12.5,
                },
                {
                    "item_number": 2,
                    "description": '4" SCH 40 Pipe ASTM A106 Gr.B',
                    "category": "pipe",
                    "size": '4"',
                    "rating": "SCH 40",
                    "material": "ASTM A106 Gr.B",
                    "quantity": 1,
                    "unit": "M",
                    "length_m": 8.2,
                },
                {
                    "item_number": 3,
                    "description": '4" 90° Elbow LR 150#',
                    "category": "fitting",
                    "size": '4"',
                    "rating": "150#",
                    "quantity": 2,
                    "unit": "EA",
                },
                {
                    "item_number": 4,
                    "description": '4" Tee Equal 150#',
                    "category": "fitting",
                    "size": '4"',
                    "rating": "150#",
                    "quantity": 1,
                    "unit": "EA",
                },
                {
                    "item_number": 5,
                    "description": '4" Gate Valve 150# Handwheel',
                    "category": "valve",
                    "size": '4"',
                    "rating": "150#",
                    "quantity": 1,
                    "unit": "EA",
                },
                {
                    "item_number": 6,
                    "description": '4" WN Flange 150# ASTM A105',
                    "category": "flange",
                    "size": '4"',
                    "rating": "150#",
                    "quantity": 4,
                    "unit": "EA",
                },
                {
                    "item_number": 7,
                    "description": '4" Pipe Shoe',
                    "category": "support",
                    "size": '4"',
                    "quantity": 2,
                    "unit": "EA",
                },
            ],
            "summary": {
                "total_items": 7,
                "total_pipe_length_m": 20.7,
                "fitting_count": 3,
                "valve_count": 1,
                "flange_count": 4,
                "support_count": 2,
                "categories": {},
            },
        }


class GeminiProvider(ExtractionProvider):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._model = None

    def _get_model(self):
        if self._model is None:
            import google.generativeai as genai

            genai.configure(api_key=self.settings.GEMINI_API_KEY)
            self._model = genai.GenerativeModel(
                model_name=self.settings.GEMINI_MODEL,
                system_instruction=EXTRACTION_SYSTEM_PROMPT,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    temperature=0.1,
                ),
            )
        return self._model

    def extract_mto(self, image_bytes: bytes, mime_type: str) -> Dict[str, Any]:
        model = self._get_model()
        schema_hint = SCHEMA_PATH.read_text()
        prompt = (
            f"{EXTRACTION_USER_PROMPT}\n\n"
            f"Return JSON matching this schema exactly:\n{schema_hint}"
        )
        image_part = {"mime_type": mime_type, "data": image_bytes}

        response = model.generate_content(
            [prompt, image_part],
            request_options={"timeout": self.settings.EXTRACTION_TIMEOUT},
        )

        text = response.text
        if not text:
            raise ValueError("Empty response from Gemini API")

        # Strip markdown code fences if present
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[-1]
            if cleaned.endswith("```"):
                cleaned = cleaned.rsplit("```", 1)[0]
            cleaned = cleaned.strip()

        return json.loads(cleaned)


def get_provider(settings: Settings | None = None) -> ExtractionProvider:
    settings = settings or get_settings()
    if settings.GEMINI_API_KEY:
        logger.info("Using Gemini provider for extraction")
        return GeminiProvider(settings)
    logger.warning("No API key configured, using mock provider")
    return MockProvider()


class ExtractionService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.provider = get_provider(self.settings)

    def extract(self, image_bytes: bytes, mime_type: str) -> MTOReport:
        raw = self.provider.extract_mto(image_bytes, mime_type)
        return postprocess_mto(raw)
