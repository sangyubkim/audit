# -*- coding: utf-8 -*-
"""OCR only priority targets: 2026 gamri + large 2025 exam scans."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
SCRIPT = ROOT / "tools" / "force_ocr.py"


def main() -> None:
    lecture = exam = None
    for d in ROOT.iterdir():
        if not d.is_dir():
            continue
        names = [p.name for p in d.glob("*.pdf")]
        if any(n.startswith("2026_") for n in names):
            lecture = d
        if any("2016" in n for n in names) and any("2023" in n for n in names):
            exam = d

    jobs: list[tuple[Path, Path]] = []

    # Exact gamri by known page counts from probe (154, 144) and name pattern year_ prefix large
    if lecture:
        for f in sorted(lecture.glob("2026_*.pdf")):
            # Only files whose stem matches 감리 — detect via existing OCR status source or size+pages
            import fitz

            try:
                doc = fitz.open(f)
                pages = doc.page_count
                doc.close()
            except Exception:
                continue
            if pages in (154, 144) and f.stat().st_size > 80_000_000:
                # verify not already done with tesseract success
                st = lecture / "ocr" / f"{f.stem}_ocr_status.json"
                if st.exists():
                    meta = json.loads(st.read_text(encoding="utf-8"))
                    if "tesseract" in meta.get("method", "") and meta.get("pages_ocrd") == pages:
                        print(f"SKIP done: {f.name}")
                        continue
                jobs.append((f, lecture / "ocr"))

    if exam:
        for f in sorted(exam.glob("2025*.pdf")):
            if f.stat().st_size <= 5_000_000:
                continue
            st = exam / "ocr" / f"{f.stem}_ocr_status.json"
            if st.exists():
                meta = json.loads(st.read_text(encoding="utf-8"))
                if "tesseract" in meta.get("method", "") and meta.get("success"):
                    print(f"SKIP done: {f.name}")
                    continue
            jobs.append((f, exam / "ocr"))

    print("JOBS:", [j[0].name for j in jobs], flush=True)
    log = []
    for src, out in jobs:
        print("=" * 60, flush=True)
        print(f"OCR: {src.name}", flush=True)
        cmd = [
            PY,
            str(SCRIPT),
            str(src),
            "--out",
            str(out),
            "--force-ocr",
            "--skip-pdf",
            "--dpi",
            "180",
        ]
        r = subprocess.run(cmd, cwd=str(ROOT))
        log.append({"file": src.name, "returncode": r.returncode})
    (ROOT / "tools" / "batch_ocr_log.json").write_text(
        json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("Batch done", log, flush=True)


if __name__ == "__main__":
    main()
