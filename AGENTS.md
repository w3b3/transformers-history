# AGENTS.md

Instructions for agents iterating on the presentation **Dos Transformers de 2017 à "Caixa-Preta" da IA Moderna**.

## Source of Truth & Context Pointers

- **Upstream Google Slides:** `https://docs.google.com/presentation/d/1ekfxY9O47AFonneB41J-0AI3kCILv1u9tK-VnluHRF8/edit` (private; requires login).
- **Extracted baseline copy:** Read `extracted/pptx.json` (structured text blocks, speaker notes, exact fonts/colors) or `extracted/slides.md` when drafting, editing, or porting slide text from the v1 deck.
- **Visual baseline:** Inspect `extracted/renders/slide-N.png` before recreating or refining slide `N` in HTML so layout hierarchy and proportions stay grounded.
- **Reusable raster figures:** Check `extracted/pptx-media/` (original uncropped PPTX JPEGs) and `extracted/images/` before regenerating illustrations; prefer crisp inline SVG over raster for diagrams, matrices, and charts.
- **Re-extraction:** Run `python3 scripts/extract_pptx.py <path-to-pptx>` for `.pptx` exports (zero dependencies; emits `extracted/pptx.json` + `extracted/pptx-media/`) and `python3 scripts/extract_pdf.py <path-to-pdf>` for `.pdf` snapshots (normalizes PUA glyphs, renders 150 DPI PNGs).

## Target Architecture (HTML-First Deck)

Build and evolve the presentation as a self-contained, reusable HTML/CSS deck under `slides/`:

- **Canvas:** Strict 16:9 aspect ratio (`1280×720` logical canvas scaling cleanly to viewport) with one `<section class="slide">` per slide.
- **Reusable primitives:** Factor shared layout patterns into semantic CSS classes (e.g., `.slide-cover`, `.slide-question`, `.slide-split`, `.slide-timeline`, `.slide-matrix`) and CSS custom properties (`:root` tokens) so new slides compose without copy-pasting inline styles.
- **Print / PDF export parity:** Maintain `@page { size: 16in 9in; margin: 0; }` and `@media print` rules so printing to PDF produces exactly one slide per page with preserved backgrounds (`print-color-adjust: exact`) and zero overflow.
- **Deck navigation:** Support arrow keys (`ArrowRight`/`ArrowLeft`), slide counter, URL hash sync (`#slide-03`), and clean full-bleed presentation view.

## Visual Identity Contract ("Swiss Dataism")

Preserve this editorial system unless an issue explicitly asks to redesign it:

- **Palette (extracted from v1 PPTX):** Warm off-white paper canvas (`#F4F4F0`), subtle surface/grid (`#E8E8E2`, `#DCDCC6`), charcoal primary ink (`#1A1A1A`), muted secondary ink (`#595959`), Swiss vermilion accent (`#E63946`), deep navy structural accent (`#1D3557`).
- **Typography (extracted from v1 PPTX):** `Space Grotesk` (headings, display titles, uppercase metadata) + `Inter` (body copy, lists, captions).
- **Layout:** Exposed Swiss editorial grid with hairline outer frame, clean 2-column or 3-column rhythm, generous negative space, and uppercase technical metadata captions (`FIG 01. ...`, `SWISS DATAISM // ESSAY 01`).
- **Diagrams:** Replace cropped or low-clarity raster diagrams (such as the clipped attention matrix on v1 Slide 3 and conceptual Scaling Laws chart on v1 Slide 9) with clean inline SVGs using the exact palette tokens.

## Content & Editorial Standards

- **Language:** Portuguese (pt-BR). Keep canonical English ML terms when standard in Brazilian technical discourse (*Self-Attention*, *Encoder-Decoder*, *Backpropagation*, *RLHF*, *Scaling Laws*, *Tokens*).
- **Technical accuracy:** Distinguish Vaswani et al. (2017, *Attention Is All You Need*, 65M base / 213M big parameters) from later papers (*Foundation Transformers* / Magneto, Wang et al. 2022); verify any newly added dates, parameter counts, or quotes against primary sources.
- **Slide density:** Keep slides scannable—prefer concise structured blocks, contrast tables, and visual diagrams over walls of prose.

## Verification Gate

Every change to `slides/` requires visual proof before finishing:

1. Serve `slides/` locally and inspect every modified slide in Chrome DevTools at `1280×720` (`take_screenshot`).
2. Confirm zero text clipping, zero unintended scrollbars, balanced whitespace, and intact grid alignment across all edited slides.
3. When print/PDF styles change, verify PDF export page count equals slide count with zero blank trailing pages.
