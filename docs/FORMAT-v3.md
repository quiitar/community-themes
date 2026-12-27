# Portable MonetBox Theme · interaction feedback preview reference v3

**English** · [Русский](FORMAT-v3.ru.md) · [简体中文](FORMAT-v3.zh-CN.md)

[Gallery](../README.md) · [Base v1](FORMAT.md) · [Personalization v2](FORMAT-v2.md) · [Contributing](../CONTRIBUTING.md)

**Offline reference for local compatibility testing.** The current public gallery remains v1. V2 and v3 are local interoperability formats verified against the app codec fixtures, not a stable-client installation or physical-device playback claim. Do not add a v3 gallery theme or publish a v3 gallery index until client import, playback, consent, applying, persistence and platform compatibility have been reviewed.

## 1. Envelope and limits

V3 retains all v2 fields, personalization IDs, contrast/AMOLED/PNG and Unicode rules. The only required addition is `feedback`; `schemaVersion` must be integer `3`. V1 and v2 reject `feedback`; v3 requires both `personalization` and `feedback` even after reset. No silent downgrade; legacy export must explicitly confirm loss of customization, including feedback/media separately.

| Bound | V1 and v2 | V3 |
| --- | ---: | ---: |
| Exact UTF-8 bytes | 1,600,000 | 4 MiB (4,194,304) |
| Keys per object | 64 | 128 |
| Field values (excludes root and keys) | 512 | 4096 |
| Object nesting depth (root = 1) | 8 | 8 |

Strict object-only JSON: unique decoded keys, no arrays/BOM, non-finite, decimal/exponent numbers, malformed UTF-8, surrogate or unknown values. Version-specific size limits apply after parsing the exact integer version, never from filename, raw text or catalog metadata. Existing per-image and aggregate background caps remain unchanged. V3 audio has a separate bounded budget.

Example (no bundled audio clip):

```json
{
  "format": "monetbox.theme",
  "schemaVersion": 3,
  "name": "Harbor feedback",
  "appearance": {
    "shapeFamily": "expressive",
    "cornerRadiusDp": 28,
    "density": "comfortable",
    "spacingDp": 12,
    "dock": "mattePill",
    "hero": "cookie",
    "font": "onest",
    "emphasis": "normal",
    "motion": "subtle",
    "cardOpacityPermille": 1000,
    "backdropOpacityPermille": 0
  },
  "variants": {
    "light": {
      "source": "seed",
      "seed": "#176C78"
    },
    "dark": {
      "source": "seed",
      "seed": "#86D4DE"
    }
  },
  "personalization": {
    "labels": {},
    "components": {},
    "motion": {}
  },
  "feedback": {
    "defaults": {
      "sound": {
        "mode": "off"
      }
    },
    "groups": {
      "navigation": {
        "haptic": {
          "mode": "preset",
          "preset": "selection"
        }
      }
    },
    "actions": {
      "home.connect": {
        "sound": {
          "mode": "builtIn",
          "earcon": "tick",
          "volumePermille": 250
        }
      },
      "home.connected": {
        "haptic": {
          "mode": "pattern",
          "pulses": {
            "p1": {
              "durationMs": 25,
              "gapAfterMs": 10,
              "amplitudePermille": 400
            },
            "p2": {
              "durationMs": 30,
              "gapAfterMs": 0,
              "amplitudePermille": 350
            }
          }
        }
      }
    },
    "clips": {}
  }
}
```

## 2. Feedback layers and independent axes

`feedback` contains exactly four required object maps: `defaults`, `groups`, `actions`, `clips`. All may be empty; every individual group/action override must be nonempty and contain only `sound` and/or `haptic`. An omitted axis inherits (stock → defaults → group → action); `null` is invalid, `off` explicitly disables the axis. Reset removes the field or entry. Both axes can independently be set, inherited or off.

| Sound `mode` | Exact additional fields |
| --- | --- |
| `off` or `system` | None (system-standard interaction effect) |
| `builtIn` | `earcon`: `tick`, `pop`, `confirm`, `soft`; `volumePermille`: integer 0–1000 |
| `clip` | `sha256`: existing clip digest, exactly 64 lowercase hex characters; `volumePermille`: integer 0–1000 |

| Haptic `mode` | Exact additional fields |
| --- | --- |
| `off` or `system` | None |
| `preset` | `preset`: `selection`, `lightImpact`, `mediumImpact`, `heavyImpact` |
| `pattern` | `pulses`: contiguous object keys `p1`, optionally `p2`, `p3`, no array |

Every pulse has exactly integer `durationMs` 1–180, `gapAfterMs` 0–180 and `amplitudePermille` 1–1000. All non-final gaps are ≥1 ms, final gap zero. Sum of pulse durations and gaps ≤180 ms. No loops, delays beyond the pattern, arbitrary vibration instructions or device setting overrides.

## 3. Exact group and action registry

The 94 IDs below are the typed wire allowlist; arbitrary strings, aliases, casing changes and dynamic callback names are forbidden. This is format coverage, not a claim that every control is wired in a released client. Each generic ID is its group's fallback for an unmapped accepted user interaction. Never dispatch for rendering, pointer-down plus pointer-up, disabled controls or repeated passive updates. `home.connected` and `home.disconnected` describe real user-initiated completion, not a tap, background reconnect or fake success. Safety events, consent and explicit audition use separate app-owned paths; the format cannot override their behavior.


| Group ID | Action IDs |
| --- | --- |
| `navigation` | `nav.generic`, `nav.home`, `nav.servers`, `nav.settings` |
| `home` | `home.generic`, `home.connect`, `home.cancel`, `home.disconnect`, `home.stop`, `home.connected`, `home.disconnected`, `home.routePicker`, `home.selectRoute`, `home.pingTest`, `home.routingMode`, `home.trafficDetails`, `home.connectionTools` |
| `servers` | `servers.generic`, `servers.nodesTab`, `servers.sourcesTab`, `servers.search`, `servers.filter`, `source.add`, `source.importLink`, `source.importClipboard`, `source.importQr`, `source.refreshOne`, `source.refreshAll`, `source.toggle`, `source.detail`, `source.menu`, `source.edit`, `source.reorder`, `node.select`, `node.autoSelect`, `node.detail`, `node.ping`, `node.pingAll`, `node.menu` |
| `settings` | `settings.generic`, `settings.appearance`, `settings.studio`, `settings.device`, `settings.adapters`, `settings.connection`, `settings.routing`, `settings.advanced`, `settings.diagnostics`, `settings.appearanceMode`, `settings.accent`, `settings.dynamicColor`, `settings.updateChannel`, `device.copyHwid`, `device.importHwid`, `device.regenerateHwid`, `device.headersExpand`, `adapters.refresh`, `adapters.select`, `adapters.detail`, `changelog.version` |
| `studio` | `studio.generic`, `studio.create`, `studio.import`, `studio.export`, `studio.apply`, `studio.save`, `studio.reset`, `studio.undo`, `studio.redo`, `studio.preview`, `studio.compare`, `studio.selectTheme`, `studio.selectComponent`, `studio.editField`, `studio.browseCommunity` |
| `overlays` | `overlays.generic`, `overlays.sheetOpen`, `overlays.sheetDismiss`, `overlays.sheetTab`, `overlays.menuSelect`, `overlays.dialogCancel` |
| `common` | `common.generic`, `common.tap`, `common.longPress`, `common.switch`, `common.radio`, `common.checkbox`, `common.slider`, `common.expand`, `common.back`, `common.copy`, `common.picker`, `common.menu`, `common.submit` |

## 4. Canonical short clip data

`clips` maps SHA-256 keys to exact descriptors with only `mimeType` = `audio/wav`, integer `bytes`, `sha256` (equal to key and actual digest), integer `sampleCount`, and `data` (canonical padded standard base64). Signed little-endian 16-bit PCM, 24,000 Hz, mono. Exactly 480–12,000 samples (20–500 ms), bytes = 44 + 2 × sampleCount (1004–24,044). At most 24 clips and ≤512 KiB (524,288 bytes) of decoded audio total. Every clip is verified, even if unreferenced; every clip cue must reference an existing key. Multiple cues referencing one digest do not duplicate data.

Only canonical RIFF/WAVE: `RIFF` size = bytes − 8; `WAVE`; `fmt ` size 16; PCM format 1, 1 channel, 24,000 Hz, byte rate 48,000, block align 2, sample width 16; immediately `data` size = bytes − 44. No additional chunks, file names, metadata, trailing data, paths, URLs, external fetch or executable media. Canonical base64 length and padding bits, exact bytes, sample count and SHA-256 are checked offline. Other audio containers are not portable assets.

Only share original or appropriately licensed clips you are authorized to redistribute under the gallery's AGPL-3.0-only terms; review media before export. Do not include private recordings, samples of protected music or third-party assets without redistribution permission. The format does not authorize audio playback or publication. Device sound/vibration settings, silent/DND, local activation consent, volume and hardware capabilities remain authoritative. Import, browsing, cancellation and startup must not play clips. Audition requires a separate explicit action, enabling imported feedback requires separate local consent scoped to the exact profile revision; consent never lives in the portable file. No VPN, provider, routing or secrets can be altered.

## 5. Mixed catalog and offline validation

The generator uses the highest verified package version: an all-v1/empty catalog stays byte-identical v1; v2 with no v3 stays exact v2; root v3 exists iff at least one package is v3. Every v3 index entry declares exact integer `themeSchemaVersion` 1, 2 or 3, original path, byte count and SHA-256. Per-package byte caps apply to each version; v1/v2 rules, ordering, preview and count caps stay unchanged. Reject unsupported index versions or package/index mismatch, not infer compatibility.

[Manifest schema v3](../schemas/monettheme-v3.schema.json) and [catalog schema v3](../schemas/catalog-v3.schema.json) are self-contained offline references. Schema alone cannot check lexical/value budgets, duration sums, decoded byte totals, canonical WAV/PNG, hashes, clip references, file metadata, contrast or NFC. Use the [authoritative offline checker](../scripts/check_catalog.py) with Python 3.12 / Unicode 15.0.0:

```sh
python3 -B scripts/check_catalog.py --check
python3 -B -m unittest discover -s tests -v
```

The full-registry fixture in [tests/fixtures](../tests/fixtures/README.md) is generated through the exact local app codec, with synthetic silent PCM only. It is not a gallery entry or evidence of hardware playback. Accessibility, capabilities, playback, consent and release compatibility are separate gates; validation does not imply publication.
