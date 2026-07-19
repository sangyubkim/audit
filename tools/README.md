# OCR toolchain notes (UTF-8)

## Installed
- Tesseract OCR 5.4.0 (UB-Mannheim) → `C:\Program Files\Tesseract-OCR\`
- Languages in workspace: `tools/tessdata/` = `kor`, `eng`, `osd`
- Set before running: `$env:TESSDATA_PREFIX = "<Audit>\tools\tessdata"`
- Python 3.12 + packages: `pymupdf`, `pytesseract`, `pillow`, `tqdm`

## Primary command (OCR txt + searchable PDF)
```powershell
cd <Audit>
$env:TESSDATA_PREFIX = "$PWD\tools\tessdata"
$py = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"

# List remaining jobs
& $py .\tools\full_ocr_batch.py --list

# Run (2–3 parallel PDFs). Resumes mid-file via `_parts_*` folders.
& $py .\tools\full_ocr_batch.py --workers 2 --dpi 160

# Refresh status markdown
& $py .\tools\refresh_ocr_status.py
```

## Other helpers
- `force_ocr.py` — single-file OCR
- `probe_pdf_text.py` — text-layer probe
- `analyze_exams.py` — 감리 태그 / 출제빈도 분석

## Verify
```powershell
$env:TESSDATA_PREFIX = "$PWD\tools\tessdata"
& "C:\Program Files\Tesseract-OCR\tesseract.exe" --list-langs
# expect: eng, kor, osd
```

## Outputs
- Lecture: `기본강의 교재/ocr/*.{txt,_searchable.pdf,_ocr_status.json}`
- Exams: `기출문제/ocr/*`
- Status: `분석/OCR_진행상태.md`
