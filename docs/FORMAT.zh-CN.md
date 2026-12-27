# MonetBox 可移植主题 · 预览格式 v1

[English](FORMAT.md) · [Русский](FORMAT.ru.md) · **简体中文**

[返回画廊](../README.zh-CN.md) · [贡献主题](CONTRIBUTING.zh-CN.md) · [许可证与署名](ATTRIBUTION.zh-CN.md)

**状态：** 格式草案，而非稳定的应用 API。主题工作室正式发布前，格式仍可能变更；目前不承诺已发布的应用版本能够读取此格式。[严格的参考验证器](../scripts/check_catalog.py) 是本预览目录的验收依据；[JSON Schema](../schemas/monettheme-v1.schema.json) 描述数据结构和基本限制。验证器不得通过 Schema URL 获取任何内容。应用端实现必须独立实施同等或更严格的限制，并验证所有元素合成后的实际主题效果。

[个性化 v2](FORMAT-v2.zh-CN.md)和[交互反馈 v3](FORMAT-v3.zh-CN.md)是独立的离线参考扩展；公开 v1 画廊保持不变。

## 1. 文件外层结构

`.monettheme` 文件仅包含一个 UTF-8 JSON 对象，不带 BOM，最大 **1,600,000 字节**。所有对象键区分大小写、必须唯一（包括转义后等价的键），且必须在允许列表中。拒绝未知或缺失字段、错误类型及不支持的版本；不进行类型强制转换，不接受小数、指数形式的数字、NaN 或 Infinity。整数必须是 JSON 整数标记，不能用布尔值代替。此处未记录的字段一律不接受。该格式不提供压缩包、脚本、URI、文件系统路径、凭据、插件、root 权限、VPN 或请求设置功能。

| 键 | 类型 | 含义 |
| --- | --- | --- |
| `format` | 必须为 `"monetbox.theme"` | 格式标识符 |
| `schemaVersion` | 必须为整数 `1` | 预览格式版本号 |
| `name` | 1–64 个 Unicode 码位 | 用户可见的名称，去除首尾空白并采用 NFC 规范化形式 |
| `appearance` | 对象 | 下文全部十一项设置 |
| `variants` | 对象 | 必须包含 `light` 和 `dark` 对象；`amoled` 可选 |

文本字段拒绝控制字符、代理码位、未分配码位、私用码位及不可见格式字符（Unicode C 类别），以及行/段落分隔符、链接、标记、正斜杠/反斜杠和电子邮件地址标记。名称为纯文本，不是 Markdown。主题包**不包含**与本地配置文件绑定的标识符、账号身份信息或公开作者信息；作者信息可单独存于目录元数据中。未来的导入器必须自行分配不可变的本地标识符，并处理名称冲突，不得静默覆盖。

## 2. 外观配置

所有字段均为必填项。任何设置都不得改变界面元素的语义或最小无障碍触控区域。

| 字段 | 允许值（含边界） |
| --- | --- |
| `shapeFamily` | `rounded`、`soft`、`expressive` |
| `cornerRadiusDp` | 整数 16–32 |
| `density` | `compact`、`comfortable`、`spacious` |
| `spacingDp` | 整数 8–24 |
| `dock` | `mattePill`、`compactIndicator` |
| `hero` | `cookie`、`squircle`、`rounded` |
| `font` | `system`、`onest`（仅限内置字体） |
| `emphasis` | `normal`、`strong` |
| `motion` | `normal`、`subtle`、`off` |
| `cardOpacityPermille` | 整数 900–1000（1000 表示完全不透明） |
| `backdropOpacityPermille` | 整数 0–180（0 表示隐藏背景） |

这些是受限的外观偏好，不代表可以缩小界面内容。文字缩放遵循系统设置，标签始终清晰可读，最小触控区域保持 48 dp。系统的减少动态效果设置优先于主题所请求的动效设置。不接受持续运行动画、任意字体、CSS、任意图标、自定义路径或着色器代码。

## 3. 独立配色变体

每个变体均须提供 `source` 和 `seed`。来源 `"seed"` 表示使用应用根据种子色生成的 ColorScheme。来源 `"device"` 表示在设备支持时使用系统动态配色，否则回退到种子色。种子色与所有显式指定的颜色均须为大写的六位不透明 sRGB 字符串：`#RRGGBB`。

可选的 `roles` 对象仅允许在 seed 来源中使用，以避免对不可预测的动态配色进行任意覆盖。该对象不能为空。以下每组颜色必须成对提供，或整组省略：

| 容器 | 对应前景色 |
| --- | --- |
| `primary` | `onPrimary` |
| `primaryContainer` | `onPrimaryContainer` |
| `secondary` | `onSecondary` |
| `secondaryContainer` | `onSecondaryContainer` |
| `tertiary` | `onTertiary` |
| `tertiaryContainer` | `onTertiaryContainer` |

以下六个界面表面色彩角色与全部三个前景角色共同构成一组可选但必须**完整**的配置：

- `surface`、`surfaceContainerLowest`、`surfaceContainerLow`、`surfaceContainer`、`surfaceContainerHigh`、`surfaceContainerHighest`
- `onSurface`、`onSurfaceVariant`、`outline`

验证器要求每一组指定颜色之间的 WCAG 相对亮度对比度 ≥4.5:1。若提供完整表面组，则每个指定前景角色（包括用作文字颜色的 primary、secondary 和 tertiary）与所有指定表面之间也须达到该对比度。用户不得覆盖危险、错误或状态色彩角色。省略的角色继承自应用的基准配色。应用必须验证**所有最终解析出的角色**，以及图像、遮罩、禁用/按下状态和动画过渡所形成的实际合成颜色；此离线验证器不复刻应用的配色生成器。部分配置的主题通过验证，并不意味着最终显示时的对比度一定合格。

对于 AMOLED，若覆盖 `surface` 和 `surfaceContainerLowest`，两者都必须为 `#000000`；若省略，未来的应用也必须确保纯黑。预览格式 v1 不接受 AMOLED 壁纸。若未提供 AMOLED 变体，须基于深色配色生成纯黑 AMOLED 方案，而不是显示灰色背景。

## 4. 可选静态背景

`light` 和 `dark` 各自可包含一个内联的 `background` 对象，其字段必须恰好如下：

| 字段 | 含义 |
| --- | --- |
| `mimeType` | 必须为 `"image/png"` |
| `bytes` | 解码后的准确字节数，1–524,288 |
| `sha256` | 解码后字节的 SHA-256 摘要，由 64 个小写十六进制字符组成 |
| `width`、`height` | 实际图片尺寸，整数 1–1600，总像素数不超过 1,500,000 |
| `data` | 规范的标准 base64（含填充字符），不得有空白字符或 data URI 前缀 |

所有背景解码后的数据总量不得超过 1 MiB，同时还须满足主题清单的字节数上限。**仅接受规范化静态 PNG**：有效文件签名，首个且唯一的 IHDR 数据块，RGB/RGBA 每通道 8 位，无隔行扫描，连续的 IDAT 数据块，以及末尾空的 IEND 数据块。每个 CRC、尺寸、解压后的精确扫描行字节数、行滤波类型（0–4）、deflate 流结尾以及解码数据的哈希都必须匹配。数据块总数最多 256 个。不接受辅助数据块、文本、ICC/EXIF 元数据、尾随字节、索引色调色板、APNG、SVG、GIF、JPEG/WebP 或内嵌的外部 URL。未来的主题工作室可以允许用户私下选择 JPEG/WebP 图片，但导出的背景必须转化为此可移植 PNG 子集；本目录有意不实现这些格式的解码器。不要信任图片文件名或声明的 MIME 类型。

预览背景属于装饰层；未来的应用必须在渲染时正确叠加遮罩、透明度与对比度，限制解码资源并在主线程之外处理，缓存缩略图，且在内存紧张时平稳回退。不得自动获取或导出用户另行选取的私人媒体文件。

## 5. 公共目录

目前目录还不是安装 API。每个已审核的主题目录必须恰好包含 `theme.monettheme`、`metadata.json`、`preview.png`。公开标识符为目录 slug（ASCII 小写字母和数字，使用单个连字符分隔，长度 1–64）。不同的本地配置或导入记录可以使用其他标识符。元数据只包含作者名（纯文本公开署名，1–80 个 Unicode 码位）和 AGPL-3.0-only 许可证；大小最多 4,096 字节。预览图为独立的规范化静态 PNG，最大 256 KiB，单边最长 960 像素，总像素数不超过 600,000。预览可以展示概念效果，但不得暗示已经过应用兼容性测试。

`catalog.json` 为规范的 UTF-8 JSON：对象键排序、两个空格缩进、Unicode 字符原样保留、文件末尾仅一个换行符，所有条目按标识符排序。当所有主题包均为 v1 时，包含 `format: "monetbox.theme-catalog"`、`schemaVersion: 1`、`status: "preview"` 和 `themes`。每个条目包括标识符、显示名称、作者、许可证，以及主题包和预览图的描述信息（仓库相对路径、准确字节数及 SHA-256；预览图另含宽高）。上限为 200 个条目、512 KiB 的目录索引。验证器逐字节比较生成结果，禁止符号链接，拒绝主题目录中的额外文件，并重新计算每个摘要；绝不会仅凭声明的哈希接受目录。

未来客户端必须使用经用户明确选定、已审核且锁定版本的来源；在暂存前验证准确的哈希和大小，拒绝路径穿越与重复标识符，限制下载字节数，进行独立验证，并在保存或应用主题前展示预览和征求同意。哈希不代表作者身份或可信度。目录绝不能导致 VPN/网络配置变化、自动替换配置文件或执行命令，也不得自动发布或更新主题。

## 6. 本地工具

```sh
# 仅使用 Python 标准库，无需联网
python3 -B scripts/check_catalog.py --write   # 在本地重新生成目录
python3 -B scripts/check_catalog.py --check   # 只读检查，CI 使用此命令
python3 -B -m unittest discover -s tests -v
# 仅在内置原创插图的配色发生变化时重新生成该插图
python3 -B scripts/render_demo.py --write
```

预览图的生成结果在给定渲染器及运行环境下是确定的；仓库中实际提交的图片和主题包的精确字节决定其目录哈希值。
