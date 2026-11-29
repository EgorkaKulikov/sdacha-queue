# Дизайн «Очереди на сдачу»

Дизайн-система и прототипы в формате пакета Open Design (`nexu-io/open-design`, `design-systems/_schema`).
Сделано агентом Veai по правилам Open Design `craft/state-coverage.md`, `craft/accessibility-baseline.md`,
`craft/anti-ai-slop.md`; вход — `docs/product/PRD.md` и `api/openapi.yaml`.

| Файл | Что это |
|---|---|
| `DESIGN.md` | дизайн-система: принципы, цвет, типографика, состояния |
| `tokens.css`, `tokens.json` | семантические токены (единственный источник цветов и отступов) |
| `components.css`, `kit.html` | кит компонентов: SlotChip, SlotGrid, BookingCard, WindowHeader, AttendanceRow, Banner |
| `screens/student.html`, `screens/teacher-day.html` | прототипы экранов студента и принимающего |
| `state-map.md` | мост к разработке: поля и ошибки API → вариант компонента → текст и действие |
| `manifest.json` | манифест пакета дизайн-системы Open Design |
| `png/` | скриншоты 1280 и 390 px, масштаб 1 |

## Проверки

```sh
cd design
python3 check_contrast.py                       # WCAG AA для всех пар токенов
npm install && npx playwright install chromium  # один раз
npm run shoot                                   # скриншоты в png/, переполнение, размер целей, фокус по Tab
```

`npm run shoot` завершается с кодом 1, если найдена проблема. `SCALE=2 npm run shoot` даёт retina-скриншоты
(в три раза тяжелее; в репозиторий не коммитим).
