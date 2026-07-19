# OCR / 텍스트 추출 진행 상태

- 갱신: 2026-07-19T04:55:41+09:00
- 엔진: Tesseract 5.4 + `kor`/`eng` (`tools/tessdata`, env `TESSDATA_PREFIX`)
- PDF 도구: PyMuPDF + Tesseract CLI (`tools/full_ocr_batch.py`)

## 요약

- 기본강의: txt 18/18 · searchable PDF 18/18
- 기출문제: txt 12/12 · searchable PDF 12/12

## 기본강의 교재

- [skip] `2025년 감리기출문제(1).pdf` — 기출문제 폴더 OCR로 대체
- [skip] `2025년 감리기출문제(2).pdf` — 기출문제 폴더 OCR로 대체
- [x] `2026_DB(1).pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=162/162 hangul=39029
- [x] `2026_DB(2).pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=170/170 hangul=51300
- [x] `2026_SQL.pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=158/158 hangul=24797
- [x] `2026_감리(1).pdf` txt=True pdf=True method=`overlay_existing_ocr_txt+images` pages=154/154 hangul=87664
- [x] `2026_감리(2).pdf` txt=True pdf=True method=`overlay_existing_ocr_txt+images` pages=144/144 hangul=87617
- [x] `2026_보안_1.pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=138/138 hangul=35971
- [x] `2026_보안_2.pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=122/122 hangul=42447
- [x] `2026_사업관리(1).pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=174/174 hangul=50218
- [x] `2026_사업관리(2).pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=174/174 hangul=61579
- [x] `2026_소프트웨어공학1(1).pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=186/186 hangul=57748
- [x] `2026_소프트웨어공학1(2).pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=130/130 hangul=34756
- [x] `2026_소프트웨어공학2(1).pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=136/136 hangul=41743
- [x] `2026_소프트웨어공학2(2).pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=118/118 hangul=35119
- [x] `2026_시스템구조1(1).pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=144/144 hangul=39710
- [x] `2026_시스템구조1(2).pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=122/122 hangul=36565
- [x] `2026_시스템구조2(1).pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=142/142 hangul=52781
- [x] `2026_시스템구조2(2).pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=112/112 hangul=37767
- [x] `2026_시스템구조2(3).pdf` txt=True pdf=True method=`tesseract_cli_kor+eng_pdf+txt` pages=92/92 hangul=28243

## 기출문제

- [x] `2016년(제17회) 정보시스템 감리사 필기시험 문제 및 답안.pdf` txt=True pdf=True method=`pymupdf_text_extract_quality_ok` pages=27/27 hangul=16305
- [x] `2017년(제18회) 정보시스템 감리사 필기시험 문제.pdf` txt=True pdf=True method=`pymupdf_text_extract_quality_ok` pages=23/23 hangul=14188
- [x] `2018년(제19회)정보시스템 감리사 필기시험 문제.pdf` txt=True pdf=True method=`pymupdf_text_extract_quality_ok` pages=22/22 hangul=16041
- [x] `2019년(제20회)정보시스템 감리사 필기시험 문제.pdf` txt=True pdf=True method=`pymupdf_text_extract_quality_ok` pages=23/23 hangul=16604
- [x] `2020년(제21회) 정보시스템 감리사 필기시험 문제.pdf` txt=True pdf=True method=`pymupdf_text_extract_quality_ok` pages=23/23 hangul=15954
- [x] `2021년(제22회) 정보시스템 감리사 필기시험 문제.pdf` txt=True pdf=True method=`pymupdf_text_extract_quality_ok` pages=25/25 hangul=16915
- [x] `2022년(제23회) 정보시스템 감리사 필기시험 문제지.pdf` txt=True pdf=True method=`pymupdf_text_extract_quality_ok` pages=24/24 hangul=16146
- [x] `2023년(제23회) 정보시스템 감리사 필기시험 문제지.pdf` txt=True pdf=True method=`pymupdf_text_extract_quality_ok` pages=22/22 hangul=15149
- [x] `2024년(제25회) 감리사 자격검정 필기시험 문제-A형 (1).pdf` txt=True pdf=True method=`pymupdf_text_extract_quality_ok` pages=21/21 hangul=14438
- [x] `2025년 감리기출문제1.pdf` txt=True pdf=True method=`overlay_existing_ocr_txt+images` pages=142/142 hangul=46955
- [x] `2025년 감리기출문제2.pdf` txt=True pdf=True method=`overlay_existing_ocr_txt+images` pages=114/114 hangul=35719
- [x] `2025년 감리사 자격검정 필기시험 문제-A형(답제거).pdf` txt=True pdf=True method=`pymupdf_text_extract_quality_ok` pages=22/22 hangul=15334

## 사용법

```powershell
$env:TESSDATA_PREFIX = "$PWD\tools\tessdata"
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" .\tools\full_ocr_batch.py --workers 2
```

## 한계

- Tesseract 한국어는 음절 사이 공백이 흔함 → 검색·복사는 가능, 정독은 원본 병행.
- 스캔본은 강제 OCR; 기출 소용량 PDF는 네이티브 텍스트 레이어 사용.
