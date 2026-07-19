# -*- coding: utf-8 -*-
import json
from pathlib import Path

base = Path(__file__).parent / "_pages"
for i in range(16, 48):
    p = base / f"c_{i:03d}.json"
    j = json.loads(p.read_text(encoding="utf-8"))
    t = j["pages"][0]["properties"]["title"]
    clen = len(j["pages"][0]["content"])
    print(f"{i:03d}\t{clen}\t{t}")
