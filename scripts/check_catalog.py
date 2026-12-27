#!/usr/bin/env python3
"""Validate preview-v1 themes and produce a byte-reproducible catalog offline.

Only Python's standard library. JSON Schema describes structure; this checker
also enforces byte limits, canonical PNG, cross-field contrast and integrity.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
from pathlib import Path
import re
import stat
import struct
import sys
import unicodedata
import zlib

MAX_MANIFEST_BYTES = 1_600_000
MAX_METADATA_BYTES = 4096
MAX_MEDIA_BYTES = 512 * 1024
MAX_TOTAL_MEDIA_BYTES = 1024 * 1024
MAX_IMAGE_SIDE = 1600
MAX_IMAGE_PIXELS = 1_500_000
MAX_PREVIEW_BYTES = 256 * 1024
MAX_PREVIEW_SIDE = 960
MAX_PREVIEW_PIXELS = 600_000
MAX_PNG_CHUNKS = 256
MAX_CATALOG_BYTES = 512 * 1024
MAX_ENTRIES = 200
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
HEX_COLOR = re.compile(r"#[0-9A-F]{6}\Z")
HEX_DIGEST = re.compile(r"[0-9a-f]{64}\Z")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
PAIRS = (
    ("primary", "onPrimary"), ("primaryContainer", "onPrimaryContainer"),
    ("secondary", "onSecondary"), ("secondaryContainer", "onSecondaryContainer"),
    ("tertiary", "onTertiary"), ("tertiaryContainer", "onTertiaryContainer"),
)
SURFACES = ("surface", "surfaceContainerLowest", "surfaceContainerLow",
            "surfaceContainer", "surfaceContainerHigh", "surfaceContainerHighest")
SURFACE_TEXT = ("onSurface", "onSurfaceVariant", "outline")
ROLE_GROUPS = (*PAIRS, SURFACES + SURFACE_TEXT)
ROLES = frozenset(role for group in ROLE_GROUPS for role in group)
APPEARANCE_ENUMS = {
    "shapeFamily": ("rounded", "soft", "expressive"),
    "density": ("compact", "comfortable", "spacious"),
    "dock": ("mattePill", "compactIndicator"),
    "hero": ("cookie", "squircle", "rounded"),
    "font": ("system", "onest"),
    "emphasis": ("normal", "strong"),
    "motion": ("normal", "subtle", "off"),
}
APPEARANCE_RANGES = {
    "cornerRadiusDp": (16, 32), "spacingDp": (8, 24),
    "cardOpacityPermille": (900, 1000), "backdropOpacityPermille": (0, 180),
}


class ValidationError(ValueError):
    """Raised on invalid or unsupported data. No untrusted contents in errors."""


def require(condition, label):
    if not condition:
        raise ValidationError(label)


def exact_keys(value, required, optional=(), *, label):
    require(type(value) is dict, f"{label}: expected object")
    keys = set(value)
    require(set(required) <= keys <= set(required) | set(optional),
            f"{label}: missing or unknown field")


def bounded_int(value, lo, hi, label):
    require(type(value) is int and lo <= value <= hi, f"{label}: integer outside allowed range")


def pattern(value, regex, label):
    require(type(value) is str and regex.fullmatch(value) is not None, f"{label}: invalid format")


def plain_text(value, maximum, label):
    require(type(value) is str and 1 <= len(value) <= maximum, f"{label}: invalid text length")
    require(value == value.strip() and unicodedata.normalize("NFC", value) == value,
            f"{label}: expected trimmed NFC text")
    require(all(not unicodedata.category(ch).startswith("C")
                and unicodedata.category(ch) not in ("Zl", "Zp") for ch in value),
            f"{label}: control or directional formatting character")
    require(not any(part in value.casefold() for part in ("://", "www.", "/", "\\", "<", ">", "@")),
            f"{label}: no URLs, email addresses, paths or markup")


def strict_json(raw, limit):
    require(type(raw) is bytes and 0 < len(raw) <= limit, "JSON: invalid byte size")

    def unique_keys(pairs):
        obj = {}
        for key, value in pairs:
            require(key not in obj, "JSON: duplicate key")
            obj[key] = value
        return obj

    def integer(token):
        require(len(token) <= 12, "JSON: oversized integer")
        return int(token)

    def forbidden_number(_):
        raise ValidationError("JSON: only bounded integers are supported")

    try:
        return json.loads(raw.decode("utf-8", errors="strict"),
                          object_pairs_hook=unique_keys, parse_int=integer,
                          parse_float=forbidden_number, parse_constant=forbidden_number)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as e:
        raise ValidationError("JSON: invalid UTF-8, syntax or nesting") from e


def luminance(color):
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
    return sum(a * b for a, b in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


def validate_roles(roles, mode):
    exact_keys(roles, (), ROLES, label="roles")
    require(bool(roles), "roles: empty override")
    for value in roles.values():
        pattern(value, HEX_COLOR, "color role")
    keys = set(roles)
    for group in ROLE_GROUPS:
        require(not keys.intersection(group) or set(group) <= keys,
                "roles: override complete role pairs or surface group")
    for bg, fg in PAIRS:
        if bg in roles:
            require(contrast(roles[bg], roles[fg]) >= 4.5, f"roles: {bg}/{fg} contrast below 4.5")
    if "surface" in roles:
        if mode == "amoled":
            require(roles["surface"] == roles["surfaceContainerLowest"] == "#000000",
                    "roles: AMOLED surface and lowest container must be black")
        # The actual application must also validate the resolved ColorScheme,
        # compositing, press/disabled colors and any omitted roles after import.
        for surface in SURFACES:
            for text_role in (*SURFACE_TEXT, "primary", "secondary", "tertiary"):
                if text_role in roles:
                    require(contrast(roles[surface], roles[text_role]) >= 4.5,
                            f"roles: {surface}/{text_role} contrast below 4.5")


def validate_png(raw, *, byte_limit=MAX_MEDIA_BYTES, side_limit=MAX_IMAGE_SIDE,
                 pixel_limit=MAX_IMAGE_PIXELS):
    """Canonical still PNG: RGB/RGBA8, non-interlaced, no ancillary metadata.

    Verifies every CRC, chunk order and complete bounded deflate stream, exact
    scanline size and each filter selector. A correct-sized scanline with a
    legal filter reconstructs only 8-bit RGB/RGBA by PNG's modulo-256 rules.
    No decoder or network is invoked.
    """
    require(type(raw) is bytes and len(PNG_SIGNATURE) < len(raw) <= byte_limit,
            "PNG: invalid byte size")
    require(raw.startswith(PNG_SIGNATURE), "PNG: bad signature")
    cursor = len(PNG_SIGNATURE)
    count = 0
    dimensions = None
    channels = 0
    compressed = bytearray()
    ended = False
    while cursor < len(raw):
        count += 1
        require(count <= MAX_PNG_CHUNKS and len(raw) - cursor >= 12,
                "PNG: truncated or excessive chunks")
        length, kind = struct.unpack_from(">I4s", raw, cursor)
        end = cursor + 12 + length
        require(end <= len(raw), "PNG: truncated chunk")
        body = raw[cursor + 8:end - 4]
        crc, = struct.unpack_from(">I", raw, end - 4)
        require(crc == binascii.crc32(kind + body) & 0xFFFFFFFF, "PNG: CRC mismatch")
        require(not ended, "PNG: data after IEND")
        if kind == b"IHDR":
            require(count == 1 and length == 13, "PNG: invalid IHDR")
            width, height, depth, color, comp, filt, interlace = struct.unpack(">IIBBBBB", body)
            require(1 <= width <= side_limit and 1 <= height <= side_limit and width * height <= pixel_limit,
                    "PNG: image dimensions exceed limits")
            require(depth == 8 and color in (2, 6) and (comp, filt, interlace) == (0, 0, 0),
                    "PNG: use non-interlaced RGB/RGBA8")
            dimensions = (width, height)
            channels = 3 if color == 2 else 4
        elif kind == b"IDAT":
            require(dimensions is not None, "PNG: IDAT before IHDR")
            compressed.extend(body)
        elif kind == b"IEND":
            require(dimensions is not None and compressed and length == 0,
                    "PNG: invalid IEND")
            ended = True
        else:
            raise ValidationError("PNG: ancillary, animation and other chunks are forbidden")
        cursor = end
    require(ended, "PNG: missing IEND")
    width, height = dimensions
    stride = 1 + width * channels
    expected = stride * height
    try:
        decoder = zlib.decompressobj()
        decoded = decoder.decompress(bytes(compressed), expected + 1)
    except zlib.error as e:
        raise ValidationError("PNG: invalid deflate stream") from e
    require(len(decoded) == expected and decoder.eof and not decoder.unconsumed_tail
            and not decoder.unused_data, "PNG: inflated size or stream boundary mismatch")
    require(all(decoded[i] <= 4 for i in range(0, expected, stride)), "PNG: invalid row filter")
    return dimensions


def validate_media(value):
    exact_keys(value, ("mimeType", "bytes", "sha256", "width", "height", "data"), label="background")
    require(value["mimeType"] == "image/png", "background: PNG only")
    bounded_int(value["bytes"], 1, MAX_MEDIA_BYTES, "background bytes")
    bounded_int(value["width"], 1, MAX_IMAGE_SIDE, "background width")
    bounded_int(value["height"], 1, MAX_IMAGE_SIDE, "background height")
    pattern(value["sha256"], HEX_DIGEST, "background sha256")
    encoded = value["data"]
    require(type(encoded) is str and len(encoded) == 4 * ((value["bytes"] + 2) // 3),
            "background: base64 length mismatch")
    try:
        decoded = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error) as e:
        raise ValidationError("background: invalid base64") from e
    require(base64.b64encode(decoded).decode("ascii") == encoded,
            "background: noncanonical base64")
    require(len(decoded) == value["bytes"] and hashlib.sha256(decoded).hexdigest() == value["sha256"],
            "background: size or SHA-256 mismatch")
    require(validate_png(decoded) == (value["width"], value["height"]),
            "background: PNG dimensions mismatch")
    return len(decoded)


def validate_theme(raw):
    value = strict_json(raw, MAX_MANIFEST_BYTES)
    exact_keys(value, ("format", "schemaVersion", "name", "appearance", "variants"), label="theme")
    require(value["format"] == "monetbox.theme", "theme: format mismatch")
    bounded_int(value["schemaVersion"], 1, 1, "schemaVersion")
    plain_text(value["name"], 64, "name")
    appearance = value["appearance"]
    exact_keys(appearance, (*APPEARANCE_ENUMS, *APPEARANCE_RANGES), label="appearance")
    for key, choices in APPEARANCE_ENUMS.items():
        require(type(appearance[key]) is str and appearance[key] in choices,
                f"appearance: unsupported {key}")
    for key, (lo, hi) in APPEARANCE_RANGES.items():
        bounded_int(appearance[key], lo, hi, key)
    variants = value["variants"]
    exact_keys(variants, ("light", "dark"), ("amoled",), label="variants")
    media_bytes = 0
    for mode, variant in variants.items():
        exact_keys(variant, ("source", "seed"), ("roles", "background"), label=mode)
        require(type(variant["source"]) is str and variant["source"] in ("seed", "device"),
                f"{mode}: unsupported color source")
        pattern(variant["seed"], HEX_COLOR, f"{mode} seed")
        if "roles" in variant:
            require(variant["source"] == "seed", "roles: explicit overrides require seed source")
            validate_roles(variant["roles"], mode)
        if "background" in variant:
            require(mode != "amoled", "AMOLED: wallpaper not supported in preview v1")
            media_bytes += validate_media(variant["background"])
    require(media_bytes <= MAX_TOTAL_MEDIA_BYTES, "theme: total background bytes exceed limit")
    return value


def read_file(path, limit):
    try:
        require(stat.S_ISREG(path.lstat().st_mode), "file: expected regular file (no symlink)")
        with path.open("rb") as f:
            raw = f.read(limit + 1)
    except OSError as e:
        raise ValidationError("file: unreadable") from e
    require(0 < len(raw) <= limit, "file: byte size outside limit")
    return raw


def describe(root, path, raw):
    return {"path": path.relative_to(root).as_posix(), "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest()}


def canonical_json(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def generate_catalog(root):
    root = Path(root)
    themes = root / "themes"
    require(themes.is_dir() and not themes.is_symlink(), "themes: expected directory (no symlink)")
    dirs = sorted(themes.iterdir(), key=lambda p: p.name)
    require(len(dirs) <= MAX_ENTRIES, "catalog: too many entries")
    entries = []
    for loc in dirs:
        require(len(loc.name) <= 64 and SLUG.fullmatch(loc.name) is not None,
                "catalog: invalid theme ID")
        try:
            require(loc.is_dir() and not loc.is_symlink(), "entry: expected directory (no symlink)")
            require({p.name for p in loc.iterdir()} == {"theme.monettheme", "metadata.json", "preview.png"},
                    "entry: exactly theme.monettheme, metadata.json, preview.png required")
            package_path = loc / "theme.monettheme"
            package_raw = read_file(package_path, MAX_MANIFEST_BYTES)
            package = validate_theme(package_raw)
            metadata = strict_json(read_file(loc / "metadata.json", MAX_METADATA_BYTES), MAX_METADATA_BYTES)
            exact_keys(metadata, ("author", "license"), label="metadata")
            plain_text(metadata["author"], 80, "author")
            require(metadata["license"] == "AGPL-3.0-only", "metadata: unsupported license")
            preview_path = loc / "preview.png"
            preview = read_file(preview_path, MAX_PREVIEW_BYTES)
            width, height = validate_png(preview, byte_limit=MAX_PREVIEW_BYTES,
                                         side_limit=MAX_PREVIEW_SIDE, pixel_limit=MAX_PREVIEW_PIXELS)
            entries.append({
                "id": loc.name, "name": package["name"],
                "author": metadata["author"], "license": metadata["license"],
                "package": describe(root, package_path, package_raw),
                "preview": {**describe(root, preview_path, preview), "width": width, "height": height},
            })
        except ValidationError as e:
            raise ValidationError(f"theme {loc.name}: {e}") from e
    result = canonical_json({"format": "monetbox.theme-catalog", "schemaVersion": 1,
                             "status": "preview", "themes": entries})
    require(len(result) <= MAX_CATALOG_BYTES, "catalog: generated bytes exceed limit")
    return result


def check_catalog(root):
    root = Path(root)
    expected = generate_catalog(root)
    actual = read_file(root / "catalog.json", MAX_CATALOG_BYTES)
    require(actual == expected, "catalog.json: stale or tampered; regenerate and review")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="validate committed catalog (default)")
    mode.add_argument("--write", action="store_true", help="locally regenerate catalog.json")
    args = parser.parse_args(argv)
    root = Path(__file__).resolve().parents[1]
    try:
        if args.write:
            output = root / "catalog.json"
            require(not output.exists() or stat.S_ISREG(output.lstat().st_mode),
                    "catalog.json: expected regular file")
            require(not output.is_symlink(), "catalog.json: no symlink")
            output.write_bytes(generate_catalog(root))
            print("Regenerated catalog.json (preview format)")
        else:
            check_catalog(root)
            print("Catalog and every entry verified (preview format)")
    except (ValidationError, OSError) as e:
        # Don't print file contents, credential strings or arbitrary JSON keys.
        print("Validation failed:", e if isinstance(e, ValidationError) else "filesystem error",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
