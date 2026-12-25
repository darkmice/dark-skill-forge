#!/usr/bin/env python3
"""Zero-dependency PNG I/O, image transforms, and antialiased digit/glyph rendering helpers.

Supports reading/writing 8-bit PNG (grayscale, RGB, indexed, gray+alpha, RGBA) using only
the Python standard library. For JPEG/WebP or interlaced/non-8-bit PNG inputs, optionally
uses Pillow or macOS `sips` when available to convert into a temporary 8-bit RGBA PNG.
"""

from __future__ import annotations

import os
import shutil
import struct
import subprocess
import tempfile
import zlib
from dataclasses import dataclass
from typing import Iterable

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_IMAGE_PIXELS = 40_000_000
MAX_DECOMPRESSED_BYTES = MAX_IMAGE_PIXELS * 4 + 1_000_000


class ImageError(RuntimeError):
    """Raised when an image cannot be decoded, encoded, or validated."""


@dataclass
class ImageRGBA:
    width: int
    height: int
    pixels: bytearray  # len == width * height * 4 (R, G, B, A)

    def copy(self) -> "ImageRGBA":
        return ImageRGBA(self.width, self.height, bytearray(self.pixels))

    def crop(self, x: int, y: int, w: int, h: int) -> "ImageRGBA":
        validate_box(x, y, w, h, self.width, self.height)
        out = bytearray(w * h * 4)
        src_stride = self.width * 4
        dst_stride = w * 4
        for row in range(h):
            s0 = (y + row) * src_stride + x * 4
            d0 = row * dst_stride
            out[d0 : d0 + dst_stride] = self.pixels[s0 : s0 + dst_stride]
        return ImageRGBA(w, h, out)

    def fill_rect(self, x: int, y: int, w: int, h: int, color: tuple[int, int, int, int]) -> None:
        validate_box(x, y, w, h, self.width, self.height)
        r, g, b, a = (max(0, min(255, int(c))) for c in color)
        row_bytes = bytes([r, g, b, a]) * w
        stride = self.width * 4
        for row in range(y, y + h):
            start = row * stride + x * 4
            self.pixels[start : start + w * 4] = row_bytes

    def sample_border_median_rgb(self, x: int, y: int, w: int, h: int) -> tuple[int, int, int]:
        """Sample the 1px outer ring around a box (clamped inside the image) and take channel medians."""
        validate_box(x, y, w, h, self.width, self.height)
        rs: list[int] = []
        gs: list[int] = []
        bs: list[int] = []
        stride = self.width * 4

        def add_px(px: int, py: int) -> None:
            idx = py * stride + px * 4
            rs.append(self.pixels[idx])
            gs.append(self.pixels[idx + 1])
            bs.append(self.pixels[idx + 2])

        step_x = max(1, w // 64)
        step_y = max(1, h // 64)
        if y > 0:
            for px in range(x, x + w, step_x):
                add_px(px, y - 1)
        if y + h < self.height:
            for px in range(x, x + w, step_x):
                add_px(px, y + h)
        if x > 0:
            for py in range(y, y + h, step_y):
                add_px(x - 1, py)
        if x + w < self.width:
            for py in range(y, y + h, step_y):
                add_px(x + w, py)
        if not rs:
            for px, py in ((0, 0), (self.width - 1, 0), (0, self.height - 1), (self.width - 1, self.height - 1)):
                add_px(px, py)
        if not rs:
            return (0, 0, 0)
        rs.sort()
        gs.sort()
        bs.sort()
        mid = len(rs) // 2
        return (rs[mid], gs[mid], bs[mid])

    def paste_rgba(
        self,
        patch: "ImageRGBA",
        x: int,
        y: int,
        feather: int = 0,
        alpha_composite: bool = True,
    ) -> None:
        if feather < 0:
            raise ImageError("feather must be >= 0")
        validate_box(x, y, patch.width, patch.height, self.width, self.height)
        pw, ph = patch.width, patch.height
        dst_stride = self.width * 4
        src_stride = pw * 4
        p_px = patch.pixels
        d_px = self.pixels

        for py in range(ph):
            row_dst = (y + py) * dst_stride + x * 4
            row_src = py * src_stride
            edge_y = min(py, ph - 1 - py) if feather > 0 else feather
            for px in range(pw):
                si = row_src + px * 4
                di = row_dst + px * 4
                if feather > 0:
                    edge = min(edge_y, px, pw - 1 - px)
                    weight = 1.0 if edge >= feather else (edge + 0.5) / (feather + 0.5)
                else:
                    weight = 1.0
                if not alpha_composite and weight >= 1.0:
                    d_px[di : di + 4] = p_px[si : si + 4]
                    continue
                sa = (p_px[si + 3] / 255.0) * weight
                if sa <= 0.0:
                    continue
                if sa >= 1.0 and p_px[si + 3] == 255:
                    d_px[di] = p_px[si]
                    d_px[di + 1] = p_px[si + 1]
                    d_px[di + 2] = p_px[si + 2]
                    d_px[di + 3] = 255
                else:
                    inv = 1.0 - sa
                    da = d_px[di + 3] / 255.0
                    out_a = sa + da * inv
                    if out_a <= 1e-6:
                        d_px[di : di + 4] = b"\x00\x00\x00\x00"
                    else:
                        d_px[di] = min(255, int(round((p_px[si] * sa + d_px[di] * da * inv) / out_a)))
                        d_px[di + 1] = min(255, int(round((p_px[si + 1] * sa + d_px[di + 1] * da * inv) / out_a)))
                        d_px[di + 2] = min(255, int(round((p_px[si + 2] * sa + d_px[di + 2] * da * inv) / out_a)))
                        d_px[di + 3] = min(255, int(round(out_a * 255.0)))

    def resize_bilinear(self, new_w: int, new_h: int) -> "ImageRGBA":
        if new_w <= 0 or new_h <= 0:
            raise ImageError("target dimensions must be positive")
        if new_w * new_h > MAX_IMAGE_PIXELS:
            raise ImageError("target image exceeds maximum allowed pixel count")
        if new_w == self.width and new_h == self.height:
            return self.copy()
        out = bytearray(new_w * new_h * 4)
        sw, sh = self.width, self.height
        src = self.pixels
        x_ratio = (sw - 1) / max(1, new_w - 1) if new_w > 1 else 0.0
        y_ratio = (sh - 1) / max(1, new_h - 1) if new_h > 1 else 0.0

        for dy in range(new_h):
            sy = dy * y_ratio
            y0 = int(sy)
            y1 = min(y0 + 1, sh - 1)
            wy = sy - y0
            iwy = 1.0 - wy
            r0 = y0 * sw * 4
            r1 = y1 * sw * 4
            dr = dy * new_w * 4
            for dx in range(new_w):
                sx = dx * x_ratio
                x0 = int(sx)
                x1 = min(x0 + 1, sw - 1)
                wx = sx - x0
                iwx = 1.0 - wx
                p00 = r0 + x0 * 4
                p10 = r0 + x1 * 4
                p01 = r1 + x0 * 4
                p11 = r1 + x1 * 4
                w00 = iwx * iwy
                w10 = wx * iwy
                w01 = iwx * wy
                w11 = wx * wy
                di = dr + dx * 4
                out[di] = int(round(src[p00] * w00 + src[p10] * w10 + src[p01] * w01 + src[p11] * w11))
                out[di + 1] = int(round(src[p00 + 1] * w00 + src[p10 + 1] * w10 + src[p01 + 1] * w01 + src[p11 + 1] * w11))
                out[di + 2] = int(round(src[p00 + 2] * w00 + src[p10 + 2] * w10 + src[p01 + 2] * w01 + src[p11 + 2] * w11))
                out[di + 3] = int(round(src[p00 + 3] * w00 + src[p10 + 3] * w10 + src[p01 + 3] * w01 + src[p11 + 3] * w11))
        return ImageRGBA(new_w, new_h, out)


def validate_box(x: int, y: int, w: int, h: int, img_w: int, img_h: int) -> None:
    if w <= 0 or h <= 0:
        raise ImageError(f"ROI width/height must be positive, got w={w}, h={h}")
    if x < 0 or y < 0 or x + w > img_w or y + h > img_h:
        raise ImageError(
            f"ROI ({x},{y},{w},{h}) is out of bounds for image {img_w}x{img_h}"
        )


def make_image(width: int, height: int, color: tuple[int, int, int, int] = (0, 0, 0, 255)) -> ImageRGBA:
    if width <= 0 or height <= 0:
        raise ImageError("image dimensions must be positive")
    if width * height > MAX_IMAGE_PIXELS:
        raise ImageError("image exceeds maximum allowed pixel count")
    r, g, b, a = (max(0, min(255, int(c))) for c in color)
    return ImageRGBA(width, height, bytearray(bytes([r, g, b, a]) * (width * height)))


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _unfilter_scanlines(raw: bytes, width: int, height: int, bpp: int) -> bytearray:
    stride = width * bpp
    expected = height * (stride + 1)
    if len(raw) != expected:
        raise ImageError(f"unexpected PNG scanline size: got {len(raw)}, expected {expected}")
    out = bytearray(height * stride)
    prev_row = bytearray(stride)
    pos = 0
    for row in range(height):
        ftype = raw[pos]
        pos += 1
        line = bytearray(raw[pos : pos + stride])
        pos += stride
        if ftype == 0:
            pass
        elif ftype == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                line[i] = (line[i] + prev_row[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                up = prev_row[i]
                line[i] = (line[i] + ((left + up) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                up = prev_row[i]
                up_left = prev_row[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + _paeth(left, up, up_left)) & 0xFF
        else:
            raise ImageError(f"unsupported PNG filter type: {ftype}")
        start = row * stride
        out[start : start + stride] = line
        prev_row = line
    return out


def _decompress_bounded(data: bytes, max_bytes: int) -> bytes:
    decomp = zlib.decompressobj()
    chunks: list[bytes] = []
    total = 0
    view = memoryview(data)
    step = 65536
    for i in range(0, len(view), step):
        chunk = decomp.decompress(view[i : i + step], max_bytes - total + 1)
        total += len(chunk)
        if total > max_bytes:
            raise ImageError("PNG decompressed payload exceeds safety limit")
        chunks.append(chunk)
    tail = decomp.flush()
    total += len(tail)
    if total > max_bytes:
        raise ImageError("PNG decompressed payload exceeds safety limit")
    chunks.append(tail)
    return b"".join(chunks)


def decode_png_bytes(data: bytes) -> ImageRGBA:
    if not data.startswith(PNG_SIGNATURE):
        raise ImageError("not a PNG stream")
    offset = 8
    ihdr = None
    plte = b""
    trns = b""
    idat_parts: list[bytes] = []

    while offset + 8 <= len(data):
        length = struct.unpack(">I", data[offset : offset + 4])[0]
        ctype = data[offset + 4 : offset + 8]
        offset += 8
        if offset + length + 4 > len(data):
            raise ImageError("truncated PNG chunk")
        chunk = data[offset : offset + length]
        offset += length + 4  # skip CRC for fast read

        if ctype == b"IHDR":
            if length != 13:
                raise ImageError("invalid IHDR length")
            ihdr = struct.unpack(">IIBBBBB", chunk)
        elif ctype == b"PLTE":
            plte = chunk
        elif ctype == b"tRNS":
            trns = chunk
        elif ctype == b"IDAT":
            idat_parts.append(chunk)
        elif ctype == b"IEND":
            break

    if ihdr is None:
        raise ImageError("missing IHDR chunk")
    width, height, bit_depth, color_type, compression, filter_method, interlace = ihdr
    if width <= 0 or height <= 0 or width * height > MAX_IMAGE_PIXELS:
        raise ImageError(f"invalid or oversized PNG dimensions: {width}x{height}")
    if compression != 0 or filter_method != 0:
        raise ImageError("unsupported PNG compression/filter method")
    if bit_depth != 8 or interlace != 0:
        raise ImageError(
            f"pure-stdlib PNG decoder requires 8-bit non-interlaced PNG (got depth={bit_depth}, interlace={interlace})"
        )

    channels_map = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
    if color_type not in channels_map:
        raise ImageError(f"unsupported PNG color type: {color_type}")
    bpp = channels_map[color_type]

    expected_raw = height * (width * bpp + 1)
    if expected_raw > MAX_DECOMPRESSED_BYTES:
        raise ImageError("PNG payload exceeds safety limit")
    raw = _decompress_bounded(b"".join(idat_parts), expected_raw)
    pixels_raw = _unfilter_scanlines(raw, width, height, bpp)

    if color_type == 6:
        return ImageRGBA(width, height, pixels_raw)

    rgba = bytearray(width * height * 4)
    if color_type == 2:
        for i in range(width * height):
            si = i * 3
            di = i * 4
            rgba[di] = pixels_raw[si]
            rgba[di + 1] = pixels_raw[si + 1]
            rgba[di + 2] = pixels_raw[si + 2]
            rgba[di + 3] = 255
    elif color_type == 0:
        for i in range(width * height):
            v = pixels_raw[i]
            di = i * 4
            rgba[di] = v
            rgba[di + 1] = v
            rgba[di + 2] = v
            rgba[di + 3] = 255
    elif color_type == 4:
        for i in range(width * height):
            v = pixels_raw[i * 2]
            a = pixels_raw[i * 2 + 1]
            di = i * 4
            rgba[di] = v
            rgba[di + 1] = v
            rgba[di + 2] = v
            rgba[di + 3] = a
    elif color_type == 3:
        if not plte or len(plte) % 3 != 0:
            raise ImageError("indexed PNG missing valid PLTE chunk")
        num_colors = len(plte) // 3
        for i in range(width * height):
            idx = pixels_raw[i]
            if idx >= num_colors:
                raise ImageError("palette index out of range")
            di = i * 4
            rgba[di] = plte[idx * 3]
            rgba[di + 1] = plte[idx * 3 + 1]
            rgba[di + 2] = plte[idx * 3 + 2]
            rgba[di + 3] = trns[idx] if idx < len(trns) else 255
    return ImageRGBA(width, height, rgba)


def _chunk(ctype: bytes, payload: bytes) -> bytes:
    crc = zlib.crc32(ctype + payload) & 0xFFFFFFFF
    return struct.pack(">I", len(payload)) + ctype + payload + struct.pack(">I", crc)


def encode_png_bytes(img: ImageRGBA, preserve_rgb_opaque: bool = False) -> bytes:
    w, h = img.width, img.height
    if len(img.pixels) != w * h * 4:
        raise ImageError("pixel buffer length mismatch")
    if preserve_rgb_opaque:
        is_opaque = all(img.pixels[i] == 255 for i in range(3, len(img.pixels), 4))
    else:
        is_opaque = False

    if is_opaque:
        color_type = 2
        row_len = w * 3
        raw = bytearray(h * (row_len + 1))
        for y in range(h):
            raw[y * (row_len + 1)] = 0
            dst = y * (row_len + 1) + 1
            src_row = y * w * 4
            for x in range(w):
                si = src_row + x * 4
                di = dst + x * 3
                raw[di] = img.pixels[si]
                raw[di + 1] = img.pixels[si + 1]
                raw[di + 2] = img.pixels[si + 2]
    else:
        color_type = 6
        stride = w * 4
        raw = bytearray(h * (stride + 1))
        for y in range(h):
            dst = y * (stride + 1)
            raw[dst] = 0
            src = y * stride
            raw[dst + 1 : dst + 1 + stride] = img.pixels[src : src + stride]

    ihdr = struct.pack(">IIBBBBB", w, h, 8, color_type, 0, 0, 0)
    compressed = zlib.compress(bytes(raw), level=6)
    return PNG_SIGNATURE + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", compressed) + _chunk(b"IEND", b"")


def _try_convert_with_pil(path: str) -> ImageRGBA | None:
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        return None
    with Image.open(path) as im:
        im = im.convert("RGBA")
        if im.width * im.height > MAX_IMAGE_PIXELS:
            raise ImageError(f"image exceeds safety limit: {im.width}x{im.height}")
        return ImageRGBA(im.width, im.height, bytearray(im.tobytes()))


def _try_convert_with_sips(path: str) -> ImageRGBA | None:
    if shutil.which("sips") is None:
        return None
    with tempfile.TemporaryDirectory(prefix="darkdeck_sips_") as td:
        out_png = os.path.join(td, "converted.png")
        proc = subprocess.run(
            ["sips", "-s", "format", "png", path, "--out", out_png],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0 or not os.path.isfile(out_png):
            return None
        with open(out_png, "rb") as fh:
            return decode_png_bytes(fh.read())


def _try_save_with_pil(img: ImageRGBA, path: str, preserve_rgb_opaque: bool = False) -> bool:
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        return False
    im = Image.frombytes("RGBA", (img.width, img.height), bytes(img.pixels))
    if preserve_rgb_opaque:
        im = im.convert("RGB")
    im.save(path, format="PNG", compress_level=6)
    return True


def load_image(path: str, allow_optional_backends: bool = True) -> ImageRGBA:
    if not os.path.isfile(path):
        raise ImageError(f"image file not found: {path}")
    if allow_optional_backends:
        try:
            converted = _try_convert_with_pil(path)
        except ImageError:
            raise
        except Exception:
            converted = None
        if converted is not None:
            return converted
    with open(path, "rb") as fh:
        data = fh.read()
    if data.startswith(PNG_SIGNATURE):
        try:
            return decode_png_bytes(data)
        except ImageError as exc:
            if not allow_optional_backends:
                raise
            converted = _try_convert_with_sips(path)
            if converted is not None:
                return converted
            raise ImageError(f"{path}: {exc}") from exc
    if not allow_optional_backends:
        raise ImageError(
            f"{path}: non-PNG format requires Pillow or macOS sips, or pre-converting to 8-bit PNG"
        )
    converted = _try_convert_with_sips(path)
    if converted is not None:
        return converted
    raise ImageError(
        f"{path}: unsupported image format without Pillow or sips; convert to 8-bit PNG first"
    )


def save_png(img: ImageRGBA, path: str, preserve_rgb_opaque: bool = False, allow_pil: bool = True) -> None:
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    if allow_pil and _try_save_with_pil(img, path, preserve_rgb_opaque=preserve_rgb_opaque):
        return
    with open(path, "wb") as fh:
        fh.write(encode_png_bytes(img, preserve_rgb_opaque=preserve_rgb_opaque))


def parse_hex_color(value: str, alpha: int = 255) -> tuple[int, int, int, int]:
    s = value.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) != 6 or any(ch not in "0123456789abcdefABCDEF" for ch in s):
        raise ImageError(f"invalid hex color: {value}")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), max(0, min(255, alpha)))


def read_image_size(path: str) -> tuple[int, int, str]:
    """Read image dimensions and mime type without decoding full pixel buffers."""
    if not os.path.isfile(path):
        raise ImageError(f"image not found: {path}")
    with open(path, "rb") as fh:
        head = fh.read(32)
        if head.startswith(PNG_SIGNATURE) and len(head) >= 24 and head[12:16] == b"IHDR":
            w, h = struct.unpack(">II", head[16:24])
            return (w, h, "image/png")
        if head[:2] == b"\xff\xd8":
            fh.seek(2)
            while True:
                marker_head = fh.read(1)
                if not marker_head:
                    break
                if marker_head != b"\xff":
                    continue
                marker = fh.read(1)
                while marker == b"\xff":
                    marker = fh.read(1)
                if not marker:
                    break
                if marker in (b"\xd8", b"\xd9") or (0xD0 <= marker[0] <= 0xD7):
                    continue
                seg_len_b = fh.read(2)
                if len(seg_len_b) != 2:
                    break
                seg_len = struct.unpack(">H", seg_len_b)[0]
                if marker[0] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    sof = fh.read(5)
                    if len(sof) == 5:
                        h, w = struct.unpack(">HH", sof[1:5])
                        return (w, h, "image/jpeg")
                    break
                fh.seek(max(0, seg_len - 2), 1)
    # Fallback to loading full image
    img = load_image(path)
    ext = os.path.splitext(path)[1].lower()
    mime = "image/jpeg" if ext in (".jpg", ".jpeg") else "image/png"
    return (img.width, img.height, mime)


# ---- Built-in 4x supersampled vector glyph strokes (stdlib fallback for clean digits & "/") ----
# Coordinate space per glyph: x in [0.0, 1.0], y in [0.0, 1.0]
_VECTOR_GLYPHS: dict[str, list[tuple[tuple[float, float], tuple[float, float]]]] = {
    "0": [
        ((0.25, 0.10), (0.75, 0.10)),
        ((0.75, 0.10), (0.86, 0.24)),
        ((0.86, 0.24), (0.86, 0.76)),
        ((0.86, 0.76), (0.75, 0.90)),
        ((0.75, 0.90), (0.25, 0.90)),
        ((0.25, 0.90), (0.14, 0.76)),
        ((0.14, 0.76), (0.14, 0.24)),
        ((0.14, 0.24), (0.25, 0.10)),
    ],
    "1": [
        ((0.28, 0.24), (0.54, 0.10)),
        ((0.54, 0.10), (0.54, 0.90)),
        ((0.26, 0.90), (0.80, 0.90)),
    ],
    "2": [
        ((0.16, 0.25), (0.30, 0.10)),
        ((0.30, 0.10), (0.74, 0.10)),
        ((0.74, 0.10), (0.86, 0.24)),
        ((0.86, 0.24), (0.86, 0.38)),
        ((0.86, 0.38), (0.15, 0.90)),
        ((0.15, 0.90), (0.86, 0.90)),
    ],
    "3": [
        ((0.18, 0.18), (0.32, 0.10)),
        ((0.32, 0.10), (0.74, 0.10)),
        ((0.74, 0.10), (0.85, 0.24)),
        ((0.85, 0.24), (0.85, 0.37)),
        ((0.85, 0.37), (0.68, 0.49)),
        ((0.38, 0.49), (0.68, 0.49)),
        ((0.68, 0.49), (0.86, 0.62)),
        ((0.86, 0.62), (0.86, 0.77)),
        ((0.86, 0.77), (0.74, 0.90)),
        ((0.74, 0.90), (0.30, 0.90)),
        ((0.30, 0.90), (0.16, 0.80)),
    ],
    "4": [
        ((0.70, 0.90), (0.70, 0.10)),
        ((0.70, 0.10), (0.14, 0.64)),
        ((0.14, 0.64), (0.88, 0.64)),
    ],
    "5": [
        ((0.82, 0.10), (0.20, 0.10)),
        ((0.20, 0.10), (0.16, 0.46)),
        ((0.16, 0.46), (0.72, 0.46)),
        ((0.72, 0.46), (0.86, 0.59)),
        ((0.86, 0.59), (0.86, 0.76)),
        ((0.86, 0.76), (0.72, 0.90)),
        ((0.72, 0.90), (0.28, 0.90)),
        ((0.28, 0.90), (0.16, 0.80)),
    ],
    "6": [
        ((0.76, 0.13), (0.36, 0.10)),
        ((0.36, 0.10), (0.16, 0.30)),
        ((0.16, 0.30), (0.16, 0.76)),
        ((0.16, 0.76), (0.30, 0.90)),
        ((0.30, 0.90), (0.72, 0.90)),
        ((0.72, 0.90), (0.86, 0.76)),
        ((0.86, 0.76), (0.86, 0.58)),
        ((0.86, 0.58), (0.72, 0.46)),
        ((0.72, 0.46), (0.16, 0.46)),
    ],
    "7": [
        ((0.14, 0.10), (0.86, 0.10)),
        ((0.86, 0.10), (0.38, 0.90)),
    ],
    "8": [
        ((0.30, 0.10), (0.70, 0.10)),
        ((0.70, 0.10), (0.83, 0.23)),
        ((0.83, 0.23), (0.83, 0.36)),
        ((0.83, 0.36), (0.70, 0.48)),
        ((0.70, 0.48), (0.30, 0.48)),
        ((0.30, 0.48), (0.17, 0.36)),
        ((0.17, 0.36), (0.17, 0.23)),
        ((0.17, 0.23), (0.30, 0.10)),
        ((0.30, 0.48), (0.14, 0.62)),
        ((0.14, 0.62), (0.14, 0.76)),
        ((0.14, 0.76), (0.28, 0.90)),
        ((0.28, 0.90), (0.72, 0.90)),
        ((0.72, 0.90), (0.86, 0.76)),
        ((0.86, 0.76), (0.86, 0.62)),
        ((0.86, 0.62), (0.70, 0.48)),
    ],
    "9": [
        ((0.24, 0.87), (0.64, 0.90)),
        ((0.64, 0.90), (0.84, 0.70)),
        ((0.84, 0.70), (0.84, 0.24)),
        ((0.84, 0.24), (0.70, 0.10)),
        ((0.70, 0.10), (0.28, 0.10)),
        ((0.28, 0.10), (0.14, 0.24)),
        ((0.14, 0.24), (0.14, 0.42)),
        ((0.14, 0.42), (0.28, 0.54)),
        ((0.28, 0.54), (0.84, 0.54)),
    ],
    "/": [
        ((0.76, 0.08), (0.24, 0.92)),
    ],
    "-": [
        ((0.20, 0.50), (0.80, 0.50)),
    ],
    ".": [
        ((0.48, 0.84), (0.52, 0.84)),
    ],
    "P": [
        ((0.20, 0.90), (0.20, 0.10)),
        ((0.20, 0.10), (0.70, 0.10)),
        ((0.70, 0.10), (0.84, 0.24)),
        ((0.84, 0.24), (0.84, 0.40)),
        ((0.84, 0.40), (0.70, 0.52)),
        ((0.70, 0.52), (0.20, 0.52)),
    ],
}


def _point_to_seg_dist(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    dx = x2 - x1
    dy = y2 - y1
    if dx == 0.0 and dy == 0.0:
        return ((px - x1) ** 2 + (py - y1) ** 2) ** 0.5
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return ((px - proj_x) ** 2 + (py - proj_y) ** 2) ** 0.5


def render_vector_text_rgba(
    text: str,
    height_px: int,
    color: tuple[int, int, int, int] = (242, 244, 248, 255),
    stroke_ratio: float = 0.095,
    tracking_ratio: float = 0.08,
) -> tuple[ImageRGBA, list[str]]:
    """Render clean antialiased digits / '/' labels using pure stdlib SDF strokes.

    Returns (image, unsupported_chars).
    """
    h = max(8, int(height_px))
    gw = max(6, int(round(h * 0.62)))
    space_w = max(3, int(round(h * 0.30)))
    gap = max(1, int(round(h * tracking_ratio)))

    widths: list[int] = []
    unsupported: list[str] = []
    for ch in text:
        if ch == " ":
            widths.append(space_w)
        elif ch.upper() in _VECTOR_GLYPHS or ch in _VECTOR_GLYPHS:
            widths.append(gw)
        else:
            unsupported.append(ch)
            widths.append(gw)
    total_w = sum(widths) + gap * max(0, len(text) - 1) + 2
    img = make_image(total_w, h, (0, 0, 0, 0))
    radius = max(0.65, h * stroke_ratio * 0.5)
    aa = 1.0
    r, g, b, base_a = color
    cursor_x = 1

    for ch, cw in zip(text, widths):
        segs = _VECTOR_GLYPHS.get(ch.upper()) or _VECTOR_GLYPHS.get(ch)
        if segs:
            for py in range(h):
                for px in range(cw):
                    tx = (px + 0.5) / cw
                    ty = (py + 0.5) / h
                    d_min = 1e9
                    for (x1, y1), (x2, y2) in segs:
                        d = _point_to_seg_dist(tx * cw, ty * h, x1 * cw, y1 * h, x2 * cw, y2 * h)
                        if d < d_min:
                            d_min = d
                    cov = max(0.0, min(1.0, (radius + aa * 0.5 - d_min) / aa))
                    if cov > 0.0:
                        di = (py * total_w + cursor_x + px) * 4
                        img.pixels[di] = r
                        img.pixels[di + 1] = g
                        img.pixels[di + 2] = b
                        img.pixels[di + 3] = min(255, int(round(base_a * cov)))
        cursor_x += cw + gap
    return img, sorted(set(unsupported))


def composite_labels_into_box(
    base: ImageRGBA,
    label: str,
    box: tuple[int, int, int, int],
    color: tuple[int, int, int, int],
    align: str = "right",
    glyph_images: dict[str, ImageRGBA] | None = None,
    font_size: int | None = None,
    font_path: str | None = None,
    allow_pil: bool = True,
    strict_glyphs: bool = False,
) -> str:
    """Draw label into box; returns renderer name ('glyph_atlas', 'pillow_ttf', or 'builtin_vector_fallback')."""
    x, y, w, h = box
    validate_box(x, y, w, h, base.width, base.height)
    pad_y = max(1, int(h * 0.12))
    target_h = max(8, h - pad_y * 2)
    if font_size is not None and font_size > 0:
        target_h = min(h, font_size)

    rendered: ImageRGBA | None = None
    renderer = ""

    if glyph_images is not None:
        parts: list[ImageRGBA] = []
        missing: list[str] = []
        for ch in label:
            if ch == " ":
                parts.append(make_image(max(2, int(target_h * 0.25)), target_h, (0, 0, 0, 0)))
                continue
            key = "slash" if ch == "/" else ch
            g_img = glyph_images.get(key)
            if g_img is None:
                missing.append(key)
                continue
            scale = target_h / max(1, g_img.height)
            parts.append(g_img.resize_bilinear(max(1, int(round(g_img.width * scale))), target_h))
        if missing:
            if strict_glyphs:
                raise ImageError(f"glyph atlas missing required glyph(s) for '{label}': {', '.join(sorted(set(missing)))}")
        elif parts:
            gap = max(1, int(round(target_h * 0.06)))
            total_w = sum(p.width for p in parts) + gap * max(0, len(parts) - 1)
            if total_w > w:
                shrink = w / total_w
                target_h = max(6, int(target_h * shrink))
                parts = [
                    p.resize_bilinear(max(1, int(round(p.width * shrink))), target_h)
                    for p in parts
                ]
                gap = max(1, int(round(gap * shrink)))
                total_w = sum(p.width for p in parts) + gap * max(0, len(parts) - 1)
            canvas = make_image(max(1, total_w), target_h, (0, 0, 0, 0))
            cx = 0
            for p in parts:
                canvas.paste_rgba(p, cx, 0, feather=0, alpha_composite=True)
                cx += p.width + gap
            rendered = canvas
            renderer = "glyph_atlas"

    if rendered is None and allow_pil:
        try:
            from PIL import Image, ImageDraw, ImageFont  # type: ignore

            candidates: Iterable[str] = (
                [font_path]
                if font_path
                else (
                    "/System/Library/Fonts/Helvetica.ttc",
                    "/System/Library/Fonts/Supplemental/Arial.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                )
            )
            chosen_font = None
            for cand in candidates:
                if cand and os.path.isfile(cand):
                    try:
                        chosen_font = ImageFont.truetype(cand, target_h)
                        break
                    except OSError:
                        continue
            if chosen_font is not None:
                tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                draw = ImageDraw.Draw(tmp)
                bbox = draw.textbbox((0, 0), label, font=chosen_font)
                tw = bbox[2] - bbox[0]
                th = bbox[3] - bbox[1]
                if tw > w:
                    scale_sz = max(8, int(target_h * (w / max(1, tw)) * 0.94))
                    chosen_font = ImageFont.truetype(chosen_font.path, scale_sz)
                    bbox = draw.textbbox((0, 0), label, font=chosen_font)
                    tw = bbox[2] - bbox[0]
                    th = bbox[3] - bbox[1]
                if align == "center":
                    tx = (w - tw) // 2 - bbox[0]
                elif align == "left":
                    tx = -bbox[0]
                else:
                    tx = w - tw - bbox[0]
                ty = (h - th) // 2 - bbox[1]
                draw.text((tx, ty), label, fill=color, font=chosen_font)
                base.paste_rgba(ImageRGBA(w, h, bytearray(tmp.tobytes())), x, y, alpha_composite=True)
                return "pillow_ttf"
        except ImportError:
            pass

    if rendered is None:
        rendered, unsupported = render_vector_text_rgba(label, target_h, color=color)
        if unsupported:
            raise ImageError(
                f"builtin_vector_fallback cannot render character(s) {unsupported} in '{label}'; "
                "supply --glyph-dir or install Pillow with a matching TTF font"
            )
        if rendered.width > w:
            shrink = w / rendered.width
            rendered = rendered.resize_bilinear(
                max(1, int(round(rendered.width * shrink))),
                max(6, int(round(rendered.height * shrink))),
            )
        renderer = "builtin_vector_fallback"

    if align == "center":
        ox = x + (w - rendered.width) // 2
    elif align == "left":
        ox = x
    else:
        ox = x + (w - rendered.width)
    oy = y + (h - rendered.height) // 2
    base.paste_rgba(rendered, ox, oy, feather=0, alpha_composite=True)
    return renderer
