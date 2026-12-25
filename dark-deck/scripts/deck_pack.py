#!/usr/bin/env python3
"""Zero-dependency 16:9 OOXML PPTX packer, ECMA-376 structural verifier, and contact-sheet builder.

Backends supported:
- pack-images: Full-bleed 2K/16:9 slide images (+ optional notes from deck.spec.json)
- pack-hybrid: Background image (optional) + native editable PPTX text boxes, accent lines, pagination, notes
- verify: Strict ZIP safety, XML validity, 16:9 aspect, rId closure, orphan media, and optional spec count match
- contact-sheet: Zero-dependency N-column overview PNG with slide number badges for visual QA
"""

from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from typing import Any
from xml.sax.saxutils import escape

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from _png_io import (  # noqa: E402
    ImageError,
    composite_labels_into_box,
    load_image,
    make_image,
    parse_hex_color,
    read_image_size,
    save_png,
)

SLIDE_W = 12192000  # 13.333 in (16:9 widescreen)
SLIDE_H = 6858000   # 7.5 in
NOTES_W = 6858000
NOTES_H = 9144000
IMG_EXTS = {".png", ".jpg", ".jpeg"}
MAX_VERIFY_ENTRIES = 5000
MAX_VERIFY_SINGLE = 100 * 1024 * 1024
MAX_VERIFY_TOTAL = 500 * 1024 * 1024

XML_HDR = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
R_ID = f"{{{R_NS}}}id"
R_EMBED = f"{{{R_NS}}}embed"


def _natural_key(name: str) -> list[Any]:
    return [int(tok) if tok.isdigit() else tok.lower() for tok in re.split(r"(\d+)", name)]


def _list_slide_images(images_dir: str) -> list[str]:
    if not os.path.isdir(images_dir):
        raise FileNotFoundError(f"images directory not found: {images_dir}")
    files = [
        f
        for f in os.listdir(images_dir)
        if not f.startswith(".")
        and os.path.isfile(os.path.join(images_dir, f))
        and os.path.splitext(f)[1].lower() in IMG_EXTS
    ]
    files.sort(key=_natural_key)
    return [os.path.join(images_dir, f) for f in files]


def _hex_no_hash(color: str, fallback: str) -> str:
    s = (color or "").strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) == 6 and all(c in "0123456789abcdefABCDEF" for c in s):
        return s.upper()
    return fallback


def _fit_contain(src_w: int, src_h: int, box_w: int, box_h: int) -> tuple[int, int, int, int]:
    if src_w <= 0 or src_h <= 0:
        return (0, 0, box_w, box_h)
    src_r = src_w / src_h
    box_r = box_w / box_h
    if src_r >= box_r:
        w = box_w
        h = int(round(box_w / src_r))
        return (0, (box_h - h) // 2, w, h)
    h = box_h
    w = int(round(box_h * src_r))
    return ((box_w - w) // 2, 0, w, h)


def _xml_text(s: str) -> str:
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", s or "")
    return escape(cleaned)


def _theme_xml(accent_hex: str, bg_hex: str, fg_hex: str, display_font: str = "Songti SC", body_font: str = "PingFang SC") -> str:
    df_esc = _xml_text(display_font)
    bf_esc = _xml_text(body_font)
    return (
        f'{XML_HDR}<a:theme xmlns:a="{A_NS}" name="DarkDeck">'
        '<a:themeElements>'
        '<a:clrScheme name="DarkDeck">'
        f'<a:dk1><a:srgbClr val="{bg_hex}"/></a:dk1>'
        f'<a:lt1><a:srgbClr val="{fg_hex}"/></a:lt1>'
        '<a:dk2><a:srgbClr val="1E293B"/></a:dk2>'
        '<a:lt2><a:srgbClr val="E2E8F0"/></a:lt2>'
        f'<a:accent1><a:srgbClr val="{accent_hex}"/></a:accent1>'
        '<a:accent2><a:srgbClr val="64748B"/></a:accent2>'
        '<a:accent3><a:srgbClr val="38BDF8"/></a:accent3>'
        '<a:accent4><a:srgbClr val="10B981"/></a:accent4>'
        '<a:accent5><a:srgbClr val="F59E0B"/></a:accent5>'
        '<a:accent6><a:srgbClr val="EF4444"/></a:accent6>'
        f'<a:hlink><a:srgbClr val="{accent_hex}"/></a:hlink>'
        '<a:folHlink><a:srgbClr val="94A3B8"/></a:folHlink>'
        '</a:clrScheme>'
        '<a:fontScheme name="DarkDeck">'
        f'<a:majorFont><a:latin typeface="{df_esc}"/><a:ea typeface="{df_esc}"/><a:cs typeface="{df_esc}"/></a:majorFont>'
        f'<a:minorFont><a:latin typeface="{bf_esc}"/><a:ea typeface="{bf_esc}"/><a:cs typeface="{bf_esc}"/></a:minorFont>'
        '</a:fontScheme>'
        '<a:fmtScheme name="DarkDeck">'
        '<a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
        '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
        '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>'
        '<a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>'
        '<a:ln w="12700"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>'
        '<a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>'
        '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle>'
        '<a:effectStyle><a:effectLst/></a:effectStyle>'
        '<a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
        '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
        '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
        '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>'
        '</a:fmtScheme>'
        '</a:themeElements><a:objectDefaults/><a:extraClrSchemeLst/></a:theme>'
    )


def _slide_master_xml() -> str:
    return (
        f'{XML_HDR}<p:sldMaster xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}">'
        '<p:cSld><p:spTree>'
        '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
        '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        '</p:spTree></p:cSld>'
        '<p:clrMap bg1="dk1" tx1="lt1" bg2="dk2" tx2="lt2" accent1="accent1" accent2="accent2" '
        'accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
        '<p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles>'
        '</p:sldMaster>'
    )


def _slide_layout_xml() -> str:
    return (
        f'{XML_HDR}<p:sldLayout xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}" type="blank" preserve="1">'
        '<p:cSld name="Blank"><p:spTree>'
        '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
        '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        '</p:spTree></p:cSld>'
        '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
        '</p:sldLayout>'
    )


def _notes_master_xml() -> str:
    return (
        f'{XML_HDR}<p:notesMaster xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}">'
        '<p:cSld><p:spTree>'
        '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
        '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        '</p:spTree></p:cSld>'
        '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" '
        'accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        '<p:notesStyle/>'
        '</p:notesMaster>'
    )


def _notes_slide_xml(note_text: str) -> str:
    paras = []
    for line in (note_text or "").splitlines():
        paras.append(
            f'<a:p><a:r><a:rPr lang="zh-CN" sz="1200"/><a:t>{_xml_text(line)}</a:t></a:r></a:p>'
        )
    if not paras:
        paras.append('<a:p><a:endParaRPr lang="zh-CN"/></a:p>')
    return (
        f'{XML_HDR}<p:notes xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}">'
        '<p:cSld><p:spTree>'
        '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
        '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        '<p:sp>'
        '<p:nvSpPr><p:cNvPr id="2" name="NotesBody"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
        '<p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr>'
        '<p:spPr><a:xfrm><a:off x="457200" y="457200"/><a:ext cx="5943600" cy="8229600"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
        f'<p:txBody><a:bodyPr/><a:lstStyle/>{"".join(paras)}</p:txBody>'
        '</p:sp>'
        '</p:spTree></p:cSld>'
        '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
        '</p:notes>'
    )


def _pic_xml(sp_id: int, name: str, rel_id: str, x: int, y: int, cx: int, cy: int) -> str:
    return (
        '<p:pic>'
        f'<p:nvPicPr><p:cNvPr id="{sp_id}" name="{escape(name)}"/>'
        '<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
        f'<p:blipFill><a:blip r:embed="{rel_id}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
        '</p:pic>'
    )


def _rect_xml(sp_id: int, name: str, x: int, y: int, cx: int, cy: int, fill_hex: str) -> str:
    return (
        '<p:sp>'
        f'<p:nvSpPr><p:cNvPr id="{sp_id}" name="{escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'<a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill><a:ln><a:noFill/></a:ln></p:spPr>'
        '<p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody>'
        '</p:sp>'
    )


def _textbox_xml(
    sp_id: int,
    name: str,
    x: int,
    y: int,
    cx: int,
    cy: int,
    lines: list[str],
    font_name: str,
    font_sz_pt: float,
    color_hex: str,
    bold: bool = False,
    align: str = "l",
    space_after_pt: float = 10.0,
) -> str:
    sz = int(round(font_sz_pt * 100))
    spc = int(round(space_after_pt * 100))
    b_attr = ' b="1"' if bold else ""
    f_esc = _xml_text(font_name)
    paras = []
    for line in lines:
        paras.append(
            f'<a:p><a:pPr algn="{align}"><a:spcAft><a:spcPts val="{spc}"/></a:spcAft></a:pPr>'
            f'<a:r><a:rPr lang="zh-CN" sz="{sz}"{b_attr} dirty="0">'
            f'<a:solidFill><a:srgbClr val="{color_hex}"/></a:solidFill>'
            f'<a:latin typeface="{f_esc}"/><a:ea typeface="{f_esc}"/>'
            f'</a:rPr><a:t>{_xml_text(line)}</a:t></a:r></a:p>'
        )
    if not paras:
        paras.append('<a:p><a:endParaRPr lang="zh-CN"/></a:p>')
    return (
        '<p:sp>'
        f'<p:nvSpPr><p:cNvPr id="{sp_id}" name="{escape(name)}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0"/><a:lstStyle/>{"".join(paras)}</p:txBody>'
        '</p:sp>'
    )


def _write_pptx_package(
    out_path: str,
    slide_specs: list[dict[str, Any]],
    title: str,
    bg_hex: str,
    fg_hex: str,
    accent_hex: str,
    display_font: str = "Songti SC",
    body_font: str = "PingFang SC",
) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    used_img_exts: set[str] = set()
    has_notes = any(bool(s.get("notes")) for s in slide_specs)

    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        # Core & app metadata
        zf.writestr(
            "_rels/.rels",
            f'{XML_HDR}<Relationships xmlns="{REL_NS}">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
            '</Relationships>',
        )
        zf.writestr(
            "docProps/core.xml",
            f'{XML_HDR}<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/">'
            f'<dc:title>{_xml_text(title)}</dc:title><dc:creator>Dark Deck</dc:creator></cp:coreProperties>',
        )
        zf.writestr(
            "docProps/app.xml",
            f'{XML_HDR}<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
            f'<Application>Dark Deck</Application><Slides>{len(slide_specs)}</Slides>'
            '<PresentationFormat>Widescreen</PresentationFormat></Properties>',
        )
        zf.writestr("ppt/theme/theme1.xml", _theme_xml(accent_hex, bg_hex, fg_hex, display_font, body_font))
        zf.writestr("ppt/slideMasters/slideMaster1.xml", _slide_master_xml())
        zf.writestr(
            "ppt/slideMasters/_rels/slideMaster1.xml.rels",
            f'{XML_HDR}<Relationships xmlns="{REL_NS}">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
            '</Relationships>',
        )
        zf.writestr("ppt/slideLayouts/slideLayout1.xml", _slide_layout_xml())
        zf.writestr(
            "ppt/slideLayouts/_rels/slideLayout1.xml.rels",
            f'{XML_HDR}<Relationships xmlns="{REL_NS}">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>'
            '</Relationships>',
        )
        zf.writestr(
            "ppt/presProps.xml",
            f'{XML_HDR}<p:presProps xmlns:p="{P_NS}"/>',
        )
        zf.writestr(
            "ppt/viewProps.xml",
            f'{XML_HDR}<p:viewProps xmlns:p="{P_NS}"/>',
        )
        zf.writestr(
            "ppt/tableStyles.xml",
            f'{XML_HDR}<a:tblStyleLst xmlns:a="{A_NS}" def="{{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}}"/>',
        )

        if has_notes:
            zf.writestr("ppt/notesMasters/notesMaster1.xml", _notes_master_xml())
            zf.writestr(
                "ppt/notesMasters/_rels/notesMaster1.xml.rels",
                f'{XML_HDR}<Relationships xmlns="{REL_NS}">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
                '</Relationships>',
            )

        pres_rels: list[str] = [
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>',
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>',
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/presProps" Target="presProps.xml"/>',
            '<Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/viewProps" Target="viewProps.xml"/>',
            '<Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/tableStyles" Target="tableStyles.xml"/>',
        ]
        next_pres_rid = 6
        if has_notes:
            notes_master_rid = f"rId{next_pres_rid}"
            next_pres_rid += 1
            pres_rels.append(
                f'<Relationship Id="{notes_master_rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster" Target="notesMasters/notesMaster1.xml"/>'
            )

        sld_id_xml: list[str] = []
        ct_overrides: list[str] = [
            '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>',
            '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>',
            '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>',
            '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>',
            '<Override PartName="/ppt/presProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presProps+xml"/>',
            '<Override PartName="/ppt/viewProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.viewProps+xml"/>',
            '<Override PartName="/ppt/tableStyles.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.tableStyles+xml"/>',
            '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>',
            '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>',
        ]
        if has_notes:
            ct_overrides.append(
                '<Override PartName="/ppt/notesMasters/notesMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesMaster+xml"/>'
            )

        for idx, sspec in enumerate(slide_specs, start=1):
            s_rid = f"rId{next_pres_rid}"
            next_pres_rid += 1
            pres_rels.append(
                f'<Relationship Id="{s_rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{idx}.xml"/>'
            )
            sld_id_xml.append(f'<p:sldId id="{255 + idx}" r:id="{s_rid}"/>')
            ct_overrides.append(
                f'<Override PartName="/ppt/slides/slide{idx}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
            )

            s_rels: list[str] = [
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
            ]
            s_next_rid = 2
            shapes = list(sspec.get("shapes_xml") or [])

            img_path = sspec.get("image_path")
            if img_path:
                ext = os.path.splitext(img_path)[1].lower()
                if ext == ".jpeg":
                    ext = ".jpg"
                used_img_exts.add(ext)
                media_name = f"slide_{idx:03d}{ext}"
                with open(img_path, "rb") as fh:
                    zf.writestr(f"ppt/media/{media_name}", fh.read())
                img_rid = f"rId{s_next_rid}"
                s_next_rid += 1
                s_rels.append(
                    f'<Relationship Id="{img_rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/{media_name}"/>'
                )
                try:
                    iw, ih, _mime = read_image_size(img_path)
                except ImageError as exc:
                    raise ValueError(f"failed to read image '{img_path}': {exc}") from exc
                px, py, pcx, pcy = _fit_contain(iw, ih, SLIDE_W, SLIDE_H)
                shapes.insert(0, _pic_xml(2, f"SlideImage{idx}", img_rid, px, py, pcx, pcy))

            notes_text = sspec.get("notes")
            if notes_text:
                n_rid = f"rId{s_next_rid}"
                s_next_rid += 1
                s_rels.append(
                    f'<Relationship Id="{n_rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide" Target="../notesSlides/notesSlide{idx}.xml"/>'
                )
                zf.writestr(f"ppt/notesSlides/notesSlide{idx}.xml", _notes_slide_xml(notes_text))
                zf.writestr(
                    f"ppt/notesSlides/_rels/notesSlide{idx}.xml.rels",
                    f'{XML_HDR}<Relationships xmlns="{REL_NS}">'
                    f'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="../slides/slide{idx}.xml"/>'
                    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster" Target="../notesMasters/notesMaster1.xml"/>'
                    '</Relationships>',
                )
                ct_overrides.append(
                    f'<Override PartName="/ppt/notesSlides/notesSlide{idx}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"/>'
                )

            slide_bg_hex = _hex_no_hash(sspec.get("bg_hex", ""), bg_hex)
            slide_xml = (
                f'{XML_HDR}<p:sld xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}">'
                '<p:cSld>'
                f'<p:bg><p:bgPr><a:solidFill><a:srgbClr val="{slide_bg_hex}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
                '<p:spTree>'
                '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
                '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
                f'{"".join(shapes)}'
                '</p:spTree></p:cSld>'
                '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
                '</p:sld>'
            )
            zf.writestr(f"ppt/slides/slide{idx}.xml", slide_xml)
            zf.writestr(
                f"ppt/slides/_rels/slide{idx}.xml.rels",
                f'{XML_HDR}<Relationships xmlns="{REL_NS}">{"".join(s_rels)}</Relationships>',
            )

        notes_master_list = (
            f'<p:notesMasterIdLst><p:notesMasterId r:id="{notes_master_rid}"/></p:notesMasterIdLst>'
            if has_notes
            else ""
        )
        zf.writestr(
            "ppt/presentation.xml",
            f'{XML_HDR}<p:presentation xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}" saveSubsetFonts="1">'
            '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
            f'{notes_master_list}'
            f'<p:sldIdLst>{"".join(sld_id_xml)}</p:sldIdLst>'
            f'<p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}" type="screen16x9"/>'
            f'<p:notesSz cx="{NOTES_W}" cy="{NOTES_H}"/>'
            '</p:presentation>',
        )
        zf.writestr(
            "ppt/_rels/presentation.xml.rels",
            f'{XML_HDR}<Relationships xmlns="{REL_NS}">{"".join(pres_rels)}</Relationships>',
        )

        ct_defaults = [
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
            '<Default Extension="xml" ContentType="application/xml"/>',
        ]
        if ".png" in used_img_exts:
            ct_defaults.append('<Default Extension="png" ContentType="image/png"/>')
        if ".jpg" in used_img_exts:
            ct_defaults.append('<Default Extension="jpg" ContentType="image/jpeg"/>')
        zf.writestr(
            "[Content_Types].xml",
            f'{XML_HDR}<Types xmlns="{CT_NS}">{"".join(ct_defaults)}{"".join(ct_overrides)}</Types>',
        )


def cmd_pack_images(args: argparse.Namespace) -> int:
    images = _list_slide_images(args.images_dir)
    if not images:
        print(f"ERROR: no PNG/JPG images found in {args.images_dir}", file=sys.stderr)
        return 1
    title = args.title or os.path.basename(args.output)
    bg_hex = "0B1626"
    fg_hex = "F2F4F8"
    accent_hex = "C9A462"
    notes_list: list[str] = [""] * len(images)

    if args.spec:
        with open(args.spec, encoding="utf-8") as fh:
            spec = json.load(fh)
        title = spec.get("meta", {}).get("title", title)
        pal = spec.get("design_system", {}).get("palette", {})
        bg_hex = _hex_no_hash(pal.get("background", ""), bg_hex)
        fg_hex = _hex_no_hash(pal.get("text", ""), fg_hex)
        accent_hex = _hex_no_hash(pal.get("accent", ""), accent_hex)
        slides = spec.get("slides") or []
        if len(slides) != len(images):
            print(
                f"ERROR: slide count mismatch (images={len(images)} != spec.slides={len(slides)})",
                file=sys.stderr,
            )
            return 1
        notes_list = [str(s.get("notes") or "") for s in slides]

    slide_specs = [
        {"image_path": img_p, "shapes_xml": [], "notes": notes_list[i], "bg_hex": bg_hex}
        for i, img_p in enumerate(images)
    ]
    try:
        _write_pptx_package(args.output, slide_specs, title, bg_hex, fg_hex, accent_hex)
    except (ValueError, ImageError, OSError) as exc:
        print(f"ERROR: failed to pack PPTX: {exc}", file=sys.stderr)
        return 1
    print(f"OK packed {len(slide_specs)} full-image 16:9 slide(s) -> {args.output}")
    return 0


def cmd_pack_hybrid(args: argparse.Namespace) -> int:
    with open(args.spec, encoding="utf-8") as fh:
        spec = json.load(fh)
    slides = spec.get("slides") or []
    if not slides:
        print("ERROR: spec contains no slides", file=sys.stderr)
        return 1

    ds = spec.get("design_system") or {}
    pal = ds.get("palette") or {}
    typo = ds.get("typography") or {}
    bg_hex = _hex_no_hash(pal.get("background", ""), "0B1626")
    fg_hex = _hex_no_hash(pal.get("text", ""), "F2F4F8")
    muted_hex = _hex_no_hash(pal.get("muted", ""), "9AA8BE")
    accent_hex = _hex_no_hash(pal.get("accent", ""), "C9A462")
    display_font = str(typo.get("display") or "Songti SC")
    body_font = str(typo.get("body") or "PingFang SC")
    metrics = {m["id"]: m for m in spec.get("metrics") or [] if isinstance(m, dict) and "id" in m}

    bg_images = _list_slide_images(args.bg_dir) if args.bg_dir else []
    if bg_images and len(bg_images) != len(slides):
        print(
            f"ERROR: bg-dir image count ({len(bg_images)}) != spec.slides ({len(slides)})",
            file=sys.stderr,
        )
        return 1

    slide_specs: list[dict[str, Any]] = []
    for idx, slide in enumerate(slides):
        shapes: list[str] = []
        sp_id = 3
        role = slide.get("role", "content")
        title_txt = str(slide.get("title") or "")
        subtitle_txt = str(slide.get("subtitle") or "")
        bullets = [str(b) for b in slide.get("bullets") or []]
        pn = str(slide.get("display_page_number") or "")

        if role == "cover":
            shapes.append(_rect_xml(sp_id, "AccentBar", 914400, 2150000, 1200000, 50800, accent_hex))
            sp_id += 1
            shapes.append(
                _textbox_xml(sp_id, "CoverTitle", 914400, 2380000, 10363200, 1800000, [title_txt], display_font, 46, fg_hex, bold=True)
            )
            sp_id += 1
            if subtitle_txt:
                shapes.append(
                    _textbox_xml(sp_id, "CoverSubtitle", 914400, 4200000, 9600000, 900000, [subtitle_txt], body_font, 20, muted_hex)
                )
                sp_id += 1
        else:
            shapes.append(_rect_xml(sp_id, "TopRule", 762000, 1320000, 10668000, 19050, accent_hex))
            sp_id += 1
            shapes.append(
                _textbox_xml(sp_id, "SlideTitle", 762000, 560000, 10668000, 680000, [title_txt], display_font, 30, fg_hex, bold=True)
            )
            sp_id += 1
            content_y = 1650000
            if subtitle_txt:
                shapes.append(
                    _textbox_xml(sp_id, "SlideSub", 762000, content_y, 10668000, 450000, [subtitle_txt], body_font, 16, muted_hex)
                )
                sp_id += 1
                content_y += 520000
            if bullets:
                shapes.append(
                    _textbox_xml(
                        sp_id,
                        "BodyBullets",
                        762000,
                        content_y,
                        6400000 if slide.get("metric_refs") else 10668000,
                        4200000,
                        [f"•  {b}" for b in bullets],
                        body_font,
                        18,
                        fg_hex,
                        space_after_pt=14,
                    )
                )
                sp_id += 1
            mrefs = [mid for mid in slide.get("metric_refs") or [] if mid in metrics]
            if mrefs:
                my = content_y
                for mid in mrefs[:3]:
                    m = metrics[mid]
                    shapes.append(
                        _textbox_xml(sp_id, f"MetricVal_{mid}", 7600000, my, 3830000, 520000, [str(m.get("value", ""))], display_font, 32, accent_hex, bold=True, align="r", space_after_pt=2)
                    )
                    sp_id += 1
                    shapes.append(
                        _textbox_xml(sp_id, f"MetricLbl_{mid}", 7600000, my + 500000, 3830000, 320000, [str(m.get("label", ""))], body_font, 13, muted_hex, align="r", space_after_pt=0)
                    )
                    sp_id += 1
                    my += 1100000
            if pn:
                shapes.append(
                    _textbox_xml(sp_id, "PageNumber", 9800000, 6280000, 1630000, 320000, [pn], body_font, 12, muted_hex, align="r", space_after_pt=0)
                )
                sp_id += 1

        slide_specs.append(
            {
                "image_path": bg_images[idx] if bg_images else None,
                "shapes_xml": shapes,
                "notes": str(slide.get("notes") or ""),
                "bg_hex": bg_hex,
            }
        )

    try:
        _write_pptx_package(
            args.output,
            slide_specs,
            spec.get("meta", {}).get("title", "Dark Deck"),
            bg_hex,
            fg_hex,
            accent_hex,
            display_font=display_font,
            body_font=body_font,
        )
    except (ValueError, ImageError, OSError) as exc:
        print(f"ERROR: failed to pack PPTX: {exc}", file=sys.stderr)
        return 1
    mode = "hybrid" if bg_images else "native"
    print(f"OK packed {len(slide_specs)} {mode} editable 16:9 slide(s) -> {args.output}")
    return 0


def _rels_path(part_path: str) -> str:
    d = posixpath.dirname(part_path)
    b = posixpath.basename(part_path)
    return f"{d}/_rels/{b}.rels" if d else f"_rels/{b}.rels"


def _resolve_part(base_part: str, target: str) -> str:
    if target.startswith("/"):
        return posixpath.normpath(target.lstrip("/"))
    return posixpath.normpath(posixpath.join(posixpath.dirname(base_part), target))


def cmd_verify(args: argparse.Namespace) -> int:
    errors: list[str] = []
    pptx_path = os.path.abspath(args.pptx)
    if not os.path.isfile(pptx_path):
        print(f"FAIL: file not found: {pptx_path}", file=sys.stderr)
        return 1

    try:
        zf = zipfile.ZipFile(pptx_path, "r")
    except Exception as exc:
        print(f"FAIL: invalid ZIP archive: {exc}", file=sys.stderr)
        return 1

    with zf:
        infos = zf.infolist()
        if len(infos) > MAX_VERIFY_ENTRIES:
            errors.append(f"ZIP entry count exceeds limit ({len(infos)})")
        total_bytes = 0
        for info in infos:
            norm = posixpath.normpath(info.filename.replace("\\", "/"))
            if norm.startswith("/") or norm == ".." or norm.startswith("../") or "/../" in norm:
                errors.append(f"unsafe ZIP path: {info.filename}")
            if ((info.external_attr >> 16) & 0o170000) == 0o120000:
                errors.append(f"forbidden symlink entry in ZIP: {info.filename}")
            if info.flag_bits & 0x1:
                errors.append(f"encrypted entry in ZIP: {info.filename}")
            if info.file_size > MAX_VERIFY_SINGLE:
                errors.append(f"ZIP entry too large: {info.filename}")
            total_bytes += info.file_size
        if total_bytes > MAX_VERIFY_TOTAL:
            errors.append(f"ZIP total uncompressed bytes exceed limit ({total_bytes})")

        names = set(zf.namelist())
        for req in ("[Content_Types].xml", "_rels/.rels", "ppt/presentation.xml", "ppt/_rels/presentation.xml.rels"):
            if req not in names:
                errors.append(f"missing required OOXML part: {req}")

        parsed: dict[str, ET.Element] = {}
        for name in sorted(names):
            if name.endswith((".xml", ".rels")):
                try:
                    parsed[name] = ET.fromstring(zf.read(name))
                except Exception as exc:
                    errors.append(f"invalid XML in {name}: {exc}")

        if "_rels/.rels" in parsed:
            root_targets = [
                _resolve_part("", el.attrib.get("Target", ""))
                for el in parsed["_rels/.rels"]
                if el.attrib.get("TargetMode", "Internal") == "Internal"
            ]
            if "ppt/presentation.xml" not in root_targets:
                errors.append("_rels/.rels does not reference ppt/presentation.xml")

        # Validate content types cover slides and media extensions
        if "[Content_Types].xml" in parsed:
            ct = parsed["[Content_Types].xml"]
            default_exts = {
                el.attrib.get("Extension", "").lower()
                for el in ct
                if el.tag.endswith("Default")
            }
            overrides = {
                el.attrib.get("PartName", "")
                for el in ct
                if el.tag.endswith("Override")
            }
            for name in sorted(names):
                if name.startswith("ppt/slides/slide") and name.endswith(".xml"):
                    if f"/{name}" not in overrides:
                        errors.append(f"[Content_Types].xml missing Override for /{name}")
                if name.startswith("ppt/media/"):
                    ext = os.path.splitext(name)[1].lower().lstrip(".")
                    if ext and ext not in default_exts and f"/{name}" not in overrides:
                        errors.append(f"[Content_Types].xml missing content type for {name}")

        # Validate 16:9 canvas & slide list
        slide_parts: list[str] = []
        if "ppt/presentation.xml" in parsed and "ppt/_rels/presentation.xml.rels" in parsed:
            pres = parsed["ppt/presentation.xml"]
            sld_sz = pres.find(f"{{{P_NS}}}sldSz")
            if sld_sz is None:
                errors.append("ppt/presentation.xml missing p:sldSz")
            else:
                try:
                    cx = int(sld_sz.attrib.get("cx", "0"))
                    cy = int(sld_sz.attrib.get("cy", "0"))
                except ValueError:
                    cx, cy = 0, 0
                if cy <= 0 or abs((cx / cy) - (16.0 / 9.0)) > 0.02:
                    errors.append(f"presentation size {cx}x{cy} is not 16:9")

            pres_rels = {}
            for el in parsed["ppt/_rels/presentation.xml.rels"]:
                rid = el.attrib.get("Id", "")
                if rid in pres_rels:
                    errors.append(f"duplicate rId in presentation.xml.rels: {rid}")
                pres_rels[rid] = el.attrib.get("Target", "")

            for sm in pres.findall(f"{{{P_NS}}}sldMasterIdLst/{{{P_NS}}}sldMasterId"):
                sm_rid = sm.attrib.get(R_ID, "")
                if sm_rid not in pres_rels or _resolve_part("ppt/presentation.xml", pres_rels[sm_rid]) not in names:
                    errors.append(f"broken slideMaster relationship: r:id='{sm_rid}'")
            for nm in pres.findall(f"{{{P_NS}}}notesMasterIdLst/{{{P_NS}}}notesMasterId"):
                nm_rid = nm.attrib.get(R_ID, "")
                if nm_rid not in pres_rels or _resolve_part("ppt/presentation.xml", pres_rels[nm_rid]) not in names:
                    errors.append(f"broken notesMaster relationship: r:id='{nm_rid}'")

            seen_ids: set[str] = set()
            seen_rids: set[str] = set()
            for sld in pres.findall(f"{{{P_NS}}}sldIdLst/{{{P_NS}}}sldId"):
                sid = sld.attrib.get("id", "")
                rid = sld.attrib.get(R_ID, "")
                if sid in seen_ids:
                    errors.append(f"duplicate p:sldId id='{sid}'")
                if rid in seen_rids:
                    errors.append(f"duplicate p:sldId r:id='{rid}'")
                seen_ids.add(sid)
                seen_rids.add(rid)
                target = pres_rels.get(rid)
                if not target:
                    errors.append(f"p:sldId r:id='{rid}' missing from presentation.xml.rels")
                    continue
                resolved = _resolve_part("ppt/presentation.xml", target)
                if resolved not in names:
                    errors.append(f"missing slide part referenced by {rid}: {resolved}")
                else:
                    slide_parts.append(resolved)

        # Validate slide rels & media closure
        referenced_media: set[str] = set()
        for sp in slide_parts:
            rp = _rels_path(sp)
            if rp not in parsed:
                errors.append(f"missing rels part for slide: {rp}")
                continue
            rmap: dict[str, str] = {}
            for el in parsed[rp]:
                if el.attrib.get("TargetMode", "Internal") != "Internal":
                    continue
                rid = el.attrib.get("Id", "")
                target = _resolve_part(sp, el.attrib.get("Target", ""))
                rmap[rid] = target
                if target not in names:
                    errors.append(f"{rp}: broken target '{target}' (rId={rid})")
                if target.startswith("ppt/media/"):
                    referenced_media.add(target)
            for blip in parsed[sp].findall(f".//{{{A_NS}}}blip"):
                embed = blip.attrib.get(R_EMBED, "")
                if embed and embed not in rmap:
                    errors.append(f"{sp}: a:blip references missing rId='{embed}'")
            for rid, target in rmap.items():
                if target.startswith("ppt/notesSlides/") and target.endswith(".xml"):
                    nrp = _rels_path(target)
                    if nrp not in parsed:
                        errors.append(f"missing rels part for notesSlide: {nrp}")
                    else:
                        for nel in parsed[nrp]:
                            if nel.attrib.get("TargetMode", "Internal") != "Internal":
                                continue
                            nt = _resolve_part(target, nel.attrib.get("Target", ""))
                            if nt not in names:
                                errors.append(f"{nrp}: broken target '{nt}'")

        all_media = {n for n in names if n.startswith("ppt/media/")}
        orphans = sorted(all_media - referenced_media)
        if orphans:
            errors.append(f"orphan unreferenced media file(s): {', '.join(orphans)}")

        if args.spec:
            with open(args.spec, encoding="utf-8") as fh:
                spec = json.load(fh)
            expected_n = len(spec.get("slides") or [])
            if len(slide_parts) != expected_n:
                errors.append(f"slide count {len(slide_parts)} != spec.slides {expected_n}")

    if errors:
        print(f"FAIL ({len(errors)} error(s)):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(
        f"PASS: valid 16:9 OOXML ({len(slide_parts)} slides, {len(referenced_media)} media, 0 broken refs, 0 orphans)"
    )
    return 0


def cmd_contact_sheet(args: argparse.Namespace) -> int:
    images = _list_slide_images(args.images_dir)
    if not images:
        print(f"ERROR: no images found in {args.images_dir}", file=sys.stderr)
        return 1
    cols = max(1, int(args.cols))
    tw = max(80, int(args.thumb_width))
    th = max(45, int(round(tw * 9 / 16)))
    pad = max(8, int(args.gap))
    label_h = 26
    rows = (len(images) + cols - 1) // cols
    sheet_w = pad + cols * (tw + pad)
    sheet_h = pad + rows * (th + label_h + pad)
    bg = parse_hex_color(args.bg_color)
    card_bg = (min(255, bg[0] + 18), min(255, bg[1] + 22), min(255, bg[2] + 30), 255)
    text_col = (242, 244, 248, 255)

    sheet = make_image(sheet_w, sheet_h, bg)
    for idx, img_path in enumerate(images, start=1):
        r = (idx - 1) // cols
        c = (idx - 1) % cols
        x0 = pad + c * (tw + pad)
        y0 = pad + r * (th + label_h + pad)
        sheet.fill_rect(x0, y0, tw, th + label_h, card_bg)
        composite_labels_into_box(
            sheet,
            f"{idx:02d}/{len(images):02d}",
            (x0 + 8, y0 + 2, tw - 16, label_h - 4),
            color=text_col,
            align="left",
            allow_pil=not args.no_pil,
        )
        try:
            im = load_image(img_path, allow_optional_backends=not args.no_pil)
        except ImageError as exc:
            print(f"ERROR: failed to load slide image '{img_path}': {exc}", file=sys.stderr)
            return 1
        # Preserve aspect inside thumbnail slot
        scale = min(tw / im.width, th / im.height)
        nw = max(1, int(round(im.width * scale)))
        nh = max(1, int(round(im.height * scale)))
        thumb = im.resize_bilinear(nw, nh)
        sheet.paste_rgba(thumb, x0 + (tw - nw) // 2, y0 + label_h + (th - nh) // 2, alpha_composite=False)

    save_png(sheet, args.output, allow_pil=not args.no_pil)
    print(f"OK contact-sheet ({len(images)} slides, {cols} cols, {sheet_w}x{sheet_h}) -> {args.output}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Dark Deck 16:9 OOXML packer, verifier, and contact-sheet tool.")
    sub = p.add_subparsers(dest="cmd", required=True)

    pi = sub.add_parser("pack-images", help="Pack full-bleed slide images into a 16:9 PPTX")
    pi.add_argument("images_dir")
    pi.add_argument("output")
    pi.add_argument("--spec", help="Optional deck.spec.json to attach notes, theme, and check slide count")
    pi.add_argument("--title")
    pi.set_defaults(func=cmd_pack_images)

    ph = sub.add_parser("pack-hybrid", help="Pack native editable PPTX (with optional background images)")
    ph.add_argument("spec")
    ph.add_argument("output")
    ph.add_argument("--bg-dir", help="Optional folder of background images matching slide count")
    ph.set_defaults(func=cmd_pack_hybrid)

    pv = sub.add_parser("verify", help="Verify ECMA-376 structure, ZIP safety, 16:9 ratio, and ref closure")
    pv.add_argument("pptx")
    pv.add_argument("--spec", help="Optional deck.spec.json to verify exact slide count")
    pv.set_defaults(func=cmd_verify)

    pc = sub.add_parser("contact-sheet", help="Generate N-column PNG overview grid for visual QA")
    pc.add_argument("images_dir")
    pc.add_argument("output")
    pc.add_argument("--cols", type=int, default=5)
    pc.add_argument("--thumb-width", type=int, default=320)
    pc.add_argument("--gap", type=int, default=16)
    pc.add_argument("--bg-color", default="#0B1626")
    pc.add_argument("--no-pil", action="store_true", help="Force pure-stdlib PNG path")
    pc.set_defaults(func=cmd_contact_sheet)
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
