import json
import pathlib
from collections import OrderedDict

base = pathlib.Path(r"C:\Users\박기쁨\Desktop\workspace\Audit\notion\토픽콘텐츠")
m = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
out = base / "_mcp_payloads"
created_titles = {
    "7. 소프트웨어아키텍처",
    "8. 성숙도모델(CMMI/SPICE/SP)",
    "9. 객체지향개념",
    "10. SDLC/개발프로세스",
}
ascii_map = {
    "소프트웨어공학": "se",
    "시스템구조": "sys",
    "데이터베이스": "db",
    "보안": "sec",
    "감리및사업관리": "audit",
}
groups = OrderedDict()
for it in m["create_pages"]:
    if it["title"] in created_titles:
        continue
    groups.setdefault(it["subject"], []).append(it)

for subj, items in groups.items():
    pages = [
        {
            "properties": {"title": it["title"]},
            "content": it["notion_markdown"],
            "icon": "📖",
        }
        for it in items
    ]
    payload = {
        "parent": {"page_id": items[0]["parent_page_id"], "type": "page_id"},
        "pages": pages,
        "allow_async": True,
    }
    fp = out / f"cp_{ascii_map[subj]}.json"
    fp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    avg = sum(len(p["content"]) for p in pages) // len(pages)
    print(f"{subj}\t{len(pages)}\t{fp.stat().st_size}\tavg={avg}")

print("done")
