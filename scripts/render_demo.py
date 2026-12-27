#!/usr/bin/env python3
"""Render the original Harbor Glass concept art from its declared roles.

No fonts/images from the app, external services or graphics dependencies.
This is a palette illustration, not an in-app screenshot.
"""
from __future__ import annotations

import argparse
import binascii
import math
from pathlib import Path
import struct
import zlib

if __package__:
    from . import check_catalog
else:
    import check_catalog

W, H, S = 864, 480, 2
# Tiny custom geometric lettering: only glyphs used in this illustration.
GLYPHS = {
    "A": ("01110","10001","10001","11111","10001","10001","10001"),
    "B": ("11110","10001","10001","11110","10001","10001","11110"),
    "C": ("01111","10000","10000","10000","10000","10000","01111"),
    "D": ("11110","10001","10001","10001","10001","10001","11110"),
    "E": ("11111","10000","10000","11110","10000","10000","11111"),
    "G": ("01111","10000","10000","10111","10001","10001","01111"),
    "H": ("10001","10001","10001","11111","10001","10001","10001"),
    "I": ("111","010","010","010","010","010","111"),
    "K": ("10001","10010","10100","11000","10100","10010","10001"),
    "L": ("10000","10000","10000","10000","10000","10000","11111"),
    "M": ("10001","11011","10101","10101","10001","10001","10001"),
    "N": ("10001","11001","11001","10101","10011","10011","10001"),
    "O": ("01110","10001","10001","10001","10001","10001","01110"),
    "P": ("11110","10001","10001","11110","10000","10000","10000"),
    "R": ("11110","10001","10001","11110","10100","10010","10001"),
    "S": ("01111","10000","10000","01110","00001","00001","11110"),
    "T": ("11111","00100","00100","00100","00100","00100","00100"),
    "U": ("10001","10001","10001","10001","10001","10001","01110"),
    "V": ("10001","10001","10001","10001","10001","01010","00100"),
    "W": ("10001","10001","10001","10101","10101","11011","10001"),
    "X": ("10001","10001","01010","00100","01010","10001","10001"),
    "Y": ("10001","10001","01010","00100","00100","00100","00100"),
    "1": ("010","110","010","010","010","010","111"),
    "2": ("01110","10001","00001","00010","00100","01000","11111"),
    " ": ("000",) * 7,
}


def rgb(value):
    return bytes.fromhex(value.lstrip("#"))


class Canvas:
    def __init__(self, background):
        self.width = W * S
        self.height = H * S
        self.pixels = bytearray(rgb(background) * self.width * self.height)

    def band(self, y, x0, x1, color):
        if not (0 <= y < self.height):
            return
        x0, x1 = max(0, x0), min(self.width, x1)
        if x1 > x0:
            start = (y * self.width + x0) * 3
            self.pixels[start:start + (x1 - x0) * 3] = color * (x1 - x0)

    def rect(self, x, y, w, h, color, radius=0):
        x, y, w, h, radius = (int(n * S) for n in (x, y, w, h, radius))
        color = rgb(color)
        radius = min(radius, w // 2, h // 2)
        for j in range(h):
            dy = max(radius - j - 0.5, j + 0.5 - (h - radius), 0)
            inset = int(radius - math.sqrt(max(0, radius * radius - dy * dy))) if dy else 0
            self.band(y + j, x + inset, x + w - inset, color)

    def circle(self, x, y, r, color):
        self.rect(x - r, y - r, r * 2, r * 2, color, r)

    def segment(self, x0, y0, x1, y1, width, color):
        steps = max(1, int(math.hypot(x1 - x0, y1 - y0) * S))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)

    def cookie(self, cx, cy, radius, color):
        # Low-amplitude eight-lobe outline, different from any external asset.
        color = rgb(color)
        for py in range(int((cy - radius - 5) * S), int((cy + radius + 5) * S)):
            for px in range(int((cx - radius - 5) * S), int((cx + radius + 5) * S)):
                x, y = (px + 0.5) / S - cx, (py + 0.5) / S - cy
                if math.hypot(x, y) <= radius * (1 + 0.058 * math.cos(8 * math.atan2(y, x))):
                    pos = (py * self.width + px) * 3
                    self.pixels[pos:pos + 3] = color

    def text(self, x, y, text, color, scale=2):
        for ch in text:
            rows = GLYPHS[ch]
            for iy, row in enumerate(rows):
                for ix, pixel in enumerate(row):
                    if pixel == "1":
                        self.rect(x + ix * scale, y + iy * scale, scale, scale, color)
            x += (len(rows[0]) + 1) * scale

    def png(self):
        # Box downsample with integer arithmetic. Sub-filter scanlines compress
        # repeated flat colors without adding arbitrary metadata or timestamps.
        rows = bytearray()
        for y in range(H):
            rows.append(1)
            left = [0, 0, 0]
            for x in range(W):
                p = ((y * S) * self.width + x * S) * 3
                q = p + self.width * 3
                for c in range(3):
                    v = (self.pixels[p + c] + self.pixels[p + c + 3] +
                         self.pixels[q + c] + self.pixels[q + c + 3] + 2) // 4
                    rows.append((v - left[c]) & 255)
                    left[c] = v

        def chunk(kind, payload):
            return struct.pack(">I", len(payload)) + kind + payload + struct.pack(
                ">I", binascii.crc32(kind + payload) & 0xFFFFFFFF)
        compressor = zlib.compressobj(9, zlib.DEFLATED, 15, 9, zlib.Z_FIXED)
        compressed = compressor.compress(rows) + compressor.flush()
        return (check_catalog.PNG_SIGNATURE +
                chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
                chunk(b"IDAT", compressed) + chunk(b"IEND", b""))


def render(theme):
    canvas = Canvas("#101E21")
    canvas.text(30, 24, "MONETBOX", "#A4CED3", 2)
    canvas.text(30, 49, "HARBOR GLASS", "#EBF8F9", 4)
    canvas.text(651, 30, "PREVIEW V1", "#A4CED3", 2)
    canvas.rect(30, 88, 804, 2, "#334B4F", 1)
    for index, mode in enumerate(("light", "dark", "amoled")):
        roles = theme["variants"][mode]["roles"]
        x = 30 + index * 276
        # Broad, equal comparison plates; phone-inspired UI motifs only.
        canvas.rect(x, 106, 252, 326, roles["surfaceContainerHighest"], 28)
        canvas.rect(x + 5, 111, 242, 316, roles["surface"], 24)
        canvas.rect(x + 22, 129, 166, 34, roles["surfaceContainerHigh"], 17)
        canvas.text(x + 35, 140, mode.upper(), roles["onSurface"], 2)
        canvas.circle(x + 218, 146, 17, roles["surfaceContainerHigh"])
        canvas.segment(x + 211, 149, x + 218, 139, 3, roles["onSurfaceVariant"])
        canvas.segment(x + 218, 139, x + 225, 149, 3, roles["onSurfaceVariant"])
        canvas.circle(x + 218, 139, 2, roles["onSurfaceVariant"])

        cx, cy = x + 126, 225
        canvas.cookie(cx, cy, 48, roles["primaryContainer"])
        # Original route-line letter M, terminal dots signal a completed link.
        points = [(cx - 23, cy + 13), (cx - 23, cy - 15), (cx, cy + 3),
                  (cx + 23, cy - 15), (cx + 23, cy + 13)]
        for a, b in zip(points, points[1:]):
            canvas.segment(*a, *b, 5, roles["onPrimaryContainer"])
        for px, py in (points[0], points[-1]):
            canvas.circle(px, py, 4, roles["onPrimaryContainer"])
        canvas.text(x + 72, 280, "CONNECTED", roles["onSurface"], 2)

        canvas.rect(x + 22, 306, 208, 51, roles["surfaceContainerLow"], 17)
        canvas.circle(x + 44, 331, 11, roles["secondaryContainer"])
        canvas.circle(x + 44, 331, 4, roles["onSecondaryContainer"])
        canvas.text(x + 62, 317, "HARBOR", roles["onSurface"], 2)
        canvas.rect(x + 62, 339, 76, 3, roles["outline"], 2)
        canvas.rect(x + 174, 319, 43, 25, roles["tertiaryContainer"], 12)
        canvas.text(x + 184, 327, "21", roles["onTertiaryContainer"], 1)

        canvas.rect(x + 28, 374, 196, 36, roles["surfaceContainer"], 18)
        canvas.rect(x + 32, 378, 60, 28, roles["primaryContainer"], 14)
        canvas.segment(x + 55, 394, x + 62, 385, 3, roles["onPrimaryContainer"])
        canvas.segment(x + 62, 385, x + 69, 394, 3, roles["onPrimaryContainer"])
        for yy in (387, 393, 399):
            canvas.rect(x + 118, yy, 15, 2, roles["onSurfaceVariant"], 1)
        canvas.circle(x + 190, 392, 7, roles["onSurfaceVariant"])
        canvas.circle(x + 190, 392, 4, roles["surfaceContainer"])
        # Palette swatches aligned across modes.
        for j, role in enumerate(("primary", "secondary", "tertiary", "surfaceContainerHigh")):
            canvas.rect(x + 38 + j * 47, 445, 35, 12, roles[role], 6)
    return canvas.png()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace demo preview locally")
    args = parser.parse_args()
    demo = Path(__file__).resolve().parents[1] / "themes" / "harbor-glass"
    theme = check_catalog.validate_theme((demo / "theme.monettheme").read_bytes())
    raw = render(theme)
    check_catalog.validate_png(raw, byte_limit=check_catalog.MAX_PREVIEW_BYTES,
                               side_limit=check_catalog.MAX_PREVIEW_SIDE,
                               pixel_limit=check_catalog.MAX_PREVIEW_PIXELS)
    if args.write:
        (demo / "preview.png").write_bytes(raw)
        print(f"Rendered Harbor Glass preview ({len(raw)} bytes)")
    elif raw != (demo / "preview.png").read_bytes():
        parser.error("demo preview differs; regenerate and review")
    else:
        print("Harbor Glass preview is reproducible")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
