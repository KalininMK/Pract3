"""Публичные функции формата команд УВМ."""

from src.machine import (
    ADDRESS_BITS,
    CONSTANT_BITS,
    OFFSET_BITS,
    SIZES,
    encode,
    decode,
)

__all__ = [
    "ADDRESS_BITS",
    "CONSTANT_BITS",
    "OFFSET_BITS",
    "SIZES",
    "encode",
    "decode",
]
