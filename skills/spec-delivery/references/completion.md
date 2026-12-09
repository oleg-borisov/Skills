# Merge и завершение

Вход для single и graph: quality GREEN, writers нет. Цель — `merge_target`, источник — task-ветка либо integration. Зафиксируй проверенный SHA кандидата. При отказе от согласованного по умолчанию merge, tracker completion или удаления созданных worktrees — вопрос и WAITING_FOR_HUMAN/pending_action для соответствующего действия.

Сверяй актуальный tip цели с `review_target` и HEAD источника с проверенным SHA. Сдвиг tip цели типичен при параллельных запусках, мержащих в ту же цель: подожди 5 минут, затем повтори подготовку кандидата по [Review](review.md) и Review → Verify. Третий сдвиг цели во время completion → HUMAN_ATTENTION. Необъяснимый сдвиг источника → HUMAN_ATTENTION. Цель уже содержит spec/изменился graph → решение человека.

## PR / direct merge

- PR (по запросу или когда его требует repo/tracker workflow): найди существующий PR по head/base и сверь сохранённый intent/result. Push проверенного SHA в head-ветку без force; non-fast-forward → HUMAN_ATTENTION. Если PR ещё нет, создай один draft с проверенными head/base и closing refs по tracker. До ready зафиксируй expected head/base SHA и механизм запрета merge при смене любого ref: атомарная проверка обоих. Одного чтения refs/проверки head недостаточно; нет механизма → draft/HUMAN_ATTENTION. После GREEN источника — ready при наличии этого механизма. Merge человеком/CI → WAITING_FOR_HUMAN с URL/refs до подтверждения. Squash/rebase допустим только по repo workflow с evidence проверенных refs и merged result SHA. Другие фактические refs → HUMAN_ATTENTION без GREEN/COMPLETED.
- Direct (если PR не нужен): fast-forward цели до проверенного SHA. Найди worktree с этой веткой через `git worktree list --porcelain`. Ветка checked out → в этом worktree при чистом дереве и tip = `review_target` выполни `git merge --ff-only <SHA>`. Не checked out → `git update-ref refs/heads/<цель> <SHA> <review_target>`: CLI атомарно сравнит ожидаемый tip. `update-ref` для checked-out ветки запрещён: рабочее дерево отстанет от ref. Drift ожидаемого tip при записи — сдвиг цели по правилу выше, не ошибка. Иная ошибка/необъяснимый target → HUMAN_ATTENTION.

## Завершение

После подтверждённого merge выполни ещё не выполненные согласованные tracker transitions/publication: проверь автоматическое закрытие tickets. Внешние действия имеют текущие intent/result; успешные после recovery не повторяй. Ошибка → HUMAN_ATTENTION/checkpoint.

Удаляй только созданные этим запуском зарегистрированные worktrees по согласию, без writers/dirty, с доказанной сохранностью commits. Для squash/rebase ancestry заменяет merged PR evidence. Исходный worktree, worktree цели merge и shared worktree сохраняй; ветки — только по отдельному разрешению.

COMPLETED только после успешного подтверждённого merge и всех согласованных completion actions. Сначала итог в диалог/разрешённый tracker: результат, short SHA/PR, verdict и число проверок с их ограничениями, оставленные замечания (`left`), human dispositions/linked tasks и ограничения запуска; exact commands — только failing/RED/BLOCKED либо по запросу; для graph — перечень tasks. Не ссылайся на удаляемые логи как доступный архив.

Затем `ledger.py set status=COMPLETED` и `ledger.py cleanup` без нового вопроса, чтения содержимого и архивации; writers нет. Ошибка cleanup → сохрани состояние/путь, сообщи. Незавершённый/HUMAN_ATTENTION/STOP запуск не удаляй. При отказе от merge работа остаётся незавершённой; явное прекращение → STOPPED_BY_HUMAN, данные сохраняются.
