# fix-review-pr1 — ответ на ревью PR #1

## Why

Ревью PR #1 (`add-availability-flags`) нашло два правила, которые код закрепил без решения владельца:

1. Принимающий окна отменял запись после отметки «не пришёл» — отменённая запись выпадала из счётчика
   неявок (§5.3), то есть ассистент фактически исправлял отметку, что по §5.2 может только преподаватель.
2. Тест согласованности закрепил запись преподавателем на уже начавшийся слот (`201`) — открытый вопрос
   PRD №4.

Владелец решил: D-20 и D-21 (`docs/product/owner-decisions.md`).

## What Changes

- Запись с отмеченной явкой (`attended` или `no_show`) не отменяет никто: `409 ATTENDANCE_ALREADY_SET`
  (§5.2, D-20); `cancellable = false` с этой причиной.
- На начавшийся слот (`startsAt ≤ serverNow`) не записывает никто, в том числе преподаватель:
  `409 TOO_LATE` (D-21). Порог 2 часа (§3.4) по-прежнему только для самостоятельной записи.
- Новый код `ErrorCode` не добавляется: `ATTENDANCE_ALREADY_SET` уже есть (для `setAttendance`),
  ему добавляется основание D-20 и место в `cancelBooking`.

## Impact

- `api/openapi.yaml`: описания `createBooking`, `cancelBooking`, `Slot.blockReason`, `Booking.cancelBlockReason`.
- `backend/app/rules.py`: `booking_block`, `cancel_block`; `backend/app/service.py`.
- `frontend/src/view.ts`, `design/state-map.md`: текст отказа отмены с отметкой явки.
