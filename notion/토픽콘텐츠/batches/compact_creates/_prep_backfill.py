# -*- coding: utf-8 -*-
"""Prepare content backfill: map created page_id -> source content from subject JSON by order number."""
import json
import re
from pathlib import Path

base = Path(__file__).parent
# created page ids by order number (from async results)
CREATED = {
    # DB
    206: "3a1d85114ad181508c40d6e30d852041",
    208: "3a1d85114ad18103a1c8fe6ffa56416e",
    209: "3a1d85114ad181eb8e40e5860d36841d",
    210: "3a1d85114ad1813482c6f71ffa07d5bc",
    211: "3a1d85114ad18192931ddb037e592ad1",
    212: "3a1d85114ad181f7bf7ce5c0762d05e8",
    213: "3a1d85114ad181feaa3edc8e937faf8d",
    214: "3a1d85114ad1814f9473ea172ff8017d",
    215: "3a1d85114ad1814298e2c42df641be45",
    216: "3a1d85114ad181d7b0e4eaac14464cd0",
    # 보안
    306: "3a1d85114ad18125b8f0c4c749c0b0c0",
    307: "3a1d85114ad181bfba10c6a22bce59eb",
    308: "3a1d85114ad181d4bce4df57d193185d",
    310: "3a1d85114ad181e59d13fab1c13585dc",
    311: "3a1d85114ad181d08b36e4bc32b94d20",
    312: "3a1d85114ad181ec82b6e076945b5f17",
    313: "3a1d85114ad18124ad90d87179a28d12",
    314: "3a1d85114ad181919c8ae675881202be",
    315: "3a1d85114ad18198a7eff9b0c817a099",
    316: "3a1d85114ad181bf9789e9e23be6ed50",
    # 감리
    507: "3a1d85114ad18148bd41c1e488aba47d",
    508: "3a1d85114ad1812cb740cc75cf8c6b39",
    509: "3a1d85114ad181449cbfc820a091bc38",
    510: "3a1d85114ad181668c22e0c4ee0616a1",
    511: "3a1d85114ad1818eaa32f66fa63f34e0",
    512: "3a1d85114ad1813d9f72dcacf9f6b80b",
    513: "3a1d85114ad181c7977bffa24c4d11ba",
    514: "3a1d85114ad1819cbcb5fe5ac522e14d",
    515: "3a1d85114ad181a68658e1b60d094392",
    516: "3a1d85114ad181768327eb854b78f7c6",
    517: "3a1d85114ad181b3bd16ea31e206efc4",
    518: "3a1d85114ad181d89a06ff6708d6e5bb",
    # 시구
    103: "3a1d85114ad181bbbdd9d1cf45edb258",
    106: "3a1d85114ad181b9b337e2052e9da32e",
    109: "3a1d85114ad181668d35f29e5235d314",
    110: "3a1d85114ad181129232f42af84fcdb1",
    111: "3a1d85114ad1815981dbc6dbce07fa7e",
}

# 시구 112-116 from later create - need to poll
# sogong 8-16 also

out_dir = base / "_backfill"
out_dir.mkdir(exist_ok=True)

for fname in ["시스템구조.json", "데이터베이스.json", "보안.json", "감리및사업관리.json", "소프트웨어공학_rest.json"]:
    path = base / fname
    if not path.exists():
        continue
    j = json.loads(path.read_text(encoding="utf-8"))
    for p in j["pages"]:
        title = p["properties"]["title"]
        m = re.match(r"^(\d+)\.", title)
        if not m:
            continue
        num = int(m.group(1))
        if num not in CREATED:
            continue
        payload = {
            "page_id": CREATED[num],
            "command": "replace_content",
            "new_str": p["content"],
            "allow_async": True,
        }
        fp = out_dir / f"{num}.json"
        fp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        print(f"wrote {fp.name} {title} {len(p['content'])}")

print("done", len(list(out_dir.glob('*.json'))))
