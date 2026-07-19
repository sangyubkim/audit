# -*- coding: utf-8 -*-
"""
Full OCR batch: txt + searchable PDF via Tesseract CLI (one pass/page).
Requires tools/tessdata/{kor,eng,osd}.traineddata AND configs/ (pdf).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parent.parent
TESSERACT = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
TESSDATA = ROOT / "tools" / "tessdata"
DPI = 160
LANG = "kor+eng"


def ensure_configs() -> None:
    src_cfg = Path(r"C:\Program Files\Tesseract-OCR\tessdata\configs")
    dst_cfg = TESSDATA / "configs"
    if src_cfg.exists():
        dst_cfg.mkdir(parents=True, exist_ok=True)
        for f in src_cfg.iterdir():
            target = dst_cfg / f.name
            if not target.exists():
                shutil.copy2(f, target)


def hangul_count(text: str) -> int:
    return len(re.findall(r"[\uac00-\ud7a3]", text or ""))


def hangul_ratio(text: str) -> float:
    if not text:
        return 0.0
    return hangul_count(text) / max(len(text), 1)


def text_quality_ok(doc: fitz.Document) -> bool:
    chunks = [(doc[i].get_text("text") or "") for i in range(min(5, doc.page_count))]
    sample = "\n".join(chunks)
    return len(sample.strip()) >= 200 and hangul_ratio(sample) >= 0.15


def write_status(out_dir: Path, stem: str, status: dict) -> None:
    (out_dir / f"{stem}_ocr_status.json").write_text(
        json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (out_dir / f"{stem}_ocr_status.md").write_text(
        "\n".join(
            [
                f"# OCR Status: {Path(str(status.get('source', ''))).name}",
                "",
                f"- **source**: `{status.get('source')}`",
                f"- **method**: `{status.get('method')}`",
                f"- **pages**: {status.get('pages_ocrd')} / {status.get('pages_total')}",
                f"- **success**: {status.get('success')}",
                f"- **elapsed_sec**: {status.get('elapsed_sec')}",
                f"- **txt**: `{status.get('txt')}`",
                f"- **searchable_pdf**: `{status.get('searchable_pdf')}`",
                f"- **hangul_chars**: {status.get('hangul_chars')}",
                f"- **finished_at**: {status.get('finished_at')}",
                f"- **notes**: {status.get('notes')}",
                "",
            ]
        ),
        encoding="utf-8",
    )


def env_with_tessdata() -> dict:
    env = os.environ.copy()
    env["TESSDATA_PREFIX"] = str(TESSDATA)
    return env


def ocr_page_cli(png_path: Path, out_base: Path) -> tuple[str, Path]:
    """Run tesseract to produce out_base.pdf and out_base.txt. Returns (text, pdf_path)."""
    cmd = [
        str(TESSERACT),
        str(png_path),
        str(out_base),
        "-l",
        LANG,
        "pdf",
        "txt",
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env_with_tessdata())
    pdf_path = out_base.with_suffix(".pdf")
    txt_path = out_base.with_suffix(".txt")
    if r.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(f"tesseract failed rc={r.returncode}: {r.stderr[-500:]}")
    text = txt_path.read_text(encoding="utf-8", errors="replace") if txt_path.exists() else ""
    return text, pdf_path


def save_native(src: Path, out_dir: Path) -> dict:
    t0 = time.time()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = src.stem
    txt_path = out_dir / f"{stem}.txt"
    pdf_path = out_dir / f"{stem}_searchable.pdf"
    doc = fitz.open(src)
    parts = []
    for i in range(doc.page_count):
        parts.append(f"\n\n===== PAGE {i+1} =====\n\n")
        parts.append(doc[i].get_text("text") or "")
    txt_path.write_text("".join(parts), encoding="utf-8")
    doc.save(pdf_path, deflate=True, garbage=3)
    total = doc.page_count
    doc.close()
    h = hangul_count(txt_path.read_text(encoding="utf-8", errors="replace"))
    status = {
        "source": str(src.relative_to(ROOT)),
        "method": "pymupdf_text_extract_quality_ok",
        "pages_total": total,
        "pages_ocrd": total,
        "success": True,
        "notes": "Native text OK; searchable PDF = original copy.",
        "txt": str(txt_path.relative_to(ROOT)),
        "searchable_pdf": str(pdf_path.relative_to(ROOT)),
        "elapsed_sec": round(time.time() - t0, 1),
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "hangul_chars": h,
    }
    write_status(out_dir, stem, status)
    return status


def ocr_one(
    src: Path,
    out_dir: Path,
    *,
    dpi: int = DPI,
    force_ocr: bool = True,
    pdf_only: bool = False,
) -> dict:
    ensure_configs()
    t0 = time.time()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = src.stem
    txt_path = out_dir / f"{stem}.txt"
    pdf_path = out_dir / f"{stem}_searchable.pdf"
    progress_path = out_dir / f"{stem}_ocr_progress.json"
    part_dir = out_dir / f"_parts_{stem}"
    part_dir.mkdir(exist_ok=True)

    doc = fitz.open(src)
    total = doc.page_count

    if (not force_ocr) and (not pdf_only) and text_quality_ok(doc):
        doc.close()
        return save_native(src, out_dir)

    # If pdf_only and existing good txt from prior OCR, we still rebuild PDF+txt via OCR
    start_i = 0
    while (part_dir / f"p{start_i:04d}.pdf").exists() and (part_dir / f"p{start_i:04d}.txt").exists() and start_i < total:
        start_i += 1

    mat = fitz.Matrix(dpi / 72, dpi / 72)
    errors: list[str] = []
    print(f"[{stem}] OCR {start_i+1}..{total} dpi={dpi}", flush=True)

    with tempfile.TemporaryDirectory(prefix=f"tess_{stem}_") as td:
        td_path = Path(td)
        for i in range(start_i, total):
            try:
                page = doc[i]
                pix = page.get_pixmap(matrix=mat, alpha=False)
                png = td_path / f"p{i:04d}.png"
                pix.save(str(png))
                out_base = td_path / f"o{i:04d}"
                text, page_pdf = ocr_page_cli(png, out_base)
                shutil.copy2(page_pdf, part_dir / f"p{i:04d}.pdf")
                (part_dir / f"p{i:04d}.txt").write_text(text, encoding="utf-8")
                try:
                    png.unlink()
                    page_pdf.unlink(missing_ok=True)
                    out_base.with_suffix(".txt").unlink(missing_ok=True)
                except Exception:
                    pass
            except Exception as e:
                errors.append(f"page {i+1}: {e}")
                # image-only fallback + empty text
                try:
                    page = doc[i]
                    pix = page.get_pixmap(matrix=mat, alpha=False)
                    tmp = fitz.open()
                    np = tmp.new_page(width=page.rect.width, height=page.rect.height)
                    np.insert_image(np.rect, stream=pix.tobytes("png"))
                    (part_dir / f"p{i:04d}.pdf").write_bytes(tmp.tobytes())
                    tmp.close()
                except Exception as e2:
                    errors.append(f"page {i+1} fallback: {e2}")
                    tmp = fitz.open()
                    tmp.new_page()
                    (part_dir / f"p{i:04d}.pdf").write_bytes(tmp.tobytes())
                    tmp.close()
                (part_dir / f"p{i:04d}.txt").write_text("", encoding="utf-8")

            if (i + 1) % 10 == 0 or i + 1 == total:
                print(f"[{stem}] {i+1}/{total} err={len(errors)}", flush=True)
                progress_path.write_text(
                    json.dumps({"done": i + 1, "total": total}, ensure_ascii=False),
                    encoding="utf-8",
                )

    doc.close()

    print(f"[{stem}] Assembling...", flush=True)
    out_pdf = fitz.open()
    page_texts: list[str] = []
    for i in range(total):
        part_pdf = part_dir / f"p{i:04d}.pdf"
        part_txt = part_dir / f"p{i:04d}.txt"
        text = part_txt.read_text(encoding="utf-8", errors="replace") if part_txt.exists() else ""
        page_texts.append(text)
        if part_pdf.exists():
            page_doc = fitz.open(part_pdf)
            out_pdf.insert_pdf(page_doc)
            page_doc.close()
        else:
            out_pdf.new_page()

    if pdf_path.exists():
        try:
            pdf_path.unlink()
        except Exception:
            pass
    out_pdf.save(pdf_path, deflate=True, garbage=3)
    out_pdf.close()

    buf = []
    for i, t in enumerate(page_texts):
        buf.append(f"\n\n===== PAGE {i+1} =====\n\n")
        buf.append(t)
    txt_path.write_text("".join(buf), encoding="utf-8")
    h = hangul_count("".join(page_texts))

    # cleanup parts
    shutil.rmtree(part_dir, ignore_errors=True)
    if progress_path.exists():
        progress_path.unlink()

    # verify searchable has text
    try:
        check = fitz.open(pdf_path)
        sample = "".join((check[i].get_text("text") or "") for i in range(min(3, check.page_count)))
        check.close()
        pdf_text_ok = hangul_count(sample) > 10 or len(sample.strip()) > 50
    except Exception:
        pdf_text_ok = False

    def rel(p: Path) -> str:
        try:
            return str(p.resolve().relative_to(ROOT))
        except Exception:
            return str(p)

    status = {
        "source": rel(src),
        "method": f"tesseract_cli_{LANG}_pdf+txt",
        "pages_total": total,
        "pages_ocrd": total,
        "success": h > 500 and pdf_text_ok,
        "notes": f"DPI={dpi}, errors={len(errors)}, pdf_text_layer_ok={pdf_text_ok}, pdf_only={pdf_only}",
        "txt": rel(txt_path),
        "searchable_pdf": rel(pdf_path),
        "elapsed_sec": round(time.time() - t0, 1),
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "hangul_chars": h,
        "page_errors": errors[:20],
    }
    write_status(out_dir, stem, status)
    print(f"[{stem}] DONE hangul={h} pdf_ok={pdf_text_ok} sec={status['elapsed_sec']}", flush=True)
    return status


def parse_page_texts(txt_path: Path, expected_pages: int) -> list[str]:
    raw = txt_path.read_text(encoding="utf-8", errors="replace")
    parts = re.split(r"\n*===== PAGE\s+(\d+)\s*=====\n*", raw)
    # parts: [preamble, num, body, num, body, ...]
    by_num: dict[int, str] = {}
    if len(parts) >= 3:
        for i in range(1, len(parts), 2):
            try:
                n = int(parts[i])
            except ValueError:
                continue
            by_num[n] = parts[i + 1] if i + 1 < len(parts) else ""
    texts = []
    for i in range(1, expected_pages + 1):
        texts.append(by_num.get(i, ""))
    return texts


def build_searchable_from_txt(src: Path, out_dir: Path, *, dpi: int = DPI) -> dict:
    """Fast path: page images + invisible OCR text overlay from existing .txt."""
    t0 = time.time()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = src.stem
    txt_path = out_dir / f"{stem}.txt"
    pdf_path = out_dir / f"{stem}_searchable.pdf"
    if not txt_path.exists():
        raise FileNotFoundError(txt_path)

    doc = fitz.open(src)
    total = doc.page_count
    page_texts = parse_page_texts(txt_path, total)
    mat = fitz.Matrix(dpi / 72, dpi / 72)
    out_pdf = fitz.open()
    print(f"[{stem}] overlay searchable from txt ({total} pages)", flush=True)

    for i in range(total):
        page = doc[i]
        pix = page.get_pixmap(matrix=mat, alpha=False)
        # page size in points matching image aspect
        w, h = page.rect.width, page.rect.height
        np = out_pdf.new_page(width=w, height=h)
        np.insert_image(np.rect, stream=pix.tobytes("png"))
        text = (page_texts[i] if i < len(page_texts) else "") or ""
        text = text.strip()
        if text:
            # Invisible text overlay (render_mode=3). Font must support Hangul.
            try:
                np.insert_textbox(
                    np.rect,
                    text[:8000],
                    fontsize=6,
                    fontname="korea",
                    render_mode=3,
                    align=0,
                    overlay=True,
                )
            except Exception:
                try:
                    # Register a CJK font if available
                    fontfile = Path(r"C:\Windows\Fonts\malgun.ttf")
                    if fontfile.exists():
                        np.insert_font(fontname="malgun", fontfile=str(fontfile))
                        np.insert_textbox(
                            np.rect,
                            text[:8000],
                            fontsize=6,
                            fontname="malgun",
                            render_mode=3,
                            align=0,
                            overlay=True,
                        )
                    else:
                        np.insert_textbox(
                            np.rect,
                            text[:8000],
                            fontsize=6,
                            render_mode=3,
                            align=0,
                            overlay=True,
                        )
                except Exception as e:
                    # last resort: plain insert_text
                    np.insert_text((20, 20), text[:1000], fontsize=6, render_mode=3)
        if (i + 1) % 20 == 0 or i + 1 == total:
            print(f"[{stem}] overlay {i+1}/{total}", flush=True)

    doc.close()
    if pdf_path.exists():
        try:
            pdf_path.unlink()
        except Exception:
            pass
    out_pdf.save(pdf_path, deflate=True, garbage=3)
    out_pdf.close()

    h = hangul_count(txt_path.read_text(encoding="utf-8", errors="replace"))
    try:
        check = fitz.open(pdf_path)
        sample = "".join((check[i].get_text("text") or "") for i in range(min(3, check.page_count)))
        check.close()
        pdf_text_ok = hangul_count(sample) > 10 or len(sample.strip()) > 30
    except Exception:
        pdf_text_ok = False

    def rel(p: Path) -> str:
        try:
            return str(p.resolve().relative_to(ROOT))
        except Exception:
            return str(p)

    status = {
        "source": rel(src),
        "method": "overlay_existing_ocr_txt+images",
        "pages_total": total,
        "pages_ocrd": total,
        "success": h > 500 and pdf_text_ok,
        "notes": f"Built searchable PDF from existing OCR txt + page images. dpi={dpi}",
        "txt": rel(txt_path),
        "searchable_pdf": rel(pdf_path),
        "elapsed_sec": round(time.time() - t0, 1),
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "hangul_chars": h,
    }
    write_status(out_dir, stem, status)
    print(f"[{stem}] OVERLAY DONE hangul={h} pdf_ok={pdf_text_ok} sec={status['elapsed_sec']}", flush=True)
    return status


def needs_work(src: Path, out_dir: Path) -> tuple[bool, str]:
    st = out_dir / f"{src.stem}_ocr_status.json"
    txt = out_dir / f"{src.stem}.txt"
    pdf = out_dir / f"{src.stem}_searchable.pdf"

    def pdf_layer_ok(p: Path) -> bool:
        try:
            d = fitz.open(p)
            sample = "".join((d[i].get_text("text") or "") for i in range(min(3, d.page_count)))
            d.close()
            return hangul_count(sample) > 10 or len(sample.strip()) > 40
        except Exception:
            return False

    # Quick native check for small exams
    if src.stat().st_size < 5_000_000:
        try:
            doc = fitz.open(src)
            ok = text_quality_ok(doc)
            doc.close()
        except Exception:
            ok = False
        if ok:
            if pdf.exists() and txt.exists() and hangul_count(txt.read_text(encoding="utf-8", errors="replace")[:5000]) > 500:
                return False, "skip"
            return True, "native"

    txt_ok = False
    if txt.exists():
        txt_ok = hangul_count(txt.read_text(encoding="utf-8", errors="replace")) > 1000

    if txt_ok and pdf.exists() and pdf_layer_ok(pdf):
        return False, "skip"

    if txt_ok and (not pdf.exists() or not pdf_layer_ok(pdf)):
        return True, "overlay"

    if st.exists():
        meta = json.loads(st.read_text(encoding="utf-8"))
        if not meta.get("success") or meta.get("hangul_chars", 0) == 0:
            return True, "force"

    return True, "force"


def _worker(args: tuple) -> dict:
    src_s, out_s, dpi, mode = args
    src, out = Path(src_s), Path(out_s)
    try:
        if mode == "native":
            return save_native(src, out)
        if mode == "overlay":
            return build_searchable_from_txt(src, out, dpi=dpi)
        return ocr_one(
            src,
            out,
            dpi=dpi,
            force_ocr=(mode == "force"),
            pdf_only=(mode == "pdf_only"),
        )
    except Exception as e:
        return {"source": src_s, "success": False, "error": str(e)}


def main() -> None:
    ensure_configs()
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--dpi", type=int, default=DPI)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--only", type=str, default="")
    args = ap.parse_args()

    lecture = exam = None
    for d in ROOT.iterdir():
        if not d.is_dir():
            continue
        names = [p.name for p in d.glob("*.pdf")]
        if any(n.startswith("2026_") for n in names):
            lecture = d
        if any("2016" in n for n in names) and any("2023" in n for n in names):
            exam = d

    jobs: list[tuple[str, str, int, str]] = []

    if lecture:
        out = lecture / "ocr"
        for f in sorted(lecture.glob("*.pdf")):
            if f.name.startswith("2025"):
                continue
            if args.only and args.only not in f.name:
                continue
            need, mode = needs_work(f, out)
            if not need:
                print(f"SKIP {f.name}")
                continue
            jobs.append((str(f), str(out), args.dpi, mode))

    if exam:
        out = exam / "ocr"
        for f in sorted(exam.glob("*.pdf")):
            if args.only and args.only not in f.name:
                continue
            need, mode = needs_work(f, out)
            if not need:
                print(f"SKIP {f.name}")
                continue
            jobs.append((str(f), str(out), args.dpi, mode))

    print(f"JOBS ({len(jobs)}):", flush=True)
    for j in jobs:
        print(f"  {Path(j[0]).name} mode={j[3]}", flush=True)
    if args.list:
        return

    # Clean failed DB outputs with hangul=0 before re-run
    for j in jobs:
        src = Path(j[0])
        out = Path(j[1])
        st = out / f"{src.stem}_ocr_status.json"
        if st.exists():
            meta = json.loads(st.read_text(encoding="utf-8"))
            if not meta.get("success") or meta.get("hangul_chars", 1) == 0:
                for pat in [f"{src.stem}.txt", f"{src.stem}_searchable.pdf", f"{src.stem}_ocr_progress.json"]:
                    p = out / pat
                    if p.exists():
                        p.unlink()
                parts = out / f"_parts_{src.stem}"
                if parts.exists():
                    shutil.rmtree(parts, ignore_errors=True)

    log = []
    workers = max(1, args.workers)
    if workers == 1:
        for j in jobs:
            log.append(_worker(j))
    else:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(_worker, j): j[0] for j in jobs}
            for fut in as_completed(futs):
                r = fut.result()
                log.append(r)
                print(f"FINISHED {r.get('source')} success={r.get('success')} hangul={r.get('hangul_chars')}", flush=True)

    (ROOT / "tools" / "full_ocr_log.json").write_text(
        json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    ok = sum(1 for x in log if x.get("success"))
    print(f"ALL DONE ok={ok}/{len(log)}", flush=True)


if __name__ == "__main__":
    main()
