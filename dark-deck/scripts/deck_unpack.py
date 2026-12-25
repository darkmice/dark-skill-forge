#!/usr/bin/env python3
"""Zero-dependency 0.5->1 PPTX lossless unpacker and asset directory triage scanner.

Security guards:
- Blocks ZIP Slip (path traversal / absolute paths) and symlinks
- Bounds max entry count, single-entry uncompressed size, and total uncompressed size (ZIP Bomb guard)
- Follows real presentation slide order via ppt/presentation.xml p:sldIdLst (never lexical slide10 < slide2)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import sys
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

MAX_ZIP_ENTRIES = 5000
MAX_SINGLE_ENTRY_BYTES = 100 * 1024 * 1024
MAX_TOTAL_UNCOMPRESSED_BYTES = 500 * 1024 * 1024
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff"}
DOC_EXTS = {".pdf", ".docx", ".doc", ".pptx", ".md", ".txt"}

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}
R_ID_ATTR = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
R_EMBED_ATTR = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"


def _safe_zip_member(name: str) -> str:
    norm = posixpath.normpath(name.replace("\\", "/"))
    if norm.startswith("/") or norm == ".." or norm.startswith("../") or "/../" in norm:
        raise ValueError(f"unsafe ZIP member path: {name}")
    return norm


def _resolve_target(base_part: str, target: str) -> str:
    if target.startswith("/"):
        return _safe_zip_member(target.lstrip("/"))
    base_dir = posixpath.dirname(base_part)
    return _safe_zip_member(posixpath.join(base_dir, target))


def _rels_part_for(part_path: str) -> str:
    d = posixpath.dirname(part_path)
    b = posixpath.basename(part_path)
    return f"{d}/_rels/{b}.rels" if d else f"_rels/{b}.rels"


def _read_rels(zf: zipfile.ZipFile, part_path: str) -> dict[str, tuple[str, str]]:
    rels_path = _rels_part_for(part_path)
    if rels_path not in zf.namelist():
        return {}
    root = ET.fromstring(zf.read(rels_path))
    out: dict[str, tuple[str, str]] = {}
    for rel in root.findall("rel:Relationship", NS):
        rid = rel.attrib.get("Id", "")
        rtype = rel.attrib.get("Type", "")
        target = rel.attrib.get("Target", "")
        mode = rel.attrib.get("TargetMode", "Internal")
        if mode != "External" and rid and target:
            out[rid] = (rtype, _resolve_target(part_path, target))
    return out


def _check_zip_safety(zf: zipfile.ZipFile) -> None:
    infos = zf.infolist()
    if len(infos) > MAX_ZIP_ENTRIES:
        raise ValueError(f"ZIP exceeds max entry limit ({len(infos)} > {MAX_ZIP_ENTRIES})")
    total = 0
    for info in infos:
        _safe_zip_member(info.filename)
        mode = (info.external_attr >> 16) & 0o170000
        if mode == 0o120000:
            raise ValueError(f"ZIP contains forbidden symlink entry: {info.filename}")
        if info.flag_bits & 0x1:
            raise ValueError(f"ZIP contains encrypted entry: {info.filename}")
        if info.file_size > MAX_SINGLE_ENTRY_BYTES:
            raise ValueError(f"ZIP entry exceeds size limit: {info.filename} ({info.file_size} bytes)")
        total += info.file_size
        if total > MAX_TOTAL_UNCOMPRESSED_BYTES:
            raise ValueError(f"ZIP total uncompressed size exceeds safety limit ({total} bytes)")


def _extract_paragraphs(elem: ET.Element) -> list[str]:
    paras: list[str] = []
    for p in elem.findall(".//a:p", NS):
        runs = [t.text or "" for t in p.findall(".//a:t", NS)]
        txt = "".join(runs).strip()
        if txt:
            paras.append(txt)
    return paras


def _extract_theme(zf: zipfile.ZipFile, pres_rels: dict[str, tuple[str, str]]) -> dict[str, Any]:
    theme_path = ""
    for _rid, (rtype, target) in pres_rels.items():
        if rtype.endswith("/theme") and target in zf.namelist():
            theme_path = target
            break
    if not theme_path and "ppt/theme/theme1.xml" in zf.namelist():
        theme_path = "ppt/theme/theme1.xml"
    if not theme_path:
        return {}
    root = ET.fromstring(zf.read(theme_path))
    colors: dict[str, str] = {}
    clr_scheme = root.find(".//a:clrScheme", NS)
    if clr_scheme is not None:
        for child in list(clr_scheme):
            tag = child.tag.split("}")[-1]
            srgb = child.find("a:srgbClr", NS)
            sys_clr = child.find("a:sysClr", NS)
            if srgb is not None and "val" in srgb.attrib:
                colors[tag] = "#" + srgb.attrib["val"].upper()
            elif sys_clr is not None and "lastClr" in sys_clr.attrib:
                colors[tag] = "#" + sys_clr.attrib["lastClr"].upper()
    fonts: dict[str, str] = {}
    for slot in ("majorFont", "minorFont"):
        node = root.find(f".//a:{slot}", NS)
        if node is not None:
            latin = node.find("a:latin", NS)
            ea = node.find("a:ea", NS)
            fonts[f"{slot}_latin"] = latin.attrib.get("typeface", "") if latin is not None else ""
            fonts[f"{slot}_ea"] = ea.attrib.get("typeface", "") if ea is not None else ""
    return {"theme_part": theme_path, "colors": colors, "fonts": fonts}


def _safe_write_contained(base_dir: str, rel_name: str, data: bytes) -> str:
    real_base = os.path.realpath(base_dir)
    dest = os.path.realpath(os.path.join(real_base, rel_name))
    if not (dest == real_base or dest.startswith(real_base + os.sep)):
        raise ValueError(f"path escapes output directory: {rel_name}")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "wb") as fh:
        fh.write(data)
    return dest


def cmd_unpack(args: argparse.Namespace) -> int:
    pptx_path = os.path.abspath(args.pptx)
    out_dir = os.path.abspath(args.out_dir)
    media_dir = os.path.join(out_dir, "media")
    if not os.path.isfile(pptx_path):
        print(f"ERROR: file not found: {pptx_path}", file=sys.stderr)
        return 1
    os.makedirs(media_dir, exist_ok=True)

    with zipfile.ZipFile(pptx_path, "r") as zf:
        _check_zip_safety(zf)
        names = set(zf.namelist())
        if "ppt/presentation.xml" not in names:
            print("ERROR: invalid PPTX (missing ppt/presentation.xml)", file=sys.stderr)
            return 1

        pres = ET.fromstring(zf.read("ppt/presentation.xml"))
        pres_rels = _read_rels(zf, "ppt/presentation.xml")

        sld_sz = pres.find("p:sldSz", NS)
        cx = int(sld_sz.attrib.get("cx", "0")) if sld_sz is not None else 0
        cy = int(sld_sz.attrib.get("cy", "0")) if sld_sz is not None else 0
        ratio = round(cx / cy, 4) if cy else 0.0

        theme = _extract_theme(zf, pres_rels)
        exported_media: dict[str, dict[str, Any]] = {}
        slides_out: list[dict[str, Any]] = []

        sld_id_nodes = pres.findall("p:sldIdLst/p:sldId", NS)
        for order, sld_node in enumerate(sld_id_nodes, start=1):
            rid = sld_node.attrib.get(R_ID_ATTR, "")
            if rid not in pres_rels:
                slides_out.append({"order": order, "error": f"broken relationship {rid}"})
                continue
            _rtype, slide_part = pres_rels[rid]
            if slide_part not in names:
                slides_out.append({"order": order, "slide_part": slide_part, "error": "missing slide xml"})
                continue

            s_root = ET.fromstring(zf.read(slide_part))
            s_rels = _read_rels(zf, slide_part)

            texts: list[str] = []
            tables: list[list[list[str]]] = []
            notes_text = ""
            images: list[str] = []

            # Extract text outside tables
            for sp in s_root.findall(".//p:sp", NS):
                tx_body = sp.find("p:txBody", NS)
                if tx_body is not None:
                    texts.extend(_extract_paragraphs(tx_body))

            # Extract tables
            for tbl in s_root.findall(".//a:tbl", NS):
                rows_data: list[list[str]] = []
                for tr in tbl.findall("a:tr", NS):
                    row_cells: list[str] = []
                    for tc in tr.findall("a:tc", NS):
                        cell_paras = _extract_paragraphs(tc)
                        row_cells.append(" / ".join(cell_paras))
                    rows_data.append(row_cells)
                tables.append(rows_data)

            # Extract embedded images referenced by slide
            seen_rids: set[str] = set()
            for blip in s_root.findall(".//a:blip", NS):
                embed_id = blip.attrib.get(R_EMBED_ATTR, "")
                if not embed_id or embed_id in seen_rids:
                    continue
                seen_rids.add(embed_id)
                if embed_id in s_rels:
                    _tr, target = s_rels[embed_id]
                    if target in names:
                        if target not in exported_media:
                            raw = zf.read(target)
                            ext = os.path.splitext(target)[1].lower() or ".bin"
                            digest = hashlib.sha256(raw).hexdigest()[:12]
                            local_name = f"{len(exported_media) + 1:03d}_{digest}{ext}"
                            _safe_write_contained(media_dir, local_name, raw)
                            exported_media[target] = {
                                "media_file": f"media/{local_name}",
                                "zip_part": target,
                                "bytes": len(raw),
                                "sha256_12": digest,
                                "suggested_disposition": "preserve",
                                "used_on_slides": [],
                            }
                        exported_media[target]["used_on_slides"].append(order)
                        images.append(exported_media[target]["media_file"])

            # Extract speaker notes (prefer body placeholder to exclude slide number tokens)
            for _nrid, (ntype, ntarget) in s_rels.items():
                if ntype.endswith("/notesSlide") and ntarget in names:
                    n_root = ET.fromstring(zf.read(ntarget))
                    note_paras: list[str] = []
                    for nsp in n_root.findall(".//p:sp", NS):
                        ph = nsp.find(".//p:ph", NS)
                        if ph is not None and ph.attrib.get("type") == "body":
                            tx_b = nsp.find("p:txBody", NS)
                            if tx_b is not None:
                                note_paras.extend(_extract_paragraphs(tx_b))
                    if not note_paras:
                        note_paras = _extract_paragraphs(n_root)
                    notes_text = "\n".join(note_paras)
                    break

            slides_out.append(
                {
                    "order": order,
                    "slide_part": slide_part,
                    "title_candidate": texts[0] if texts else "",
                    "texts": texts,
                    "tables": tables,
                    "images": images,
                    "notes": notes_text,
                }
            )

    inventory = {
        "source_file": os.path.basename(pptx_path),
        "canvas": {"width_emu": cx, "height_emu": cy, "aspect_ratio": ratio, "is_16_9": abs(ratio - 16 / 9) < 0.03},
        "slide_count": len(slides_out),
        "theme": theme,
        "media_count": len(exported_media),
        "media": list(exported_media.values()),
        "slides": slides_out,
    }
    inv_path = os.path.join(out_dir, "source_inventory.json")
    with open(inv_path, "w", encoding="utf-8") as fh:
        json.dump(inventory, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    print(
        f"OK unpacked {len(slides_out)} slide(s), {len(exported_media)} media asset(s) -> {inv_path}"
    )
    return 0


def _guess_kind(filename: str) -> tuple[str, str]:
    low = filename.lower()
    if any(k in low for k in ("cad", "plan", "总平", "平面", "红线", "分区")):
        return ("cad", "cad_overlay")
    if any(k in low for k in ("photo", "实拍", "现状", "现场", "入口")):
        return ("photo", "photo_edit")
    if any(k in low for k in ("logo", "印章", "效果", "render", "建筑", "lock")):
        return ("locked_visual", "preserve")
    return ("image", "redraw_unified")


def cmd_scan_assets(args: argparse.Namespace) -> int:
    src_dir = os.path.abspath(args.assets_dir)
    if not os.path.isdir(src_dir):
        print(f"ERROR: directory not found: {src_dir}", file=sys.stderr)
        return 1

    assets: list[dict[str, Any]] = []
    documents: list[str] = []
    for root, dirs, files in os.walk(src_dir):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for fname in sorted(files):
            if fname.startswith("."):
                continue
            ext = os.path.splitext(fname)[1].lower()
            full = os.path.join(root, fname)
            rel = os.path.relpath(full, src_dir).replace("\\", "/")
            if ext in IMAGE_EXTS:
                kind, disp = _guess_kind(fname)
                entry: dict[str, Any] = {
                    "id": f"ast_{len(assets) + 1:03d}",
                    "path": rel,
                    "kind": kind,
                    "disposition": disp,
                    "bytes": os.path.getsize(full),
                    "description": fname,
                    "triage_status": "needs_human_confirmation",
                }
                if disp in ("cad_overlay", "photo_edit"):
                    entry["allowed_edits"] = []
                    entry["frozen_regions"] = []
                assets.append(entry)
            elif ext in DOC_EXTS:
                documents.append(rel)

    report = {
        "scanned_dir_name": os.path.basename(src_dir),
        "image_count": len(assets),
        "document_count": len(documents),
        "documents": documents,
        "assets": assets,
        "note": "Suggested dispositions are filename heuristics only; confirm preserve/cad_overlay/photo_edit before rendering.",
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(f"OK scanned {len(assets)} image(s) and {len(documents)} document(s) -> {args.output}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Dark Deck 0.5->1 PPTX unpacker & asset triage scanner.")
    sub = p.add_subparsers(dest="cmd", required=True)

    pu = sub.add_parser("unpack", help="Losslessly unpack PPTX in true presentation slide order")
    pu.add_argument("pptx")
    pu.add_argument("out_dir")
    pu.set_defaults(func=cmd_unpack)

    ps = sub.add_parser("scan-assets", help="Scan a folder of images/CAD/docs into a triage skeleton JSON")
    ps.add_argument("assets_dir")
    ps.add_argument("output")
    ps.set_defaults(func=cmd_scan_assets)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
