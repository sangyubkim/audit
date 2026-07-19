# -*- coding: utf-8 -*-
"""Emit update payloads as separate JSON files for MCP calls."""
import json
import os

base = os.path.dirname(os.path.abspath(__file__))
out_dir = os.path.join(base, "_mcp_payloads")
os.makedirs(out_dir, exist_ok=True)

# Updates
n = 0
for i in range(6):
    with open(os.path.join(base, f"update_{i:02d}.json"), encoding="utf-8") as fh:
        items = json.load(fh)
    for item in items:
        payload = {
            "page_id": item["page_id"],
            "command": "replace_content",
            "new_str": item["notion_markdown"],
            "allow_async": True,
        }
        path = os.path.join(out_dir, f"upd_{n:02d}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False)
        n += 1
print(f"wrote {n} update payloads to {out_dir}")

# Creates - dump titles for dedupe
for name in ["소프트웨어공학", "시스템구조", "데이터베이스", "보안", "감리및사업관리"]:
    with open(os.path.join(base, f"mcp_create_{name}.json"), encoding="utf-8") as fh:
        j = json.load(fh)
    titles = [p["properties"]["title"] for p in j["pages"]]
    print(f"{name}: {titles}")
