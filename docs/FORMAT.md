# Portable MonetBox theme · preview v1

**English** · [Русский](FORMAT.ru.md) · [简体中文](FORMAT.zh-CN.md)

[Back to gallery](../README.md) · [Contributing](../CONTRIBUTING.md) · [License and attribution](../ATTRIBUTION.md)

**Status:** draft proposal, not a stable app API. The format may change before Theme Studio ships. Current stable builds are not claimed to read it. The [v2 personalization](FORMAT-v2.md) and [v3 feedback](FORMAT-v3.md) offline references are separate extensions; the public v1 gallery is unchanged. The [strict reference checker](../scripts/check_catalog.py) is authoritative for acceptance into this preview catalog; the [JSON Schema](../schemas/monettheme-v1.schema.json) describes shape and simple bounds. Validators must not fetch anything from a schema URL. An app implementation must independently enforce the same or stricter constraints and validate its fully composed theme.

## 1. Envelope

A `.monettheme` file is one UTF-8 JSON object, without BOM, at most **1,600,000 bytes**. All object keys are case-sensitive, unique (including escaped equivalents) and whitelisted. Reject unknown/missing fields, wrong types and unsupported version; no coercion, decimal/exponent numbers, NaN or Infinity. Integers are JSON integer tokens, not booleans. Fields not documented here are not accepted. No archive, script, URI, filesystem path, credential, plugin, root access, VPN or request-setting capability exists.

| Key | Type | Meaning |
| --- | --- | --- |
| `format` | exactly `"monetbox.theme"` | Discriminator |
| `schemaVersion` | exactly integer `1` | Preview format number |
| `name` | 1–64 Unicode code points | User-facing name, trimmed NFC |
| `appearance` | object | All eleven settings below |
| `variants` | object | Required `light` and `dark` objects; optional `amoled` |

Text fields reject control, surrogate, unassigned, private-use and invisible formatting code points (Unicode category C), line/paragraph separators, links, markup, slash/backslash and email-address markers. Names are plain text, not Markdown. The package contains **no ID** tied to a local profile, no account identity, and no public author information unless supplied separately in the catalog metadata. A future importer must assign its own local immutable ID and handle name conflicts without silent overwrite.

## 2. Appearance

All fields are required. No settings alter semantics or the layout's minimum accessible target.

| Field | Values (inclusive ranges) |
| --- | --- |
| `shapeFamily` | `rounded`, `soft`, `expressive` |
| `cornerRadiusDp` | integer 16–32 |
| `density` | `compact`, `comfortable`, `spacious` |
| `spacingDp` | integer 8–24 |
| `dock` | `mattePill`, `compactIndicator` |
| `hero` | `cookie`, `squircle`, `rounded` |
| `font` | `system`, `onest` (bundled font only) |
| `emphasis` | `normal`, `strong` |
| `motion` | `normal`, `subtle`, `off` |
| `cardOpacityPermille` | integer 900–1000 (opaque at 1000) |
| `backdropOpacityPermille` | integer 0–180 (0 means hidden background) |

These are bounded preferences, not permission to shrink content. Text scaling follows the system, labels remain legible, minimum tap targets stay 48 dp, system reduced motion overrides the requested setting. No always-running animations, arbitrary typefaces, CSS, arbitrary icons, custom paths or shader code.

## 3. Independent variants

Each variant requires `source` and `seed`. Source `"seed"` requests the app's seed-based ColorScheme. `"device"` requests device dynamic colors where available, with the seed as fallback. Seeds and all explicit colors are uppercase opaque six-digit sRGB strings: `#RRGGBB`.

Optional `roles` is permitted only with seed source, deliberately avoiding arbitrary overrides of an unpredictable dynamic palette. It must be nonempty. A pair is either entirely present or absent:

| Container | Its foreground |
| --- | --- |
| `primary` | `onPrimary` |
| `primaryContainer` | `onPrimaryContainer` |
| `secondary` | `onSecondary` |
| `secondaryContainer` | `onSecondaryContainer` |
| `tertiary` | `onTertiary` |
| `tertiaryContainer` | `onTertiaryContainer` |

The six surface roles are a single optional **complete** group together with all three foreground roles:

- `surface`, `surfaceContainerLowest`, `surfaceContainerLow`, `surfaceContainer`, `surfaceContainerHigh`, `surfaceContainerHighest`
- `onSurface`, `onSurfaceVariant`, `outline`

The checker requires WCAG relative-luminance contrast ≥4.5:1 for each supplied pair and, if the surface group exists, each supplied foreground (including primary, secondary and tertiary used as text) against every supplied surface. No dangerous/error/status roles are user-overridable. Omitted roles come from the app baseline. The app must validate **all resolved roles** and actual composed colors with media, scrims, disabled/pressed states and animated transitions; its palette generator is not replicated by this offline checker. A valid partial package does not prove final rendered contrast.

For AMOLED, `surface` and `surfaceContainerLowest` must both be `#000000` if overridden; when absent the future app must impose true black. Wallpapers are not accepted for AMOLED in preview v1. Fallback when no AMOLED variant is present must derive a black AMOLED scheme from the dark baseline, not display a grey background.

## 4. Optional still backgrounds

`light` and `dark` may each carry an inline `background` object with exactly:

| Field | Meaning |
| --- | --- |
| `mimeType` | exactly `"image/png"` |
| `bytes` | exact decoded byte size, 1–524,288 |
| `sha256` | lowercase 64-digit hexadecimal digest of decoded bytes |
| `width`, `height` | exact image dimensions, integers 1–1600, at most 1,500,000 total pixels |
| `data` | canonical padded standard base64, no whitespace or data-URI prefix |

Combined background content cannot exceed 1 MiB decoded. The manifest byte cap also applies. Ship **canonical static PNG only**: signature, one first IHDR, RGB/RGBA at 8 bits per channel, no interlace, consecutive IDAT, empty final IEND. Every CRC, dimensions, exact inflated scanline byte count, row filter (0–4), end of deflate stream and decoded hash must match. At most 256 total chunks. No ancillary chunks, text, ICC/EXIF metadata, trailing bytes, palette, APNG, SVG, GIF, JPEG/WebP or embedded external URL. The future Studio may privately select JPEG/WebP but must canonicalize exported backgrounds to this portable PNG subset; this catalog intentionally does not implement those decoders. Do not trust an image's filename or declared MIME.

Preview backgrounds are a decorative layer; a future app must compose scrim, opacity and contrast at render time, use bounded off-main-thread decode, cache thumbnail and fall back cleanly under memory pressure. No automatic fetching or export of separately selected private media.

## 5. Public catalog

The catalog is not an installation API yet. Each reviewed theme directory has exactly `theme.monettheme`, `metadata.json`, `preview.png`. The public ID is the directory slug (ASCII lowercase, 1–64, letters/digits and single separator hyphens). Different local profiles/imports may use other IDs. Metadata holds only author (plain public name, 1–80 code points) and license (AGPL-3.0-only); maximum 4,096 bytes. The preview is a separate canonical still PNG, 256 KiB / 960 px side / 600,000 pixels maximum. The preview may depict a concept, must not imply tested app compatibility.

`catalog.json` is canonical UTF-8 JSON with sorted keys, two-space indent, literal Unicode and one final newline, entries sorted by ID. The current public all-v1 catalog has `format: "monetbox.theme-catalog"`, `schemaVersion: 1`, `status: "preview"`, and `themes`. Each entry includes ID, display name, author, license, package and preview descriptors (relative repository path, exact byte count and SHA-256; preview also width/height). Limits: 200 entries, 512 KiB index. The checker compares exact generated bytes, forbids symlinks, rejects extra files in theme directories, and recomputes every digest; the catalog is never accepted on the strength of declared hashes alone.

A future client must use an explicit, user-selected, reviewed/pinned source; verify exact hash/size before staging, reject path traversal and duplicate IDs, cap downloaded bytes, validate independently, preview and ask before saving/applying. Hashes do not establish authorship or trust. The catalog must never cause VPN/network configuration changes, automatic profile replacement or execute commands. No automatic publication or theme updates.

## 6. Local tools

```sh
# Standard library only; network-free
python3 -B scripts/check_catalog.py --write   # regenerate locally
python3 -B scripts/check_catalog.py --check   # read-only; CI uses this
python3 -B -m unittest discover -s tests -v
# Re-render only the original bundled illustration if its palette changes
python3 -B scripts/render_demo.py --write
```

Preview generation is deterministic for its renderer/runtime; the exact checked-in image and package bytes determine their catalog hashes.
