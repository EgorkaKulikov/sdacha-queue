# attendance Specification

## Purpose
Отметка явки и счётчик неявок. Норма — REG-QUEUE-2 §5 и §3.5. Контракт — `api/openapi.yaml`, операции `setAttendance`, `resetNoShows`, `getMe`.

## Requirements

### Requirement: Отметка после начала слота
Система SHALL позволять принимающему окна отметить явку `attended` или `no_show` только после начала слота (REG-QUEUE-2 §5.1).

#### Scenario: До начала слота
- **GIVEN** серверное время 13:59:59Z, слот в 14:00:00Z
- **WHEN** принимающий отмечает явку
- **THEN** ответ `409 SLOT_NOT_STARTED`

#### Scenario: Неявка
- **GIVEN** серверное время 14:05:00Z, активная запись на 14:00:00Z, `noShowCount = 1`
- **WHEN** принимающий отмечает `no_show`
- **THEN** ответ `200`, у студента `noShowCount = 2`, самостоятельная запись закрыта

### Requirement: Исправление отметки
Система SHALL позволять исправлять уже поставленную отметку только преподавателю; счётчик неявок MUST пересчитываться по итоговым отметкам (REG-QUEUE-2 §5.2–5.3).

#### Scenario: Ассистент исправляет отметку
- **GIVEN** у записи `attendance = no_show`
- **WHEN** принимающий-ассистент ставит `attended`
- **THEN** ответ `409 ATTENDANCE_ALREADY_SET`

#### Scenario: Преподаватель исправляет отметку
- **GIVEN** у записи `attendance = no_show`, `noShowCount = 2`
- **WHEN** преподаватель ставит `attended`
- **THEN** ответ `200`, `noShowCount = 1`

### Requirement: Отменённые записи не считаются
Система MUST NOT учитывать отменённые записи в счётчике неявок и MUST NOT позволять отмечать по ним явку (REG-QUEUE-2 §5.3).

#### Scenario: Явка по отменённой записи
- **GIVEN** запись отменена
- **WHEN** принимающий отмечает явку
- **THEN** ответ `409 BOOKING_NOT_ACTIVE`

### Requirement: Снятие ограничения
Система SHALL позволять преподавателю обнулить счётчик неявок студента (REG-QUEUE-2 §5.4).

#### Scenario: Сброс счётчика
- **GIVEN** у студента `noShowCount = 2`
- **WHEN** преподаватель вызывает `resetNoShows`
- **THEN** ответ `200`, `noShowCount = 0`, самостоятельная запись снова доступна
