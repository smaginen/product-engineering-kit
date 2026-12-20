Handoff · LIM-42 · 15.12.2026 · Вымышленный проект
Трейдер проверяет доступный лимит перед заключением новой сделки. Если сумма выше доступного остатка, сделку отправляют на согласование.
Trade Service хранит Trade. После подтверждения статус меняется с Pending на Booked. При отмене Booked переходит в Cancelled.
Trade Service публикует событие TradeStatusChanged с tradeId, status и version. Получение события само по себе не подтверждает пересчёт.
Limit Engine читает подтверждённые Trade и считает Limit Utilization. В этом примере Booked увеличивает использование лимита, Cancelled исключается из расчёта.
Available Limit равен установленному лимиту за вычетом Limit Utilization. Limit Engine сохраняет результат в Limit Store в таблице limit_balance.
Рабочее место трейдера запрашивает Available Limit через GET /limits. API читает последнее значение из Limit Store.
В архитектурном описании пересчёт Limit Engine запускает jobs/limits.py. Подписка на TradeStatusChanged для пересчёта пока только обсуждается.
