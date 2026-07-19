# -*- coding: utf-8 -*-
"""Emit ultra-compact Notion create payloads (theory + 2 exams)."""
import json
import re
from pathlib import Path

ROOT = Path(r"C:\Users\박기쁨\Desktop\workspace\Audit")
MANIFEST = ROOT / "notion" / "토픽콘텐츠" / "manifest.json"
OUT = ROOT / "notion" / "토픽콘텐츠" / "batches" / "compact_creates"


def compact(md: str) -> str:
    # theory section
    m = re.search(r"## 이론 요약.*?(?=\n## )", md, re.S)
    theory = m.group(0).strip() if m else ""
    qs = re.findall(r"### 기출 \d+\. .*?\n```\n(.*?)```", md, re.S)
    head = md.split("## 이론")[0]
    parts = [head.strip(), theory, "", "## 기출"]
    for i, q in enumerate(qs[:2], 1):
        body = q.strip()
        if len(body) > 500:
            body = body[:500] + "\n…"
        parts.append(f"### 기출 {i}\n```\n{body}\n```")
    parts.append("\n_더 많은 기출·전문: 로컬 `notion/토픽콘텐츠/`_")
    parts.append("\n## 변형 / 오답\n- 변형:\n- 오답사유 / 복습일:")
    out = "\n".join(parts)
    return out[:4500]


def main() -> None:
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    by = {}
    for item in m["create_pages"]:
        by.setdefault(item["subject"], []).append(item)
    for subj, items in by.items():
        pages = []
        for it in items:
            pages.append(
                {
                    "properties": {"title": it["title"]},
                    "content": compact(it["notion_markdown"]),
                    "icon": "📖",
                }
            )
        payload = {
            "parent": {"page_id": items[0]["parent_page_id"], "type": "page_id"},
            "pages": pages,
            "allow_async": True,
        }
        path = OUT / f"{subj}.json"
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        print(subj, len(pages), path.stat().st_size)

    # compact updates too
    uout = OUT / "updates"
    uout.mkdir(exist_ok=True)
    for it in m["priority_updates"]:
        payload = {
            "page_id": it["page_id"],
            "command": "replace_content",
            "new_str": compact(it["notion_markdown"]),
            "allow_async": True,
        }
        (uout / f"{it['page_id']}.json").write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8"
        )
    print("updates", len(m["priority_updates"]))


if __name__ == "__main__":
    main()
