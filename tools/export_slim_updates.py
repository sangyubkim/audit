# -*- coding: utf-8 -*-
import json
from pathlib import Path

root = Path(r"C:\Users\박기쁨\Desktop\workspace\Audit\notion\토픽콘텐츠\batches")
items = []
for f in sorted(root.glob("update_*.json")):
    items.extend(json.loads(f.read_text(encoding="utf-8")))
out = root / "pages_slim"
out.mkdir(exist_ok=True)
for it in items:
    payload = {
        "page_id": it["page_id"],
        "command": "replace_content",
        "new_str": it["notion_markdown"],
        "allow_async": True,
    }
    (out / f"{it['page_id']}.json").write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )
print(len(items))
