<div align="center">

<h1><img src="docs/branding/readme-cover.svg" width="100%" alt="Community Themes"></h1>

**Your connection, in your colors.**

A community gallery for personal appearance profiles.

**English** · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

[MonetBox](https://github.com/quiitar/MonetBox) · [Format v1](docs/FORMAT.md) · [Personalization v2 reference](docs/FORMAT-v2.md) · [Interaction feedback v3 reference](docs/FORMAT-v3.md) · [Contribute](CONTRIBUTING.md)

<p><img src="https://img.shields.io/badge/Preview-v1-587377?style=flat-square" alt="Format preview"> <a href="LICENSE"><img src="https://img.shields.io/badge/License-AGPL--3.0--only-925A47?style=flat-square" alt="AGPL-3.0-only"></a></p>

</div>

> [!IMPORTANT]
> **Format v1 preview, not a stable app feature.** The current stable MonetBox APK (v2.27.3) does not support Theme Studio or community theme installation. The public gallery contains v1 format examples only; don’t treat a downloaded file as ready to install.

## What’s in development

The [Theme Studio development guide](https://github.com/quiitar/MonetBox/blob/main/docs/THEME_STUDIO.md) explains the visual editor, preview, save and apply workflow. The offline [personalization v2](docs/FORMAT-v2.md) and [interaction feedback v3](docs/FORMAT-v3.md) references, including schemas, a validator and synthetic test fixtures, are available for local compatibility testing. V2 adds labels, component geometry and motion; v3 adds personal sounds, vibration and per-action feedback. The reference fixtures are verified against the beta source codec, not a published APK. The public catalog remains v1 and contains no v2/v3 entries; this is neither a beta APK release announcement nor a stable installation claim. Feedback approval is local to the device and applied revision, never transferred with a theme.

For subscription compatibility, use [Community Payloads](https://github.com/quiitar/community-payloads). A `.monettheme` changes appearance; it does not contain an adapter, a subscription or network credentials.

## Gallery

### Harbor Glass

![Harbor Glass concept: light, dark, and pure black AMOLED](themes/harbor-glass/preview.png)

A cool mist-blue palette with muted olive and warm brass accents. Three independent modes, expressive shapes, soft corners and restrained motion. Original, generated concept art; not an application screenshot.

[Theme source](themes/harbor-glass/theme.monettheme) · [Author and license](themes/harbor-glass/metadata.json)

## What belongs here

| Appearance | What stays private |
| --- | --- |
| Independent light, dark and optional pure-black AMOLED variants | VPN, routing, accounts, subscriptions and provider configuration |
| Material color roles and a device-color or seed baseline | Credentials, HWID, request headers and network settings |
| Bounded shape, spacing, dock, hero, font and motion preferences | Scripts, plugins, downloaded fonts, external image addresses |
| Optional static, bounded, hashed PNG backgrounds | EXIF, filesystem paths, tracking links, animated or executable assets |

Themes are data, never executable packages. The catalog is a static [JSON index](catalog.json), with a relative path, exact byte size and SHA-256 for each package and preview. Hashes identify the reviewed bytes; they don't prove authorship, trust or app compatibility.

## Make a theme

1. Read the [preview format](docs/FORMAT.md) and copy the [demo](themes/harbor-glass/theme.monettheme).
2. Choose a unique slug, original title, colors and bounded preferences.
3. Add the three files described in [Contributing](CONTRIBUTING.md).
4. Run the offline checker and submit for review.

```sh
python3 -B scripts/check_catalog.py --write
python3 -B scripts/check_catalog.py --check
python3 -B -m unittest discover -s tests -v
```

No packages to install, no secrets, no service to start. The same read-only checks run in CI; contributors never need to run a theme.

- Portable manifest schemas: [v1](schemas/monettheme-v1.schema.json) · [v2](schemas/monettheme-v2.schema.json) · [v3](schemas/monettheme-v3.schema.json)
- [Attribution schema](schemas/metadata-v1.schema.json)
- Catalog schemas: [v1](schemas/catalog-v1.schema.json) · [v2](schemas/catalog-v2.schema.json) · [v3](schemas/catalog-v3.schema.json)

## MonetBox projects

| Project | What you’ll find |
| --- | --- |
| [MonetBox](https://github.com/quiitar/MonetBox) | Android client and stable APK releases. |
| [Community Payloads](https://github.com/quiitar/community-payloads) | Subscription request adapters and the published catalog. |
| **Community Themes** | Preview gallery and specification for portable appearance profiles. |

## License

[AGPL-3.0-only](LICENSE) · [Attribution](ATTRIBUTION.md)

Only submit original material or material you have permission to distribute under the repository license. Community review is not a security guarantee. A future app must validate and preview a theme locally and require explicit approval before applying it.
