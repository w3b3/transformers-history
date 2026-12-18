import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.extract_pptx import extract_pptx


def _build_synthetic_pptx(path: Path) -> None:
    slide1_xml = """<?xml version="1.0" encoding="UTF-8"?>
<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
       xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
  <p:cSld>
    <p:spTree>
      <p:sp>
        <p:txBody>
          <a:p>
            <a:r>
              <a:rPr sz="3600" b="1">
                <a:solidFill><a:srgbClr val="D63638"/></a:solidFill>
                <a:latin typeface="Space Grotesk"/>
              </a:rPr>
              <a:t>Transformers 2017</a:t>
            </a:r>
          </a:p>
          <a:p>
            <a:r><a:t>Attention Is All You Need</a:t></a:r>
          </a:p>
        </p:txBody>
      </p:sp>
    </p:spTree>
  </p:cSld>
</p:sld>"""

    notes1_xml = """<?xml version="1.0" encoding="UTF-8"?>
<p:notes xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
         xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
  <p:cSld>
    <p:spTree>
      <p:sp>
        <p:txBody>
          <a:p><a:r><a:t>Destacar o contraste entre RNNs e Self-Attention.</a:t></a:r></a:p>
        </p:txBody>
      </p:sp>
      <p:sp>
        <p:txBody>
          <a:p><a:r><a:t>1</a:t></a:r></a:p>
        </p:txBody>
      </p:sp>
    </p:spTree>
  </p:cSld>
</p:notes>"""

    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("ppt/slides/slide1.xml", slide1_xml)
        zf.writestr("ppt/notesSlides/notesSlide1.xml", notes1_xml)
        # Tiny decorative divider (should be filtered out)
        zf.writestr("ppt/media/image1.png", b"\x89PNG" + b"0" * 100)
        # Real content image (should be extracted)
        zf.writestr("ppt/media/image2.jpg", b"\xff\xd8\xff" + b"A" * 15000)


class ExtractPptxTests(unittest.TestCase):
    def test_extracts_slides_notes_styles_and_content_media(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            pptx_path = tmp_path / "sample.pptx"
            media_dir = tmp_path / "media"
            _build_synthetic_pptx(pptx_path)

            result = extract_pptx(pptx_path, media_dir=media_dir)

            self.assertEqual(result["slide_count"], 1)
            slide = result["slides"][0]
            self.assertEqual(slide["index"], 1)
            self.assertEqual(
                slide["blocks"],
                ["Transformers 2017\nAttention Is All You Need"],
            )
            self.assertEqual(
                slide["speaker_notes"],
                "Destacar o contraste entre RNNs e Self-Attention.",
            )
            self.assertIn("Space Grotesk", slide["fonts"])
            self.assertIn("#D63638", slide["colors"])
            self.assertEqual(result["media_files"], ["image2.jpg"])
            self.assertTrue((media_dir / "image2.jpg").exists())
            self.assertFalse((media_dir / "image1.png").exists())


if __name__ == "__main__":
    unittest.main()
