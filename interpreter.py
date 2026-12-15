"""Запуск интерпретатора из корня проекта."""

from src.interpreter import address, execute, main

__all__ = ["address", "execute", "main"]

if __name__ == "__main__":
    main()
