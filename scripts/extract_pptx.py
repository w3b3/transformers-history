#!/usr/bin/env python3
"""Zero-dependency extractor for PPTX slide text, speaker notes, styles, and media."""

from __future__ import annotations

import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PPTX = ROOT / "source" / "Transformers de 2017 à Caixa-Preta da IA Moderna.pptx"
EXTRACTED_DIR = ROOT / "extracted"

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}

MIN_MEDIA_BYTES = 10_000


def _slide_number(member_name: str) -> int:
    match = re.search(r"(\d+)\.xml$", member_name)
    return int(match.group(1)) if match else 0


def _extract_text_blocks(root: ET.Element) -> list[str]:
    blocks: list[str] = []
    for tx_body in root.findall(".//p:txBody", NS):
        paragraphs: list[str] = []
        for para in tx_body.findall("a:p", NS):
            runs = [t.text for t in para.findall(".//a:t", NS) if t.text]
            line = "".join(runs).strip()
            if line:
                paragraphs.append(line)
        if paragraphs:
            blocks.append("\n".join(paragraphs))
    return blocks


def _extract_fonts_and_colors(root: ET.Element) -> tuple[list[str], list[str]]:
    fonts: set[str] = set()
    colors: set[str] = set()
    for latin in root.findall(".//a:latin", NS):
        typeface = latin.attrib.get("typeface")
        if typeface and not typeface.startswith("+"):
            fonts.add(typeface)
    for srgb in root.findall(".//a:srgbClr", NS):
        val = srgb.attrib.get("val")
        if val:
            colors.add(f"#{val.upper()}")
    return sorted(fonts), sorted(colors)


def _extract_speaker_notes(zf: zipfile.ZipFile, slide_index: int) -> str:
    notes_name = f"ppt/notesSlides/notesSlide{slide_index}.xml"
    if notes_name not in zf.namelist():
        return ""
    root = ET.fromstring(zf.read(notes_name))
    blocks = _extract_text_blocks(root)
    cleaned = [b for b in blocks if b.strip() != str(slide_index)]
    return "\n\n".join(cleaned).strip()


def extract_pptx(
    pptx_path: Path,
    *,
    media_dir: Path | None = None,
    min_media_bytes: int = MIN_MEDIA_BYTES,
) -> dict[str, Any]:
    with zipfile.ZipFile(pptx_path) as zf:
        slide_members = sorted(
            [
                n
                for n in zf.namelist()
                if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)
            ],
            key=_slide_number,
        )

        slides: list[dict[str, Any]] = []
        all_fonts: set[str] = set()
        all_colors: set[str] = set()

        for member in slide_members:
            idx = _slide_number(member)
            root = ET.fromstring(zf.read(member))
            blocks = _extract_text_blocks(root)
            fonts, colors = _extract_fonts_and_colors(root)
            all_fonts.update(fonts)
            all_colors.update(colors)
            slides.append(
                {
                    "index": idx,
                    "blocks": blocks,
                    "speaker_notes": _extract_speaker_notes(zf, idx),
                    "fonts": fonts,
                    "colors": colors,
                }
            )

        media_files: list[str] = []
        if media_dir is not None:
            media_dir.mkdir(parents=True, exist_ok=True)
            for old in media_dir.glob("*"):
                if old.is_file():
                    old.unlink()

        for member in sorted(n for n in zf.namelist() if n.startswith("ppt/media/")):
            info = zf.getinfo(member)
            if info.file_size < min_media_bytes:
                continue
            filename = Path(member).name
            media_files.append(filename)
            if media_dir is not None:
                (media_dir / filename).write_bytes(zf.read(member))

    return {
        "source": pptx_path.name,
        "slide_count": len(slides),
        "fonts": sorted(all_fonts),
        "colors": sorted(all_colors),
        "media_files": media_files,
        "slides": slides,
    }


def main() -> None:
    pptx_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PPTX
    if not pptx_path.exists():
        raise SystemExit(f"PPTX not found: {pptx_path}")

    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
    data = extract_pptx(pptx_path, media_dir=EXTRACTED_DIR / "pptx-media")
    out_json = EXTRACTED_DIR / "pptx.json"
    out_json.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"Extracted {data['slide_count']} slides -> extracted/pptx.json, "
        f"{len(data['media_files'])} media files -> extracted/pptx-media/ "
        f"(fonts: {', '.join(data['fonts'])})"
    )


if __name__ == "__main__":
    main()
