#!/usr/bin/env python3
"""Extract structured slide text, visual renders, and content images from a PDF deck."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PDF = ROOT / "source" / "Transformers de 2017 à Caixa-Preta da IA Moderna.pdf"
EXTRACTED_DIR = ROOT / "extracted"

# Google Slides PDF exports map some punctuation glyphs into Unicode Private Use Area.
PUA_REPLACEMENTS = {
    "\ue081": "(",
    "\ue082": ")",
    "\ue092": ":",
    "\ufb01": "fi",
    "\ufb02": "fl",
}


def normalize_text(text: str) -> str:
    for src, dst in PUA_REPLACEMENTS.items():
        text = text.replace(src, dst)
    lines = [line.rstrip() for line in text.splitlines()]
    return "\n".join(lines).strip()


def extract_slides_markdown(pdf_path: Path, out_md: Path) -> int:
    raw = subprocess.check_output(
        ["pdftotext", str(pdf_path), "-"],
        text=True,
    )
    pages = [normalize_text(page) for page in raw.split("\f")]
    pages = [p for p in pages if p]

    blocks = [
        f"# Conteúdo Extraído — {pdf_path.name}\n",
        f"> Gerado automaticamente por `scripts/extract_pdf.py` ({len(pages)} slides).\n",
    ]
    for idx, page in enumerate(pages, start=1):
        blocks.append(f"## Slide {idx:02d}\n\n{page}\n")

    out_md.write_text("\n---\n\n".join(blocks) + "\n", encoding="utf-8")
    return len(pages)


def extract_renders(pdf_path: Path, renders_dir: Path) -> None:
    renders_dir.mkdir(parents=True, exist_ok=True)
    for old in renders_dir.glob("slide-*.png"):
        old.unlink()
    subprocess.check_call(
        ["pdftoppm", "-png", "-r", "150", str(pdf_path), str(renders_dir / "slide")]
    )


def extract_content_images(pdf_path: Path, images_dir: Path) -> int:
    """Extract embedded images, skipping tiny decorative borders/dividers and smasks."""
    images_dir.mkdir(parents=True, exist_ok=True)
    for old in images_dir.glob("*"):
        if old.is_file():
            old.unlink()

    listing = subprocess.check_output(
        ["pdfimages", "-list", str(pdf_path)],
        text=True,
    )
    keep_indices: dict[int, tuple[int, int, int]] = {}
    for line in listing.splitlines()[2:]:
        parts = line.split()
        if len(parts) < 6:
            continue
        page, num, img_type, width, height = (
            int(parts[0]),
            int(parts[1]),
            parts[2],
            int(parts[3]),
            int(parts[4]),
        )
        if img_type != "image":
            continue
        if width < 100 or height < 100:
            continue
        keep_indices[num] = (page, width, height)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        subprocess.check_call(
            ["pdfimages", "-png", str(pdf_path), str(tmp_dir / "img")]
        )
        saved = 0
        for num, (page, width, height) in sorted(keep_indices.items()):
            src = tmp_dir / f"img-{num:03d}.png"
            if not src.exists():
                continue
            dst = images_dir / f"slide-{page:02d}-img-{num:03d}-{width}x{height}.png"
            shutil.copy2(src, dst)
            saved += 1
    return saved


def main() -> None:
    pdf_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PDF
    if not pdf_path.exists():
        raise SystemExit(f"PDF not found: {pdf_path}")

    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
    slides_count = extract_slides_markdown(pdf_path, EXTRACTED_DIR / "slides.md")
    extract_renders(pdf_path, EXTRACTED_DIR / "renders")
    images_count = extract_content_images(pdf_path, EXTRACTED_DIR / "images")
    print(
        f"Extracted {slides_count} slides -> extracted/slides.md, "
        f"{slides_count} renders -> extracted/renders/, "
        f"{images_count} content images -> extracted/images/"
    )


if __name__ == "__main__":
    main()
