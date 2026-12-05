# Единая роль writer вместо implementer и reviser

Implementer и reviser объединены в одну роль writer: их контракты совпадали по шагам TDD/checks/commit дословно, tier одинаков, а входы конвергировали — implementer уже принимал optional finding_ids/gate_path. Различие сводилось к repair-специфичной дилидженсу reviser'а, которая в объединённом контракте стала условными шагами при наличии finding_ids/gate_path: чтение с locations, проверка `repaired.<file>` и смежных criteria, правило объёма targeted check при gate. Разделение не давало ни разницы в поведении, ни разницы в модели, но удваивало поверхность рассинхрона при каждой правке контрактов.

Эффект: пять обязательных ролей стали четырьмя, в CLI `--role writer|scout`, итерации repair считаются по `--ids` независимо от имени роли. Поведение запусков не меняется: implementation — writer без finding_ids, repair — writer с finding_ids, в graph режиме writer по-прежнему диспатчится per-task с `--task`.
