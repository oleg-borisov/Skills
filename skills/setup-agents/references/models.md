# Рекомендации по моделям

## Codex

Для экономии лимита подписки рекомендуем следующие настройки на 2026-12-12.

| Роль | Модель | Reasoning effort |
| --- | --- | --- |
| primary-controller | `gpt-6.3-astra` | `medium` |
| writer | `gpt-6.3-astra` | `medium` |
| spec-reviewer | `gpt-6.3-astra` | `medium` |
| standards-reviewer | `gpt-6-luna` | `medium` |
| verifier | `gpt-6-luna` | `medium` |
| scout | `gpt-6-luna` | `medium` |

Для primary-controller выбери модель и усилие в основной сессии Codex. `render.py` создаёт только профили субагентов. При переходе со старой установки проверь профиль `writer`, который заменяет `implementer` и `reviser`. После проверки удали устаревшие профили из каталога агентов.

## Умолчания для новых профилей

`writer` и `spec-reviewer` используют уровень `frontier`. Если ячейка пуста, `render.py` берёт модель `strong` того же хоста. Установленные модели имеют приоритет над таблицей. Для их замены в Codex передай `--model writer=gpt-6.3-astra --model spec-reviewer=gpt-6.3-astra`.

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

Обновляя таблицу, проверь ID и доступность на целевом хосте. Codex, Claude Code и ZCode берут `reasoning_effort` из метаданных роли. Для Codex поле `codex_reasoning_effort` имеет приоритет. В ZCode усилие действует при закреплённой модели. Vibe использует настройки `thinking` выбранного алиаса из конфигурации моделей.
