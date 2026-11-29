"""WCAG 2.x contrast check for design/tokens.css.

Usage: python3 design/check_contrast.py   (exit code 1 if any pair fails)

Pairs below are the combinations actually used in kit.html and screens/*.html.
Text pairs need 4.5:1 (normal text), non-text UI pairs (outlines, focus ring,
icons) need 3:1 (WCAG 1.4.3, 1.4.11, 2.4.13).
"""
import pathlib
import re
import sys

CSS = pathlib.Path(__file__).with_name("tokens.css").read_text(encoding="utf-8")
RAW = dict(re.findall(r"(--[a-z0-9-]+):\s*([^;]+);", CSS))


def resolve(name: str) -> str:
    value = RAW[name].strip()
    m = re.fullmatch(r"var\((--[a-z0-9-]+)\)", value)
    return resolve(m.group(1)) if m else value


def rgb(hex_: str):
    hex_ = hex_.lstrip("#")
    return [int(hex_[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def lum(hex_: str) -> float:
    def ch(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb(hex_))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a: str, b: str) -> float:
    la, lb = sorted((lum(resolve(a)), lum(resolve(b))), reverse=True)
    return (la + 0.05) / (lb + 0.05)


TEXT = 4.5
UI = 3.0
PAIRS = [
    # (foreground, background, minimum, where)
    ("--fg", "--bg", TEXT, "основной текст на фоне"),
    ("--muted", "--bg", TEXT, "вторичный текст на фоне"),
    ("--muted", "--surface", TEXT, "вторичный текст в карточке"),
    ("--muted", "--surface-warm", TEXT, "подпись «Занят» на слоте"),
    ("--accent", "--surface", TEXT, "ссылка / текст-акцент"),
    ("--accent-on", "--accent", TEXT, "текст основной кнопки"),
    ("--accent-on", "--accent-hover", TEXT, "кнопка при наведении"),
    ("--fg-2", "--accent-tint", TEXT, "текст слота «Ваша запись»"),
    ("--slot-closed-fg", "--slot-closed-bg", TEXT, "текст слота «Запись закрыта»"),
    ("--danger", "--danger-tint", TEXT, "текст баннера-ошибки"),
    ("--warn", "--warn-tint", TEXT, "текст баннера-предупреждения"),
    ("--success", "--success-tint", TEXT, "текст баннера-успеха"),
    ("--accent-hover", "--accent-tint", TEXT, "текст инфо-баннера"),
    ("--success", "--surface", TEXT, "метка «Пришёл»"),
    ("--danger", "--surface", TEXT, "метка «Не пришёл»"),
    ("--border", "--bg", UI, "контур свободного слота на фоне"),
    ("--border", "--surface", UI, "контур полей ввода в карточке"),
    ("--accent", "--accent-tint", UI, "контур слота «Ваша запись»"),
    ("--accent", "--surface", UI, "кольцо фокуса на карточке"),
    ("--accent", "--bg", UI, "кольцо фокуса на фоне"),
    ("--danger", "--surface", UI, "контур поля с ошибкой"),
]


def main() -> int:
    failed = 0
    for fg, bg, need, where in PAIRS:
        r = ratio(fg, bg)
        ok = r >= need
        failed += not ok
        print(f"{'OK  ' if ok else 'FAIL'} {r:5.2f}:1 (≥{need}) {fg} на {bg} — {where}")
    print(f"\n{len(PAIRS) - failed}/{len(PAIRS)} пар прошли")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
