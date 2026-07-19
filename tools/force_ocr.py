# -*- coding: utf-8 -*-
"""Single-pass force OCR for scanned PDFs with broken text layers."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import fitz
import pytesseract
from PIL import Image
from tqdm import tqdm

ROOT = Path(__file__).resolve().parent.parent
TESSERACT = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
TESSDATA = ROOT / "tools" / "tessdata"
pytesseract.pytesseract.tesseract_cmd = str(TESSERACT)
os.environ["TESSDATA_PREFIX"] = str(TESSDATA)
DPI = 180
LANG = "kor+eng"


def hangul_ratio(text: str) -> float:
    if not text:
        return 0.0
    return len(re.findall(r"[\uac00-\ud7a3]", text)) / max(len(text), 1)


def text_quality_ok(doc: fitz.Document) -> bool:
    chunks = [(doc[i].get_text("text") or "") for i in range(min(5, doc.page_count))]
    sample = "\n".join(chunks)
    return len(sample.strip()) >= 200 and hangul_ratio(sample) >= 0.15


def write_status(md: Path, js: Path, status: dict) -> None:
    js.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")
    md.write_text(
        "\n".join(
            [
                f"# OCR Status: {Path(str(status.get('source', ''))).name}",
                "",
                f"- **source**: `{status.get('source')}`",
                f"- **method**: `{status.get('method')}`",
                f"- **pages**: {status.get('pages_ocrd')} / {status.get('pages_total')}",
                f"- **success**: {status.get('success')}",
                f"- **elapsed_sec**: {status.get('elapsed_sec')}",
                f"- **txt**: `{status.get('txt')}`",
                f"- **searchable_pdf**: `{status.get('searchable_pdf')}`",
                f"- **finished_at**: {status.get('finished_at')}",
                f"- **notes**: {status.get('notes')}",
                "",
            ]
        ),
        encoding="utf-8",
    )


def ocr_pdf(src: Path, out_dir: Path, *, max_pages: int | None, dpi: int, force_ocr: bool, skip_pdf: bool) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = src.stem
    txt_path = out_dir / f"{stem}.txt"
    pdf_path = out_dir / f"{stem}_searchable.pdf"
    status_md = out_dir / f"{stem}_ocr_status.md"
    status_js = out_dir / f"{stem}_ocr_status.json"
    progress_path = out_dir / f"{stem}_ocr_progress.json"

    t0 = time.time()
    doc = fitz.open(src)
    total = doc.page_count
    n = total if max_pages is None else min(total, max_pages)

    if (not force_ocr) and text_quality_ok(doc):
        parts = [f"\n\n===== PAGE {i+1} =====\n\n{(doc[i].get_text('text') or '')}" for i in range(total)]
        txt_path.write_text("".join(parts), encoding="utf-8")
        doc.save(pdf_path, deflate=True, garbage=3)
        doc.close()
        status = {
            "source": str(src.relative_to(ROOT)),
            "method": "pymupdf_text_extract_quality_ok",
            "pages_total": total,
            "pages_ocrd": total,
            "success": True,
            "notes": "Native text passed Hangul-density quality check.",
            "txt": str(txt_path.relative_to(ROOT)),
            "searchable_pdf": str(pdf_path.relative_to(ROOT)),
            "elapsed_sec": round(time.time() - t0, 1),
            "finished_at": datetime.now(timezone.utc).isoformat(),
        }
        write_status(status_md, status_js, status)
        return status

    page_texts: list[str | None] = [None] * n
    start_i = 0
    if progress_path.exists():
        try:
            prog = json.loads(progress_path.read_text(encoding="utf-8"))
            if prog.get("source") == str(src.resolve()) and len(prog.get("pages", [])) == n:
                page_texts = prog["pages"]
                start_i = next((i for i, t in enumerate(page_texts) if t is None), n)
                print(f"Resuming OCR text from page {start_i+1}/{n}", flush=True)
        except Exception:
            pass

    mat = fitz.Matrix(dpi / 72, dpi / 72)
    errors: list[str] = []
    out_pdf = fitz.open()

    # If resuming and searchable pdf partially exists, rebuild from start_i only if skip_pdf false
    # For simplicity when resume: if start_i>0 and not skip_pdf, still rebuild PDF for all pages at end from images
    # Here: single pass — for each page get text; optionally embed OCR pdf page

    rebuild_pdf = not skip_pdf
    if rebuild_pdf and start_i > 0 and pdf_path.exists():
        # continue appending — open existing
        try:
            out_pdf = fitz.open(pdf_path)
            if out_pdf.page_count != start_i:
                out_pdf.close()
                out_pdf = fitz.open()
                start_i = 0
                page_texts = [None] * n
                print("PDF page count mismatch; restarting full OCR", flush=True)
        except Exception:
            out_pdf = fitz.open()
            start_i = 0
            page_texts = [None] * n

    for i in tqdm(range(start_i, n), desc=stem[:36], unit="pg", initial=start_i, total=n):
        try:
            page = doc[i]
            pix = page.get_pixmap(matrix=mat, alpha=False)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            text = pytesseract.image_to_string(img, lang=LANG) or ""
            page_texts[i] = text
            if rebuild_pdf:
                pdf_bytes = pytesseract.image_to_pdf_or_hocr(img, lang=LANG, extension="pdf")
                page_doc = fitz.open("pdf", pdf_bytes)
                out_pdf.insert_pdf(page_doc)
                page_doc.close()
        except Exception as e:
            page_texts[i] = ""
            errors.append(f"page {i+1}: {e}")
            if rebuild_pdf:
                out_pdf.new_page()

        if (i + 1) % 3 == 0 or i + 1 == n:
            progress_path.write_text(
                json.dumps({"source": str(src.resolve()), "pages": page_texts}, ensure_ascii=False),
                encoding="utf-8",
            )
            buf = []
            for pi, t in enumerate(page_texts):
                if t is None:
                    break
                buf.append(f"\n\n===== PAGE {pi+1} =====\n\n")
                buf.append(t)
            txt_path.write_text("".join(buf), encoding="utf-8")
            if rebuild_pdf and out_pdf.page_count > 0:
                out_pdf.save(pdf_path, deflate=True, garbage=3)

    doc.close()
    buf = []
    for i, t in enumerate(page_texts):
        buf.append(f"\n\n===== PAGE {i+1} =====\n\n")
        buf.append(t or "")
    txt_path.write_text("".join(buf), encoding="utf-8")
    if rebuild_pdf and out_pdf.page_count > 0:
        out_pdf.save(pdf_path, deflate=True, garbage=3)
    out_pdf.close()

    notes = [f"DPI={dpi}, lang={LANG}, force_ocr={force_ocr}, skip_pdf={skip_pdf}"]
    if n < total:
        notes.append(f"Partial: {n}/{total}")
    if errors:
        notes.append(f"errors={len(errors)}")
    hangul = len(re.findall(r"[\uac00-\ud7a3]", txt_path.read_text(encoding="utf-8", errors="replace")))
    notes.append(f"hangul_chars={hangul}")

    status = {
        "source": str(src.relative_to(ROOT)),
        "method": f"tesseract_{LANG}_singlepass",
        "pages_total": total,
        "pages_ocrd": n,
        "success": hangul > 1000,
        "notes": " | ".join(notes),
        "txt": str(txt_path.relative_to(ROOT)),
        "searchable_pdf": str(pdf_path.relative_to(ROOT)) if pdf_path.exists() else None,
        "elapsed_sec": round(time.time() - t0, 1),
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "page_errors": errors[:20],
    }
    write_status(status_md, status_js, status)
    if progress_path.exists():
        progress_path.unlink()
    return status


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--out", default="")
    ap.add_argument("--max-pages", type=int, default=0)
    ap.add_argument("--dpi", type=int, default=DPI)
    ap.add_argument("--force-ocr", action="store_true")
    ap.add_argument("--skip-pdf", action="store_true", help="txt only (faster)")
    args = ap.parse_args()

    src = Path(args.pdf)
    if not src.is_absolute():
        src = ROOT / src
    if not src.exists():
        matches = [p for p in ROOT.rglob(Path(args.pdf).name) if p.suffix.lower() == ".pdf"]
        if not matches:
            print("Missing", args.pdf)
            sys.exit(1)
        src = matches[0]

    out_dir = Path(args.out) if args.out else (src.parent / "ocr")
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir

    st = ocr_pdf(
        src,
        out_dir,
        max_pages=args.max_pages or None,
        dpi=args.dpi,
        force_ocr=args.force_ocr,
        skip_pdf=args.skip_pdf,
    )
    print(json.dumps(st, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
