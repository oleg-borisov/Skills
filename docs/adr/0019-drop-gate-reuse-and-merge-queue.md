# Удаление controller-level gate reuse и поддержки merge queue

Controller-level `ledger.py gate --reuse` удалён вместе с green-refs и tree-comparison — самой хитрой логикой cmd_gate. Его основной осмысленный сценарий — tree-identical кандидат merge queue — исчезает вместе с поддержкой merge queue, которой нет в репозиториях пользователя. Основная экономия проверок сохраняется: verifier сам переносит успешные проверки с неизменными inputs (`reuse_of` в checks), это механика другого уровня и она не затронута.

Цена: при сдвиге цели после GREEN выполняется полный verifier gate вместо принятия прошлого GREEN по proof. Это корректное поведение по умолчанию — полный gate никогда не бывает хуже для качества. Секция merge queue в completion.md, состояние `queue.*`/`candidate_cwd` и связанные recovery-правила удалены; репозитории с GitHub merge queue теперь требуют восстановления этой логики из истории либо ручного merge.
