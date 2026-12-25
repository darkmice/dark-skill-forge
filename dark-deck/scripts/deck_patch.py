#!/usr/bin/env python3
"""O(1) surgical slide patcher and batch page-number synchronizer with bit-exact outside-ROI proof.

Zero external dependencies for 8-bit PNG workflows via `_png_io.py`.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from typing import Any

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from _png_io import (  # noqa: E402
    ImageError,
    ImageRGBA,
    composite_labels_into_box,
    load_image,
    parse_hex_color,
    save_png,
    validate_box,
)

IMG_EXTS = {".png", ".jpg", ".jpeg"}


def _parse_box(raw: str) -> tuple[int, int, int, int]:
    parts = [int(p.strip()) for p in raw.split(",")]
    if len(parts) != 4:
        raise ValueError(f"box must be 'x,y,w,h', got '{raw}'")
    return (parts[0], parts[1], parts[2], parts[3])


def _parse_pos(raw: str) -> tuple[int, int]:
    parts = [int(p.strip()) for p in raw.split(",")]
    if len(parts) != 2:
        raise ValueError(f"pos must be 'x,y', got '{raw}'")
    return (parts[0], parts[1])


def _natural_key(name: str) -> list[Any]:
    return [int(tok) if tok.isdigit() else tok.lower() for tok in re.split(r"(\d+)", name)]


def _diff_stats(a: ImageRGBA, b: ImageRGBA) -> dict[str, Any]:
    if a.width != b.width or a.height != b.height:
        raise ValueError(f"dimension mismatch: {a.width}x{a.height} vs {b.width}x{b.height}")
    w, h = a.width, a.height
    pa, pb = a.pixels, b.pixels
    if pa == pb:
        return {"changed_pixels": 0, "bbox": None, "width": w, "height": h}
    changed = 0
    min_x, min_y = w, h
    max_x, max_y = -1, -1
    stride = w * 4
    for y in range(h):
        row = y * stride
        if pa[row : row + stride] == pb[row : row + stride]:
            continue
        for x in range(w):
            i = row + x * 4
            if pa[i : i + 4] != pb[i : i + 4]:
                changed += 1
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y
    bbox = [min_x, min_y, max_x - min_x + 1, max_y - min_y + 1] if changed else None
    return {"changed_pixels": changed, "bbox": bbox, "width": w, "height": h}


def _count_outside_roi(a: ImageRGBA, b: ImageRGBA, box: tuple[int, int, int, int]) -> int:
    x, y, w, h = box
    stride = a.width * 4
    pa, pb = a.pixels, b.pixels
    outside = 0
    for row in range(a.height):
        r0 = row * stride
        if row < y or row >= y + h:
            if pa[r0 : r0 + stride] != pb[r0 : r0 + stride]:
                for col in range(a.width):
                    i = r0 + col * 4
                    if pa[i : i + 4] != pb[i : i + 4]:
                        outside += 1
        else:
            left_end = r0 + x * 4
            if x > 0 and pa[r0:left_end] != pb[r0:left_end]:
                for col in range(x):
                    i = r0 + col * 4
                    if pa[i : i + 4] != pb[i : i + 4]:
                        outside += 1
            right_start = r0 + (x + w) * 4
            if x + w < a.width and pa[right_start : r0 + stride] != pb[right_start : r0 + stride]:
                for col in range(x + w, a.width):
                    i = r0 + col * 4
                    if pa[i : i + 4] != pb[i : i + 4]:
                        outside += 1
    return outside


def _load_glyph_dir(glyph_dir: str, allow_optional_backends: bool = True) -> dict[str, ImageRGBA]:
    if not os.path.isdir(glyph_dir):
        raise FileNotFoundError(f"glyph dir not found: {glyph_dir}")
    glyphs: dict[str, ImageRGBA] = {}
    for fname in sorted(os.listdir(glyph_dir)):
        if fname.startswith("."):
            continue
        stem, ext = os.path.splitext(fname)
        if ext.lower() not in IMG_EXTS:
            continue
        if stem in set("0123456789") or stem == "slash":
            glyphs[stem] = load_image(
                os.path.join(glyph_dir, fname),
                allow_optional_backends=allow_optional_backends,
            )
    return glyphs


def _format_pn(fmt: str, page: int, total: int) -> str:
    def repl(match: re.Match[str]) -> str:
        key = match.group(1)
        spec = match.group(2) or ""
        val = page if key == "page" else total
        if spec == "":
            return str(val)
        if re.fullmatch(r"0?[1-9]d", spec):
            return f"{val:0{int(spec[:-1])}d}"
        raise ValueError(f"unsupported format placeholder: {match.group(0)}")

    out = re.sub(r"\{(page|total)(?::([^}]*))?\}", repl, fmt)
    if "{" in out or "}" in out:
        raise ValueError(f"unsupported placeholder in format: {fmt}")
    return out


def cmd_clone_roi(args: argparse.Namespace) -> int:
    box = _parse_box(args.box)
    x, y, w, h = box
    src = load_image(args.src, allow_optional_backends=not args.no_pil)
    dst = load_image(args.dst, allow_optional_backends=not args.no_pil)
    if src.width != dst.width or src.height != dst.height:
        print(
            f"ERROR: dimension mismatch ({src.width}x{src.height} vs {dst.width}x{dst.height})",
            file=sys.stderr,
        )
        return 1
    validate_box(x, y, w, h, dst.width, dst.height)
    out = dst.copy()
    patch = src.crop(x, y, w, h)
    out.paste_rgba(patch, x, y, feather=args.feather, alpha_composite=(args.feather > 0))
    outside = _count_outside_roi(dst, out, box)
    if outside != 0:
        print(f"ERROR: invariant violated — {outside} outside-ROI pixels changed", file=sys.stderr)
        return 1
    save_png(out, args.output, allow_pil=not args.no_pil)
    print(json.dumps({"ok": True, "roi": list(box), "outside_diff_pixels": outside, "output": args.output}))
    return 0


def cmd_stamp_patch(args: argparse.Namespace) -> int:
    x, y = _parse_pos(args.pos)
    base = load_image(args.base, allow_optional_backends=not args.no_pil)
    patch = load_image(args.patch, allow_optional_backends=not args.no_pil)
    box = (x, y, patch.width, patch.height)
    validate_box(*box, base.width, base.height)
    out = base.copy()
    out.paste_rgba(patch, x, y, feather=args.feather, alpha_composite=True)
    outside = _count_outside_roi(base, out, box)
    if outside != 0:
        print(f"ERROR: invariant violated — {outside} outside-ROI pixels changed", file=sys.stderr)
        return 1
    save_png(out, args.output, allow_pil=not args.no_pil)
    print(json.dumps({"ok": True, "roi": list(box), "outside_diff_pixels": outside, "output": args.output}))
    return 0


def cmd_diff_mask(args: argparse.Namespace) -> int:
    a = load_image(args.img_a, allow_optional_backends=not args.no_pil)
    b = load_image(args.img_b, allow_optional_backends=not args.no_pil)
    stats = _diff_stats(a, b)
    if args.assert_within:
        box = _parse_box(args.assert_within)
        validate_box(*box, a.width, a.height)
        outside = _count_outside_roi(a, b, box)
        stats["assert_box"] = list(box)
        stats["outside_diff_pixels"] = outside
        if outside > 0:
            print(json.dumps(stats, ensure_ascii=False))
            return 1
    print(json.dumps(stats, ensure_ascii=False))
    return 0


def cmd_sync_page_numbers(args: argparse.Namespace) -> int:
    t0 = time.perf_counter()
    in_dir = os.path.abspath(args.images_dir)
    out_dir = os.path.abspath(args.out_dir)
    if not os.path.isdir(in_dir):
        print(f"ERROR: images_dir not found: {in_dir}", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    box = _parse_box(args.box)
    x, y, w, h = box

    files = sorted(
        (
            f
            for f in os.listdir(in_dir)
            if not f.startswith(".")
            and os.path.isfile(os.path.join(in_dir, f))
            and os.path.splitext(f)[1].lower() in IMG_EXTS
        ),
        key=_natural_key,
    )
    if not files:
        print(f"ERROR: no PNG/JPG images found in {in_dir}", file=sys.stderr)
        return 1

    if args.start_page < 1:
        print("ERROR: --start-page must be >= 1", file=sys.stderr)
        return 1
    if args.total is not None and args.total < 1:
        print("ERROR: --total must be >= 1", file=sys.stderr)
        return 1
    total = args.total if args.total is not None else len(files)
    seen_out_names: set[str] = set()
    for fname in files:
        ext = os.path.splitext(fname)[1].lower()
        if out_dir == in_dir and ext != ".png":
            print(
                f"ERROR: refusing in-place sync on non-PNG '{fname}' (would leave duplicate slide files); pass a separate out_dir",
                file=sys.stderr,
            )
            return 1
        oname = os.path.splitext(fname)[0] + ".png"
        if oname in seen_out_names:
            print(f"ERROR: output filename collision after PNG normalization: {oname}", file=sys.stderr)
            return 1
        seen_out_names.add(oname)
    glyphs = _load_glyph_dir(args.glyph_dir, allow_optional_backends=not args.no_pil) if args.glyph_dir else None
    bg_ref = load_image(args.bg_ref, allow_optional_backends=not args.no_pil) if args.bg_ref else None
    if bg_ref is not None and (bg_ref.width != w or bg_ref.height != h):
        print(
            f"ERROR: bg-ref dimensions ({bg_ref.width}x{bg_ref.height}) must match ROI ({w}x{h})",
            file=sys.stderr,
        )
        return 1
    color = parse_hex_color(args.color)

    renderers_used: set[str] = set()
    max_outside = 0
    processed = 0
    copied_unchanged = 0

    for idx, fname in enumerate(files, start=1):
        src_path = os.path.join(in_dir, fname)
        out_name = os.path.splitext(fname)[0] + ".png"
        dst_path = os.path.join(out_dir, out_name)
        img = load_image(src_path, allow_optional_backends=not args.no_pil)
        validate_box(x, y, w, h, img.width, img.height)

        if idx < args.start_page:
            save_png(img, dst_path, allow_pil=not args.no_pil)
            copied_unchanged += 1
            continue

        out = img.copy()
        if bg_ref is not None:
            out.paste_rgba(bg_ref, x, y, feather=0, alpha_composite=False)
        else:
            med_r, med_g, med_b = out.sample_border_median_rgb(x, y, w, h)
            out.fill_rect(x, y, w, h, (med_r, med_g, med_b, 255))

        try:
            label = _format_pn(args.format, idx, total)
            renderer = composite_labels_into_box(
                out,
                label,
                box,
                color=color,
                align=args.align,
                glyph_images=glyphs,
                font_size=args.font_size,
                font_path=args.font,
                allow_pil=not args.no_pil,
                strict_glyphs=(glyphs is not None),
            )
        except (ValueError, ImageError) as exc:
            print(f"ERROR: failed to render page label on {fname}: {exc}", file=sys.stderr)
            return 1
        renderers_used.add(renderer)
        outside = _count_outside_roi(img, out, box)
        if outside > max_outside:
            max_outside = outside
        if outside != 0:
            print(f"ERROR: outside-ROI pixel mutation detected on {fname}: {outside}", file=sys.stderr)
            return 1
        save_png(out, dst_path, allow_pil=not args.no_pil)
        processed += 1

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    report: dict[str, Any] = {
        "ok": True,
        "processed_slides": processed,
        "copied_unchanged": copied_unchanged,
        "total_label": total,
        "roi": list(box),
        "renderers": sorted(renderers_used),
        "max_outside_diff_pixels": max_outside,
        "elapsed_ms": elapsed_ms,
    }
    if "builtin_vector_fallback" in renderers_used:
        report["warning"] = (
            "Used builtin_vector_fallback digits. For flagship decks, pass --glyph-dir with cropped 2K native digits or enable Pillow + TTF font."
        )
    print(json.dumps(report, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Dark Deck O(1) surgical patch & page-number sync tool.")
    sub = p.add_subparsers(dest="cmd", required=True)

    pc = sub.add_parser("clone-roi", help="Copy exact ROI from src onto dst with outside-ROI 0-diff proof")
    pc.add_argument("src")
    pc.add_argument("dst")
    pc.add_argument("output")
    pc.add_argument("--box", required=True, help="x,y,w,h")
    pc.add_argument("--feather", type=int, default=0)
    pc.add_argument("--no-pil", action="store_true")
    pc.set_defaults(func=cmd_clone_roi)

    ps = sub.add_parser("stamp-patch", help="Composite patch PNG onto base at x,y with optional feather")
    ps.add_argument("base")
    ps.add_argument("patch")
    ps.add_argument("output")
    ps.add_argument("--pos", required=True, help="x,y")
    ps.add_argument("--feather", type=int, default=0)
    ps.add_argument("--no-pil", action="store_true")
    ps.set_defaults(func=cmd_stamp_patch)

    pd = sub.add_parser("diff-mask", help="Compute changed pixel count & bbox, optionally assert within ROI")
    pd.add_argument("img_a")
    pd.add_argument("img_b")
    pd.add_argument("--assert-within", help="x,y,w,h")
    pd.add_argument("--no-pil", action="store_true")
    pd.set_defaults(func=cmd_diff_mask)

    pn = sub.add_parser("sync-page-numbers", help="Batch update page numbers inside ROI in O(1) without regeneration")
    pn.add_argument("images_dir")
    pn.add_argument("out_dir")
    pn.add_argument("--box", required=True, help="x,y,w,h")
    pn.add_argument("--total", type=int, help="Denominator N (defaults to number of slide images)")
    pn.add_argument("--start-page", type=int, default=2, help="First page number to stamp (default: 2, skips cover)")
    pn.add_argument("--format", default="{page:02d} / {total:02d}")
    pn.add_argument("--color", default="#C9A462")
    pn.add_argument("--align", choices=("left", "center", "right"), default="right")
    pn.add_argument("--glyph-dir", help="Directory with native cropped 0.png..9.png and slash.png")
    pn.add_argument("--bg-ref", help="Clean ROI background patch PNG matching wxh")
    pn.add_argument("--font", help="Optional TTF/TTC font path (requires Pillow)")
    pn.add_argument("--font-size", type=int)
    pn.add_argument("--no-pil", action="store_true", help="Force pure-stdlib PNG + glyph/vector renderer")
    pn.set_defaults(func=cmd_sync_page_numbers)
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
