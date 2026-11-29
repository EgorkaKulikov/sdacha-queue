"""Контрактные тесты: schemathesis генерирует запросы по api/openapi.yaml и проверяет,
что каждый ответ приложения соответствует контракту: схема тела, задокументированный статус,
нет 5xx, без X-User-Id — 401, а не данные.
"""

from __future__ import annotations

import zlib
from pathlib import Path

import pytest
import schemathesis
from conftest import T0
from hypothesis import HealthCheck, settings

from app.clock import FixedClock
from app.db import Store, seed_demo
from app.main import create_app

BACKEND = Path(__file__).resolve().parents[1]
CONTRACT = BACKEND.parent / "api" / "openapi.yaml"

# Запросы идут от разных ролей: преподаватель, ассистент, студент, студент с неявкой,
# неизвестный пользователь. Так задокументированные 401/403 тоже сверяются со схемой Error.
USERS = ["u-te-1", "u-as-1", "u-st-1", "u-st-4", "nobody"]


@pytest.fixture(scope="module")
def contract_schema(tmp_path_factory):
    store = Store(str(tmp_path_factory.mktemp("contract") / "c.db"))
    seed_demo(store, T0)
    app = create_app(store, FixedClock(T0))
    config = schemathesis.Config.from_path(str(BACKEND / "schemathesis.toml"))
    # Схема — из файла контракта, а не сгенерированная FastAPI: проверяем приложение против
    # договора, а не против его самоописания. Запросы идут прямо в ASGI-приложение.
    schema = schemathesis.openapi.from_path(CONTRACT, config=config)
    schema.app = app

    @schema.auth()
    class UserHeader:
        def get(self, case, context):
            return "user"

        def set(self, case, data, context):
            key = f"{case.method} {case.path} {case.path_parameters} {case.body}"
            user = USERS[zlib.crc32(key.encode()) % len(USERS)]
            case.headers = {**(case.headers or {}), "X-User-Id": user}

    return schema


schema = schemathesis.pytest.from_fixture("contract_schema")


@schema.parametrize()
@settings(max_examples=60, deadline=None, suppress_health_check=list(HealthCheck))
def test_contract__responses_match_openapi(case):
    case.call_and_validate()
