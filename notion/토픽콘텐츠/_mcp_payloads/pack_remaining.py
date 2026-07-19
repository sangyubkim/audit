"""Create Notion pages from payload JSON via notion MCP is done by agent.
This script only packs remaining pages into subject create payloads and a run log.
Also prints a compact index of remaining page files for the agent.
"""
import json
import pathlib

base = pathlib.Path(__file__).resolve().parent
remaining = json.loads((base / "remaining.json").read_text(encoding="utf-8"))

# Group remaining into subject create calls (full pages)
by_subj = {}
for r in remaining:
    key = r["subject_key"]
    d = json.loads((base / r["file"]).read_text(encoding="utf-8"))
    by_subj.setdefault(key, {"parent": d["parent"], "pages": []})
    by_subj[key]["pages"].extend(d["pages"])

for key, payload in by_subj.items():
    payload["allow_async"] = True
    fp = base / f"create_{key}_remaining.json"
    fp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    print(key, len(payload["pages"]), fp.stat().st_size, payload["parent"]["page_id"])

print("TOTAL", sum(len(p["pages"]) for p in by_subj.values()))
