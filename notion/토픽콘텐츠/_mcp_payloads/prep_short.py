import json
import pathlib
import re
from collections import OrderedDict

base = pathlib.Path(r"C:\Users\박기쁨\Desktop\workspace\Audit\notion\토픽콘텐츠")
m = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
out = base / "_mcp_payloads"


def theory_only(md: str) -> str:
    """Keep header through theory; stub exams with pointer to local md."""
    # Keep everything before "## 기출" and add short stub
    parts = re.split(r"\n## 기출[^\n]*\n", md, maxsplit=1)
    head = parts[0].rstrip()
    stub = (
        "\n\n## 기출 본문 (토픽 매칭)\n"
        "_상세 기출 본문은 로컬 md / 아래 전체본 업데이트로 보충._\n\n"
        "## 변형 연습 / 오답 메모\n- 유사문항·정답·오답사유·복습일:\n"
    )
    return head + stub


ascii_map = {
    "소프트웨어공학": "se",
    "시스템구조": "sys",
    "데이터베이스": "db",
    "보안": "sec",
    "감리및사업관리": "audit",
}
groups = OrderedDict()
for it in m["create_pages"]:
    if it["subject"] == "소프트웨어공학":
        continue
    groups.setdefault(it["subject"], []).append(it)

for subj, items in groups.items():
    pages = []
    full_pages = []
    for it in items:
        short = theory_only(it["notion_markdown"])
        pages.append(
            {
                "properties": {"title": it["title"]},
                "content": short,
                "icon": "📖",
            }
        )
        full_pages.append(
            {
                "title": it["title"],
                "content": it["notion_markdown"],
                "parent_page_id": it["parent_page_id"],
            }
        )
    payload = {
        "parent": {"page_id": items[0]["parent_page_id"], "type": "page_id"},
        "pages": pages,
        "allow_async": True,
    }
    fp = out / f"short_{ascii_map[subj]}.json"
    fp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    (out / f"fulltext_{ascii_map[subj]}.json").write_text(
        json.dumps(full_pages, ensure_ascii=False), encoding="utf-8"
    )
    avg = sum(len(p["content"]) for p in pages) // len(pages)
    print(subj, len(pages), fp.stat().st_size, "avg_short", avg)
