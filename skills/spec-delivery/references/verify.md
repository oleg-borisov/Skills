# Verify

Часть [общего протокола](protocol.md); читай перед Verify.

## Verify

Вход: актуальное обязательное coverage, нет OPEN findings, весь план завершён по SKILL.md. Один gate итога, не каждого commit. HEAD/inputs неподвижны; dirty inputs/недостоверное evidence → HUMAN_ATTENTION.

Gate NOT_APPLICABLE (`ledger.py gate --not-applicable <reason>`) лишь для всего непроверенного диапазона неисполняемого текста по worker evidence/repo config. Agent instructions, MDX, executable examples, configs/build inputs требуют gate; сомнение → verifier.

Иначе fresh verifier: `{base_sha: review_target, head_sha: HEAD, artifacts_dir: LEDGER_DIR, gate_path?, worker_evidence?}` и refs scope. gate_path — handoff последнего gate запуска; worker_evidence — handoff_path-файлы writer, чьи checks несут log_path на коммитах кандидата. Verifier переносит успешные проверки, inputs которых не менялись, и запускает остальные: полнота gate определяется составом обязательных проверок для HEAD, а не повторным запуском каждой. Если из уже известных repo instructions/configuration следует одна команда полного gate для этого scope, передай `gate_command: {cmd, source}` с указателем на правило. JSON verifier — `ledger.py gate`. RED → writer по правилам продолжения с `{base_sha: review_target, head_sha: HEAD, spec_refs, ledger_cli, ledger_dir, gate_path, finding_ids: []}`; targeted repair/commit → delta Review → Triage → новый gate с gate_path прежнего RED. Unchanged HEAD после repair, `stop` в ответе CLI либо BLOCKED без доказанно устранимой технической причины → HUMAN_ATTENTION.

GREEN → [завершение](completion.md).
