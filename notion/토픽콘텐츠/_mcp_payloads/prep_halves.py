"""Emit MCP create-pages args as separate small JSON files per subject (from create_pages)."""
import json
import pathlib
from collections import OrderedDict

base = pathlib.Path(r"C:\Users\박기쁨\Desktop\workspace\Audit\notion\토픽콘텐츠")
m = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
out = base / "_mcp_payloads"
ascii_map = {
    "소프트웨어공학": "se",
    "시스템구조": "sys",
    "데이터베이스": "db",
    "보안": "sec",
    "감리및사업관리": "audit",
}
# only non-SE remaining
skip_subjects = {"소프트웨어공학"}
groups = OrderedDict()
for it in m["create_pages"]:
    if it["subject"] in skip_subjects:
        continue
    groups.setdefault(it["subject"], []).append(it)

results = {"created_se": [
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
], "pending_subjects": {}}

for subj, items in groups.items():
    # split into halves for MCP size
    mid = (len(items) + 1) // 2
    for part, chunk in enumerate([items[:mid], items[mid:]]):
        if not chunk:
            continue
        pages = [
            {
                "properties": {"title": it["title"]},
                "content": it["notion_markdown"],
                "icon": "📖",
            }
            for it in chunk
        ]
        payload = {
            "parent": {"page_id": chunk[0]["parent_page_id"], "type": "page_id"},
            "pages": pages,
            "allow_async": True,
        }
        name = f"half_{ascii_map[subj]}_{part}.json"
        fp = out / name
        fp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        results["pending_subjects"].setdefault(subj, []).append(
            {
                "file": name,
                "count": len(pages),
                "bytes": fp.stat().st_size,
                "titles": [p["properties"]["title"] for p in pages],
            }
        )
        print(name, len(pages), fp.stat().st_size)

(out / "progress.json").write_text(
    json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("progress written")
