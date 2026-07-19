# -*- coding: utf-8 -*-
"""Write UTF-8 title list for remaining creates and dump update page_ids."""
import json
from pathlib import Path

base = Path(__file__).parent
# titles from original subject files
out = []
for name in ["데이터베이스", "보안", "감리및사업관리"]:
    j = json.loads((base / f"{name}.json").read_text(encoding="utf-8"))
    for p in j["pages"]:
        out.append(f"{name}\t{p['properties']['title']}")
(base / "_titles_utf8.txt").write_text("\n".join(out), encoding="utf-8")

upd = base / "updates"
ids = sorted(p.stem for p in upd.glob("*.json"))
(base / "_update_ids.txt").write_text("\n".join(ids), encoding="utf-8")
print("titles", len(out), "updates", len(ids))
