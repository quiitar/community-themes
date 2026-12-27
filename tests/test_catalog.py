import base64
import binascii
import copy
import hashlib
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

from scripts import check_catalog as c


def png(width=2, height=2, *, rgba=False, extra=b"", raw=None):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(
            ">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    channels = 4 if rgba else 3
    if raw is None:
        raw = (b"\0" + b"\x33" * width * channels) * height
    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8,
                                       6 if rgba else 2, 0, 0, 0)) +
            extra + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(
        ">I", binascii.crc32(kind + data) & 0xFFFFFFFF)


def theme():
    return {
        "format": "monetbox.theme",
        "schemaVersion": 1,
        "name": "Сумеречная гавань",
        "appearance": {
            "shapeFamily": "expressive", "cornerRadiusDp": 26,
            "density": "comfortable", "spacingDp": 12, "dock": "mattePill",
            "hero": "cookie", "font": "onest", "emphasis": "normal",
            "motion": "subtle", "cardOpacityPermille": 1000,
            "backdropOpacityPermille": 0,
        },
        "variants": {
            "light": {"source": "seed", "seed": "#176C78"},
            "dark": {"source": "seed", "seed": "#86D4DE"},
            "amoled": {"source": "device", "seed": "#86D4DE"},
        },
    }


def media(payload):
    return {
        "mimeType": "image/png", "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
        "width": 2, "height": 2, "data": base64.b64encode(payload).decode("ascii"),
    }


def encode(data):
    return (json.dumps(data, ensure_ascii=False) + "\n").encode()


class ThemeValidationTests(unittest.TestCase):
    def reject(self, obj):
        with self.assertRaises(c.ValidationError):
            c.validate_theme(encode(obj))

    def test_valid_theme_and_canonical_media(self):
        sample = theme()
        sample["variants"]["dark"]["background"] = media(png())
        self.assertEqual(c.validate_theme(encode(sample)), sample)

    def test_rejects_unsafe_fields_at_each_depth(self):
        for path, key, value in [
            ((), "vpn", {}),
            ((), "id", "attacker-controlled"),
            ((), "url", "https://example.org"),
            (("appearance",), "fontUrl", "https://example.org"),
            (("appearance",), "script", "evil()"),
            (("variants", "dark"), "imageUrl", "https://example.org"),
            (("variants", "light"), "hwid", "secret"),
            (("variants", "dark"), "headers", {}),
            (("variants", "amoled"), "root", True),
        ]:
            with self.subTest(path=path, key=key):
                sample = theme()
                node = sample
                for item in path:
                    node = node[item]
                node[key] = value
                self.reject(sample)

    def test_rejects_duplicate_keys_even_escaped_and_nested(self):
        raw = encode(theme())
        for duplicate in (
            raw.replace(b'"schemaVersion": 1', b'"schemaVersion": 1, "schemaVersion": 1'),
            raw.replace(b'"source": "seed"', b'"source": "seed", "sourc\\u0065": "device"', 1),
        ):
            with self.assertRaises(c.ValidationError):
                c.validate_theme(duplicate)

    def test_rejects_invalid_encoding_and_numeric_types(self):
        for raw in [b"\xff", b"\xef\xbb\xbf{}", b"[]", b'{"x": NaN}', b'{"x": Infinity}',
                    b'{"x": 3.5}', b"[" * 1500 + b"]" * 1500, b" " * 1_600_001]:
            with self.subTest(raw=raw[:20]), self.assertRaises(c.ValidationError):
                c.validate_theme(raw)
        for key, value in [("schemaVersion", True), ("schemaVersion", 2), ("name", " a "),
                           ("name", "https://site"), ("name", "A\u202eB"),
                           ("name", "X\nY"), ("name", "e\u0301"), ("name", "\ud800")]:
            with self.subTest(key=key, value=repr(value)):
                sample = theme()
                sample[key] = value
                if value == "\ud800":
                    with self.assertRaises(c.ValidationError):
                        c.validate_theme(json.dumps(sample).encode())
                else:
                    self.reject(sample)

    def test_bounds_and_allowed_appearance(self):
        for key, value in [
            ("cornerRadiusDp", 33), ("cornerRadiusDp", 15), ("spacingDp", 25),
            ("spacingDp", True), ("font", "file://font"), ("motion", "always-animate"),
            ("density", "tiny"), ("hero", "download"), ("cardOpacityPermille", 899),
            ("backdropOpacityPermille", 181),
        ]:
            with self.subTest(key=key, value=value):
                sample = theme()
                sample["appearance"][key] = value
                self.reject(sample)

    def test_variants_and_contrast(self):
        sample = theme()
        sample["variants"]["light"]["roles"] = {
            "primary": "#005860", "onPrimary": "#FFFFFF",
        }
        self.assertEqual(c.validate_theme(encode(sample)), sample)
        sample["variants"]["light"]["roles"]["onPrimary"] = "#005961"
        self.reject(sample)
        sample["variants"]["light"]["roles"].pop("onPrimary")
        self.reject(sample)
        sample = theme()
        sample["variants"]["dark"]["roles"] = {"error": "#000000"}
        self.reject(sample)
        sample = theme()
        sample["variants"]["amoled"]["roles"] = {"primary": "#FFFFFF", "onPrimary": "#000000"}
        self.reject(sample)  # device color source cannot carry custom overrides
        sample = theme()
        del sample["variants"]["dark"]
        self.reject(sample)

    def test_amoled_full_surface_group_and_contrasting_foregrounds(self):
        sample = theme()
        variant = sample["variants"]["amoled"]
        variant["source"] = "seed"
        surface = {name: "#000000" for name in (
            "surface", "surfaceContainerLowest", "surfaceContainerLow", "surfaceContainer",
            "surfaceContainerHigh", "surfaceContainerHighest")}
        surface.update(onSurface="#FFFFFF", onSurfaceVariant="#DBDBDB", outline="#ADADAD")
        variant["roles"] = surface
        self.assertEqual(c.validate_theme(encode(sample)), sample)
        variant["roles"]["surface"] = "#242424"
        self.reject(sample)
        variant["roles"]["surface"] = "#000000"
        variant["roles"]["outline"] = "#111111"
        self.reject(sample)

    def test_media_integrity_and_strict_base64(self):
        for key, value in [("sha256", "0" * 64), ("bytes", 1), ("width", 3), ("height", True),
                           ("mimeType", "image/svg+xml"), ("data", "http://example.org"),
                           ("data", "AAAA====")]:
            sample = theme()
            sample["variants"]["dark"]["background"] = media(png())
            sample["variants"]["dark"]["background"][key] = value
            self.reject(sample)
        sample = theme()
        sample["variants"]["dark"]["background"] = media(png())
        sample["variants"]["dark"]["background"]["path"] = "../../secrets"
        self.reject(sample)

    def test_amoled_wallpaper_forbidden_to_preserve_black(self):
        sample = theme()
        sample["variants"]["amoled"]["background"] = media(png())
        self.reject(sample)


class PngValidationTests(unittest.TestCase):
    def test_rgb_and_rgba(self):
        self.assertEqual(c.validate_png(png()), (2, 2))
        self.assertEqual(c.validate_png(png(rgba=True)), (2, 2))

    def test_reject_noncanonical_animated_metadata_and_trailing(self):
        for payload in [b"GIF89a", b"<svg/>", png(extra=chunk(b"acTL", b"0" * 8)),
                        png(extra=chunk(b"eXIf", b"private")),
                        png(extra=chunk(b"tEXt", b"path\0/private")),
                        png() + b"trailer", png()[:-1] + b"\0"]:
            with self.subTest(payload=payload[:30]), self.assertRaises(c.ValidationError):
                c.validate_png(payload)

    def test_reject_invalid_dimensions_filter_and_inflated_size(self):
        for payload in [png(width=1601, height=1), png(width=1600, height=1600),
                        png(raw=b"\x05" + b"\0" * 13),
                        png(raw=b"\0" * 100000), png(raw=b"\0")]:
            with self.subTest(payload=payload[:30]), self.assertRaises(c.ValidationError):
                c.validate_png(payload)

    def test_rejects_concatenated_zlib_stream(self):
        header = chunk(b"IHDR", struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0))
        raw = zlib.compress(b"\0" * 14) + zlib.compress(b"\0")
        payload = b"\x89PNG\r\n\x1a\n" + header + chunk(b"IDAT", raw) + chunk(b"IEND", b"")
        with self.assertRaises(c.ValidationError):
            c.validate_png(payload)


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "themes").mkdir()

    def entry(self, slug="harbor"):
        loc = self.root / "themes" / slug
        loc.mkdir()
        (loc / "theme.monettheme").write_bytes(encode(theme()))
        (loc / "metadata.json").write_bytes(encode({"author": "Demo author", "license": "AGPL-3.0-only"}))
        (loc / "preview.png").write_bytes(png())
        return loc

    def test_catalog_deterministic_sorted_and_hash_exact_bytes(self):
        z = self.entry("zulu")
        self.entry("alpha")
        data = c.generate_catalog(self.root)
        self.assertEqual(data, c.generate_catalog(self.root))
        parsed = json.loads(data)
        self.assertEqual(parsed["format"], "monetbox.theme-catalog")
        self.assertEqual(parsed["schemaVersion"], 1)
        self.assertEqual(parsed["status"], "preview")
        self.assertEqual([v["id"] for v in parsed["themes"]], ["alpha", "zulu"])
        entry = parsed["themes"][1]
        for field, path in [("package", z / "theme.monettheme"), ("preview", z / "preview.png")]:
            self.assertEqual(entry[field]["path"], path.relative_to(self.root).as_posix())
            raw = path.read_bytes()
            self.assertEqual(entry[field]["sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(entry[field]["bytes"], len(raw))

    def test_catalog_reject_invalid_id_extra_files_and_metadata(self):
        loc = self.entry("Bad-ID")
        with self.assertRaises(c.ValidationError):
            c.generate_catalog(self.root)
        loc.rename(self.root / "themes" / "good-id")
        loc = self.root / "themes" / "good-id"
        (loc / "evil.py").write_text("bad")
        with self.assertRaises(c.ValidationError):
            c.generate_catalog(self.root)
        (loc / "evil.py").unlink()
        (loc / "metadata.json").write_bytes(encode({"author": "A", "license": "AGPL-3.0-only", "url": "bad"}))
        with self.assertRaises(c.ValidationError):
            c.generate_catalog(self.root)

    def test_catalog_rejects_symlinks_and_duplicate_case_names(self):
        loc = self.entry()
        actual = self.root / "hidden.png"
        (loc / "preview.png").rename(actual)
        (loc / "preview.png").symlink_to(actual)
        with self.assertRaises(c.ValidationError):
            c.generate_catalog(self.root)
        (loc / "preview.png").unlink()
        actual.rename(loc / "preview.png")
        (self.root / "themes" / "Harbor").symlink_to(loc, target_is_directory=True)
        with self.assertRaises(c.ValidationError):
            c.generate_catalog(self.root)

    def test_check_rejects_stale_catalog_wrong_hash_or_size(self):
        self.entry()
        path = self.root / "catalog.json"
        path.write_bytes(c.generate_catalog(self.root))
        c.check_catalog(self.root)
        original = json.loads(path.read_text())
        for key, tamper in [("bytes", 1), ("sha256", "0" * 64)]:
            modified = copy.deepcopy(original)
            modified["themes"][0]["package"][key] = tamper
            path.write_bytes(encode(modified))
            with self.assertRaises(c.ValidationError):
                c.check_catalog(self.root)
        path.write_bytes(c.generate_catalog(self.root))
        (self.root / "themes" / "harbor" / "theme.monettheme").write_bytes(encode(theme()) + b"\n")
        with self.assertRaises(c.ValidationError):
            c.check_catalog(self.root)
