# Переносимая тема MonetBox · эталонный предварительный формат отклика v3

[English](FORMAT-v3.md) · **Русский** · [简体中文](FORMAT-v3.zh-CN.md)

[Галерея](../README.ru.md) · [Базовый v1](FORMAT.ru.md) · [Персонализация v2](FORMAT-v2.ru.md) · [Как добавить тему](CONTRIBUTING.ru.md)

**Автономный эталон для локальной проверки совместимости.** Публичная галерея остаётся v1. V2 и v3 — локальные форматы, проверенные по фикстурам кодека клиента; это не заявление о поддержке установки в стабильном APK или воспроизведения на устройстве. Не добавляйте тему v3 в галерею и не публикуйте индекс v3 до проверки клиентского импорта, воспроизведения, согласия пользователя, применения, сохранения и совместимости с платформой.

## 1. Формат и ограничения

V3 сохраняет все поля v2, идентификаторы персонализации, правила контраста, AMOLED, PNG и Unicode. Единственное новое обязательное поле — `feedback`; `schemaVersion` должно быть целым числом `3`. V1 и v2 отклоняют `feedback`; v3 требует `personalization` и `feedback` даже после сброса. Незаметное понижение версии недопустимо; при экспорте в старый формат отдельно подтвердите потерю персонализации, а также отклика и медиа.

| Ограничение | V1 и v2 | V3 |
| --- | ---: | ---: |
| Точный размер UTF-8, байт | 1 600 000 | 4 МиБ (4 194 304) |
| Ключей в одном объекте | 64 | 128 |
| Значений полей (без ключей и корня) | 512 | 4096 |
| Глубина объектов (корень = 1) | 8 | 8 |

Строгий JSON с объектами и скалярами: уникальные декодированные ключи, без массивов/BOM, NaN, дробных и экспоненциальных чисел, битого UTF-8, одиночных суррогатов и неизвестных значений. Размер определяется разобранным целочисленным номером версии, а не именем файла, текстовым поиском или метаданными каталога. Все прежние лимиты изображений сохраняются; у звука v3 — отдельный ограниченный бюджет.

Пример (без встроенного аудиофайла):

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

## 2. Уровни отклика и независимые параметры

`feedback` содержит ровно четыре обязательных объекта: `defaults`, `groups`, `actions`, `clips`. Они могут быть пустыми. Каждая отдельная группа или действие должны задавать хотя бы одно из полей `sound` и `haptic`. Пропущенный параметр наследуется (штатный отклик → общие настройки → группа → действие); `null` недопустим, `off` явно отключает параметр. Сброс удаляет поле или запись. Звук и вибрацию можно независимо задать, унаследовать или отключить.

| Режим звука `mode` | Точные дополнительные поля |
| --- | --- |
| `off` или `system` | Нет (штатный системный эффект взаимодействия) |
| `builtIn` | `earcon`: `tick`, `pop`, `confirm`, `soft`; `volumePermille`: целое 0–1000 |
| `clip` | `sha256`: существующий хеш клипа, ровно 64 строчных шестнадцатеричных символа; `volumePermille`: целое 0–1000 |

| Режим вибрации `mode` | Точные дополнительные поля |
| --- | --- |
| `off` или `system` | Нет |
| `preset` | `preset`: `selection`, `lightImpact`, `mediumImpact`, `heavyImpact` |
| `pattern` | `pulses`: последовательные ключи объекта `p1`, необязательные `p2`, `p3`; не массив |

Каждый импульс содержит ровно целочисленные `durationMs` 1–180, `gapAfterMs` 0–180 и `amplitudePermille` 1–1000. Пауза между импульсами не меньше 1 мс, после последнего — ноль. Суммарная длительность импульсов и пауз ≤180 мс. Запрещены циклы, задержки вне шаблона, произвольные инструкции вибрации и переопределение настроек устройства.

## 3. Точный реестр групп и действий

94 идентификатора ниже образуют типизированный список разрешённых полей. Произвольные строки, псевдонимы, другой регистр и динамические имена обработчиков запрещены. Это покрытие формата, а не подтверждение подключения всех элементов в выпущенном клиенте. Общий ID группы служит запасным вариантом для принятого пользовательского действия без отдельного ID. Не запускайте отклик при отрисовке, одновременно на нажатие и отпускание, на отключённых кнопках или пассивных обновлениях модели. `home.connected` и `home.disconnected` означают реальное завершение действия пользователя, а не нажатие, фоновое переподключение или имитацию успеха. Ошибки безопасности, согласие и явное прослушивание обрабатывает приложение; тема не может их переопределять.


| ID группы | ID действий |
| --- | --- |
| `navigation` | `nav.generic`, `nav.home`, `nav.servers`, `nav.settings` |
| `home` | `home.generic`, `home.connect`, `home.cancel`, `home.disconnect`, `home.stop`, `home.connected`, `home.disconnected`, `home.routePicker`, `home.selectRoute`, `home.pingTest`, `home.routingMode`, `home.trafficDetails`, `home.connectionTools` |
| `servers` | `servers.generic`, `servers.nodesTab`, `servers.sourcesTab`, `servers.search`, `servers.filter`, `source.add`, `source.importLink`, `source.importClipboard`, `source.importQr`, `source.refreshOne`, `source.refreshAll`, `source.toggle`, `source.detail`, `source.menu`, `source.edit`, `source.reorder`, `node.select`, `node.autoSelect`, `node.detail`, `node.ping`, `node.pingAll`, `node.menu` |
| `settings` | `settings.generic`, `settings.appearance`, `settings.studio`, `settings.device`, `settings.adapters`, `settings.connection`, `settings.routing`, `settings.advanced`, `settings.diagnostics`, `settings.appearanceMode`, `settings.accent`, `settings.dynamicColor`, `settings.updateChannel`, `device.copyHwid`, `device.importHwid`, `device.regenerateHwid`, `device.headersExpand`, `adapters.refresh`, `adapters.select`, `adapters.detail`, `changelog.version` |
| `studio` | `studio.generic`, `studio.create`, `studio.import`, `studio.export`, `studio.apply`, `studio.save`, `studio.reset`, `studio.undo`, `studio.redo`, `studio.preview`, `studio.compare`, `studio.selectTheme`, `studio.selectComponent`, `studio.editField`, `studio.browseCommunity` |
| `overlays` | `overlays.generic`, `overlays.sheetOpen`, `overlays.sheetDismiss`, `overlays.sheetTab`, `overlays.menuSelect`, `overlays.dialogCancel` |
| `common` | `common.generic`, `common.tap`, `common.longPress`, `common.switch`, `common.radio`, `common.checkbox`, `common.slider`, `common.expand`, `common.back`, `common.copy`, `common.picker`, `common.menu`, `common.submit` |

## 4. Канонические короткие аудиоклипы

`clips` связывает ключи SHA-256 с точными дескрипторами: только `mimeType` = `audio/wav`, целое `bytes`, `sha256` (совпадает с ключом и фактическим хешем), целое `sampleCount` и `data` (канонический стандартный base64 с дополнением). Знаковый 16-битный PCM little-endian, 24 000 Гц, моно. 480–12 000 отсчётов (20–500 мс); bytes = 44 + 2 × sampleCount (1004–24 044). Не более 24 клипов и ≤512 КиБ (524 288 байт) декодированного аудио суммарно. Проверяется каждый клип, даже без ссылки; отклик с клипом должен ссылаться на существующий ключ. Общая ссылка на один хеш не дублирует данные.

Только канонический RIFF/WAVE: размер `RIFF` = bytes − 8; `WAVE`; `fmt ` размер 16; формат PCM 1, 1 канал, 24 000 Гц, скорость 48 000 байт/с, выравнивание блока 2, разрядность 16; сразу `data` размером bytes − 44. Без дополнительных секций, имён файлов, метаданных, хвостовых данных, путей, URL, внешних загрузок и исполняемых ресурсов. Автономно проверяются base64 (длина и биты дополнения), точные байты, число отсчётов и SHA-256. Другие аудиоконтейнеры не являются ресурсами v3.

Публикуйте только оригинальные или лицензированные клипы, которые разрешено распространять на условиях AGPL-3.0-only галереи; проверяйте медиа перед экспортом. Не включайте личные записи, фрагменты защищённой музыки и чужие материалы без прав на распространение. Формат не разрешает воспроизведение или публикацию автоматически. Системные и пользовательские настройки звука/вибрации, беззвучный режим/«Не беспокоить», локальное согласие, громкость и возможности устройства имеют приоритет. Импорт, просмотр галереи, отмена и запуск приложения не должны воспроизводить звук. Прослушивание требует отдельного явного действия, а включение импортированного отклика — отдельного локального согласия для точной ревизии профиля; это согласие не хранится в переносимом файле. Тема не изменяет VPN, провайдеров, маршрутизацию и секреты.

## 5. Смешанный каталог и автономная проверка

Генератор выбирает максимальную подтверждённую версию пакета: каталог только v1 (или пустой) остаётся побайтно прежним v1; с v2, но без v3 — точный v2; корневой v3 появляется только при наличии хотя бы одной темы v3. Каждая запись v3 указывает целое `themeSchemaVersion` 1, 2 или 3 и точные исходные путь, размер и SHA-256. Лимит размера пакета зависит от версии; правила v1/v2, сортировка, размеры превью и лимиты записей неизменны. Читатель отклоняет неподдерживаемые версии индекса и расхождение индекса с пакетом, не угадывая совместимость.

[Схема файла v3](../schemas/monettheme-v3.schema.json) и [схема каталога v3](../schemas/catalog-v3.schema.json) автономны. JSON Schema сама не проверяет лексические бюджеты, сумму длительности импульсов, декодированные объёмы, канонические WAV/PNG, хеши, ссылки на реальные клипы, точные метаданные файлов, контраст и NFC. Используйте [эталонный автономный валидатор](../scripts/check_catalog.py) с Python 3.12 и Unicode 15.0.0:

```sh
python3 -B scripts/check_catalog.py --check
python3 -B -m unittest discover -s tests -v
```

Полная тестовая фикстура реестра в [tests/fixtures](../tests/fixtures/README.md) создана точным локальным кодеком приложения; PCM синтетический и беззвучный. Это не запись галереи и не подтверждение воспроизведения на устройстве. Доступность, возможности устройства, согласие, воспроизведение и совместимость релиза проверяются отдельно; валидатор не даёт разрешения публиковать.
