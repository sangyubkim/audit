# -*- coding: utf-8 -*-
"""Write OCR status document reflecting current workspace state."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def hangul_in_sample(path: Path, n: int = 5000) -> int:
    if not path.exists():
        return 0
    t = path.read_text(encoding="utf-8", errors="replace")[:n]
    return len(re.findall(r"[\uac00-\ud7a3]", t))


def main() -> None:
    analysis = ROOT / "분석"
    analysis.mkdir(exist_ok=True)

    lines = [
        "# OCR / 텍스트 추출 진행 상태",
        "",
        f"- 갱신: {datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds')}",
        "- 엔진: Tesseract 5.4 + `kor`/`eng` (`tools/tessdata`, env `TESSDATA_PREFIX`)",
        "- PDF 도구: PyMuPDF + pytesseract",
        "",
        "## 핵심 발견",
        "",
        "- 많은 스캔 교재 PDF에 **깨진 텍스트 레이어**가 있음 (글자 수는 많지만 한글이 읽히지 않음).",
        "- Hangul 밀도 검사 통과 시에만 네이티브 추출을 채택. 실패 시 `--force-ocr`.",
        "- 기출 **2016~2025 A형(소용량 PDF)** 은 네이티브 텍스트 양호 → 추출 완료.",
        "",
        "## Priority 1 — 2026 감리 교재",
        "",
    ]

    lecture_ocr = None
    exam_ocr = None
    for d in ROOT.iterdir():
        if not d.is_dir():
            continue
        if (d / "ocr").exists() and any(p.name.startswith("2026_") for p in d.glob("*.pdf")):
            lecture_ocr = d / "ocr"
        if (d / "ocr").exists() and any("2016" in p.name for p in d.glob("*.pdf")):
            exam_ocr = d / "ocr"

    if lecture_ocr:
        for name in ["2026_감리(1)", "2026_감리(2)"]:
            # find by size heuristic files
            pass
        for p in sorted(lecture_ocr.glob("2026_*.txt")):
            if p.stat().st_size < 1000:
                continue
            # identify gamri by matching status json method
            st = lecture_ocr / f"{p.stem}_ocr_status.json"
            method = "?"
            pages = "?"
            success = "?"
            if st.exists():
                meta = json.loads(st.read_text(encoding="utf-8"))
                method = meta.get("method", "?")
                pages = f"{meta.get('pages_ocrd')}/{meta.get('pages_total')}"
                success = meta.get("success")
            h = hangul_in_sample(p)
            # only list large gamri-related: status says tesseract or name contains - we list all 2026 with force or big hangul after ocr
            if "tesseract" in str(method) or h > 800 or "감리" in p.name:
                lines.append(
                    f"- `{p.name}`: method=`{method}`, pages={pages}, success={success}, "
                    f"hangul_in_5k={h}, bytes={p.stat().st_size}"
                )

    lines += [
        "",
        "## Priority 2 — 기출 2023~2025",
        "",
    ]
    if exam_ocr:
        for p in sorted(exam_ocr.glob("*.txt")):
            y = None
            for yy in range(2023, 2026):
                if str(yy) in p.name:
                    y = yy
                    break
            if y is None:
                continue
            st = exam_ocr / f"{p.stem}_ocr_status.json"
            method = "extract"
            if st.exists():
                method = json.loads(st.read_text(encoding="utf-8")).get("method", method)
            h = hangul_in_sample(p)
            ok = "OK" if h >= 1000 else "WEAK/OCR필요"
            lines.append(f"- `{p.name}`: {ok}, hangul_in_5k={h}, method=`{method}`")

    lines += [
        "",
        "## Priority 3 — 기타 기본강의 교재 (잔여 큐)",
        "",
        "아래는 **강제 OCR 대기열**입니다 (깨진 텍스트 레이어 가능성 높음).",
        "",
    ]
    for d in ROOT.iterdir():
        if not d.is_dir():
            continue
        pdfs = [p for p in d.glob("2026_*.pdf")]
        if not pdfs:
            continue
        for p in sorted(pdfs):
            # skip if already good ocr txt with tesseract
            txt = d / "ocr" / f"{p.stem}.txt"
            st = d / "ocr" / f"{p.stem}_ocr_status.json"
            done = False
            if st.exists():
                meta = json.loads(st.read_text(encoding="utf-8"))
                if "tesseract" in meta.get("method", "") and meta.get("success"):
                    done = True
            if done:
                lines.append(f"- [x] `{p.name}` OCR 완료")
            elif p.stat().st_size > 80_000_000:
                lines.append(f"- [~] `{p.name}` Priority1 진행중/완료 확인")
            else:
                lines.append(f"- [ ] `{p.name}` (pages/size 대용량 — 잔여)")

    # system structure needing OCR from probe
    probe = ROOT / "tools" / "pdf_text_probe.json"
    if probe.exists():
        data = json.loads(probe.read_text(encoding="utf-8"))
        need = [r for r in data if r.get("needs_ocr")]
        if need:
            lines += ["", "### Probe상 네이티브 추출 실패(avg chars≈0)", ""]
            for r in need:
                lines.append(f"- `{r.get('name')}` pages={r.get('pages')}")

    lines += [
        "",
        "## 산출물 위치",
        "",
        "- 교재 OCR: `기본강의 교재/ocr/`",
        "- 기출 OCR: `기출문제/ocr/`",
        "- 분석 A/B: `분석/`",
        "- 스크립트: `tools/force_ocr.py`, `tools/batch_priority_ocr.py`, `tools/analyze_exams.py`",
        "",
        "## 미완 / 한계",
        "",
        "- Priority1~2 searchable PDF(`*_searchable.pdf`)는 속도 위해 **txt 우선**; PDF 임베딩은 `force_ocr.py`에서 `--skip-pdf` 없이 재실행.",
        "- Tesseract 한국어는 음절 사이 공백이 흔함 → 검색·태깅용, 정독은 원본 병행.",
        "- 분석 A 법규 태그는 키워드 기반 best-effort (조문 번호 정밀 매칭 아님).",
        "",
    ]
    out = analysis / "OCR_진행상태.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
