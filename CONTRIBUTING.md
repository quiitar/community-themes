# Contributing / Как добавить тему

This repository accepts **declarative appearance data only**. Submissions are manually reviewed, not automatically installed or published to users. The project is at **preview-format** stage.

## File layout

Create one directory with a unique lowercase ASCII slug (1–64 characters, letters, digits and single separating hyphens):

```text
themes/<theme-id>/
  theme.monettheme
  metadata.json
  preview.png
```

- `theme.monettheme`: strict UTF-8 JSON per [Format v1](docs/FORMAT.md).
- `metadata.json`: exactly `{"author":"Your public name","license":"MIT"}`. Use a public pseudonym if preferred; no email address, link or personal path.
- `preview.png`: your own static, canonical RGB/RGBA8 PNG, maximum 256 KiB, 960 px per side and 600,000 pixels. Show the actual declared variants; label design illustrations, not real app screenshots. No private data, copied brand assets or metadata.

No directories, symlinks, executables, archives, remote asset addresses, build hooks or extra files inside a theme directory. Use a new ID for a distinct profile. Change an existing theme only with its author's approval; no duplicate or case-variant IDs. The portable theme itself does not carry a local profile ID.

## Checklist

- [ ] The submission is original or I have permission to license every part under MIT.
- [ ] Light and dark variants are intentionally designed; AMOLED, if provided, is black.
- [ ] Text and paired colors contrast by at least 4.5:1 on supplied surfaces.
- [ ] Settings preserve system text scaling, reduced motion and 48 dp targets in the future app.
- [ ] The preview is truthful, contains no personal information, is not animated, and is within the limits.
- [ ] Only my theme directory and regenerated `catalog.json` change.
- [ ] Local checks pass.

```sh
python3 -B scripts/check_catalog.py --write
python3 -B scripts/check_catalog.py --check
python3 -B -m unittest discover -s tests -v
git diff -- catalog.json
```

Open a pull request describing your palette and the intended modes. Maintainers review the source, preview, licensing, accessibility and exact generated index; passing CI is necessary, not sufficient. Format/validation changes require a separate reviewed PR. Never weaken a validator simply to admit a theme.

## По-русски

1. Создай папку `themes/<уникальный-id>/` с тремя указанными файлами.
2. Опиши только оформление. Используй собственные изображения и палитры, без паролей, ссылок, сетевых настроек и персональных данных.
3. Для светлой, тёмной и AMOLED-версии подбери читаемые цветовые пары. Не имитируй скриншоты ещё не реализованной функции.
4. Укажи публичное имя автора и лицензию MIT, прогони команды проверки.
5. Открой PR. Модератор проверит содержимое, авторство и соответствие формату.

Не добавляй скрипты, архивы, SVG, GIF, ссылки на внешние картинки и лишние файлы. Студия тем пока не выпущена; каталог не обещает установку или автоматическую доставку обновлений.

### Maintainer review boundary

A green pull-request check is a useful signal, not an authorization to merge or install a theme. Contributions that change the validator, schemas, tests, catalog-generation logic, workflow files or licensing must be separate from a theme submission and reviewed by the maintainer against the previously trusted revision. Theme authors should edit only their own new theme directory and the regenerated catalog. Never add write permissions, secrets, privileged workflow triggers or deployment from untrusted pull requests. The CODEOWNERS file requests maintainer review; mandatory review and status checks are repository settings, not enforced by this file alone.
