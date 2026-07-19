import json
import pathlib

base = pathlib.Path(__file__).resolve().parent
created = json.loads((base / "created.json").read_text(encoding="utf-8"))
(base / "replace").mkdir(exist_ok=True)
for c in created:
    src = json.loads((base / c["src"]).read_text(encoding="utf-8"))
    content = src["pages"][0]["content"]
    rp = {
        "page_id": c["id"],
        "command": "replace_content",
        "new_str": content,
        "allow_async": True,
    }
    fp = base / "replace" / f"{c['id']}.json"
    fp.write_text(json.dumps(rp, ensure_ascii=False), encoding="utf-8")
    print("replace", c["title"], fp.stat().st_size, len(content))

se = json.loads((base / "se.json").read_text(encoding="utf-8"))
rest = [
    p
    for p in se["pages"]
    if p["properties"]["title"].startswith(("11.", "12.", "13.", "14.", "15.", "16."))
]
batch = {"parent": se["parent"], "pages": rest, "allow_async": True}
(base / "se_rest6.json").write_text(json.dumps(batch, ensure_ascii=False), encoding="utf-8")
print("se_rest6", len(rest), (base / "se_rest6.json").stat().st_size)
