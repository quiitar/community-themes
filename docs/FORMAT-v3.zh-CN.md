# MonetBox 可移植主题 · 交互反馈预览参考格式 v3

[English](FORMAT-v3.md) · [Русский](FORMAT-v3.ru.md) · **简体中文**

[画廊](../README.zh-CN.md) · [基础 v1](FORMAT.zh-CN.md) · [个性化 v2](FORMAT-v2.zh-CN.md) · [贡献主题](CONTRIBUTING.zh-CN.md)

**用于本地兼容性测试的离线参考。** 公开画廊仍为 v1。v2 和 v3 是通过应用编解码器测试夹具验证的本地互操作格式，并不代表稳定版 APK 安装或实际设备播放支持。须单独验证客户端导入、播放、用户同意、应用主题、持久化和平台兼容性后，才能将 v3 主题添加到画廊或公开 v3 目录索引。

## 1. 格式与限制

v3 保留 v2 的全部字段、个性化标识符、对比度、AMOLED、PNG 和 Unicode 规则。仅新增必填对象 `feedback`；`schemaVersion` 必须为整数 `3`。v1 和 v2 拒绝 `feedback`；v3 即使重置后也必须保留 `personalization` 和 `feedback`。不得静默降级；导出旧格式前须明确确认个性化数据的丢失，以及反馈和媒体数据的额外丢失。

| 限制 | v1 与 v2 | v3 |
| --- | ---: | ---: |
| UTF-8 文件实际字节数 | 1,600,000 | 4 MiB（4,194,304） |
| 每个对象的键数量 | 64 | 128 |
| 字段值总数（不含根对象和键） | 512 | 4096 |
| 对象嵌套深度（根 = 1） | 8 | 8 |

严格 JSON 仅允许对象和标量：解码后的键唯一；禁止数组、BOM、非有限值、小数和指数形式数字、损坏的 UTF-8、未配对代理字符及未知值。必须解析确切的整数版本后才能应用相应字节限制，不得根据文件名、文本片段或目录元数据推断版本。原有图片限制保持不变；v3 音频具有独立限额。

示例（不包含音频片段）：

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

## 2. 反馈层级与两个独立维度

`feedback` 恰好包含四个必填对象：`defaults`、`groups`、`actions`、`clips`，都可以为空。每个单独的组或操作覆盖项必须非空，只能包含 `sound` 和/或 `haptic`。省略某一维度表示继承（应用原始反馈 → 全局默认 → 组 → 操作）；不允许 `null`，`off` 明确关闭该维度。重置会移除对应字段或条目。声音与触觉可分别设置、继承或关闭。

| 声音 `mode` | 确切附加字段 |
| --- | --- |
| `off` 或 `system` | 无（系统标准交互效果） |
| `builtIn` | `earcon`：`tick`、`pop`、`confirm`、`soft`；`volumePermille`：整数 0–1000 |
| `clip` | `sha256`：现有片段的 64 位小写十六进制摘要；`volumePermille`：整数 0–1000 |

| 触觉 `mode` | 确切附加字段 |
| --- | --- |
| `off` 或 `system` | 无 |
| `preset` | `preset`：`selection`、`lightImpact`、`mediumImpact`、`heavyImpact` |
| `pattern` | `pulses`：连续对象键 `p1`，可选 `p2`、`p3`；不是数组 |

每个脉冲恰好包含整数 `durationMs` 1–180、`gapAfterMs` 0–180、`amplitudePermille` 1–1000。非末尾脉冲间隔至少 1 毫秒，末尾间隔必须为 0。所有脉冲与间隔总时长 ≤180 毫秒。禁止循环、模式之外的延迟、任意振动指令和设备设置覆盖。

## 3. 确切的操作与分组注册表

下列 94 个操作 ID 是类型化格式的允许列表；禁止任意字符串、别名、大小写变更及动态回调名称。这里描述格式覆盖范围，不表示已发布客户端的每个控件都已接入。各组的通用 ID 用作该组没有专用 ID 的已接受用户交互的回退项。渲染、同时针对按下和释放、禁用控件或被动模型更新不得触发反馈。`home.connected` 和 `home.disconnected` 代表由用户发起操作后的真实完成状态，不是点击、后台自动重连或虚假的成功提示。安全事件、同意提示和显式试听由应用独立处理，主题不可覆盖。


| 组 ID | 操作 ID |
| --- | --- |
| `navigation` | `nav.generic`, `nav.home`, `nav.servers`, `nav.settings` |
| `home` | `home.generic`, `home.connect`, `home.cancel`, `home.disconnect`, `home.stop`, `home.connected`, `home.disconnected`, `home.routePicker`, `home.selectRoute`, `home.pingTest`, `home.routingMode`, `home.trafficDetails`, `home.connectionTools` |
| `servers` | `servers.generic`, `servers.nodesTab`, `servers.sourcesTab`, `servers.search`, `servers.filter`, `source.add`, `source.importLink`, `source.importClipboard`, `source.importQr`, `source.refreshOne`, `source.refreshAll`, `source.toggle`, `source.detail`, `source.menu`, `source.edit`, `source.reorder`, `node.select`, `node.autoSelect`, `node.detail`, `node.ping`, `node.pingAll`, `node.menu` |
| `settings` | `settings.generic`, `settings.appearance`, `settings.studio`, `settings.device`, `settings.adapters`, `settings.connection`, `settings.routing`, `settings.advanced`, `settings.diagnostics`, `settings.appearanceMode`, `settings.accent`, `settings.dynamicColor`, `settings.updateChannel`, `device.copyHwid`, `device.importHwid`, `device.regenerateHwid`, `device.headersExpand`, `adapters.refresh`, `adapters.select`, `adapters.detail`, `changelog.version` |
| `studio` | `studio.generic`, `studio.create`, `studio.import`, `studio.export`, `studio.apply`, `studio.save`, `studio.reset`, `studio.undo`, `studio.redo`, `studio.preview`, `studio.compare`, `studio.selectTheme`, `studio.selectComponent`, `studio.editField`, `studio.browseCommunity` |
| `overlays` | `overlays.generic`, `overlays.sheetOpen`, `overlays.sheetDismiss`, `overlays.sheetTab`, `overlays.menuSelect`, `overlays.dialogCancel` |
| `common` | `common.generic`, `common.tap`, `common.longPress`, `common.switch`, `common.radio`, `common.checkbox`, `common.slider`, `common.expand`, `common.back`, `common.copy`, `common.picker`, `common.menu`, `common.submit` |

## 4. 规范短音频片段

`clips` 通过内容 SHA-256 作为对象键映射到精确描述符，仅允许 `mimeType` = `audio/wav`、整数 `bytes`、`sha256`（等于对象键及真实摘要）、整数 `sampleCount` 和 `data`（带规范填充的标准 base64）。有符号 16 位小端 PCM；24,000 Hz，单声道。采样数 480–12,000（20–500 毫秒）；bytes = 44 + 2 × sampleCount（1004–24,044）。最多 24 个片段，解码音频总量 ≤512 KiB（524,288 字节）。每个片段都必须验证，即使未被引用；片段反馈必须引用现有摘要键。多个反馈共享同一摘要不重复存储数据。

仅允许规范 RIFF/WAVE：`RIFF` 大小 = bytes − 8；`WAVE`；`fmt ` 大小 16；PCM 格式 1、1 声道、24,000 Hz、字节率 48,000、块对齐 2、位宽 16；紧随其后的 `data` 大小 = bytes − 44。禁止额外区块、文件名、元数据、尾部数据、路径、URL、外部下载和可执行媒体。离线独立验证 base64 长度及填充位、实际字节数、采样数及 SHA-256。其他音频容器不是 v3 可移植资源。

仅分享原创或获得适当许可且有权按画廊 AGPL-3.0-only 条款再分发的片段，导出前须审查媒体。不要包含私密录音、受保护音乐片段或未获再分发许可的第三方素材。格式本身不授权播放或发布。系统和用户的声音/振动设置、静音/勿扰、本机启用同意、音量和硬件能力始终优先。导入、浏览、取消和启动应用均不得播放片段。试听必须是单独的显式操作；启用导入的反馈需要针对准确主题版本单独在本机授权，绝不随主题文件保存同意。主题不得改动 VPN、服务提供商、路由或秘密数据。

## 5. 混合版本目录与离线验证

生成器采用已验证主题的最高版本：全 v1 或空目录保持原有 v1 字节不变；有 v2 而无 v3 时保持准确的 v2；仅当至少存在一个 v3 主题时才生成根 v3。v3 目录中每项的 `themeSchemaVersion` 必须是准确的整数 1、2 或 3，并记录原始路径、字节数与 SHA-256。各主题适用自身版本的文件大小上限；v1/v2 目录规则、顺序、预览限制和条目数量上限保持不变。读取器必须拒绝不支持的目录版本或目录与主题不一致的情况，不得猜测兼容性。

[v3 主题 Schema](../schemas/monettheme-v3.schema.json) 与 [v3 目录 Schema](../schemas/catalog-v3.schema.json) 均可独立离线使用。JSON Schema 无法单独检查词法与值数量预算、振动时长总和、解码后字节总数、规范 WAV/PNG、摘要、真实片段引用、文件元数据、对比度和 NFC。请使用 Python 3.12 / Unicode 15.0.0 的[权威离线校验器](../scripts/check_catalog.py)：

```sh
python3 -B scripts/check_catalog.py --check
python3 -B -m unittest discover -s tests -v
```

[tests/fixtures](../tests/fixtures/README.md) 中的完整注册表测试夹具由确切的本地应用编解码器生成，只包含合成静音 PCM。这不是画廊条目，也不证明在真实设备上的播放能力。无障碍、设备能力、播放、同意和发布兼容性需要独立验证；通过校验不意味着获准发布。
