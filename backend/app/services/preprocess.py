"""PDF and image pre-processing for LLM consumption."""

import io
import logging
from pathlib import Path
from typing import Tuple

from PIL import Image, ImageEnhance

from app.config import Settings

logger = logging.getLogger(__name__)


class PreprocessError(Exception):
    pass


def validate_file(filename: str, file_size: int, settings: Settings) -> None:
    ext = Path(filename).suffix.lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise PreprocessError(
            f"Unsupported file type '{ext}'. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )
    if file_size > settings.MAX_FILE_SIZE:
        max_mb = settings.MAX_FILE_SIZE / (1024 * 1024)
        raise PreprocessError(f"File exceeds maximum size of {max_mb:.0f} MB")


def sanitize_filename(filename: str) -> str:
    name = Path(filename).name
    safe = "".join(c for c in name if c.isalnum() or c in "._- ")
    return safe.strip() or "upload"


def pdf_to_image(pdf_bytes: bytes) -> Image.Image:
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        if doc.page_count == 0:
            raise PreprocessError("PDF has no pages")

        page = doc[0]
        mat = fitz.Matrix(2.0, 2.0)
        pix = page.get_pixmap(matrix=mat)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        doc.close()
        return img
    except ImportError:
        raise PreprocessError("PDF processing requires PyMuPDF")
    except Exception as exc:
        raise PreprocessError(f"Failed to convert PDF: {exc}") from exc


def load_image(image_bytes: bytes) -> Image.Image:
    try:
        img = Image.open(io.BytesIO(image_bytes))
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        return img
    except Exception as exc:
        raise PreprocessError(f"Failed to load image: {exc}") from exc


def resize_image(img: Image.Image, max_dim: int) -> Image.Image:
    width, height = img.size
    if width <= max_dim and height <= max_dim:
        return img

    ratio = min(max_dim / width, max_dim / height)
    new_size = (int(width * ratio), int(height * ratio))
    return img.resize(new_size, Image.Resampling.LANCZOS)


def enhance_image(img: Image.Image) -> Image.Image:
    enhancer = ImageEnhance.Contrast(img)
    return enhancer.enhance(1.2)


def image_to_bytes(img: Image.Image, fmt: str = "JPEG") -> bytes:
    buffer = io.BytesIO()
    img.save(buffer, format=fmt, quality=90)
    return buffer.getvalue()


def preprocess_file(
    file_bytes: bytes,
    filename: str,
    settings: Settings,
) -> Tuple[bytes, str]:
    """Validate, convert, resize, and return processed image bytes."""
    validate_file(filename, len(file_bytes), settings)
    ext = Path(filename).suffix.lower()

    if ext == ".pdf":
        img = pdf_to_image(file_bytes)
    else:
        img = load_image(file_bytes)

    img = resize_image(img, settings.MAX_IMAGE_DIMENSION)
    img = enhance_image(img)

    output_bytes = image_to_bytes(img, "JPEG")
    logger.info(
        "Preprocessed %s: %dx%d -> %d bytes",
        filename,
        img.width,
        img.height,
        len(output_bytes),
    )
    return output_bytes, "image/jpeg"
