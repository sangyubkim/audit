import json
import pathlib
from collections import OrderedDict

base = pathlib.Path(r"C:\Users\박기쁨\Desktop\workspace\Audit\notion\토픽콘텐츠")
out = base / "_mcp_payloads" / "cp_pages"
out.mkdir(parents=True, exist_ok=True)
m = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
created_titles = {
    "7. 소프트웨어아키텍처",
    "8. 성숙도모델(CMMI/SPICE/SP)",
    "9. 객체지향개념",
    "10. SDLC/개발프로세스",
    # 11-16 are being created abbreviated; will replace later
}
ascii_map = {
    "소프트웨어공학": "se",
    "시스템구조": "sys",
    "데이터베이스": "db",
    "보안": "sec",
    "감리및사업관리": "audit",
}
idx = 0
meta = []
for it in m["create_pages"]:
    if it["title"] in created_titles:
        continue
    key = ascii_map[it["subject"]]
    payload = {
        "parent": {"page_id": it["parent_page_id"], "type": "page_id"},
        "pages": [
            {
                "properties": {"title": it["title"]},
                "content": it["notion_markdown"],
                "icon": "📖",
            }
        ],
        "allow_async": True,
    }
    fp = out / f"{key}_{idx:02d}.json"
    fp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    meta.append(
        {
            "file": fp.name,
            "title": it["title"],
            "subject": it["subject"],
            "bytes": fp.stat().st_size,
            "parent": it["parent_page_id"],
        }
    )
    idx += 1

(base / "_mcp_payloads" / "cp_pages_meta.json").write_text(
    json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("pages", len(meta), "max_bytes", max(x["bytes"] for x in meta))
# also subject batches for one-call-per-subject with FULL create_pages text
groups = OrderedDict()
for it in m["create_pages"]:
    if it["title"] in created_titles:
        continue
    # skip SE 11-16 titles that may already be queued
    if it["subject"] == "소프트웨어공학" and it["title"].startswith(
        ("11.", "12.", "13.", "14.", "15.", "16.")
    ):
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
    fp = base / "_mcp_payloads" / f"fullsubj_{ascii_map[subj]}.json"
    fp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    print("fullsubj", subj, len(pages), fp.stat().st_size)
