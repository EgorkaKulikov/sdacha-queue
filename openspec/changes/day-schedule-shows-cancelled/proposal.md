# day-schedule-shows-cancelled — список на день показывает отменённые записи

> Только предложение, без реализации. Найдено на шаге frontend (`case-log/06-frontend.md`, эпизод 5).

## Why

`design/state-map.md` §3 и прототип `design/screens/teacher-day.html` показывают в списке на день строку
отменённой записи: «Олег Зуев — Отменена · «Попросил перенести» · не неявка». Принимающему это нужно, чтобы
не ждать студента, который отменил запись, и видеть причину (REG-QUEUE-2 §4.3, §6.2–6.3).

Контракт этого не обещает и не запрещает: у `DayEntry.booking` тип `Booking | null`, а `Booking.status`
допускает `cancelled`. Backend отдаёт только активные записи (`service.day_schedule`: `b.status = 'active'`),
поэтому строка карты состояний «`booking.status = cancelled`» недостижима: после отмены слот выглядит
«Свободно». Проверено на живом backend: после `cancelBooking` для `w-1-1600` `getDaySchedule` отдаёт
`booking = null`.

## What Changes

- `getDaySchedule`: если в слоте нет активной записи, `DayEntry.booking` — последняя отменённая запись этого
  слота (с `cancelReason`), иначе `null`. Активная запись по-прежнему имеет приоритет.
- Явно описать это в контракте (описание `DayEntry.booking`) и сценарием в `windows`.

## Impact

- Спецификация `windows`, требование «Список на день».
- Контракт: только описание `DayEntry.booking`, форма не меняется.
- Backend: запрос в `service.day_schedule`; тест сценария.
- Frontend: изменений нет — вариант `AttendanceRow.cancelled` уже реализован (`src/view.ts`, тест
  «booking.status=cancelled → cancelled»).

## Открытый вопрос владельцу

Показывать ли отменённую запись, если на тот же слот потом записался другой студент (сейчас — нет, активная
важнее).
