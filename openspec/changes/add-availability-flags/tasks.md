# Задачи

## 1. Спецификация и контракт
- [ ] 1.1 Дельта спек `windows` и `booking` со сценариями и ссылками на §
- [ ] 1.2 `api/openapi.yaml`: `Slot.bookable`, `Slot.blockReason`, `Booking.cancellable`, `Booking.cancelBlockReason`, заголовок `X-Server-Time`, примеры, версия 0.2.0
- [ ] 1.3 `redocly lint`, `tools/check_refs.py`, `openspec validate --strict`

## 2. Backend
- [ ] 2.1 Перегенерировать модели (`backend/scripts/gen.sh`)
- [ ] 2.2 Тесты сценариев и границ флагов — сначала красные
- [ ] 2.3 Флаги и решения POST — одна функция правил в `app/rules.py`
- [ ] 2.4 Тест согласованности: флаг `GET` = исход `POST` в тот же момент
- [ ] 2.5 Мутация `>=` → `>` краснит и флаг, и `POST`

## 3. Процесс
- [ ] 3.1 PR по шаблону, зелёный CI, squash-merge
- [ ] 3.2 `openspec archive add-availability-flags`
- [ ] 3.3 Frontend: перегенерировать клиент и показать `closed` / `active-late` из флагов — отдельная задача
