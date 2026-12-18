# Dos Transformers de 2017 à "Caixa-Preta" da IA Moderna

Repositório vivo da apresentação **Dos Transformers de 2017 à "Caixa-Preta" da IA Moderna** — uma análise estrutural da evolução arquitetônica do artigo fundador *Attention Is All You Need* (2017) até os modelos de fronteira atuais.

- **Versão atual (Google Slides):** [Abrir apresentação](https://docs.google.com/presentation/d/1ekfxY9O47AFonneB41J-0AI3kCILv1u9tK-VnluHRF8/edit?slide=id.h465b47a347d80b41_3_0#slide=id.h465b47a347d80b41_3_0)
- **Direção visual:** *Swiss Dataism* (grid editorial 16:9, papel off-white, tinta carvão, acento vermelhão e azul-marinho técnico)
- **Idioma da apresentação:** Português (pt-BR)

## Objetivo do Repositório

Migrar a apresentação de um PDF/Slides estático para um fluxo **HTML-first** versionável, reutilizável e exportável:

1. **Fonte única em HTML/CSS semântico** (`slides/`), com tokens de design e componentes de slide reutilizáveis (capa, pergunta, comparativo, diagrama, matriz de escala).
2. **Exportação limpa para PDF** via `@media print` / Chrome headless (`1 slide = 1 página 16:9`), mantendo tipografia vetorial e diagramas nítidos.
3. **Iteração assistida por agentes** guiada por [AGENTS.md](AGENTS.md), com verificação visual automatizada de cada slide.

## Estrutura do Projeto

- `source/` — Exports originais do Google Slides (`.pdf` e `.pptx`, baseline v1, 9 slides).
- `extracted/` — Conteúdo já extraído para servir de base na conversão para HTML:
  - `extracted/pptx.json` — Texto estruturado por bloco, *speaker notes*, fontes (`Space Grotesk` + `Inter`) e paleta exata extraídos do `.pptx`.
  - `extracted/pptx-media/` — Ilustrações originais (`.jpg`) extraídas diretamente do `.pptx`.
  - `extracted/slides.md` — Texto completo dos 9 slides normalizado a partir do PDF.
  - `extracted/renders/` — Renders PNG em 150 DPI (`slide-1.png` a `slide-9.png`) para referência visual fiel de layout e hierarquia.
  - `extracted/images/` — Imagens embutidas extraídas do PDF.
- `scripts/extract_pptx.py` — Extrator sem dependências externas (`zipfile` + XML) para `.pptx`.
- `scripts/extract_pdf.py` — Script determinístico para re-extrair texto, renders e imagens de qualquer novo export PDF.
- `slides/` — Apresentação HTML/CSS/JS 16:9 reutilizável (`index.html`, `styles.css`, `deck.js`, `assets/`), pronta para apresentação no navegador e exportação limpa para PDF.

## Como Extrair e Atualizar o Conteúdo

### A partir do `.pptx` (recomendado — sem dependências externas)

```bash
python3 scripts/extract_pptx.py "source/Transformers de 2017 à Caixa-Preta da IA Moderna.pptx"
```

Isso regenera `extracted/pptx.json` (blocos de texto, notas do apresentador, fontes e cores exatas) e `extracted/pptx-media/`.

### A partir de um PDF local (para renders PNG de referência)

Requer `poppler` (`pdftotext`, `pdftoppm`, `pdfimages`) e `python3`:

```bash
python3 scripts/extract_pdf.py "source/Transformers de 2017 à Caixa-Preta da IA Moderna.pdf"
```

Isso regenera `extracted/slides.md`, `extracted/renders/` e `extracted/images/`.

### A partir do Google Slides (quando precisar de notas do apresentador ou vetores)

O link atual do Google Slides exige autenticação. Para trazer atualizações de lá:

- **Opção A (mais rápida):** No Google Slides, vá em **Arquivo → Fazer download → PDF (.pdf)**, salve em `source/` e rode `python3 scripts/extract_pdf.py <arquivo.pdf>`.
- **Opção B (com notas do apresentador e objetos estruturados):** Exporte como **Microsoft PowerPoint (.pptx)** (`Arquivo → Fazer download → .pptx`) para extrair texto, speaker notes e imagens originais via `python-pptx`.
- **Opção C (via CLI):** Se o compartilhamento for alterado para *"Qualquer pessoa com o link pode ver"*, o export direto funciona via `curl -L "https://docs.google.com/presentation/d/1ekfxY9O47AFonneB41J-0AI3kCILv1u9tK-VnluHRF8/export/pdf" -o source/latest.pdf`.

## Como Apresentar e Exportar para PDF

```bash
python3 -m http.server 8765 --directory slides
```

Abra `http://localhost:8765/`:
- **Navegação:** setas (`←`/`→`), `Espaço`, `Home`/`End`, sincronização por URL (`#slide-01`..`#slide-09`).
- **Grade de slides:** tecla `O` (ou botão `⊞` no canto inferior direito).
- **Exportar PDF (16:9, 1 slide por página):** botão `PDF` (`Cmd/Ctrl + P` com gráficos de fundo ativados) ou via Chrome headless:
  ```bash
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
    --headless=new --no-pdf-header-footer \
    --print-to-pdf=dist/transformers-history.pdf \
    http://127.0.0.1:8765/
  ```

## Próximas Iterações

- [x] Converter os 9 slides de `extracted/pptx.json` + `extracted/renders/` para um deck HTML/CSS 16:9 reutilizável em `slides/index.html`.
- [x] Substituir diagramas rasterizados/cortados (matrizes de atenção no Slide 3, gráfico de *Scaling Laws* no Slide 9) por SVGs vetoriais nítidos.
- [x] Adicionar navegação por teclado, modo grade (`O`) e exportação automatizada HTML → PDF (9 páginas exatas em 16:9).
- [ ] Revisar rigor técnico, narrativa e ritmo dos slides com base nas novas melhorias planejadas.
