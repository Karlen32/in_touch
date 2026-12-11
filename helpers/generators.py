"""Генераторы тестовых данных."""

import struct
import uuid
import zlib
from pathlib import Path


def unique_email(prefix: str = "test") -> str:
    """Уникальный email на каждый вызов (а не один на всю сессию)."""
    return f"{prefix}_{uuid.uuid4().hex[:10]}@example.com"


def make_png(path: Path, color: tuple = (66, 125, 136), size: int = 64) -> Path:
    """Создать простую однотонную PNG-картинку для загрузки в форму.

    Нужна, чтобы тесты не зависели от файлов на конкретной машине (раньше был C:\\...).
    """
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    row = b"\x00" + bytes(color) * size
    raw = row * size
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )
    path = Path(path)
    path.write_bytes(png)
    return path
