# -*- coding: utf-8 -*-
"""Extract native text from PDFs into ocr/ folders (page-separated)."""
from __future__ import annotations

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parent.parent


def extract_one(src: Path, out_dir: Path, force: bool = False) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = src.stem
    txt_path = out_dir / f"{stem}.txt"
    pdf_path = out_dir / f"{stem}_searchable.pdf"
    status_md = out_dir / f"{stem}_ocr_status.md"
    status_js = out_dir / f"{stem}_ocr_status.json"

    if not force and txt_path.exists() and txt_path.stat().st_size > 500:
        return {"source": src.name, "status": "skipped_existing"}

    t0 = time.time()
    doc = fitz.open(src)
    parts = []
    empty = 0
    for i in range(doc.page_count):
        t = doc[i].get_text("text") or ""
        if len(t.strip()) < 5:
            empty += 1
        parts.append(f"\n\n===== PAGE {i+1} =====\n\n")
        parts.append(t)
    txt_path.write_text("".join(parts), encoding="utf-8")
    # already searchable — copy lightly
    doc.save(pdf_path, deflate=True, garbage=3)
    pages = doc.page_count
    doc.close()

    try:
        rel_src = str(src.relative_to(ROOT))
        rel_txt = str(txt_path.relative_to(ROOT))
        rel_pdf = str(pdf_path.relative_to(ROOT))
    except ValueError:
        rel_src, rel_txt, rel_pdf = str(src), str(txt_path), str(pdf_path)

    method = "pymupdf_text_extract"
    notes = f"Native text extract. emptyish_pages={empty}/{pages}"
    if empty > pages * 0.5:
        notes += " | WARNING: many empty pages — may need OCR"
        method = "pymupdf_text_extract_weak"

    status = {
        "source": rel_src,
        "method": method,
        "pages_total": pages,
        "pages_ocrd": pages,
        "success": empty < pages * 0.5,
        "notes": notes,
        "txt": rel_txt,
        "searchable_pdf": rel_pdf,
        "elapsed_sec": round(time.time() - t0, 1),
        "finished_at": datetime.now(timezone.utc).isoformat(),
    }
    status_js.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")
    status_md.write_text(
        "\n".join(
            [
                f"# OCR Status: {src.name}",
                "",
                f"- **source**: `{rel_src}`",
                f"- **method**: `{method}`",
                f"- **pages**: {pages}",
                f"- **success**: {status['success']}",
                f"- **elapsed_sec**: {status['elapsed_sec']}",
                f"- **txt**: `{rel_txt}`",
                f"- **searchable_pdf**: `{rel_pdf}`",
                f"- **notes**: {notes}",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return status


def find_by_substring(parent: Path, *subs: str) -> list[Path]:
    hits = []
    for f in parent.glob("*.pdf"):
        name = f.name
        if all(s in name for s in subs):
            hits.append(f)
    return hits


def main() -> None:
    # locate folders by content heuristics
    exam_dir = None
    lecture_dir = None
    for d in ROOT.iterdir():
        if not d.is_dir():
            continue
        names = [p.name for p in d.glob("*.pdf")]
        if any("2016" in n for n in names) and any("2023" in n for n in names):
            exam_dir = d
        if any(n.startswith("2026_") for n in names):
            lecture_dir = d

    jobs: list[tuple[Path, Path]] = []
    if lecture_dir:
        out = lecture_dir / "ocr"
        for f in sorted(lecture_dir.glob("2026_*.pdf")):
            # priority: gamri first (contains Hangul that may display garbled — match by size/name pattern)
            jobs.append((f, out))
        # also 2025 duplicates in lecture
        for f in lecture_dir.glob("2025*.pdf"):
            jobs.append((f, out))

    if exam_dir:
        out = exam_dir / "ocr"
        for f in sorted(exam_dir.glob("*.pdf")):
            jobs.append((f, out))

    # Deduplicate by resolved path keeping first
    seen = set()
    uniq = []
    for src, out in jobs:
        key = str(src.resolve())
        if key in seen:
            continue
        seen.add(key)
        uniq.append((src, out))

    # Prioritize: 2026 gamri (files with 감리 in name — detect via unicode), then 2023-2025 exams
    def prio(item: tuple[Path, Path]) -> tuple:
        src = item[0]
        n = src.name
        # gamri lecture: 2026_ and large ~80MB — name contains year and (1)/(2)
        is_gamri_lecture = n.startswith("2026_") and ("(1)" in n or "(2)" in n) and src.stat().st_size > 80_000_000
        # Actually 감리 files are ~85MB and 84MB — detect by exact known sizes from probe or by reading probe json
        year = 0
        for y in range(2016, 2027):
            if str(y) in n[:6] or n.startswith(str(y)):
                year = y
                break
        # higher priority = lower sort key
        if n.startswith("2026_") and src.stat().st_size > 80_000_000:
            return (0, n)  # 감리(1)(2) are largest 2026 files ~80MB+
        if year >= 2023 and exam_dir and src.parent == exam_dir:
            return (1, -year, n)
        if n.startswith("2026_"):
            return (2, n)
        return (3, n)

    # Load probe to identify 감리 files precisely
    probe = ROOT / "tools" / "pdf_text_probe.json"
    gamri_names = set()
    if probe.exists():
        data = json.loads(probe.read_text(encoding="utf-8"))
        for r in data:
            # 감리: parent lecture, name starts 2026_, pages 154 or 144 from probe output
            if r.get("pages") in (154, 144) and r.get("size_mb", 0) > 80:
                gamri_names.add(r.get("name"))

    def prio2(item: tuple[Path, Path]) -> tuple:
        src = item[0]
        n = src.name
        if n in gamri_names:
            return (0, n)
        if exam_dir and src.parent == exam_dir:
            y = 0
            for yy in range(2025, 2015, -1):
                if str(yy) in n:
                    y = yy
                    break
            if y >= 2023:
                return (1, -y, n)
            return (3, -y, n)
        if n.startswith("2026_"):
            return (2, n)
        return (4, n)

    uniq.sort(key=prio2)

    # Allow filter via argv: --priority-only
    priority_only = "--priority-only" in sys.argv
    results = []
    for src, out in uniq:
        if priority_only:
            n = src.name
            keep = False
            if n in gamri_names:
                keep = True
            if exam_dir and src.parent == exam_dir:
                if any(str(y) in n for y in (2023, 2024, 2025)):
                    keep = True
            if not keep:
                continue
        print(f"Extracting: {src.parent.name}/{src.name}", flush=True)
        st = extract_one(src, out)
        print(f"  -> {st.get('status', st.get('method'))} pages={st.get('pages_total')} success={st.get('success')}", flush=True)
        results.append(st)

    summary = ROOT / "tools" / "extract_summary.json"
    summary.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done {len(results)} files. Summary: {summary}", flush=True)


if __name__ == "__main__":
    main()
