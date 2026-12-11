# Рекомендации по моделям

На 2026-12-12 для `spec-reviewer` в Codex пробуем `gpt-6.3-astra` с усилием `high`. Только эта роль использует уровень `frontier`. Если ячейка пуста, `render.py` берёт модель `strong` того же хоста. Для новой установки действуют рекомендации из таблицы. Чтобы заменить уже установленную модель, укажи `--model spec-reviewer=gpt-6.3-astra` при генерации профилей Codex.

| Хост | strong | cheap | frontier |
| --- | --- | --- | --- |
| codex | `gpt-6.2-sol` | `gpt-6-luna` | `gpt-6.3-astra` |
| claude | `sonnet` | `haiku` | |
| qoder | `performance` | `efficient` | |
| antigravity | `pro` | `flash` | |
| cursor | `inherit` | `composer-2.5-fast` | |
| devin | `inherit` | `inherit` | |
| opencode | `inherit` | `inherit` | |
| vibe | `inherit` | `inherit` | |
| zcode | `inherit` | `inherit` | |

Claude Code использует алиасы семейств, Qoder и Antigravity используют алиасы хоста. Cursor принимает `inherit` или конкретный model ID (опции в скобках, например `composer-2.5[fast=true]`). `inherit` оставляет выбор хосту. Для OpenCode и Vibe конкретный ID или алиас зависит от настроенного провайдера.

Обновляя таблицу, проверь ID и доступность на целевом хосте. Reasoning effort берётся из метаданных роли для Codex, Claude Code и ZCode. В ZCode это поле действует при закреплённой модели. Vibe использует настройки `thinking` выбранного алиаса из конфигурации моделей.
