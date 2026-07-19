import json
import pathlib

base = pathlib.Path(r"C:\Users\박기쁨\Desktop\workspace\Audit\notion")
out = base / "토픽콘텐츠" / "_mcp_payloads"

created = {
    "소프트웨어공학": [
        {"title": "7. 소프트웨어아키텍처", "url": "https://app.notion.com/p/3a1d85114ad181e8a805e9a6d5991baa"},
        {"title": "8. 성숙도모델(CMMI/SPICE/SP)", "url": "https://app.notion.com/p/3a1d85114ad181a99431ea4b3de4d83c"},
        {"title": "9. 객체지향개념", "url": "https://app.notion.com/p/3a1d85114ad1818bb958fdddc51be212"},
        {"title": "10. SDLC/개발프로세스", "url": "https://app.notion.com/p/3a1d85114ad18165bae1ca361fd87725"},
        {"title": "11. 검증·확인(V&V)", "url": "https://app.notion.com/p/3a1d85114ad1811f8addec6fb52b759b"},
        {"title": "12. 기능점수·비용산정", "url": "https://app.notion.com/p/3a1d85114ad181b58d3ec74c36b62f09"},
        {"title": "13. 요구공학/분석", "url": "https://app.notion.com/p/3a1d85114ad181f5a112eeddd030ce05"},
        {"title": "14. 형상·버전관리", "url": "https://app.notion.com/p/3a1d85114ad1818fa755c9143ef450e1"},
        {"title": "15. 유지보수", "url": "https://app.notion.com/p/3a1d85114ad181a1a670f88202cb012e"},
        {"title": "16. 구현·리팩토링·CASE", "url": "https://app.notion.com/p/3a1d85114ad181538cf4c1adc01e2981"},
    ],
    "시스템구조": [
        {"title": "103. 네트워크응용(DNS/웹/메일)", "url": "https://app.notion.com/p/3a1d85114ad1811297daceb39beee025"},
        {"title": "106. 서버·스토리지·백업", "url": "https://app.notion.com/p/3a1d85114ad181999f7fcafa91af4245"},
        {"title": "109. 웹·분산처리", "url": "https://app.notion.com/p/3a1d85114ad18147aa1af33e3c460571"},
        {"title": "110. 이동통신·IoT/USN", "url": "https://app.notion.com/p/3a1d85114ad1816baa0af43b940627c3"},
        {"title": "111. 시스템표준·TA/가이드", "url": "https://app.notion.com/p/3a1d85114ad181c3b380d0fb6322fca7"},
        {"title": "112. 운영체제·프로세스", "url": "https://app.notion.com/p/3a1d85114ad1819db95cf142b009cb35"},
        {"title": "113. AI·신기술(블록체인 등)", "url": "https://app.notion.com/p/3a1d85114ad18153a6e6d26faed4d974"},
        {"title": "114. 입출력·버스", "url": "https://app.notion.com/p/3a1d85114ad18100901feb4c015df884"},
        {"title": "115. 벤치마크·용량산정", "url": "https://app.notion.com/p/3a1d85114ad181179e41fb2e20c3bcb7"},
        {"title": "116. 정보시스템·프로그래밍환경", "url": "https://app.notion.com/p/3a1d85114ad181d6ac26dc6e6c4ceb6f"},
    ],
    "데이터베이스": [
        {"title": "206. 관계대수·관계해석", "url": "https://app.notion.com/p/3a1d85114ad181fda66fca97a0730ec6"},
        {"title": "208. 무결성·키·제약조건", "url": "https://app.notion.com/p/3a1d85114ad1818abc44e6393abf8420"},
        {"title": "209. DB기초·DBMS·스키마", "url": "https://app.notion.com/p/3a1d85114ad181008ebcde2fa11e7551"},
        {"title": "210. 백업·회복·로그", "url": "https://app.notion.com/p/3a1d85114ad1816ca791da5d66859406"},
        {"title": "211. 저장구조·해싱·파일", "url": "https://app.notion.com/p/3a1d85114ad18161bc5fe305f2b337b4"},
        {"title": "212. PL/SQL·프로시저", "url": "https://app.notion.com/p/3a1d85114ad18138b6b8d99e7c00c185"},
        {"title": "213. DW·마이닝·정보검색", "url": "https://app.notion.com/p/3a1d85114ad181d1aabed5ec2e01c991"},
        {"title": "214. NoSQL·분산DB·빅데이터", "url": "https://app.notion.com/p/3a1d85114ad181c8b5aaf32d4e304854"},
        {"title": "215. DB보안·접근통제", "url": "https://app.notion.com/p/3a1d85114ad181f48f82ccb1db81fd98"},
        {"title": "216. 파티션·반정규화", "url": "https://app.notion.com/p/3a1d85114ad18121b85ee97f03d1014e"},
    ],
    "보안": [
        {"title": "306. 사이버공격·DoS·악성코드", "url": "https://app.notion.com/p/3a1d85114ad181baaafad4c8279f2d1b"},
        {"title": "307. 인증(SSO/IAM/Kerberos)", "url": "https://app.notion.com/p/3a1d85114ad1815aafd7c0daf93b37ba"},
        {"title": "308. 접근통제모델", "url": "https://app.notion.com/p/3a1d85114ad181fc8462faa7bc5bdee1"},
        {"title": "310. 개인정보보호·법령", "url": "https://app.notion.com/p/3a1d85114ad1816590e9fba432d9857d"},
        {"title": "311. 개발보안·시큐어코딩", "url": "https://app.notion.com/p/3a1d85114ad181ac8fe6e4ea4919d8b0"},
        {"title": "312. 시스템·OS보안", "url": "https://app.notion.com/p/3a1d85114ad181a2b4d5ec100626dbab"},
        {"title": "313. 클라우드·모바일보안", "url": "https://app.notion.com/p/3a1d85114ad1818f922ec5a26af4c23f"},
        {"title": "314. 무선네트워크보안", "url": "https://app.notion.com/p/3a1d85114ad181cc8f73c3e745594ba2"},
        {"title": "315. 위험관리·BCP/DRS", "url": "https://app.notion.com/p/3a1d85114ad181108855f6fc90467fbe"},
        {"title": "316. 포렌식·APT·침해대응", "url": "https://app.notion.com/p/3a1d85114ad181de9fd0e32efd9a575c"},
    ],
    "감리및사업관리": [
        {"title": "507. 프로젝트 생애주기", "url": "https://app.notion.com/p/3a1d85114ad181a5b576f5f5a73797e4"},
        {"title": "508. 팀/조직", "url": "https://app.notion.com/p/3a1d85114ad1817396f8fbdf5826eb9b"},
        {"title": "509. 데이터품질/AI", "url": "https://app.notion.com/p/3a1d85114ad1815cab91fe01c2bd7cbf"},
        {"title": "510. 지식재산권", "url": "https://app.notion.com/p/3a1d85114ad1812e84e0dd1b7e6c2734"},
        {"title": "511. 감리대가산정", "url": "https://app.notion.com/p/3a1d85114ad181a7b145cae7b49ade9d"},
        {"title": "512. 애자일/반복개발", "url": "https://app.notion.com/p/3a1d85114ad181228a48fe65b2ff84e6"},
        {"title": "513. 일정단축기법", "url": "https://app.notion.com/p/3a1d85114ad1812db40df5aa5237a37b"},
        {"title": "514. PMBOK/성과영역", "url": "https://app.notion.com/p/3a1d85114ad181eab0f1e00e8043996f"},
        {"title": "515. 과업이행점검", "url": "https://app.notion.com/p/3a1d85114ad181fbab23deab1313a59a"},
        {"title": "516. 장애대응/운영", "url": "https://app.notion.com/p/3a1d85114ad181358a44e0864c6b1657"},
        {"title": "517. 정보시스템 운영성과", "url": "https://app.notion.com/p/3a1d85114ad18167b724cd90da3b7a55"},
        {"title": "518. 기타/미분류", "url": "https://app.notion.com/p/3a1d85114ad1819f9485e314cff898df"},
    ],
}

(out / "all_created.json").write_text(
    json.dumps(created, ensure_ascii=False, indent=2), encoding="utf-8"
)

# Append section to Notion_URL.md
url_md = base / "Notion_URL.md"
text = url_md.read_text(encoding="utf-8")
section = "\n## 토픽 학습본문 (자동생성)\n\n"
section += "과목 허브 하위 토픽 페이지(이론 요약 + 기출 본문). 총 **52**페이지.\n\n"
order = ["소프트웨어공학", "시스템구조", "데이터베이스", "보안", "감리및사업관리"]
labels = {
    "소프트웨어공학": "소프트웨어공학 (10)",
    "시스템구조": "시스템구조 (10)",
    "데이터베이스": "데이터베이스 (10)",
    "보안": "보안 (10)",
    "감리및사업관리": "감리및사업관리 (12)",
}
for subj in order:
    section += f"### {labels[subj]}\n\n"
    section += "| 토픽 | URL |\n|------|-----|\n"
    for p in created[subj]:
        section += f"| {p['title']} | {p['url']} |\n"
    section += "\n"

if "## 토픽 학습본문 (자동생성)" in text:
    # replace existing section through EOF or next ## at same level after it
    idx = text.index("## 토픽 학습본문 (자동생성)")
    text = text[:idx].rstrip() + "\n" + section
else:
    text = text.rstrip() + "\n" + section

url_md.write_text(text, encoding="utf-8")
print("Notion_URL.md updated, total", sum(len(v) for v in created.values()))

# Update hub briefly
hub = base / "00_허브.md"
hub_text = hub.read_text(encoding="utf-8")
note = (
    "\n> **토픽 학습본문:** Notion에서 이론요약+기출본문으로 바로 공부 가능. "
    "교재 정독은 searchable PDF 병행.\n"
)
if "토픽 학습본문:" not in hub_text:
    # insert after learning order blockquote
    marker = "> **감리 법규:** 2023년 이후만 현행 가중.\n"
    if marker in hub_text:
        hub_text = hub_text.replace(marker, marker + note)
    else:
        hub_text = note + hub_text
    hub.write_text(hub_text, encoding="utf-8")
    print("00_허브.md updated")
else:
    print("00_허브.md already has note")

# Prepare replace jobs: map title -> (page_id, full create_pages content)
m = json.loads((base / "토픽콘텐츠" / "manifest.json").read_text(encoding="utf-8"))
title_to_md = {it["title"]: it["notion_markdown"] for it in m["create_pages"]}
# flatten created with ids from urls
replace_jobs = []
for subj, pages in created.items():
    for p in pages:
        md = title_to_md.get(p["title"])
        if not md:
            continue
        page_id = p["url"].rstrip("/").split("/")[-1]
        replace_jobs.append(
            {
                "page_id": page_id,
                "title": p["title"],
                "subject": subj,
                "content_len": len(md),
            }
        )
(out / "replace_jobs.json").write_text(
    json.dumps(replace_jobs, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("replace_jobs", len(replace_jobs))
