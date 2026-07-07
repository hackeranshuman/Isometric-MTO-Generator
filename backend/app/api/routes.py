"""API route handlers."""

import csv
import io
import logging
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from app.api.dependencies import (
    get_app_settings,
    get_extraction_service,
    get_job_storage,
)
from app.config import Settings
from app.models.job import ExtractResponse, Job, JobStatus
from app.services.extraction import ExtractionService
from app.services.preprocess import PreprocessError, preprocess_file, sanitize_filename
from app.services.storage import JobStorage

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api")


@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }


@router.post("/extract", response_model=ExtractResponse)
async def extract_mto(
    file: UploadFile = File(...),
    settings: Settings = Depends(get_app_settings),
    extraction_service: ExtractionService = Depends(get_extraction_service),
    job_storage: JobStorage = Depends(get_job_storage),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    filename = sanitize_filename(file.filename)
    file_bytes = await file.read()

    job_id = str(uuid.uuid4())
    job = Job(job_id=job_id, status=JobStatus.PROCESSING, filename=filename)
    job_storage.save(job)

    try:
        image_bytes, mime_type = preprocess_file(file_bytes, filename, settings)
        mto = extraction_service.extract(image_bytes, mime_type)

        job.status = JobStatus.COMPLETE
        job.mto = mto
        job.completed_at = datetime.now(timezone.utc)
        job_storage.save(job)

        return ExtractResponse(job_id=job_id, status=JobStatus.COMPLETE, mto=mto)

    except PreprocessError as exc:
        logger.warning("Preprocess error for job %s: %s", job_id, exc)
        job.status = JobStatus.FAILED
        job.error = str(exc)
        job_storage.save(job)
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        logger.exception("Extraction failed for job %s", job_id)
        job.status = JobStatus.FAILED
        job.error = str(exc)
        job_storage.save(job)
        raise HTTPException(status_code=500, detail=f"Extraction failed: {exc}") from exc


@router.get("/mto/{job_id}/csv")
async def download_mto_csv(
    job_id: str,
    job_storage: JobStorage = Depends(get_job_storage),
):
    job = job_storage.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != JobStatus.COMPLETE or not job.mto:
        raise HTTPException(status_code=400, detail="MTO not available for this job")

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Item #",
        "Description",
        "Category",
        "Size",
        "Rating",
        "Material",
        "Quantity",
        "Unit",
        "Length (m)",
        "Notes",
        "Confidence",
    ])

    for item in job.mto.line_items:
        writer.writerow([
            item.item_number,
            item.description,
            item.category.value,
            item.size or "",
            item.rating or "",
            item.material or "",
            item.quantity,
            item.unit,
            item.length_m or "",
            item.notes or "",
            item.confidence or "",
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="mto_{job_id}.csv"',
        },
    )
