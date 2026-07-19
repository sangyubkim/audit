# -*- coding: utf-8 -*-
"""PDF -> OCR (txt + searchable PDF) using PyMuPDF + Tesseract kor+eng."""
from __future__ import annotations

import argparse
import json
import os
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

DPI = 200
LANG = "kor+eng"


def resolve_out_dir(src: Path, out_arg: str) -> Path:
    if out_arg:
        p = Path(out_arg)
        return p if p.is_absolute() else ROOT / p
    # Prefer sibling ocr/ under same parent
    ocr = src.parent / "ocr"
    ocr.mkdir(parents=True, exist_ok=True)
    return ocr


def write_status(md: Path, js: Path, status: dict) -> None:
    js.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        f"# OCR Status: {Path(str(status.get('source', ''))).name}",
        "",
        f"- **source**: `{status.get('source')}`",
        f"- **method**: `{status.get('method')}`",
        f"- **pages**: {status.get('pages_ocrd', status.get('pages'))} / "
        f"{status.get('pages_total', status.get('pages'))}",
        f"- **success**: {status.get('success')}",
        f"- **elapsed_sec**: {status.get('elapsed_sec')}",
        f"- **txt**: `{status.get('txt')}`",
        f"- **searchable_pdf**: `{status.get('searchable_pdf')}`",
        f"- **finished_at**: {status.get('finished_at')}",
        f"- **notes**: {status.get('notes')}",
        "",
    ]
    md.write_text("\n".join(lines), encoding="utf-8")


def ocr_pdf(
    src: Path,
    out_dir: Path,
    *,
    max_pages: int | None = None,
    dpi: int = DPI,
    skip_if_done: bool = True,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = src.stem
    txt_path = out_dir / f"{stem}.txt"
    pdf_path = out_dir / f"{stem}_searchable.pdf"
    status_path = out_dir / f"{stem}_ocr_status.md"
    json_path = out_dir / f"{stem}_ocr_status.json"

    if skip_if_done and txt_path.exists() and txt_path.stat().st_size > 500:
        return {
            "source": str(src),
            "status": "skipped_existing",
            "txt": str(txt_path),
            "pages_done": "existing",
        }

    t0 = time.time()
    doc = fitz.open(src)
    total_pages = doc.page_count
    n = total_pages if max_pages is None else min(total_pages, max_pages)

    sample_chars = 0
    sample_n = min(3, total_pages)
    for i in range(sample_n):
        sample_chars += len((doc[i].get_text("text") or "").strip())
    avg = sample_chars / max(sample_n, 1)

    if avg >= 40:
        parts = []
        for i in range(total_pages):
            parts.append(f"\n\n===== PAGE {i+1} =====\n\n")
            parts.append(doc[i].get_text("text") or "")
        txt_path.write_text("".join(parts), encoding="utf-8")
        doc.save(pdf_path)
        doc.close()
        try:
            rel_src = str(src.relative_to(ROOT))
            rel_txt = str(txt_path.relative_to(ROOT))
            rel_pdf = str(pdf_path.relative_to(ROOT))
        except ValueError:
            rel_src, rel_txt, rel_pdf = str(src), str(txt_path), str(pdf_path)
        status = {
            "source": rel_src,
            "method": "pymupdf_text_extract",
            "pages": total_pages,
            "pages_total": total_pages,
            "pages_ocrd": total_pages,
            "success": True,
            "notes": "Native text layer present; OCR skipped.",
            "txt": rel_txt,
            "searchable_pdf": rel_pdf,
            "elapsed_sec": round(time.time() - t0, 1),
            "finished_at": datetime.now(timezone.utc).isoformat(),
        }
        write_status(status_path, json_path, status)
        return status

    out_pdf = fitz.open()
    page_texts: list[str] = []
    page_errors: list[str] = []
    mat = fitz.Matrix(dpi / 72, dpi / 72)

    for i in tqdm(range(n), desc=stem[:40], unit="pg"):
        try:
            page = doc[i]
            pix = page.get_pixmap(matrix=mat, alpha=False)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            text = pytesseract.image_to_string(img, lang=LANG) or ""
            page_texts.append(text)
            try:
                pdf_bytes = pytesseract.image_to_pdf_or_hocr(img, lang=LANG, extension="pdf")
                page_doc = fitz.open("pdf", pdf_bytes)
                out_pdf.insert_pdf(page_doc)
                page_doc.close()
            except Exception as e:
                new_page = out_pdf.new_page(width=page.rect.width, height=page.rect.height)
                new_page.insert_image(new_page.rect, stream=pix.tobytes("png"))
                page_errors.append(f"page {i+1} pdf-embed: {e}")
        except Exception as e:
            page_errors.append(f"page {i+1}: {e}")
            page_texts.append("")
            out_pdf.new_page()

    buf = []
    for i, t in enumerate(page_texts):
        buf.append(f"\n\n===== PAGE {i+1} =====\n\n")
        buf.append(t)
    txt_path.write_text("".join(buf), encoding="utf-8")

    if out_pdf.page_count > 0:
        out_pdf.save(pdf_path, deflate=True, garbage=3)
    out_pdf.close()
    doc.close()

    notes = [f"DPI={dpi}, lang={LANG}, tessdata={TESSDATA}"]
    if n < total_pages:
        notes.insert(0, f"Partial OCR: {n}/{total_pages} pages.")
    if page_errors:
        notes.append(f"Errors on {len(page_errors)} pages: " + "; ".join(page_errors[:5]))

    try:
        rel_src = str(src.relative_to(ROOT))
        rel_txt = str(txt_path.relative_to(ROOT))
        rel_pdf = str(pdf_path.relative_to(ROOT)) if pdf_path.exists() else None
    except ValueError:
        rel_src, rel_txt, rel_pdf = str(src), str(txt_path), str(pdf_path) if pdf_path.exists() else None

    status = {
        "source": rel_src,
        "method": f"pymupdf_render+tesseract_{LANG}",
        "pages_total": total_pages,
        "pages_ocrd": n,
        "success": len(page_errors) < max(n * 0.2, 1),
        "notes": " | ".join(notes),
        "txt": rel_txt,
        "searchable_pdf": rel_pdf,
        "elapsed_sec": round(time.time() - t0, 1),
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "page_errors": page_errors[:20],
    }
    write_status(status_path, json_path, status)
    return status


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", type=str)
    ap.add_argument("--out", type=str, default="")
    ap.add_argument("--max-pages", type=int, default=0)
    ap.add_argument("--dpi", type=int, default=DPI)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    src = Path(args.pdf)
    if not src.is_absolute():
        src = ROOT / src
    if not src.exists():
        # allow passing just filename — search
        matches = list(ROOT.rglob(src.name))
        if matches:
            src = matches[0]
        else:
            print(f"Missing: {args.pdf}", file=sys.stderr)
            sys.exit(1)

    out_dir = resolve_out_dir(src, args.out)
    status = ocr_pdf(
        src,
        out_dir,
        max_pages=args.max_pages or None,
        dpi=args.dpi,
        skip_if_done=not args.force,
    )
    print(json.dumps(status, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
