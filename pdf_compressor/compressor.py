"""Core compression logic."""

import io
import os
from typing import Optional, Tuple

import fitz  # pymupdf
from PIL import Image


# Quality presets: (scale, quality, subsampling)
PRESETS = {
    "high": (1.5, 90, 0),
    "medium": (1.25, 82, 0),
    "low": (1.0, 70, 2),
}

# Candidates for binary search: ordered from best to worst visual quality
SEARCH_CANDIDATES = [
    (1.5, 92), (1.5, 88), (1.5, 85), (1.5, 82),
    (1.4, 88), (1.4, 85), (1.4, 82),
    (1.35, 86), (1.35, 83),
    (1.3, 88), (1.3, 85), (1.3, 82),
    (1.3, 78), (1.25, 85), (1.25, 82), (1.25, 80),
    (1.2, 85), (1.2, 82), (1.2, 80),
    (1.15, 85), (1.15, 82), (1.15, 78),
    (1.0, 85), (1.0, 80), (1.0, 75), (1.0, 70),
    (0.9, 70), (0.8, 65), (0.75, 60),
]


def compress_pdf(
    input_path: str,
    output_path: str,
    scale: float = 1.0,
    quality: int = 85,
    subsampling: int = 0,
) -> int:
    """
    Compress a PDF by rasterizing pages to JPEG and rebuilding.

    Args:
        input_path: Path to source PDF file.
        output_path: Path for compressed output PDF.
        scale: Resolution multiplier (1.0 = native resolution).
        quality: JPEG quality 1-95 (higher = better quality, larger file).
        subsampling: JPEG chroma subsampling.
            0 = 4:4:4 (no subsampling, best for graphics/text)
            2 = 4:2:0 (smaller file, acceptable for photos)

    Returns:
        Output file size in bytes.
    """
    doc = fitz.open(input_path)
    new_doc = fitz.open()

    for page in doc:
        mat = fitz.Matrix(scale, scale)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)

        buf = io.BytesIO()
        img.save(
            buf,
            format="JPEG",
            quality=quality,
            optimize=True,
            progressive=True,
            subsampling=subsampling,
        )

        rect = page.rect
        new_page = new_doc.new_page(width=rect.width, height=rect.height)
        new_page.insert_image(rect, stream=buf.getvalue())

    new_doc.save(output_path, deflate=True, garbage=4, clean=True)
    new_doc.close()
    doc.close()

    return os.path.getsize(output_path)


def compress_to_target(
    input_path: str,
    output_path: str,
    target_mb: float = 10.0,
    verbose: bool = False,
) -> Tuple[float, int, float]:
    """
    Compress PDF to fit under a target file size.

    Uses decimal MB (1 MB = 1,000,000 bytes) for target calculation,
    which matches most platform upload limits.

    Args:
        input_path: Path to source PDF.
        output_path: Path for compressed output.
        target_mb: Maximum output size in decimal MB.
        verbose: Print progress during search.

    Returns:
        Tuple of (scale, quality, output_size_bytes).
    """
    target_bytes = int(target_mb * 1_000_000)

    for scale, quality in SEARCH_CANDIDATES:
        size = compress_pdf(input_path, output_path, scale, quality, subsampling=0)
        if verbose:
            print(f"  scale={scale} q={quality} -> {size/1e6:.2f} MB", end="")
            print(" ✓" if size <= target_bytes else " ✗")
        if size <= target_bytes:
            return (scale, quality, size)

    # Fallback: most aggressive
    size = compress_pdf(input_path, output_path, 0.75, 55, subsampling=2)
    return (0.75, 55, size)


def compress_with_preset(
    input_path: str,
    output_path: str,
    preset: str = "medium",
) -> Tuple[float, int, int]:
    """
    Compress PDF using a named quality preset.

    Args:
        input_path: Path to source PDF.
        output_path: Path for compressed output.
        preset: One of "high", "medium", "low".

    Returns:
        Tuple of (scale, quality, output_size_bytes).
    """
    if preset not in PRESETS:
        raise ValueError(f"Unknown preset '{preset}'. Choose from: {list(PRESETS.keys())}")

    scale, quality, subsampling = PRESETS[preset]
    size = compress_pdf(input_path, output_path, scale, quality, subsampling)
    return (scale, quality, size)


def get_pdf_info(path: str) -> dict:
    """Get basic info about a PDF file."""
    doc = fitz.open(path)
    info = {
        "path": path,
        "size_bytes": os.path.getsize(path),
        "size_mb": os.path.getsize(path) / 1_000_000,
        "pages": len(doc),
        "page_width": doc[0].rect.width,
        "page_height": doc[0].rect.height,
    }
    doc.close()
    return info
