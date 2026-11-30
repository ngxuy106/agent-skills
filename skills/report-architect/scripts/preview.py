"""
PDF Visual Preview Inspector v2.0.
Renders PDF pages to PNG images using pypdfium2 or PyMuPDF (fitz) fallback.
"""

import os
import sys


def _configure_utf8():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def render_pdf_to_images(pdf_path: str, output_dir: str = None, scale: float = 2.0) -> list[str]:
    """Renders each page of a PDF into a PNG image and returns the file paths."""
    abs_pdf = os.path.abspath(pdf_path)
    if not os.path.exists(abs_pdf):
        raise FileNotFoundError(f"PDF not found: {abs_pdf}")

    if output_dir is None:
        base_name = os.path.splitext(os.path.basename(abs_pdf))[0]
        output_dir = os.path.join(os.path.dirname(abs_pdf), f"{base_name}_preview")

    os.makedirs(output_dir, exist_ok=True)
    image_paths = []

    try:
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(abs_pdf)
        for idx, page in enumerate(doc):
            bitmap = page.render(scale=scale)
            pil_image = bitmap.to_pil()
            img_path = os.path.join(output_dir, f"page_{idx + 1:02d}.png")
            pil_image.save(img_path, "PNG")
            image_paths.append(img_path)
        return image_paths
    except ImportError:
        pass

    try:
        import fitz
        dpi = max(72, int(72 * scale))
        doc = fitz.open(abs_pdf)
        try:
            for idx, page in enumerate(doc):
                pix = page.get_pixmap(dpi=dpi)
                img_path = os.path.join(output_dir, f"page_{idx + 1:02d}.png")
                pix.save(img_path)
                image_paths.append(img_path)
        finally:
            doc.close()
        return image_paths
    except ImportError as exc:
        raise ImportError("Cần pypdfium2 hoặc PyMuPDF (fitz) để render ảnh PDF.") from exc


if __name__ == "__main__":
    _configure_utf8()
    if len(sys.argv) < 2:
        print("Usage: python preview.py <document.pdf> [output_dir]")
        sys.exit(1)

    in_pdf = sys.argv[1]
    out_d = sys.argv[2] if len(sys.argv) > 2 else None
    try:
        images = render_pdf_to_images(in_pdf, out_d)
        print(f"SUCCESS: Rendered {len(images)} pages:")
        for p in images:
            print(f"  -> {p}")
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)
