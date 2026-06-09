# PDF Compressor

Compress PDF files to a target file size while preserving visual quality. Ideal for design portfolios, presentations, and image-heavy documents that need to meet upload size limits.

## Features

- **Target size mode** — specify a max file size (e.g., 8 MB), automatically finds the best quality parameters
- **Quality presets** — choose `high`, `medium`, or `low` for quick compression
- **Batch processing** — compress multiple PDFs in one command
- **Smart parameter search** — tries highest quality first, steps down only as needed
- **No external binaries** — pure Python, no Ghostscript needed

## Installation

```bash
pip install pdf-compressor
```

Or install from source:

```bash
git clone https://github.com/liyin0519-beep/pdf-compressor.git
cd pdf-compressor
pip install -e .
```

## Usage

### Compress to a target size

```bash
# Compress to under 8 MB
pdf-compressor input.pdf -s 8

# Compress to under 5 MB with verbose output
pdf-compressor input.pdf -s 5 -v

# Custom output path
pdf-compressor input.pdf -s 10 -o output.pdf
```

### Use quality presets

```bash
# High quality (best visual, larger file)
pdf-compressor input.pdf -p high

# Medium quality (balanced)
pdf-compressor input.pdf -p medium

# Low quality (smallest file)
pdf-compressor input.pdf -p low
```

### Batch compression

```bash
pdf-compressor *.pdf -s 10
```

### Inspect PDF info

```bash
pdf-compressor input.pdf --info
```

## Quality Presets

| Preset | Scale | JPEG Quality | Best for |
|--------|-------|-------------|----------|
| high   | 1.5x  | 90          | Design portfolios, presentations |
| medium | 1.25x | 82          | General documents |
| low    | 1.0x  | 70          | Maximum compression, photos |

## Python API

```python
from pdf_compressor.compressor import compress_to_target, compress_with_preset, get_pdf_info

# Check file info
info = get_pdf_info("portfolio.pdf")
print(f"{info['pages']} pages, {info['size_mb']:.1f} MB")

# Compress to target size
scale, quality, size = compress_to_target("input.pdf", "output.pdf", target_mb=8.0)
print(f"Compressed to {size/1e6:.2f} MB (scale={scale}, q={quality})")

# Use preset
scale, quality, size = compress_with_preset("input.pdf", "output.pdf", preset="high")
```

## How It Works

1. Opens the source PDF with PyMuPDF
2. Renders each page to a high-resolution raster image
3. Encodes the raster as optimized progressive JPEG (4:4:4 chroma for design work)
4. Rebuilds a new PDF from the JPEG pages
5. Applies PDF-level optimizations (garbage collection, deflation)

For target-size mode, it searches through a ranked list of (scale, quality) parameters from best to worst visual quality, stopping at the first combination that fits under the target.

## Limitations

- **Text becomes non-selectable** — since pages are rasterized to images, you cannot copy/paste text from the output PDF
- **Vector graphics are flattened** — SVG/vector elements become pixel images
- Designed for visual-heavy PDFs (portfolios, presentations). For text-heavy documents, consider tools that only recompress embedded images without rasterizing pages.

## License

MIT
