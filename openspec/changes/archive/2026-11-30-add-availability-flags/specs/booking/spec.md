## ADDED Requirements

### Requirement: Признак возможности отмены
Система SHALL в каждой записи ответа сообщать, может ли текущий пользователь отменить её прямо сейчас: `cancellable` и `cancelBlockReason` — код, которым ответил бы `cancelBooking`. Для студента действует порог самостоятельной отмены, для принимающего окна и преподавателя — нет (REG-QUEUE-2 §4.1–4.3, §1.2).

#### Scenario: Ровно за 2 часа
- **GIVEN** серверное время 12:00:00Z, активная запись студента на 14:00:00Z
- **WHEN** студент запрашивает `listMyBookings`
- **THEN** у записи `cancellable = true`, `cancelBlockReason = null`

#### Scenario: За 1:59:59
- **GIVEN** серверное время 12:00:01Z, активная запись студента на 14:00:00Z
- **WHEN** студент запрашивает `listMyBookings`
- **THEN** у записи `cancellable = false`, `cancelBlockReason = TOO_LATE`

#### Scenario: Принимающий после порога
- **GIVEN** серверное время 13:30:00Z, активная запись на 14:00:00Z в окне ассистента
- **WHEN** ассистент запрашивает `getDaySchedule`
- **THEN** у записи `cancellable = true`

#### Scenario: Отменённая запись
- **GIVEN** запись отменена
- **WHEN** студент запрашивает `listMyBookings`
- **THEN** у записи `cancellable = false`, `cancelBlockReason = BOOKING_NOT_ACTIVE`

#### Scenario: Флаг совпадает с исходом отмены
- **GIVEN** любая запись и момент серверного времени
- **WHEN** владелец запрашивает `listMyBookings`, а затем в тот же момент — `cancelBooking`
- **THEN** `cancellable = true` тогда и только тогда, когда ответ `200`; иначе `code` ошибки равен `cancelBlockReason`
