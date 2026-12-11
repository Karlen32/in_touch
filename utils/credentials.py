import os


def _account(prefix: str, default_email: str) -> dict:
    """Учётка из переменных окружения <PREFIX>_EMAIL / <PREFIX>_PASSWORD (с заглушками по умолчанию)."""
    return {
        "email": os.getenv(f"{prefix}_EMAIL", default_email),
        "password": os.getenv(f"{prefix}_PASSWORD", "Password123!"),
    }


class Credentials:
    """Тестовые учётные данные. Реальные значения передавать через переменные окружения,
    например: INTOUCH_DOCTOR_EMAIL=... INTOUCH_DOCTOR_PASSWORD=... pytest
    """

    DOCTOR = _account("INTOUCH_DOCTOR", "doctor@example.com")
    CLIENT = _account("INTOUCH_CLIENT", "client@example.com")
    ADMIN = _account("INTOUCH_ADMIN", "admin@example.com")

    INVALID_EMAIL = {
        "email": "invalid_email_format",
        "password": "Password123!",
    }

    INVALID_PASSWORD = {
        "email": DOCTOR["email"],
        "password": "short",
    }

    INVALID_CREDENTIALS = {
        "email": "unknown_user@example.com",
        "password": "WrongPass123!",
    }
