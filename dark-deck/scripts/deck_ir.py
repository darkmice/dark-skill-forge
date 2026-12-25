#!/usr/bin/env python3
"""Canonical Deck Spec IR CLI: init, validate (INV-1..5 & INV-7), compile-prompts, renumber.

Zero external dependencies (Python 3 standard library only).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any

VALID_AUDIENCES = {"gov", "vc", "exec", "enterprise", "keynote", "tech"}
VALID_TRACKS = {"0_to_1", "0.5_to_1"}
VALID_SELECTION_STATUS = {"draft", "options_presented", "confirmed"}
VALID_RULE_TYPES = {"ban_text", "ban_pattern", "ban_visual"}
VALID_METRIC_SOURCES = {
    "user_provided",
    "source_doc",
    "public_verified",
    "assumption",
    "placeholder_tbd",
}
VALID_METRIC_STATUS = {"confirmed", "tbd"}
VALID_DISPOSITIONS = {
    "preserve",
    "cad_overlay",
    "photo_edit",
    "redraw_unified",
    "reference_only",
}
VALID_RENDER_MODES = {"full_image", "full_redraw", "hybrid", "native", "composite"}
SAFE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")

AUDIENCE_DEFAULT_STYLE = {
    "gov": ("W1", "深海曜石精装展厅灯箱 + 拉丝鎏金双线画框", "#0B1626", "#122138", "#F2F4F8", "#9AA8BE", "#C9A462", "精装宋体", "现代黑体"),
    "vc": ("W3", "瑞士建筑网格 + 非对称大序号", "#F4F6F9", "#FFFFFF", "#111317", "#5B6472", "#1A4CE0", "高反差几何黑体", "现代无衬线体"),
    "exec": ("W7", "金融研究报刊 + 严密图表栅格", "#FFFFFF", "#F5F7FA", "#142640", "#5D6B82", "#166534", "权威衬线宋体", "高可读无衬线体"),
    "enterprise": ("W1", "商务精装画册 + 客户价值对比结构", "#0F172A", "#1E293B", "#F8FAFC", "#94A3B8", "#D4A853", "精装宋体", "现代黑体"),
    "keynote": ("W4", "暗房光学发布台 + 聚光高反差极简", "#090A0D", "#14161D", "#EEF1F6", "#8B93A7", "#38BDF8", "锐利压缩黑体", "清晰无衬线体"),
    "tech": ("W5", "精密工程蓝图 + 坐标标尺", "#0E1B2A", "#16263A", "#E6EDF5", "#8FA3BA", "#F59E0B", "工业等宽黑体", "清晰无衬线体"),
}


def format_page_number(fmt: str, page: int, total: int) -> str:
    """Safely format page number templates without exposing arbitrary Python format expressions."""
    def repl(match: re.Match[str]) -> str:
        key = match.group(1)
        spec = match.group(2) or ""
        val = page if key == "page" else total
        if spec == "":
            return str(val)
        if re.fullmatch(r"0?[1-9]d", spec):
            width = int(spec[:-1])
            return f"{val:0{width}d}"
        raise ValueError(f"unsupported pagination format token: {match.group(0)}")

    token_re = re.compile(r"\{(page|total)(?::([^}]*))?\}")
    result = token_re.sub(repl, fmt)
    if "{" in result or "}" in result:
        raise ValueError(f"unsupported placeholder in pagination.format: {fmt}")
    return result


def load_spec(path: str) -> dict[str, Any]:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("deck spec root must be a JSON object")
    return data


def save_spec(path: str, spec: dict[str, Any]) -> None:
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def cmd_init(args: argparse.Namespace) -> int:
    if os.path.exists(args.output) and not args.force:
        print(f"ERROR: output already exists (use --force to overwrite): {args.output}", file=sys.stderr)
        return 1
    arch_id, summary, bg, surface, fg, muted, accent, display_f, body_f = AUDIENCE_DEFAULT_STYLE[args.audience]
    spec: dict[str, Any] = {
        "schema_version": "1.0",
        "meta": {
            "title": args.title,
            "subtitle": args.subtitle,
            "audience": args.audience,
            "track": args.track,
            "canvas": {"width_px": 1920, "height_px": 1080, "aspect": "16:9"},
            "pagination": {"hide_on_cover": True, "format": "{page:02d} / {total:02d}"},
        },
        "design_system": {
            "selection_status": "draft",
            "archetype_options_presented": 0,
            "user_reference_locked": False,
            "selected_archetype_id": arch_id,
            "worldview_summary": summary,
            "palette": {
                "background": bg,
                "surface": surface,
                "text": fg,
                "muted": muted,
                "accent": accent,
            },
            "typography": {
                "display": display_f,
                "body": body_f,
                "numbers": body_f,
                "extra_families_allowed": False,
            },
            "header_decor_en": "",
        },
        "rejected_rules": [
            {
                "id": "rej_marketing_fluff",
                "date": "2026-01-01",
                "reason": "禁止空洞营销口号",
                "rule_type": "ban_text",
                "pattern": "全面赋能",
            }
        ],
        "metrics": [],
        "assets": [],
        "entities": [],
        "locations": [],
        "slides": [
            {
                "id": "s01",
                "order": 1,
                "role": "cover",
                "title": args.title,
                "subtitle": args.subtitle,
                "display_page_number": "",
                "render_mode": "full_image",
                "asset_refs": [],
                "location_id": None,
                "entities": [],
                "entity_overrides": [],
                "metric_refs": [],
                "bullets": [],
                "claims": [],
                "visual_intent": f"{summary}主视觉封面",
                "notes": "开场陈述本次提案的核心判断与决策诉求。",
                "qa_status": "pending",
            },
            {
                "id": "s02",
                "order": 2,
                "role": "content",
                "title": "请替换为本页唯一结论标题",
                "subtitle": "",
                "display_page_number": "02 / 02",
                "render_mode": "full_image",
                "asset_refs": [],
                "location_id": None,
                "entities": [],
                "entity_overrides": [],
                "metric_refs": [],
                "bullets": ["核心证据要点 1", "核心证据要点 2"],
                "claims": [],
                "visual_intent": "简洁双栏或主次对比信息排版",
                "notes": "补充数据口径与细节。",
                "qa_status": "pending",
            },
        ],
    }
    save_spec(args.output, spec)
    print(f"OK initialized {args.output} (audience={args.audience}, track={args.track})")
    return 0


def _collect_slide_texts(slide: dict[str, Any]) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for k in ("title", "subtitle", "visual_intent"):
        v = slide.get(k)
        if isinstance(v, str) and v:
            out.append((k, v))
    for idx, b in enumerate(slide.get("bullets") or []):
        if isinstance(b, str) and b:
            out.append((f"bullets[{idx}]", b))
    for idx, c in enumerate(slide.get("claims") or []):
        if isinstance(c, dict) and isinstance(c.get("text"), str) and c["text"]:
            out.append((f"claims[{idx}].text", c["text"]))
    return out


def validate_spec(spec: dict[str, Any], strict_render: bool = False) -> list[str]:
    errors: list[str] = []

    meta = spec.get("meta")
    if not isinstance(meta, dict):
        return ["INV-1: missing 'meta' object"]
    if meta.get("audience") not in VALID_AUDIENCES:
        errors.append(f"INV-1: invalid meta.audience '{meta.get('audience')}' (expected one of {sorted(VALID_AUDIENCES)})")
    if meta.get("track") not in VALID_TRACKS:
        errors.append(f"INV-1: invalid meta.track '{meta.get('track')}'")
    canvas = meta.get("canvas") or {}
    cw = canvas.get("width_px")
    ch = canvas.get("height_px")
    if not (isinstance(cw, int) and isinstance(ch, int) and cw > 0 and ch > 0):
        errors.append("INV-6: meta.canvas width_px/height_px must be positive integers")
    elif abs((cw / ch) - (16.0 / 9.0)) > 0.02:
        errors.append(f"INV-6: meta.canvas ratio {cw}x{ch} deviates from 16:9")

    pagination = meta.get("pagination") or {}
    hide_on_cover = bool(pagination.get("hide_on_cover", True))
    pag_fmt = str(pagination.get("format", "{page:02d} / {total:02d}"))
    try:
        _ = format_page_number(pag_fmt, 2, 10)
    except ValueError as exc:
        errors.append(f"INV-4: {exc}")
        pag_fmt = "{page:02d} / {total:02d}"

    # Design System & INV-7 (taste translation gate)
    ds = spec.get("design_system")
    if not isinstance(ds, dict):
        errors.append("INV-7: missing 'design_system' object")
        ds = {}
    sel_status = ds.get("selection_status")
    if sel_status not in VALID_SELECTION_STATUS:
        errors.append(f"INV-7: invalid design_system.selection_status '{sel_status}'")
    opts_n = int(ds.get("archetype_options_presented") or 0)
    ref_locked = bool(ds.get("user_reference_locked", False))
    if strict_render:
        if sel_status != "confirmed":
            errors.append(
                f"INV-7: strict-render blocked because design_system.selection_status='{sel_status}' != 'confirmed'"
            )
        if not ref_locked and opts_n < 3:
            errors.append(
                f"INV-7: strict-render blocked; present >=3 heterogeneous style archetypes (got {opts_n}) or lock user reference"
            )

    # Typography lock (INV-4)
    typo = ds.get("typography")
    if not isinstance(typo, dict) or not typo.get("display") or not typo.get("body"):
        errors.append("INV-4: design_system.typography must define non-empty 'display' and 'body'")
        typo = {}
    extra_families = typo.get("extra_families_allowed", False)
    allowed_fonts = {str(typo.get("display", "")).strip(), str(typo.get("body", "")).strip()}
    if typo.get("numbers"):
        allowed_fonts.add(str(typo["numbers"]).strip())
    if typo.get("mono"):
        allowed_fonts.add(str(typo["mono"]).strip())
    allowed_fonts.discard("")
    if ds.get("header_decor_en"):
        errors.append(
            f"INV-4: non-empty design_system.header_decor_en '{ds.get('header_decor_en')}' violates clean Chinese header rule"
        )

    # Rejected rules (INV-4)
    ban_texts: list[tuple[str, str]] = []
    ban_patterns: list[tuple[str, re.Pattern[str], str]] = []
    for r in spec.get("rejected_rules") or []:
        if not isinstance(r, dict):
            errors.append("INV-4: rejected_rules entry must be an object")
            continue
        rid = str(r.get("id") or "unknown")
        rtype = r.get("rule_type")
        pat = r.get("pattern")
        if rtype not in VALID_RULE_TYPES or not isinstance(pat, str) or not pat:
            errors.append(f"INV-4: invalid rejected_rule '{rid}'")
            continue
        if not r.get("reason"):
            errors.append(f"INV-4: rejected_rule '{rid}' must record human-readable 'reason'")
        if rtype == "ban_text":
            ban_texts.append((rid, pat))
        elif rtype == "ban_pattern":
            try:
                ban_patterns.append((rid, re.compile(pat), pat))
            except re.error as exc:
                errors.append(f"INV-4: invalid regex in rejected_rule '{rid}': {exc}")

    # Metrics ledger (INV-1 & INV-5)
    metrics_by_id: dict[str, dict[str, Any]] = {}
    for m in spec.get("metrics") or []:
        if not isinstance(m, dict):
            errors.append("INV-5: metric entry must be an object")
            continue
        mid = m.get("id")
        if not isinstance(mid, str) or not SAFE_ID_RE.match(mid):
            errors.append(f"INV-5: invalid metric id '{mid}'")
            continue
        if mid in metrics_by_id:
            errors.append(f"INV-1: duplicate metric id '{mid}'")
            continue
        metrics_by_id[mid] = m
        src = m.get("source")
        st = m.get("status")
        if src not in VALID_METRIC_SOURCES:
            errors.append(f"INV-5: metric '{mid}' invalid source '{src}'")
        if st not in VALID_METRIC_STATUS:
            errors.append(f"INV-5: metric '{mid}' invalid status '{st}'")
        if m.get("value") in (None, ""):
            errors.append(f"INV-5: metric '{mid}' missing value")
        if strict_render and (st == "tbd" or src == "placeholder_tbd"):
            errors.append(f"INV-5: strict-render blocked by unconfirmed metric '{mid}' (source={src}, status={st})")

    # Assets (INV-2)
    assets_by_id: dict[str, dict[str, Any]] = {}
    for a in spec.get("assets") or []:
        if not isinstance(a, dict):
            errors.append("INV-2: asset entry must be an object")
            continue
        aid = a.get("id")
        if not isinstance(aid, str) or not SAFE_ID_RE.match(aid):
            errors.append(f"INV-2: invalid asset id '{aid}'")
            continue
        if aid in assets_by_id:
            errors.append(f"INV-2: duplicate asset id '{aid}'")
            continue
        disp = a.get("disposition")
        if disp not in VALID_DISPOSITIONS:
            errors.append(f"INV-2: asset '{aid}' invalid disposition '{disp}'")
        if disp in ("cad_overlay", "photo_edit"):
            if not a.get("allowed_edits") or not a.get("frozen_regions"):
                errors.append(f"INV-2: asset '{aid}' ({disp}) must declare non-empty allowed_edits and frozen_regions")
        assets_by_id[aid] = a

    # Entities & Locations (INV-3)
    entities_by_id: dict[str, dict[str, Any]] = {}
    for e in spec.get("entities") or []:
        if not isinstance(e, dict):
            errors.append("INV-3: entity entry must be an object")
            continue
        eid = e.get("id")
        if not isinstance(eid, str) or not SAFE_ID_RE.match(eid):
            errors.append(f"INV-3: invalid entity id '{eid}'")
            continue
        if eid in entities_by_id:
            errors.append(f"INV-3: duplicate entity id '{eid}'")
            continue
        ref_a = e.get("ref_asset_id")
        if ref_a and ref_a not in assets_by_id:
            errors.append(f"INV-3: entity '{eid}' references unknown ref_asset_id '{ref_a}'")
        if not e.get("canonical_visual_spec"):
            errors.append(f"INV-3: entity '{eid}' missing canonical_visual_spec")
        entities_by_id[eid] = e

    locations_by_id: dict[str, dict[str, Any]] = {}
    for loc in spec.get("locations") or []:
        if not isinstance(loc, dict):
            errors.append("INV-3: location entry must be an object")
            continue
        lid = loc.get("id")
        if not isinstance(lid, str) or not SAFE_ID_RE.match(lid):
            errors.append(f"INV-3: invalid location id '{lid}'")
            continue
        if lid in locations_by_id:
            errors.append(f"INV-3: duplicate location id '{lid}'")
            continue
        ref_a = loc.get("ref_asset_id")
        if ref_a and ref_a not in assets_by_id:
            errors.append(f"INV-3: location '{lid}' references unknown ref_asset_id '{ref_a}'")
        for pe in loc.get("persistent_entities") or []:
            if pe not in entities_by_id:
                errors.append(f"INV-3: location '{lid}' lists unknown persistent entity '{pe}'")
        locations_by_id[lid] = loc

    # Slides validation
    slides = spec.get("slides")
    if not isinstance(slides, list) or not slides:
        errors.append("INV-4: slides must be a non-empty list")
        return errors

    total = len(slides)
    seen_slide_ids: set[str] = set()
    numeric_conflict_unit_re = r"[0-9]+(?:\.[0-9]+)?\s*(?:亿元|万元|亿|万|%|倍|元|人|家|年|个月|㎡|平方米|km²|km)"

    for idx, slide in enumerate(slides, start=1):
        if not isinstance(slide, dict):
            errors.append(f"slide[{idx}] must be an object")
            continue
        sid = slide.get("id")
        if not isinstance(sid, str) or not SAFE_ID_RE.match(sid):
            errors.append(f"slide[{idx}]: invalid slide id '{sid}'")
            sid = f"idx_{idx}"
        elif sid in seen_slide_ids:
            errors.append(f"INV-4: duplicate slide id '{sid}'")
        seen_slide_ids.add(sid)

        # INV-4: order & pagination conservation
        order = slide.get("order")
        if order != idx:
            errors.append(f"INV-4: slide '{sid}' order={order}, expected contiguous {idx}")
        expected_pn = "" if (idx == 1 and hide_on_cover) else format_page_number(pag_fmt, idx, total)
        actual_pn = str(slide.get("display_page_number") or "")
        if actual_pn != expected_pn:
            errors.append(
                f"INV-4: slide '{sid}' display_page_number='{actual_pn}', expected '{expected_pn}'"
            )

        # INV-4: font override check
        for sf in slide.get("font_families") or []:
            sf_s = str(sf).strip()
            if sf_s and sf_s not in allowed_fonts and not extra_families:
                errors.append(
                    f"INV-4: slide '{sid}' introduces unauthorized font family '{sf_s}' (allowed: {sorted(allowed_fonts)})"
                )
        if slide.get("header_decor_en"):
            errors.append(f"INV-4: slide '{sid}' has forbidden English decorative header '{slide.get('header_decor_en')}'")

        # INV-4: rejected rules check across text fields
        for field_name, txt in _collect_slide_texts(slide):
            for rid, needle in ban_texts:
                if needle in txt:
                    errors.append(
                        f"INV-4: slide '{sid}' {field_name} violates rejected rule '{rid}' (banned text: '{needle}')"
                    )
            for rid, cre, raw_pat in ban_patterns:
                if cre.search(txt):
                    errors.append(
                        f"INV-4: slide '{sid}' {field_name} violates rejected rule '{rid}' (banned pattern: '{raw_pat}')"
                    )

        # INV-2: render_mode & asset fidelity
        rmode = slide.get("render_mode")
        if rmode not in VALID_RENDER_MODES:
            errors.append(f"INV-2: slide '{sid}' invalid render_mode '{rmode}'")
        composite_preserve = bool(slide.get("composite_preserve", False))
        for aid in slide.get("asset_refs") or []:
            if aid not in assets_by_id:
                errors.append(f"INV-2: slide '{sid}' references unknown asset '{aid}'")
                continue
            disp = assets_by_id[aid]["disposition"]
            if disp == "preserve" and rmode in ("full_redraw", "full_image") and not composite_preserve:
                errors.append(
                    f"INV-2: slide '{sid}' routes preserve asset '{aid}' into {rmode} without composite_preserve=true"
                )
            if disp == "cad_overlay" and rmode == "full_redraw" and not composite_preserve:
                errors.append(
                    f"INV-2: slide '{sid}' routes cad_overlay asset '{aid}' into full_redraw without composite_preserve=true"
                )

        # INV-3: entity-location continuity graph
        present_entities = list(slide.get("entities") or [])
        for eid in present_entities:
            if eid not in entities_by_id:
                errors.append(f"INV-3: slide '{sid}' references unknown entity '{eid}'")

        overrides: dict[str, dict[str, Any]] = {}
        for ov in slide.get("entity_overrides") or []:
            if not isinstance(ov, dict):
                errors.append(f"INV-3: slide '{sid}' entity_overrides entry must be an object")
                continue
            oeid = ov.get("entity_id")
            if not oeid or oeid not in entities_by_id:
                errors.append(f"INV-3: slide '{sid}' entity_override references unknown entity '{oeid}'")
                continue
            if not ov.get("action") or not ov.get("reason"):
                errors.append(f"INV-3: slide '{sid}' entity_override for '{oeid}' requires action and reason")
                continue
            overrides[oeid] = ov

        # Check explicit entity_ref_overrides consistency
        for ref_ov in slide.get("entity_ref_overrides") or []:
            if not isinstance(ref_ov, dict):
                errors.append(f"INV-3: slide '{sid}' entity_ref_overrides entry must be an object")
                continue
            reid = ref_ov.get("entity_id")
            if not reid or reid not in entities_by_id:
                errors.append(f"INV-3: slide '{sid}' entity_ref_overrides references unknown entity '{reid}'")
                continue
            new_ref = ref_ov.get("ref_asset_id")
            if not new_ref or new_ref not in assets_by_id:
                errors.append(f"INV-3: slide '{sid}' entity_ref_overrides references unknown ref_asset_id '{new_ref}'")
                continue
            canonical_ref = entities_by_id[reid].get("ref_asset_id")
            if canonical_ref and new_ref != canonical_ref and not ref_ov.get("reason"):
                errors.append(
                    f"INV-3: slide '{sid}' swaps ref_asset_id for '{reid}' ({canonical_ref} -> {new_ref}) without reason"
                )

        lid = slide.get("location_id")
        if lid is not None:
            if lid not in locations_by_id:
                errors.append(f"INV-3: slide '{sid}' references unknown location_id '{lid}'")
            else:
                loc = locations_by_id[lid]
                for pe in loc.get("persistent_entities") or []:
                    if pe not in present_entities:
                        ov = overrides.get(pe)
                        if not ov or ov.get("action") not in ("removed", "replaced", "hidden_by_angle"):
                            errors.append(
                                f"INV-3: slide '{sid}' uses location '{lid}' missing persistent entity '{pe}' without authorized entity_overrides"
                            )

        # INV-1: metric_refs & claims consistency
        for mid in slide.get("metric_refs") or []:
            if mid not in metrics_by_id:
                errors.append(f"INV-1: slide '{sid}' references unknown metric_ref '{mid}'")

        for ci, claim in enumerate(slide.get("claims") or []):
            if not isinstance(claim, dict):
                errors.append(f"INV-1: slide '{sid}' claims[{ci}] must be an object")
                continue
            cmid = claim.get("metric_id")
            ctext = str(claim.get("text") or "")
            if cmid not in metrics_by_id:
                errors.append(f"INV-1: slide '{sid}' claims[{ci}] references unknown metric_id '{cmid}'")
                continue
            expected_val = str(metrics_by_id[cmid].get("value") or "")
            if expected_val and expected_val not in ctext:
                errors.append(
                    f"INV-1: slide '{sid}' claims[{ci}] text '{ctext}' conflicts with metric '{cmid}' value '{expected_val}'"
                )

        # Heuristic conflict check for referenced metric labels appearing with mismatched values
        for mid, mobj in metrics_by_id.items():
            label = str(mobj.get("label") or "").strip()
            expected_val = str(mobj.get("value") or "").strip()
            allowed_vars = {str(v) for v in (mobj.get("allow_variants") or [])}
            allowed_vars.add(expected_val)
            if not label or not expected_val:
                continue
            pat = re.compile(re.escape(label) + r"\s*(?:[:：是为约达]?\s*)(" + numeric_conflict_unit_re + r")")
            for field_name, txt in _collect_slide_texts(slide):
                for match in pat.finditer(txt):
                    found = re.sub(r"\s+", "", match.group(1))
                    norm_allowed = {re.sub(r"\s+", "", v) for v in allowed_vars}
                    if found not in norm_allowed:
                        errors.append(
                            f"INV-1: slide '{sid}' {field_name} mentions '{label}' with '{match.group(1)}', expected '{expected_val}'"
                        )

    return errors


def cmd_validate(args: argparse.Namespace) -> int:
    try:
        spec = load_spec(args.spec)
    except Exception as exc:
        print(f"ERROR: failed to load spec: {exc}", file=sys.stderr)
        return 1
    errors = validate_spec(spec, strict_render=args.strict_render)
    if errors:
        print(f"FAIL ({len(errors)} violation(s)):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    mode = "strict-render" if args.strict_render else "draft"
    print(
        f"PASS [{mode}]: {len(spec['slides'])} slides, {len(spec.get('metrics') or [])} metrics, "
        f"{len(spec.get('assets') or [])} assets, {len(spec.get('entities') or [])} entities, "
        f"{len(spec.get('locations') or [])} locations."
    )
    return 0


def cmd_compile_prompts(args: argparse.Namespace) -> int:
    spec = load_spec(args.spec)
    errors = validate_spec(spec, strict_render=args.strict_render)
    if errors:
        print("ERROR: cannot compile prompts from invalid spec:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    ds = spec["design_system"]
    palette = ds.get("palette") or {}
    typo = ds.get("typography") or {}
    assets = {a["id"]: a for a in spec.get("assets") or []}
    entities = {e["id"]: e for e in spec.get("entities") or []}
    locations = {l["id"]: l for l in spec.get("locations") or []}
    metrics = {m["id"]: m for m in spec.get("metrics") or []}

    ban_texts = [r["pattern"] for r in spec.get("rejected_rules") or [] if r.get("rule_type") == "ban_text"]
    ban_visuals = [r["pattern"] for r in spec.get("rejected_rules") or [] if r.get("rule_type") == "ban_visual"]
    manifest: list[dict[str, Any]] = []

    for slide in spec["slides"]:
        order = slide["order"]
        sid = slide["id"]
        if not SAFE_ID_RE.match(sid):
            print(f"ERROR: unsafe slide id '{sid}'", file=sys.stderr)
            return 1
        ref_files: list[str] = []
        lines: list[str] = [
            f"# Slide {order:02d} ({sid}) — {slide['title']}",
            f"画布：16:9 ({spec['meta']['canvas']['width_px']}x{spec['meta']['canvas']['height_px']})",
            f"受众：{spec['meta']['audience']} | 渲染模式：{slide['render_mode']}",
            f"页码：{slide.get('display_page_number') or '（封面不显示页码）'}",
            "",
            "## 全局视觉系统契约",
            f"- 世界观：{ds.get('worldview_summary', '')}",
            f"- 配色：background={palette.get('background', '')}, surface={palette.get('surface', '')}, "
            f"text={palette.get('text', '')}, muted={palette.get('muted', '')}, accent={palette.get('accent', '')}",
            f"- 唯一字体配对：标题={typo.get('display', '')}；正文与小字={typo.get('body', '')}；数字={typo.get('numbers', typo.get('body', ''))}（严禁引入第三种字体）",
            "- 零冗余英文装饰页眉（严禁左上角塞入无意义英文角标）",
            "",
            "## 本页内容（严格逐字准确，杜绝错别字）",
            f"- 主标题：{slide.get('title', '')}",
        ]
        if slide.get("subtitle"):
            lines.append(f"- 副标题：{slide['subtitle']}")
        for b in slide.get("bullets") or []:
            lines.append(f"- 要点：{b}")
        if slide.get("metric_refs"):
            lines.append("- 锁定数字账本（禁止改动数值）：")
            for mid in slide["metric_refs"]:
                m = metrics[mid]
                lines.append(f"  - {m['label']}：{m['value']}（状态：{m['status']}）")
        if slide.get("visual_intent"):
            lines.extend(["", "## 画面构图意图", slide["visual_intent"]])

        if slide.get("asset_refs"):
            lines.extend(["", "## 资产保真约束"])
            for aid in slide["asset_refs"]:
                a = assets[aid]
                if a.get("path"):
                    ref_files.append(a["path"])
                lines.append(f"- [{a['disposition']}] {aid} ({a.get('path', '')})：{a.get('description', '')}")
                if a.get("frozen_regions"):
                    lines.append(f"  - 冻结不可改区域：{'、'.join(a['frozen_regions'])}")
                if a.get("allowed_edits"):
                    lines.append(f"  - 仅允许操作：{'、'.join(a['allowed_edits'])}")

        lid = slide.get("location_id")
        if lid:
            loc = locations[lid]
            if loc.get("ref_asset_id") and loc["ref_asset_id"] in assets:
                rp = assets[loc["ref_asset_id"]].get("path", "")
                if rp and rp not in ref_files:
                    ref_files.append(rp)
            lines.extend(
                [
                    "",
                    "## 跨页机位锚定",
                    f"- 机位 {lid}（{loc.get('name', '')}）：{loc.get('canonical_camera_spec', '')}",
                ]
            )
        if slide.get("entities"):
            ref_ov_map = {
                ov["entity_id"]: ov
                for ov in (slide.get("entity_ref_overrides") or [])
                if isinstance(ov, dict) and ov.get("entity_id") and ov.get("ref_asset_id")
            }
            lines.extend(["", "## 跨页实体一致性（必须与黄金母图一致）"])
            for eid in slide["entities"]:
                e = entities[eid]
                active_ref_id = ref_ov_map.get(eid, {}).get("ref_asset_id") or e.get("ref_asset_id")
                if active_ref_id and active_ref_id in assets:
                    rp = assets[active_ref_id].get("path", "")
                    if rp and rp not in ref_files:
                        ref_files.append(rp)
                suffix = (
                    f" [参考图已授权替换为 {active_ref_id}：{ref_ov_map[eid].get('reason', '')}]"
                    if eid in ref_ov_map and active_ref_id != e.get("ref_asset_id")
                    else ""
                )
                lines.append(f"- {eid}（{e.get('name', '')}）：{e.get('canonical_visual_spec', '')}{suffix}")
        if slide.get("entity_overrides"):
            lines.extend(["", "## 本页已授权实体变更说明"])
            for ov in slide["entity_overrides"]:
                lines.append(f"- {ov['entity_id']} -> {ov['action']}：{ov['reason']}")

        if ban_texts or ban_visuals:
            lines.extend(["", "## 否决记忆负向约束（严禁出现）"])
            if ban_texts:
                lines.append(f"- 禁用词/元素：{'；'.join(ban_texts)}")
            if ban_visuals:
                lines.append(f"- 禁用视觉特征：{'；'.join(ban_visuals)}")

        fname = f"{order:02d}_{sid}.md"
        fpath = os.path.join(out_dir, fname)
        with open(fpath, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        manifest.append(
            {
                "order": order,
                "slide_id": sid,
                "prompt_file": fname,
                "render_mode": slide["render_mode"],
                "display_page_number": slide.get("display_page_number", ""),
                "reference_assets": ref_files,
            }
        )

    manifest_path = os.path.join(out_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(f"OK compiled {len(manifest)} prompt(s) -> {out_dir}")
    return 0


def cmd_renumber(args: argparse.Namespace) -> int:
    spec = load_spec(args.spec)
    slides: list[dict[str, Any]] = list(spec.get("slides") or [])
    if not slides:
        print("ERROR: spec contains no slides", file=sys.stderr)
        return 1

    if args.remove_slide:
        before = len(slides)
        slides = [s for s in slides if s.get("id") != args.remove_slide]
        if len(slides) == before:
            print(f"ERROR: slide id not found: {args.remove_slide}", file=sys.stderr)
            return 1
        if not slides:
            print("ERROR: cannot remove the last remaining slide", file=sys.stderr)
            return 1
        if slides[0].get("role") != "cover" and bool((spec.get("meta", {}).get("pagination") or {}).get("hide_on_cover", True)):
            print(
                f"NOTE: slide '{slides[0].get('id')}' is now first (role='{slides[0].get('role')}'); page number hidden by hide_on_cover.",
                file=sys.stderr,
            )

    if args.insert_after:
        if not args.new_id or not SAFE_ID_RE.match(args.new_id):
            print("ERROR: --insert-after requires a valid --new-id", file=sys.stderr)
            return 1
        if any(s.get("id") == args.new_id for s in slides):
            print(f"ERROR: slide id already exists: {args.new_id}", file=sys.stderr)
            return 1
        idx_pos = next((i for i, s in enumerate(slides) if s.get("id") == args.insert_after), -1)
        if idx_pos < 0:
            print(f"ERROR: anchor slide id not found: {args.insert_after}", file=sys.stderr)
            return 1
        new_slide = {
            "id": args.new_id,
            "order": idx_pos + 2,
            "role": "content",
            "title": args.title or "新增页标题",
            "subtitle": "",
            "display_page_number": "",
            "render_mode": args.render_mode,
            "asset_refs": [],
            "location_id": None,
            "entities": [],
            "entity_overrides": [],
            "metric_refs": [],
            "bullets": [],
            "claims": [],
            "visual_intent": "",
            "notes": "",
            "qa_status": "pending",
        }
        slides.insert(idx_pos + 1, new_slide)

    pag = spec.get("meta", {}).get("pagination") or {}
    hide_on_cover = bool(pag.get("hide_on_cover", True))
    fmt = str(pag.get("format", "{page:02d} / {total:02d}"))
    total = len(slides)
    try:
        for i, slide in enumerate(slides, start=1):
            slide["order"] = i
            slide["display_page_number"] = "" if (i == 1 and hide_on_cover) else format_page_number(fmt, i, total)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    spec["slides"] = slides
    out_path = args.output or args.spec
    save_spec(out_path, spec)
    print(f"OK renumbered {total} slide(s) -> {out_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Dark Deck canonical IR manager & invariant checker.")
    sub = p.add_subparsers(dest="cmd", required=True)

    pi = sub.add_parser("init", help="Create a starter deck.spec.json")
    pi.add_argument("output")
    pi.add_argument("--audience", choices=sorted(VALID_AUDIENCES), default="gov")
    pi.add_argument("--track", choices=sorted(VALID_TRACKS), default="0_to_1")
    pi.add_argument("--title", default="提案标题")
    pi.add_argument("--subtitle", default="核心价值副标题")
    pi.add_argument("--force", action="store_true")
    pi.set_defaults(func=cmd_init)

    pv = sub.add_parser("validate", help="Validate INV-1..5 & INV-7 invariants")
    pv.add_argument("spec")
    pv.add_argument("--strict-render", action="store_true", help="Enforce pre-render gates (INV-5 & INV-7)")
    pv.set_defaults(func=cmd_validate)

    pc = sub.add_parser("compile-prompts", help="Compile per-slide prompts with continuity & rejection constraints")
    pc.add_argument("spec")
    pc.add_argument("--out-dir", required=True)
    pc.add_argument("--strict-render", action="store_true")
    pc.set_defaults(func=cmd_compile_prompts)

    pr = sub.add_parser("renumber", help="Remove/insert slide and maintain contiguous pagination")
    pr.add_argument("spec")
    pr.add_argument("--output", help="Write to a separate path instead of modifying in place")
    pr.add_argument("--remove-slide")
    pr.add_argument("--insert-after")
    pr.add_argument("--new-id")
    pr.add_argument("--title")
    pr.add_argument("--render-mode", choices=sorted(VALID_RENDER_MODES), default="full_image")
    pr.set_defaults(func=cmd_renumber)
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
