# -*- coding: utf-8 -*-
"""Parse exam texts -> Analysis A (감리 tags) + Analysis B (frequency map)."""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SUBJECT_ALIASES = {
    "감리 및 사업관리": "감리및사업관리",
    "감리및사업관리": "감리및사업관리",
    "소프트웨어공학": "소프트웨어공학",
    "데이터베이스": "데이터베이스",
    "시스템구조": "시스템구조",
    "보안": "보안",
}

# Keywords for topic / 법규 tagging (감리-focused)
LAW_PATTERNS = [
    (r"전자정부법\s*시행령?", "전자정부법/시행령"),
    (r"전자정부법", "전자정부법"),
    (r"정보시스템\s*감리기준", "정보시스템 감리기준"),
    (r"감리\s*수행\s*가이드", "정보시스템 감리 수행가이드"),
    (r"감리기준", "정보시스템 감리기준"),
    (r"소프트웨어진흥법", "소프트웨어진흥법"),
    (r"소프트웨어\s*사업\s*계약\s*및\s*관리감독", "SW사업계약및관리감독지침"),
    (r"용역계약일반조건", "용역계약일반조건"),
    (r"국가계약법", "국가계약법"),
    (r"SW사업\s*대가산정", "SW사업 대가산정 가이드"),
    (r"대가산정\s*가이드", "SW사업 대가산정 가이드"),
    (r"공공데이터(?:베이스)?\s*표준화", "공공DB표준화지침"),
    (r"공공데이터\s*관리지침", "공공데이터관리지침"),
    (r"전자정부\s*성과관리", "전자정부성과관리지침"),
    (r"소프트웨어\s*프로세스\s*품질인증", "SP인증 지침"),
    (r"인공지능\s*학습용\s*데이터", "AI학습용데이터 품질관리 가이드"),
    (r"초거대\s*AI", "공공부문 초거대AI 가이드"),
    (r"지능정보기술\s*감리", "지능정보기술 감리 실무 가이드"),
    (r"CBD\s*SW개발", "CBD SW개발 표준 산출물 가이드"),
    (r"ISP[·\.]?ISMP", "ISP·ISMP 공통가이드"),
    (r"개인정보", "개인정보보호 관련"),
    (r"정보통신망", "정보통신망법 관련"),
    (r"클라우드", "클라우드 관련 기준"),
    (r"적정\s*사업기간", "SW 적정 사업기간 산정 기준"),
]

TOPIC_PATTERNS = [
    (r"획득가치|Earned\s*Value|EV\b|CPI|SPI", "프로젝트성과/EVM"),
    (r"WBS|작업분류체계|작업패키지", "WBS/범위관리"),
    (r"애자일|agile|스크럼|스프린트", "애자일/반복개발"),
    (r"생애주기|life\s*cycle|예측형|점증적|반복적", "프로젝트 생애주기"),
    (r"공정압축|fast\s*tracking|crashing|일정\s*단축", "일정단축기법"),
    (r"감리대가|기본감리비|난이도계수", "감리대가산정"),
    (r"과업이행|부적합\s*판정", "과업이행점검"),
    (r"감리법인|감리원\s*등록|행정처분", "감리법인/자격·처분"),
    (r"요구분석|유스케이스|점검항목", "감리시점/점검항목"),
    (r"장애\s*대응|장애예방", "장애대응/운영"),
    (r"기능점수|FP\b", "기능점수/대가"),
    (r"PMBOK|성과영역", "PMBOK/성과영역"),
    (r"팀\s*발달|Tuckman|교차기능", "팀/조직"),
    (r"지식재산권|IPR", "지식재산권"),
    (r"과업변경|과업심의", "과업변경/심의"),
    (r"품질관리|라벨링|비식별", "데이터품질/AI"),
    (r"운영성과|통폐합", "정보시스템 운영성과"),
]


def find_analysis_dir() -> Path:
    for p in ROOT.iterdir():
        if p.is_dir() and not list(p.glob("*.pdf")):
            # prefer empty-ish analysis folder created earlier
            kids = list(p.iterdir())
            if p.name not in ("tools",) and "ocr" not in p.name.lower():
                # 분석 folder typically has few/no template subdirs
                if not any(c.name.startswith("_") for c in kids):
                    if not kids or all(c.suffix in (".json", ".md", ".csv") or c.is_file() for c in kids):
                        return p
    # fallback: find by checking sibling of tools that we know
    for p in ROOT.iterdir():
        if p.is_dir() and p.name.encode("utf-8") and len(p.name) <= 4 and not list(p.glob("*.pdf")):
            # Korean short names: 분석, 취약점, 중요도, 매핑
            pass
    out = ROOT / "분석"
    out.mkdir(exist_ok=True)
    return out


def find_exam_ocr() -> Path:
    for d in ROOT.iterdir():
        if d.is_dir() and (d / "ocr").exists():
            if any("2023" in p.name for p in (d / "ocr").glob("*.txt")):
                return d / "ocr"
    raise SystemExit("exam ocr dir not found")


def split_subjects(text: str) -> list[tuple[str, str]]:
    """Return list of (subject, chunk). Match section titles, not inline mentions."""
    # Actual headers (after page markers): 감리 및 사업관리 / 소프트웨어 공학 /
    # 데이터베이스 / 시스템 구조 / 보  안
    header_re = re.compile(
        r"(?m)^(?:\s*-\s*\d+\s*-\s*\n)?\s*"
        r"(감리\s*및\s*사업관리|소프트웨어\s*공학|데이터베이스|시스템\s*구조|보\s*안)\s*$"
    )
    name_map = {
        "감리및사업관리": "감리및사업관리",
        "소프트웨어공학": "소프트웨어공학",
        "데이터베이스": "데이터베이스",
        "시스템구조": "시스템구조",
        "보안": "보안",
    }
    matches = []
    for m in header_re.finditer(text):
        raw = re.sub(r"\s+", "", m.group(1))
        name = name_map.get(raw, raw)
        matches.append((m.start(), name))
    if not matches:
        m = re.search(r"감리\s*및\s*사업관리", text)
        if m:
            return [("감리및사업관리", text[m.start() :])]
        return [("미분류", text)]
    cleaned = []
    for pos, name in matches:
        if cleaned and cleaned[-1][1] == name and pos - cleaned[-1][0] < 80:
            continue
        cleaned.append((pos, name))
    chunks = []
    for i, (pos, name) in enumerate(cleaned):
        end = cleaned[i + 1][0] if i + 1 < len(cleaned) else len(text)
        chunks.append((name, text[pos:end]))
    return chunks


def parse_questions(chunk: str) -> list[tuple[int, str]]:
    # Match question numbers 1..999 at line starts
    parts = re.split(r"(?m)^\s*(\d{1,3})\.\s+", chunk)
    qs = []
    if len(parts) < 3:
        return qs
    for i in range(1, len(parts), 2):
        try:
            qid = int(parts[i])
        except ValueError:
            continue
        body = parts[i + 1] if i + 1 < len(parts) else ""
        body = body.strip()
        if len(body) < 20:
            continue
        qs.append((qid, body))
    return qs


def tag_laws(body: str) -> list[str]:
    found = []
    for pat, label in LAW_PATTERNS:
        if re.search(pat, body, re.I):
            if label not in found:
                found.append(label)
    return found


def tag_topics(body: str) -> list[str]:
    found = []
    for pat, label in TOPIC_PATTERNS:
        if re.search(pat, body, re.I):
            if label not in found:
                found.append(label)
    if not found:
        # fallback: first ~40 chars as hint
        found.append("기타/미분류")
    return found


def validity_note(year: int, laws: list[str], body: str) -> str:
    if year >= 2023:
        base = "현행(2023+) 기출 — 기본 유효로 간주"
    else:
        base = "2023년 이전 — 패턴 참고용, 법규 문항은 현행 대조 필요"
    # flag version-dated guides
    if re.search(r"20(1\d|2[0-2])\s*년", body) and year >= 2023:
        base += " | 본문에 구버전 연도 언급 가능 — 개정본 확인"
    if any("감리기준" in x or "전자정부" in x or "진흥법" in x for x in laws):
        if year < 2023:
            base += " | 법규 문항: 현행 고시/법률과 대조 필수"
        else:
            base += " | 법규 문항: 최신 고시 개정일 재확인 권장"
    return base


def year_from_name(name: str) -> int | None:
    m = re.search(r"(20\d{2})", name)
    return int(m.group(1)) if m else None


def analyze_a(ocr_dir: Path, out_dir: Path) -> list[dict]:
    rows = []
    for f in sorted(ocr_dir.glob("*.txt")):
        year = year_from_name(f.name)
        if year is None or year < 2023 or year > 2025:
            continue
        # Prefer official A-type small exams over huge scan dumps
        if "기출문제1" in f.name or "기출문제2" in f.name:
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        for subject, chunk in split_subjects(text):
            if subject != "감리및사업관리":
                continue
            for qid, body in parse_questions(chunk):
                laws = tag_laws(body)
                topics = tag_topics(body)
                preview = re.sub(r"\s+", " ", body)[:180]
                rows.append(
                    {
                        "year": year,
                        "question_id": f"{year}-감리-{qid:02d}",
                        "qnum": qid,
                        "subject": subject,
                        "topics": topics,
                        "laws": laws,
                        "still_valid_note": validity_note(year, laws, body),
                        "preview": preview,
                        "source_file": f.name,
                    }
                )
    # write md + json
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "A_감리_2023-2025_주제법규태그.json"
    md_path = out_dir / "A_감리_2023-2025_주제법규태그.md"
    json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# A. 감리(2023~2025) 주제·법규 태그",
        "",
        "> 자동 파싱+키워드 태깅 결과입니다. OCR/추출 품질·문항 경계 오류 가능. 법규는 **2023년 이후를 현행**으로 두고, 고시·가이드 개정일은 별도 확인하세요.",
        "",
        f"- 태그된 문항 수: **{len(rows)}**",
        f"- 연도: {sorted({r['year'] for r in rows})}",
        "",
        "## 연도별 요약",
        "",
    ]
    by_year = defaultdict(list)
    for r in rows:
        by_year[r["year"]].append(r)
    for y in sorted(by_year):
        law_c = Counter(l for r in by_year[y] for l in r["laws"])
        topic_c = Counter(t for r in by_year[y] for t in r["topics"] if t != "기타/미분류")
        lines.append(f"### {y}년 ({len(by_year[y])}문항)")
        lines.append("")
        lines.append("주요 법규/기준: " + (", ".join(f"{k}({v})" for k, v in law_c.most_common(8)) or "(명시적 법규 키워드 적음)"))
        lines.append("")
        lines.append("주요 주제: " + (", ".join(f"{k}({v})" for k, v in topic_c.most_common(8)) or "-"))
        lines.append("")

    lines.append("## 문항별 태그")
    lines.append("")
    lines.append("| 연도 | 문제ID | 주제 | 법규/조문키워드 | 유효성 메모 |")
    lines.append("|------|--------|------|-----------------|-------------|")
    for r in rows:
        topics = ", ".join(r["topics"])
        laws = ", ".join(r["laws"]) if r["laws"] else "-"
        note = r["still_valid_note"].replace("|", "/")
        lines.append(f"| {r['year']} | {r['question_id']} | {topics} | {laws} | {note} |")

    lines.append("")
    lines.append("## 법규 키워드 빈도 (2023~2025 합산)")
    lines.append("")
    all_laws = Counter(l for r in rows for l in r["laws"])
    for k, v in all_laws.most_common():
        lines.append(f"- {k}: {v}")
    lines.append("")
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {md_path} ({len(rows)} rows)")
    return rows


def analyze_b(ocr_dir: Path, out_dir: Path) -> None:
    """Subject frequency across years. 감리 weighted 2023+."""
    # counts[year][subject] = n_questions
    counts: dict[int, Counter] = defaultdict(Counter)
    files_used = []
    for f in sorted(ocr_dir.glob("*.txt")):
        year = year_from_name(f.name)
        if year is None:
            continue
        if "기출문제1" in f.name or "기출문제2" in f.name:
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        files_used.append(f.name)
        for subject, chunk in split_subjects(text):
            qs = parse_questions(chunk)
            counts[year][subject] += len(qs)

    years = sorted(counts)
    subjects = sorted({s for c in counts.values() for s in c})

    # Current importance: 감리 only 2023+; other subjects all years
    current = Counter()
    historical_gamri = Counter()
    for y, c in counts.items():
        for s, n in c.items():
            if s == "감리및사업관리":
                if y >= 2023:
                    current[s] += n
                else:
                    historical_gamri[s] += n
            else:
                current[s] += n
                if y < 2023:
                    historical_gamri[s] += 0  # keep structure

    out_dir.mkdir(parents=True, exist_ok=True)
    # CSV
    csv_path = out_dir / "B_과목별_출제빈도맵.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as fp:
        w = csv.writer(fp)
        w.writerow(["year", "subject", "question_count", "gamri_weight_bucket"])
        for y in years:
            for s in subjects:
                n = counts[y][s]
                bucket = "current" if (s != "감리및사업관리" or y >= 2023) else "historical"
                w.writerow([y, s, n, bucket])

    json_path = out_dir / "B_과목별_출제빈도맵.json"
    payload = {
        "by_year": {str(y): dict(counts[y]) for y in years},
        "current_importance_counts": dict(current),
        "historical_gamri_pre2023": dict(historical_gamri),
        "files_used": files_used,
        "notes": {
            "gamri_policy": "감리및사업관리는 2023+만 current importance에 합산. 이전은 historical.",
            "parsing": "과목 헤더+문항번호 정규식 기반. 경계 오차 가능.",
        },
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    md_path = out_dir / "B_과목별_출제빈도맵.md"
    lines = [
        "# B. 과목별 출제 빈도 맵",
        "",
        "## 집계 원칙",
        "",
        "- 기출문제 OCR/텍스트 추출본에서 과목 헤더·문항 번호를 파싱해 집계.",
        "- **감리및사업관리**: **2023년 이후만** ‘현재 중요도’에 합산. 그 이전은 역사적 참고.",
        "- 기타 과목: 전 연도 합산(동일 가중).",
        "",
        "## 현재 중요도 (감리=2023+)",
        "",
        "| 과목 | 문항수(가중 규칙 적용) |",
        "|------|------------------------|",
    ]
    for s, n in current.most_common():
        lines.append(f"| {s} | {n} |")

    lines += [
        "",
        "## 연도 × 과목 매트릭스",
        "",
    ]
    header = "| 연도 | " + " | ".join(subjects) + " | 합계 |"
    sep = "|------|" + "|".join(["------"] * len(subjects)) + "|------|"
    lines.append(header)
    lines.append(sep)
    for y in years:
        row = [str(y)]
        total = 0
        for s in subjects:
            n = counts[y][s]
            total += n
            cell = str(n) if n else "-"
            if s == "감리및사업관리" and y < 2023 and n:
                cell = f"{n}*"
            row.append(cell)
        row.append(str(total))
        lines.append("| " + " | ".join(row) + " |")
    lines += [
        "",
        "\\* 감리 2023년 이전 문항 — 현재 중요도 합산에서 제외(패턴 참고).",
        "",
        "## 감리 역사적 출제 (2016~2022)",
        "",
    ]
    gamri_hist = [(y, counts[y].get("감리및사업관리", 0)) for y in years if y < 2023]
    for y, n in gamri_hist:
        lines.append(f"- {y}: {n}문항")
    lines += [
        "",
        f"- 사용 파일 수: {len(files_used)}",
        f"- 상세: `{csv_path.name}`, `{json_path.name}`",
        "",
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {md_path}")


def main() -> None:
    ocr = find_exam_ocr()
    # Prefer writing into existing 분석 folder
    out = None
    for p in ROOT.iterdir():
        if p.is_dir() and p.name == "분석":
            out = p
            break
    if out is None:
        # create via pathlib — may work if filesystem OK
        out = ROOT / "분석"
        try:
            out.mkdir(exist_ok=True)
        except Exception:
            out = ROOT / "tools" / "analysis"
            out.mkdir(parents=True, exist_ok=True)
    analyze_a(ocr, out)
    analyze_b(ocr, out)


if __name__ == "__main__":
    main()
