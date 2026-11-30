"""
PDF Exporter Module v2.0.
Converts DOCX documents to native vector PDF using Microsoft Word COM Automation
(with automatic TOC/field updates) and falls back to LibreOffice headless if available.
"""

import os
import sys
import shutil
import subprocess


def _export_via_word_com(abs_docx: str, abs_pdf: str):
    import win32com.client

    word = None
    doc = None
    try:
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = False

        doc = word.Documents.Open(abs_docx, ReadOnly=True)
        try:
            for toc in doc.TablesOfContents:
                toc.Update()
            doc.Fields.Update()
        except Exception:
            pass
        # wdFormatPDF = 17
        doc.SaveAs(abs_pdf, FileFormat=17)
        doc.Close(SaveChanges=False)
        doc = None
    finally:
        if doc is not None:
            try:
                doc.Close(SaveChanges=False)
            except Exception:
                pass
        if word is not None:
            try:
                word.Quit()
            except Exception:
                pass


def convert_docx_to_pdf(docx_path: str, pdf_path: str = None) -> str:
    """
    Converts a .docx file to a .pdf file using Word COM (preferred) or LibreOffice.
    Returns the absolute path to the generated PDF.
    """
    abs_docx = os.path.abspath(docx_path)
    if not os.path.exists(abs_docx):
        raise FileNotFoundError(f"DOCX file not found: {abs_docx}")

    if pdf_path is None:
        pdf_path = os.path.splitext(abs_docx)[0] + ".pdf"
    abs_pdf = os.path.abspath(pdf_path)

    out_dir = os.path.dirname(abs_pdf)
    os.makedirs(out_dir, exist_ok=True)

    com_error = None
    try:
        _export_via_word_com(abs_docx, abs_pdf)
    except Exception as exc:
        com_error = exc
        soffice = shutil.which("soffice")
        if not soffice:
            raise RuntimeError(f"Failed to export PDF via Word COM: {exc}") from exc
        subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", out_dir, abs_docx],
            check=True,
            capture_output=True,
            text=True,
        )
        default_pdf = os.path.join(out_dir, os.path.splitext(os.path.basename(abs_docx))[0] + ".pdf")
        if os.path.abspath(default_pdf) != abs_pdf and os.path.exists(default_pdf):
            os.replace(default_pdf, abs_pdf)

    if not os.path.exists(abs_pdf) or os.path.getsize(abs_pdf) == 0:
        raise RuntimeError(
            f"Export failed: PDF file is missing or empty at {abs_pdf} (COM err: {com_error})"
        )

    return abs_pdf


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python pdf_exporter.py <input.docx> [output.pdf]")
        sys.exit(1)

    in_file = sys.argv[1]
    out_file = sys.argv[2] if len(sys.argv) > 2 else None
    try:
        res = convert_docx_to_pdf(in_file, out_file)
        print(f"SUCCESS: Exported PDF -> {res} ({os.path.getsize(res)} bytes)")
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)
