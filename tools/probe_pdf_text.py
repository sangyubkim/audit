# -*- coding: utf-8 -*-
"""Probe PDFs for extractable text vs OCR-needed."""
from __future__ import annotations

import json
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parent.parent
MIN_CHARS_PER_PAGE = 40


def probe(path: Path) -> dict:
    doc = fitz.open(path)
    pages = doc.page_count
    total_chars = 0
    sample_pages = []
    indices = list(range(min(pages, 5)))
    for extra in (pages // 2, max(pages - 1, 0)):
        if extra >= 5 and extra < pages and extra not in indices:
            indices.append(extra)
    for i in indices:
        text = doc[i].get_text("text") or ""
        total_chars += len(text.strip())
        sample_pages.append(
            {
                "page": i + 1,
                "chars": len(text.strip()),
                "preview": text.strip()[:200].replace("\n", " "),
            }
        )
    probed = len(sample_pages) or 1
    avg = total_chars / probed
    needs_ocr = avg < MIN_CHARS_PER_PAGE
    doc.close()
    try:
        rel = str(path.relative_to(ROOT))
    except ValueError:
        rel = str(path)
    return {
        "file": rel,
        "name": path.name,
        "parent": path.parent.name,
        "size_mb": round(path.stat().st_size / (1024 * 1024), 2),
        "pages": pages,
        "avg_chars_sampled": round(avg, 1),
        "needs_ocr": needs_ocr,
        "method_hint": "ocr" if needs_ocr else "text_extract",
        "samples": sample_pages,
    }


def main() -> None:
    results = []
    for d in sorted(ROOT.iterdir()):
        if not d.is_dir():
            continue
        pdfs = sorted(d.glob("*.pdf"))
        if not pdfs:
            continue
        for f in pdfs:
            try:
                r = probe(f)
                results.append(r)
                flag = "OCR" if r["needs_ocr"] else "TEXT"
                print(
                    f"[{flag}] {r['parent']}/{r['name']} pages={r['pages']} "
                    f"avg={r['avg_chars_sampled']} size={r['size_mb']}MB",
                    flush=True,
                )
            except Exception as e:
                print(f"[ERR] {f.name}: {e}", flush=True)
                results.append({"file": str(f), "name": f.name, "error": str(e)})

    out = ROOT / "tools" / "pdf_text_probe.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nWrote {out}", flush=True)


if __name__ == "__main__":
    main()
