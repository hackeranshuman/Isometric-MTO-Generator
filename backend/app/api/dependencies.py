"""Shared API dependencies."""

from app.config import Settings, get_settings
from app.services.extraction import ExtractionService
from app.services.storage import JobStorage, storage


def get_job_storage() -> JobStorage:
    return storage


def get_extraction_service() -> ExtractionService:
    return ExtractionService(get_settings())


def get_app_settings() -> Settings:
    return get_settings()
