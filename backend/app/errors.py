"""Ошибки API с машинным кодом из ``ErrorCode`` контракта."""

from __future__ import annotations

from typing import get_args

from app.generated.models import ErrorCode

KNOWN_CODES = set(get_args(ErrorCode.model_fields["root"].annotation))


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str) -> None:
        if code not in KNOWN_CODES:
            raise ValueError(f"Код {code} отсутствует в контракте api/openapi.yaml")
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def unknown_user() -> ApiError:
    return ApiError(401, "UNKNOWN_USER", "Выберите пользователя.")


def forbidden(message: str = "Недостаточно прав.") -> ApiError:
    return ApiError(403, "FORBIDDEN", message)


def not_found(what: str) -> ApiError:
    return ApiError(404, "NOT_FOUND", f"Не найдено: {what}.")


def validation(message: str) -> ApiError:
    return ApiError(422, "VALIDATION_ERROR", message)
