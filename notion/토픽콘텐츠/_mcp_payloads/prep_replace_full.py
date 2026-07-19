import json
import pathlib

base = pathlib.Path(r"C:\Users\박기쁨\Desktop\workspace\Audit\notion")
m = json.loads((base / "토픽콘텐츠" / "manifest.json").read_text(encoding="utf-8"))
created = json.loads(
    (base / "토픽콘텐츠" / "_mcp_payloads" / "all_created.json").read_text(encoding="utf-8")
)
title_to_md = {it["title"]: it["notion_markdown"] for it in m["create_pages"]}

# Prefer full local md (OCR stripped) when available
root = base.parent


def load_content(it_title: str, path: str | None) -> str:
    md = title_to_md.get(it_title, "")
    if path:
        p = root / path
        if p.exists():
            text = p.read_text(encoding="utf-8")
            lines = text.splitlines()
            if lines and lines[0].startswith("# "):
                text = "\n".join(lines[1:]).lstrip("\n")
            # strip OCR section
            import re

            text = re.sub(
                r"\n## 교재 OCR 참고 발췌\n.*?(?=\n## |\Z)",
                "\n\n## 교재\n로컬 기본강의 교재/ocr/*_searchable.pdf에서 본 토픽 키워드로 검색·정독하세요.\n\n",
                text,
                flags=re.S,
            )
            return text
    return md


path_by_title = {it["title"]: it.get("path") for it in m["create_pages"]}
out = base / "토픽콘텐츠" / "_mcp_payloads" / "replace_full"
out.mkdir(exist_ok=True)
jobs = []
for subj, pages in created.items():
    for p in pages:
        content = load_content(p["title"], path_by_title.get(p["title"]))
        page_id = p["url"].rstrip("/").split("/")[-1]
        payload = {
            "page_id": page_id,
            "command": "replace_content",
            "new_str": content,
            "allow_async": True,
        }
        fp = out / f"{page_id}.json"
        fp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        jobs.append(
            {
                "file": fp.name,
                "title": p["title"],
                "page_id": page_id,
                "bytes": fp.stat().st_size,
                "subject": subj,
            }
        )

(base / "토픽콘텐츠" / "_mcp_payloads" / "replace_full_index.json").write_text(
    json.dumps(jobs, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("jobs", len(jobs), "max", max(j["bytes"] for j in jobs), "avg", sum(j["bytes"] for j in jobs) // len(jobs))
# Print first 3 for agent
for j in jobs[:3]:
    print(j["title"], j["page_id"], j["bytes"])
