# -*- coding: utf-8 -*-
import json
import os

base = os.path.dirname(os.path.abspath(__file__))

print("=== UPDATES ===")
all_updates = []
for i in range(6):
    f = os.path.join(base, f"update_{i:02d}.json")
    with open(f, encoding="utf-8") as fh:
        j = json.load(fh)
    print(f"update_{i:02d}: {len(j)} items")
    for item in j:
        md = item.get("notion_markdown", "")
        print(f"  {item['page_id']} len={len(md)}")
        all_updates.append(item)
print(f"TOTAL updates: {len(all_updates)}")

# UML specifically
uml = "3a1d85114ad181df86d2da1e32881683"
for item in all_updates:
    if item["page_id"].replace("-", "") == uml.replace("-", ""):
        print(f"UML found, markdown starts: {item['notion_markdown'][:200]!r}")
        print(f"UML markdown len: {len(item['notion_markdown'])}")

print("\n=== CREATES ===")
for name in ["소프트웨어공학", "시스템구조", "데이터베이스", "보안", "감리및사업관리"]:
    f = os.path.join(base, f"mcp_create_{name}.json")
    with open(f, encoding="utf-8") as fh:
        j = json.load(fh)
    pages = j.get("pages", [])
    parent = j.get("parent")
    print(f"mcp_create_{name}: pages={len(pages)} parent={parent} allow_async={j.get('allow_async')}")
    for p in pages:
        title = p.get("properties", {}).get("title", "?")
        clen = len(p.get("content", ""))
        print(f"  {title} content_len={clen}")
