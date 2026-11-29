## ADDED Requirements

### Requirement: Доступность слота для записи
Система SHALL в каждом слоте ответа `listWindows` сообщать, может ли текущий пользователь прямо сейчас записаться на этот слот: `bookable` и `blockReason` — код, которым ответил бы `createBooking`. Флаги вычисляются на момент серверного времени, указанный в заголовке `X-Server-Time`, по тем же правилам, что и запись (REG-QUEUE-2 §1.2, §2.5, §3.3–3.5). Время клиента не используется.

#### Scenario: Свободный слот ровно на границе
- **GIVEN** серверное время 12:00:00Z, свободный слот на 14:00:00Z, у студента нет неявок
- **WHEN** студент запрашивает `listWindows`
- **THEN** у слота `bookable = true`, `blockReason = null`, заголовок `X-Server-Time: 2026-12-03T12:00:00Z`

#### Scenario: Свободный слот на секунду позже границы
- **GIVEN** серверное время 12:00:01Z, свободный слот на 14:00:00Z
- **WHEN** студент запрашивает `listWindows`
- **THEN** у слота `bookable = false`, `blockReason = TOO_LATE`

#### Scenario: Занятый слот
- **GIVEN** слот занят другим студентом
- **WHEN** студент запрашивает `listWindows`
- **THEN** у слота `bookable = false`, `blockReason = SLOT_TAKEN`

#### Scenario: Две неявки
- **GIVEN** у студента `noShowCount = 2`
- **WHEN** он запрашивает `listWindows`
- **THEN** у всех слотов `bookable = false`, `blockReason = NO_SHOW_LIMIT`: эту проверку `createBooking` делает первой

#### Scenario: Отменённое окно
- **GIVEN** окно отменено преподавателем
- **WHEN** студент запрашивает `listWindows`
- **THEN** у слотов окна `bookable = false`, `blockReason = WINDOW_CANCELLED`

#### Scenario: Преподаватель после порога
- **GIVEN** серверное время 12:00:01Z, свободный слот на 14:00:00Z
- **WHEN** преподаватель запрашивает `listWindows`
- **THEN** у слота `bookable = true`: порог §3.4 относится только к самостоятельной записи

#### Scenario: Флаг совпадает с исходом записи
- **GIVEN** любой слот и момент серверного времени
- **WHEN** пользователь запрашивает `listWindows`, а затем в тот же момент — `createBooking` на этот слот с заданием без активной записи
- **THEN** `bookable = true` тогда и только тогда, когда ответ `201`; иначе `code` ошибки равен `blockReason`
