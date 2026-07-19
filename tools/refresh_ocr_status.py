# -*- coding: utf-8 -*-
"""Refresh OCR_진행상태.md and tools/README.md from disk state."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def hangul5k(path: Path) -> int:
    if not path.exists():
        return 0
    t = path.read_text(encoding="utf-8", errors="replace")[:5000]
    return len(re.findall(r"[\uac00-\ud7a3]", t))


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

        lines = [
        "# OCR / 텍스트 추출 진행 상태",
        "",
        f"- 갱신: {datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds')}",
        "- 엔진: Tesseract 5.4 + `kor`/`eng` (`tools/tessdata`, env `TESSDATA_PREFIX`)",
        "- PDF 도구: PyMuPDF + Tesseract CLI (`tools/full_ocr_batch.py`)",
        "",
        "## 요약",
        "",
    ]

    def summarize(folder: Path, title: str) -> tuple[int, int, int]:
        ocr = folder / "ocr"
        total = done_txt = done_pdf = 0
        section: list[str] = [f"## {title}", ""]
        for f in sorted(folder.glob("*.pdf")):
            if title.startswith("기본") and f.name.startswith("2025"):
                section.append(f"- [skip] `{f.name}` — 기출문제 폴더 OCR로 대체")
                continue
            total += 1
            st = ocr / f"{f.stem}_ocr_status.json"
            txt = ocr / f"{f.stem}.txt"
            pdf = ocr / f"{f.stem}_searchable.pdf"
            ok_txt = txt.exists() and txt.stat().st_size > 500
            ok_pdf = pdf.exists() and pdf.stat().st_size > 10_000
            method = pages = hangul = "-"
            success = False
            if st.exists():
                m = json.loads(st.read_text(encoding="utf-8"))
                method = m.get("method", "?")
                pages = f"{m.get('pages_ocrd')}/{m.get('pages_total')}"
                hangul = m.get("hangul_chars", hangul5k(txt))
                success = bool(m.get("success"))
            mark = "[x]" if ok_txt and ok_pdf and success else ("[~]" if ok_txt or ok_pdf else "[ ]")
            if ok_txt:
                done_txt += 1
            if ok_pdf:
                done_pdf += 1
            section.append(
                f"- {mark} `{f.name}` txt={ok_txt} pdf={ok_pdf} method=`{method}` "
                f"pages={pages} hangul={hangul}"
            )
        section.append("")
        # stash
        summarize._sections.append(section)  # type: ignore
        return total, done_txt, done_pdf

    summarize._sections = []  # type: ignore
    lt, ltxt, lpdf = summarize(lecture, "기본강의 교재")
    et, etxt, epdf = summarize(exam, "기출문제")

    lines += [
        f"- 기본강의: txt {ltxt}/{lt} · searchable PDF {lpdf}/{lt}",
        f"- 기출문제: txt {etxt}/{et} · searchable PDF {epdf}/{et}",
        "",
    ]
    for sec in summarize._sections:  # type: ignore
        lines.extend(sec)

    lines += [
        "## 사용법",
        "",
        "```powershell",
        "$env:TESSDATA_PREFIX = \"$PWD\\tools\\tessdata\"",
        "& \"$env:LOCALAPPDATA\\Programs\\Python\\Python312\\python.exe\" .\\tools\\full_ocr_batch.py --workers 2",
        "```",
        "",
        "## 한계",
        "",
        "- Tesseract 한국어는 음절 사이 공백이 흔함 → 검색·복사는 가능, 정독은 원본 병행.",
        "- 스캔본은 강제 OCR; 기출 소용량 PDF는 네이티브 텍스트 레이어 사용.",
        "",
    ]
    out = ROOT / "분석" / "OCR_진행상태.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", out)

    readme = ROOT / "tools" / "README.md"
    readme.write_text(
        """# OCR toolchain notes (UTF-8)

## Installed
- Tesseract OCR 5.4.0 (UB-Mannheim) → `C:\\Program Files\\Tesseract-OCR\\`
- Languages in workspace: `tools/tessdata/` = `kor`, `eng`, `osd`
- Set before running: `$env:TESSDATA_PREFIX = \"<Audit>\\tools\\tessdata\"`
- Python 3.12 + packages: `pymupdf`, `pytesseract`, `pillow`, `tqdm`

## Primary command (OCR txt + searchable PDF)
```powershell
cd <Audit>
$env:TESSDATA_PREFIX = \"$PWD\\tools\\tessdata\"
$py = \"$env:LOCALAPPDATA\\Programs\\Python\\Python312\\python.exe\"

# List remaining jobs
& $py .\\tools\\full_ocr_batch.py --list

# Run (2–3 parallel PDFs). Resumes mid-file via `_parts_*` folders.
& $py .\\tools\\full_ocr_batch.py --workers 2 --dpi 160

# Refresh status markdown
& $py .\\tools\\refresh_ocr_status.py
```

## Other helpers
- `force_ocr.py` — single-file OCR
- `probe_pdf_text.py` — text-layer probe
- `analyze_exams.py` — 감리 태그 / 출제빈도 분석

## Verify
```powershell
$env:TESSDATA_PREFIX = \"$PWD\\tools\\tessdata\"
& \"C:\\Program Files\\Tesseract-OCR\\tesseract.exe\" --list-langs
# expect: eng, kor, osd
```

## Outputs
- Lecture: `기본강의 교재/ocr/*.{txt,_searchable.pdf,_ocr_status.json}`
- Exams: `기출문제/ocr/*`
- Status: `분석/OCR_진행상태.md`
""",
        encoding="utf-8",
    )
    print("wrote", readme)


if __name__ == "__main__":
    main()
