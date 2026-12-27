# Theme Studio interoperability fixture

`harbor-glass-studio-v2.monettheme` is the exact local MonetBox app test fixture
from commit `5622ea390d9ecbc6c00d6bc65fb10a3338d1bc1a` (SHA-256
`abbc9202745a3b44e13c1a7bbaa0ef37bb4b4f96b262c50fb73e462fe61db5bd`). It extends
Harbor Glass, by MonetBox community contributors (originally MIT; see
[retained MIT notice](../../LICENSES/MIT.txt)), with synthetic small PNGs and
v2 label/geometry/motion values. It is not a gallery entry or a released-client
compatibility claim. No network is used in the test. Current repository
distribution is [AGPL-3.0-only](../../LICENSE); previously granted MIT
permissions and notices are retained.

Русский: это точная локальная тестовая фикстура v2 приложения MonetBox из
указанного коммита: расширение Harbor Glass (MIT) с синтетическими PNG,
подписями, геометрией и движением. Не входит в галерею и не подтверждает
совместимость выпущенного клиента. Тест полностью автономный. Текущая
дистрибуция — AGPL-3.0-only; первоначальные разрешения и уведомление MIT
сохранены.

简体中文：这是上述 MonetBox 提交中的精确本地 v2 测试夹具，以 MIT 许可的
Harbor Glass 为基础，添加合成 PNG 及标签、几何和动效设置。它不是画廊条目，
不代表已发布客户端的兼容性声明。测试完全离线。当前仓库按 AGPL-3.0-only 分发，并保留原有 MIT 授权与声明。

## V3 feedback interoperability fixture

The file **harbor-glass-studio-v3.monettheme** was produced by the actual local
app PortableThemeCodec at commit 0af2d70d807036390915601fcda86149a639ab5e,
using model a9be95a5ff106dc88ffcb0f989709bb3deeb9c5d and WAV codec fc566f016.
Exact SHA-256: bbf0265b7c632f81d384f6f873e94a75183e98e8a3c2aa84e57d02b47dcd623e
(79,502 bytes). It extends the existing v2 fixture with all 94 registered actions,
all 7 groups and one generated silent, 480-sample PCM clip (original synthetic
PCM, no third-party audio; original MIT terms retained). This is test-only
data, not a gallery or released-client support claim.
The [Dart fixture generator](generate-v3-app-fixture.dart) documents the exact
reproduction with the app's local package config and no network:

```sh
# From the app checkout at the pinned commit, inside app/
dart --packages=.dart_tool/package_config.json /path/to/community-themes/tests/fixtures/generate-v3-app-fixture.dart generate /path/to/output.monettheme
```

Русский: тестовая фикстура v3 создана точным локальным кодеком MonetBox из
указанного коммита, включает 94 действия, 7 групп и синтетический беззвучный
PCM из 480 отсчётов (оригинальный синтетический PCM без сторонних записей;
исходные условия MIT сохранены). Это только автономный тест, не запись галереи
и не подтверждение совместимости выпущенного клиента.
Приведённая команда воспроизводит фикстуру локально из точного коммита
приложения с его конфигурацией пакетов.

简体中文：v3 测试夹具由上述确切本地 MonetBox 编解码器生成，涵盖 94 个操作、
7 个组及一个 480 采样的合成静音 PCM 片段（原创合成 PCM，无第三方音频；保留原有 MIT 条款）。仅用于离线
测试，不是画廊条目，也不意味着已发布客户端具备兼容性。上方命令使用指定应用提交
及本地包配置重现夹具。
