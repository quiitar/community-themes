<div align="center">

<h1><img src="docs/branding/readme-cover.svg" width="100%" alt="Community Themes"></h1>

**你的连接，你的色彩。**

汇集个性化外观配置的社区主题画廊。

[English](README.md) · [Русский](README.ru.md) · **简体中文**

[MonetBox](https://github.com/quiitar/MonetBox) · [格式 v1](docs/FORMAT.zh-CN.md) · [个性化 v2 参考](docs/FORMAT-v2.zh-CN.md) · [交互反馈 v3 参考](docs/FORMAT-v3.zh-CN.md) · [贡献主题](docs/CONTRIBUTING.zh-CN.md)

<p><img src="https://img.shields.io/badge/Preview-v1-587377?style=flat-square" alt="格式预览"> <a href="LICENSE"><img src="https://img.shields.io/badge/License-AGPL--3.0--only-925A47?style=flat-square" alt="AGPL-3.0-only"></a></p>

</div>

> [!IMPORTANT]
> **这是 v1 格式预览，而非稳定版功能。** 当前 MonetBox 稳定版 APK（v2.27.3）不支持主题工作室或安装社区主题。公开画廊仅包含 v1 格式示例；请勿把下载的文件视为可直接安装的主题。

## 正在开发的功能

[主题工作室开发指南](https://github.com/quiitar/MonetBox/blob/main/docs/THEME_STUDIO.zh-CN.md)介绍可视化编辑器、预览、保存和应用流程。现已公开[个性化 v2](docs/FORMAT-v2.zh-CN.md)和[交互反馈 v3](docs/FORMAT-v3.zh-CN.md)的离线参考格式，以及其 JSON Schema、校验器和合成测试夹具，供本地兼容性测试。v2 添加标签、组件几何设置及动效；v3 添加个性化声音、振动及单项操作反馈。参考夹具已与 beta 源码中的编解码器交叉验证，而非已发布的 APK。公开目录仍为 v1，不包含 v2/v3 条目；这不是 beta APK 发布公告，也不代表稳定版 APK 支持安装。反馈授权仅限本机和已应用的特定版本，不随主题转移。

如需提高订阅兼容性，请使用 [Community Payloads](https://github.com/quiitar/community-payloads)。`.monettheme` 文件用于修改外观，不包含适配器、订阅或网络凭据。

## 主题画廊

### Harbor Glass

![Harbor Glass 概念图：浅色、深色和纯黑 AMOLED 模式](themes/harbor-glass/preview.png)

清冷的雾蓝色调，搭配低饱和度的橄榄绿与暖黄铜色点缀。三套独立模式、富有表现力的造型、柔和的圆角与克制的动效。这是原创生成的设计概念图，并非应用截图。

[主题源文件](themes/harbor-glass/theme.monettheme) · [作者与许可证](themes/harbor-glass/metadata.json)

## 主题只包含外观配置

| 可自定义的外观 | 不包含在主题中的内容 |
| --- | --- |
| 独立的浅色、深色和可选纯黑 AMOLED 变体 | VPN、路由、账号、订阅及服务提供商配置 |
| Material 色彩角色，以及设备动态配色或种子色基准 | 凭据、HWID、请求头和网络设置 |
| 受限的形状、间距、底部导航栏、连接主按钮、字体及动效偏好 | 脚本、插件、下载字体及外部图片地址 |
| 可选的静态 PNG 背景，具有大小限制和哈希校验 | EXIF 元数据、文件系统路径、跟踪链接、动画或可执行资源 |

主题是声明式数据，而不是可执行软件包。静态 [JSON 目录索引](catalog.json) 记录每个主题包及预览图的仓库相对路径、精确字节数和 SHA-256 摘要。哈希用于确认审核过的文件字节是否一致，不能证明作者身份、可信度或与应用的兼容性。

## 创建自己的主题

1. 阅读[预览格式说明](docs/FORMAT.zh-CN.md)，复制[示例主题](themes/harbor-glass/theme.monettheme)作为起点。
2. 选择唯一的主题标识符（slug）、原创名称和配色，并设置范围内的外观偏好。
3. 按照[贡献指南](docs/CONTRIBUTING.zh-CN.md)添加所需的三个文件。
4. 运行离线检查，然后提交审核。

```sh
python3 -B scripts/check_catalog.py --write
python3 -B scripts/check_catalog.py --check
python3 -B -m unittest discover -s tests -v
```

无需安装额外依赖、配置密钥或启动服务。CI 执行同样的只读检查；贡献者不需要运行主题内容。

- 可移植主题清单的 JSON Schema: [v1](schemas/monettheme-v1.schema.json) · [v2](schemas/monettheme-v2.schema.json) · [v3](schemas/monettheme-v3.schema.json)
- [作者署名的 JSON Schema](schemas/metadata-v1.schema.json)
- 目录索引的 JSON Schema: [v1](schemas/catalog-v1.schema.json) · [v2](schemas/catalog-v2.schema.json) · [v3](schemas/catalog-v3.schema.json)

## MonetBox 项目

| 项目 | 内容 |
| --- | --- |
| [MonetBox](https://github.com/quiitar/MonetBox) | Android 客户端与稳定版 APK。 |
| [Community Payloads](https://github.com/quiitar/community-payloads) | 订阅请求适配器与已发布的目录。 |
| **Community Themes** | 外观配置画廊与便携主题格式预览。 |

## 许可证

[AGPL-3.0-only](LICENSE) · [作者署名与归属](docs/ATTRIBUTION.zh-CN.md)

只提交原创材料，或你已获准按本仓库许可证分发的材料。社区审核不构成安全保证。未来的应用必须在本地验证和预览主题，并在应用主题前取得用户明确同意。
