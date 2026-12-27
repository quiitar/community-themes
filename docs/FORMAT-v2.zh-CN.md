# MonetBox 可移植主题 · 详细个性化预览格式 v2

[English](FORMAT-v2.md) · [Русский](FORMAT-v2.ru.md) · **简体中文**

[返回画廊](../README.zh-CN.md) · [基础格式 v1](FORMAT.zh-CN.md) · [贡献主题](CONTRIBUTING.zh-CN.md)

**状态：离线预览参考，不代表稳定版客户端兼容性。** 此扩展描述本地主题工作室模型及其离线校验边界。本地应用编解码器已与参考夹具交叉验证，但这并不证明已发布 APK 支持安装或渲染。公开画廊及其索引仍为 v1。v2 测试夹具不是画廊条目；公开发布画廊条目须单独审核客户端兼容性。

## 1. 文件结构与兼容性

V2 是 [v1](FORMAT.zh-CN.md) 的严格增量扩展。v1 中 UTF-8、字节大小、字段、外观、各模式变体、配对色彩对比度、AMOLED 限制、规范 PNG、完整性及文本检查等规则维持不变。仅有两处差异：`schemaVersion` 必须是整数 `2`，且新增一个必需的 `personalization` 对象。v1 不允许该对象。未知版本或键、解码后重复的键、`null`、错误类型、小数或指数形式的数字以及不支持的覆盖项均会被拒绝；不进行类型转换、自动裁剪数值或静默丢弃字段。

```json
{
  "format": "monetbox.theme",
  "schemaVersion": 2,
  "name": "我的主题",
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

`personalization` 必须恰好包含三个对象：`labels`、`components`、`motion`。三个对象本身均可为空，但单个覆盖项至少包含一个字段。省略字段表示继承基础外观。删除一项的最后一个字段时，应移除整项，而不能替换为 `null` 或 `{}`。缺少某一语言时使用应用的标准本地化文案。即使重置全部可选覆盖项，已经解析的 v2 仍保持 v2。显式导出旧格式时，必须在转换成 v1 前提醒用户会丢失 v2 个性化设置，不得静默降级。

## 2. 本地化标签

每个精确的标签 ID 对应 `en`、`ru`、`zh`（简体中文）中的一种或多种语言。不支持其他语言代码或键。值为空时无效；必须是首尾无空白且采用 NFC 规范化的纯文本，按 Unicode 标量值数量度量长度。适用 v1 名称相同的 Unicode 类别及链接、路径、标记限制。标签不是表达式、模板、命令或标记语言。

| 允许的 ID | 最大标量值数量 | 用途 |
| --- | ---: | --- |
| `nav.home`、`nav.servers`、`nav.settings` | 20 | 装饰性导航标签 |
| `servers.tabNodes`、`servers.tabSources` | 32 | 装饰性选项卡标签 |
| `settings.appearance`、`settings.studio` | 32 | 装饰性设置标签 |
| `home.connectAlias`、`home.disconnectAlias` | 32 | 在可见标准操作旁显示的额外别名 |
| `source.addAlias`、`source.refreshAlias` | 32 | 在可见标准操作旁显示的额外别名 |

标准图标、导航身份、屏幕阅读器语义、状态以及操作含义均不改变。缺少某一语言时不得借用其他语言的自定义标签。取消、停止、进度、错误、同意、安全控制、破坏性操作、真实线路或服务商名称、身份/HWID、费用和计数器不能改名。别名不能遮挡标准操作。自适应布局须保持无障碍功能及系统文字缩放。

## 3. 组件覆盖项

以下字段均为可选。即便某个值对其他组件有效，未知键也必须拒绝。除 `cookieLobes`（数量）及以千分率表示的幅度外，所有数值均为整数 dp。

| 组件 ID | 允许的字段及取值（含边界） |
| --- | --- |
| `card`、`routeCard`、`sourceCard`、`sheet`、`dockSurface`、`titlePill`、`snack` | `shapeFamily`：`rounded`、`soft`、`expressive`；`cornerRadiusDp`：16–32；`paddingDp`：8–24；`gapDp`：2–16 |
| `nodeRow` | 上述四个字段，加 `minRowHeightDp`：48–72 |
| `island` | 上述五个字段，加 `seamDp`：4–12 |
| `dockIndicator` | 仅 `cornerRadiusDp`：12–16（固定 32 dp 的标记） |
| `hero` | `idleShape`、`connectedShape`：`cookie`、`squircle`、`rounded`；`cookieLobes`：6–10；`cookieAmplitudePermille`：30–60；`gapDp`：2–16 |

单行 `titlePill` 始终保持胶囊形，自定义圆角只作用于多行样式。VPN 主按钮的真实请求阶段、取消、停止、原生状态及字母标志由应用自身控制。不允许自定义路径、着色器、脚本、字体或远程资源。小屏幕和大字号可约束请求的几何设置：保证内容及完整单词可阅读，保留系统字号缩放及至少 48 dp 的可点击区域。

## 4. 动效覆盖项

精确分组 ID：`press`、`nav`、`hero`、`sheets`、`expand`、`reorder`、`refresh`。每个非空的覆盖项可包含下列可选字段：

| 字段 | 类型及取值（含边界） |
| --- | --- |
| `enabled` | 仅 JSON 布尔值（`true`/`false`） |
| `durationPermille` | 整数 750–1250；现有时长令牌的倍数 |
| `intensityPermille` | 整数 0–1000；不得提高已批准的最大幅度 |
| `spatialStyle` | `spring` 或 `settle`；`refresh` 禁用此字段 |

时长倍数越小，动效越快。现有绝对时长和幅度限制、全局关闭/减弱动效设置及系统减少动效偏好优先；局部覆盖项不能强制启动动效或绕过限制。保留原生拖动、滚动和返回手势功能。等待阶段的装饰性动效必须跟随真实操作，在窗口不可见或应用进入后台时停止，静止时保持停驻（VPN 主按钮等待动效预算 ≤2.4 秒）；不得添加人为延迟、空闲时持续刷新帧、自定义代码或回调。过渡期间实际绘制的前景与背景配色必须始终保持对比度。静态验证器无法证明真实帧序列的表现。

## 5. 混合版本目录

只要所有主题包均为 v1（包括空目录），现有[生成的 v1 目录](../schemas/catalog-v1.schema.json)的字节保持完全不变。至少存在一个 v2 主题包且无 v3 主题包时（参见 [v3 参考格式](FORMAT-v3.zh-CN.md)），生成器才输出根级 `schemaVersion: 2`，并在每个条目中加入 `themeSchemaVersion`，为整数 `1` 或 `2`，与实际解析的主题清单版本一致。格式标识符和 `status: "preview"` 保持不变。v1 索引不含这一新增条目字段，只有 v1 条目的 v2 索引无效。所有标识符、排序规则、路径、精确字节数、SHA-256、预览图尺寸、条目及文件上限均保持不变。生成器始终依据已验证的文件生成元数据；导入时不得猜测或改写声明的主题包版本。旧版读取器必须拒绝不支持的索引版本，不得猜测读取方式。

请参阅自包含的 [v2 主题清单 JSON Schema](../schemas/monettheme-v2.schema.json) 和 [v2 目录 JSON Schema](../schemas/catalog-v2.schema.json)。不得通过网络获取 Schema 引用。JSON Schema 本身无法保证字节及词法检查、NFC、对比度、PNG 完整性、标识符排序及唯一性或摘要与文件的一致性；本仓库以[参考验证器](../scripts/check_catalog.py)为准。未来客户端还必须独立验证每个主题包、预览图及规范索引字节，在暂存前验证清单版本与索引描述符一致。哈希只能标识字节，不能证明作者身份或可信度。不得自动下载、应用、更新或发布，不得影响 VPN 或服务商设置。应用主题前必须展示预览并取得用户明确同意。

## 6. 离线检查与发布边界

使用 Python 3.12 及其 Unicode 15.0.0 数据库进行 v2 参考验证，与本地可移植编解码器保持一致。其他 Unicode 数据库版本会导致 v2 验证拒绝。无需外部 Python 软件包。

```sh
python3 -B scripts/check_catalog.py --check
python3 -B -m unittest discover -s tests -v
```

精确的 v2 测试夹具位于 `tests/fixtures` 而不是 `themes/`。测试验证与本地主题工作室模型相同的可移植字段，拒绝无效或未知值，并检查混合版本目录的生成，确保纯 v1 目录保留原始 v1 字节。实际应用中的导入、应用、持久化、预览及界面无障碍性、平台集成和发布版本支持均须另行验证。在完成审查前，公共画廊保持 v1；验证器通过或设计预览图并不授权发布主题或声称客户端兼容。
