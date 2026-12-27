# Portable MonetBox theme · detailed personalization preview v2

**English** · [Русский](FORMAT-v2.ru.md) · [简体中文](FORMAT-v2.zh-CN.md)

[Back to gallery](../README.md) · [Base format v1](FORMAT.md) · [Contributing](../CONTRIBUTING.md)

**Status: offline preview reference, not a stable-client compatibility claim.** This extension describes the local Theme Studio model and its offline validation boundary. The local app codec is cross-checked against the reference fixture; that is not proof of installation or rendering in a released APK. The public gallery and its index remain v1. The v2 test fixture is not a gallery entry; gallery publication requires separately reviewed client compatibility.

## 1. Envelope and compatibility

V2 is a strict additive extension of [v1](FORMAT.md). All v1 UTF-8/byte bounds, fields, appearance settings, variants, paired color contrast, AMOLED restrictions, canonical PNG, integrity and text checks apply unchanged. Only two things differ: `schemaVersion` is exactly integer `2`, and one required `personalization` object is added. V1 rejects this object. Unknown versions, keys, duplicate decoded keys, nulls, wrong types, decimal/exponent-valued numbers and unsupported overrides are rejected; no coercion, clamping or silently dropped fields.

```json
{
  "format": "monetbox.theme",
  "schemaVersion": 2,
  "name": "My theme",
  "appearance": {
    "shapeFamily": "expressive", "cornerRadiusDp": 28,
    "density": "comfortable", "spacingDp": 12,
    "dock": "mattePill", "hero": "cookie", "font": "onest",
    "emphasis": "normal", "motion": "normal",
    "cardOpacityPermille": 1000, "backdropOpacityPermille": 0
  },
  "variants": {
    "light": {"source": "seed", "seed": "#176C78"},
    "dark": {"source": "seed", "seed": "#86D4DE"}
  },
  "personalization": {
    "labels": {"nav.home": {"ru": "Мой экран"}},
    "components": {
      "card": {"cornerRadiusDp": 30},
      "hero": {"connectedShape": "cookie", "cookieLobes": 8}
    },
    "motion": {"press": {"durationPermille": 900, "intensityPermille": 700}}
  }
}
```

`personalization` has exactly three required objects: `labels`, `components`, `motion`. All three may be empty; any individual override must be nonempty. Omitted fields inherit the base appearance. Removing the last field in an entry removes that entry, not replaces it by `null` or `{}`. Missing locales use the application's canonical translation. A parsed v2 remains v2 after every optional override has been reset. An explicit legacy export must warn about losing v2 customization before converting to v1. Never silently downgrade.

## 2. Localized labels

Each exact label ID maps to one or more of `en`, `ru`, `zh` (Simplified Chinese). No other locale or key is supported. A value is nonempty, trimmed NFC plain text, measured in Unicode scalar values; the same Unicode category and link/path/markup prohibitions as the v1 name apply. The label is not an expression, template, command or markup.

| Allowed ID | Maximum scalars | Meaning |
| --- | ---: | --- |
| `nav.home`, `nav.servers`, `nav.settings` | 20 | Cosmetic navigation captions |
| `servers.tabNodes`, `servers.tabSources` | 32 | Cosmetic tab captions |
| `settings.appearance`, `settings.studio` | 32 | Cosmetic settings captions |
| `home.connectAlias`, `home.disconnectAlias` | 32 | Extra alias beside the visible canonical action |
| `source.addAlias`, `source.refreshAlias` | 32 | Extra alias beside the visible canonical action |

Canonical icons, navigation identity, screen-reader semantics, status and action meanings remain unchanged. A missing locale must not borrow a different custom locale. Cancellation, stopping, progress, errors, consent, security controls, destructive operations, actual route/provider names, identity/HWID, charges and counters cannot be relabeled. An alias must not obscure the canonical action. Adaptive layout preserves accessibility and system text scaling.

## 3. Component overrides

The fields below are sparse. Unknown keys fail even when a value would be valid for another component. All numeric values are integer dp except `cookieLobes` (count) and the permille amplitude.

| Component IDs | Allowed fields and inclusive values |
| --- | --- |
| `card`, `routeCard`, `sourceCard`, `sheet`, `dockSurface`, `titlePill`, `snack` | `shapeFamily`: `rounded`, `soft`, `expressive`; `cornerRadiusDp`: 16–32; `paddingDp`: 8–24; `gapDp`: 2–16 |
| `nodeRow` | The previous four fields + `minRowHeightDp`: 48–72 |
| `island` | The previous five fields + `seamDp`: 4–12 |
| `dockIndicator` | `cornerRadiusDp`: 12–16 only (fixed 32 dp mark) |
| `hero` | `idleShape`, `connectedShape`: `cookie`, `squircle`, `rounded`; `cookieLobes`: 6–10; `cookieAmplitudePermille`: 30–60; `gapDp`: 2–16 |

A single-line `titlePill` remains a capsule; the custom radius affects a multiline pill. The VPN hero's actual request phases, cancellation, stopping, native status and monogram remain app-owned. No custom paths, shaders, scripts, fonts or remote assets are allowed. Small screens and large text may constrain requested geometry: keep content and whole words readable, use system type scale and preserve at least 48 dp action targets.

## 4. Motion overrides

Exact group IDs: `press`, `nav`, `hero`, `sheets`, `expand`, `reorder`, `refresh`. Each sparse nonempty override may contain:

| Field | Type and inclusive values |
| --- | --- |
| `enabled` | JSON boolean (`true`/`false`) only |
| `durationPermille` | Integer 750–1250; multiplier of the existing timing token |
| `intensityPermille` | Integer 0–1000; never increases the approved maximum amplitude |
| `spatialStyle` | `spring` or `settle`; not allowed for `refresh` |

Smaller duration multipliers mean faster motion. Existing absolute time and amplitude budgets, global motion off/subtle and the OS reduced-motion preference take priority; a local override cannot force motion or bypass them. Native drag, scroll and back gestures remain functional. Pending-state decoration must follow real work, stop offstage/background and park at rest (hero pending budget ≤2.4 s); no artificial delay, repeated idle frames, custom code or callbacks. All actual foreground/background color pairs must retain contrast during transitions. A static validator cannot certify an actual frame sequence.

## 5. Mixed-version catalog

The existing [v1 generated catalog](../schemas/catalog-v1.schema.json) remains byte-identical while every package is v1 (including an empty catalog). If at least one package is v2 and none is v3 (see [v3 reference](FORMAT-v3.md)), the generator emits `schemaVersion: 2` at the root and every entry includes `themeSchemaVersion` exactly integer `1` or `2`, matching the actual parsed manifest. The format discriminator and `status: "preview"` are unchanged. No v1 index has this additional entry field; a v2 index containing only v1 entries is invalid. All IDs, sorting, paths, exact bytes, SHA-256, preview dimensions and count/file caps remain unchanged. The generator always derives metadata from verified files; never infer or overwrite a declared package version on import. An older reader must reject unsupported index versions, not guess.

See the self-contained [v2 manifest JSON Schema](../schemas/monettheme-v2.schema.json) and [v2 catalog JSON Schema](../schemas/catalog-v2.schema.json). Do not fetch schema references. JSON Schema alone cannot enforce byte/lexical checks, NFC, contrast, PNG integrity, ordered unique IDs or equality to file digests; the [reference checker](../scripts/check_catalog.py) is authoritative for this repository. A future client must also independently verify every package, preview and canonical index, including matching the manifest version to the index descriptor before staging. Hashes identify bytes, not authorship or trust. No automatic download, apply, update or publish; no effect on VPN or provider settings. Preview and explicit consent are required before applying a theme.

## 6. Offline checks and release boundary

Use Python 3.12 with Unicode database 15.0.0 for v2 reference validation, matching the local portable codec. Other Unicode database versions fail closed for v2. No external Python package is required.

```sh
python3 -B scripts/check_catalog.py --check
python3 -B -m unittest discover -s tests -v
```

The test-only exact v2 fixture lives under `tests/fixtures`, never `themes/`. Tests validate the same portable fields as the local Studio model, reject malformed/unknown values and confirm mixed-version generation while preserving the original v1 bytes. Actual app import/apply/persistence, preview and render accessibility, platform integration and release support are separate verification gates. Keep the public gallery v1 pending that review; do not treat a green validator or an illustrative preview as permission to publish or claim compatibility.
