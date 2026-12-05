# Удаление piggyback-правила и docs_only downgrade из triage

Triage упрощён удалением двух механизм, не влиявших на качество исполнения. Piggyback дешёвых MINOR (один файл, до 20 LOC, без API/schema/test-architecture) был cost-оптимизацией раундов: те же правки теперь выполняются в FIX_NOW batch одним раундом позже, а контроллер освобождён от оценки размера fix по evidence каждого finding. Все MINOR идут единым потоком после закрытия critical.

Downgrade docs_only удалён целиком: после введения smell-базлайна (ADR-0014) механизм почти не применялся — smell-находки всегда относятся к коду, hard-нарушения в prose-docs редки, а когда случаются, затрагивают agent instructions или executable examples, которые exception-лист и так исключал из понижения. Severity унифицирована: wrong → BLOCKER, missing/partial/hard → MAJOR независимо от типа файла, judgement и outside → MINOR. Вместе с downgrade удалены DOCS-detection в CLI и команда `finding severity` — severity назначается детерминистически при приёме и ручной коррекции не требует. Leave-пороги (>3 файлов/>100 LOC/test architecture) сохранены как guardrail против крупных переделок под видом MINOR-batch.

Цена: иногда лишний раунд при одновременных critical и MINOR; редкое реальное нарушение в docs становится critical и чинится гарантированно вместо best-effort — это осознанное усиление, а не потеря.
