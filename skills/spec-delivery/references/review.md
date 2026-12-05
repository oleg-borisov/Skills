# Review → Triage → Revise

Часть [общего протокола](protocol.md); читай при входе в фазу.

## Merge-кандидат

До первого Review получи актуальный tip согласованной цели разрешённым способом. Дождись выхода writers и проверь чистоту checkout. Для graph BASE должен входить в историю цели; для single подтверждай по Git metadata, что в историю кандидата сверх цели входят только коммиты task-ветки этой задачи. Переписанная история ранее зафиксированной цели либо неизвестное происхождение коммитов → HUMAN_ATTENTION. Tip уже предок HEAD → используй HEAD. Иначе зафиксируй `candidate_intent` с исходным HEAD и точным SHA цели до операции:

- Обычный merge этого SHA в task-ветку (single) либо в integration с сохранением ticket ancestry (graph). Конфликт: для single → HUMAN_ATTENTION без автоматического retry; для graph → прерви свой merge и передай fresh writer единоличное владение integration cwd, pinned tip цели, всю spec и directive на conflict repair с formatter/targeted checks/commit. Две неудачные попытки или неразрешимый конфликт → HUMAN_ATTENTION.

Сохрани одним `ledger.py set head=<candidate> review_target=<tip> --delete candidate_intent`. `review_target` — предок кандидата. Смена tip сбрасывает coverage обеих осей, сохраняя OPEN findings. При сдвиге цели перед merge повтори подготовку, Review → Triage → Verify. Если цель уже содержит spec и свой diff пуст, сверяй состояние задачи с человеком.

## Review

При смене цели заново проверь весь собственный patch (для графа Spec снова `full-spec`) и запроси dispositions оставшихся OPEN IDs. Код из цели разрешено читать как контекст для оценки кандидата.

Один `ledger.py review --ledger <dir> --prepare` готовит обе оси. Для одной оси добавь `--axis spec|standards`. CLI один раз сверяет фактический HEAD, берёт base каждой оси из её последнего coverage или `review_target` и выгружает один diff на каждый уникальный диапазон. Для OPEN IDs формирует выборку своей оси. Ошибка подготовки → HUMAN_ATTENTION.

Передай каждой роли её `inputs.<ось>` из ответа. Spec также получает spec_refs/review_mode. Initial: criteria/общие контракты; delta: затронутые criteria/прямые зависимости; full-spec: вся spec, включая завершённые задачи. Две нужные оси запускай параллельно на одном HEAD.

Если требуется `--file` для передачи результата CLI, используй возвращённый `artifacts_dir`. После приёма результатов и выхода всех использующих эти файлы reviewers удали этот временный каталог. При прерывании он восстанавливается через `--prepare` после сверки живых исполнителей.

### Продолжение исполнителей

В повторных раундах Review → Triage → Revise продолжай последнюю сессию каждой роли (`spec-reviewer`, `standards-reviewer`, `writer`): механизмом хоста начни новый turn в той же сессии с сохранённой историей — собранный контекст spec/standards/codebase ускоряет delta review и repair. Прими предыдущий handoff и подтверди завершение turn перед продолжением. Перед новым turn writer дождись выхода его предыдущих subprocesses.

Продолжай в пределах того же запуска, роли и checkout. На новый turn передай актуальные входы роли: `{base_sha,head_sha}`, пути из текущего `review --prepare` для reviewer, текущие finding_ids для writer; входы и directives этого turn заменяют прежние. Прими handoff обычной командой CLI. Сессия недоступна, хост не поддерживает продолжение с нужной параллельностью, сменился checkout либо контракт роли → fresh исполнитель по протоколу: тёплый контекст теряется, корректность не страдает — FIXED-диспозиции reviewer обязан подтверждать по evidence в любом случае. При неизвестном исходе вызова или liveness сначала примени [Recovery](recovery.md).

### Приём результатов

JSON каждого reviewer — один `ledger.py review`; CLI требует explicit FIXED|OPEN ровно по OPEN IDs его оси. Отказ CLI (чужой HEAD, BLOCKED_CONTEXT, нет disposition OPEN ID либо disposition чужого ID) → HUMAN_ATTENTION без coverage. Severity назначает CLI: wrong → BLOCKER; missing/partial/hard → MAJOR; judgement и delta `scope: outside`, кроме wrong → MINOR. Дубль OPEN-записи той же оси закрывай `ledger.py finding close <ID> "дубль <ID>"`. После приёма всех ожидаемых результатов раунда и закрытия дублей, если остаются OPEN findings, получи лимиты через `ledger.py review --ledger <dir> --triage`. После repair Spec delta нужен всегда; Standards delta — только при OPEN IDs оси, иначе непокрытый диапазон Standards закрывает одно покрывающее Standards review финального HEAD перед Verify. Full-spec (`--full-spec`) фиксирует full_spec_reviewed_head; последующие delta оценивают влияние на всё покрытие, неясность → full-spec.

- Critical BLOCKER/MAJOR → writer по правилам продолжения выше.
- MINOR — FIX_NOW batch после закрытия critical: один writer, одно delta Review dispositions; повторяй, пока есть OPEN MINOR и CLI не вернул `minor_limit`. `minor_limit` либо MINOR >3 файлов/>100 LOC/меняющий test architecture → `ledger.py finding leave <IDs>`: оставленные замечания идут в итог запуска без остановки.
- Critical rejected worker'ом, конфликт spec/standards либо `stop` в ответе CLI (critical без прогресса, предел critical-итераций) → HUMAN_ATTENTION. Лимит critical findings не закрывает; отказ человека исправлять critical → STOPPED_BY_HUMAN.

Writer для findings всегда получает `ledger_cli`, `ledger_dir` и finding_ids; передай применимые refs/directives scope и gate_path. Его handoff — `ledger.py handoff --role writer --ids <IDs>`. Новый commit → delta Review → Triage; unchanged HEAD → решение человека без повторных checks/review. Targeted checks/быстрый ярус/formatter — worker до commit, FIXED — reviewer.
