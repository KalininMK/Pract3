"""Интерпретатор учебной виртуальной машины, вариант 8."""

import argparse
import csv
import math
from pathlib import Path

from machine import ADDRESS_BITS, SIZES, decode


def address(value):
    if int(value) != value or not 0 <= value < (1 << ADDRESS_BITS):
        raise ValueError(f"Недопустимый адрес памяти: {value}")
    return int(value)


def execute(binary):
    if len(binary) > 1 << ADDRESS_BITS:
        raise ValueError("Программа превышает адресное пространство УВМ.")
    memory = dict(enumerate(binary))
    pc = 0
    while pc < len(binary):
        first = memory[pc]
        if not isinstance(first, int) or not 0 <= first <= 255:
            raise ValueError(f"Адрес {pc}: ожидался байт команды.")
        opcode = first & 15
        if opcode not in SIZES:
            raise ValueError(f"Адрес {pc}: неизвестный код операции {opcode}.")
        end = pc + SIZES[opcode]
        if end > len(binary):
            raise ValueError(f"Адрес {pc}: неполная команда.")
        try:
            command = bytes(memory[i] for i in range(pc, end))
        except (ValueError, TypeError) as error:
            raise ValueError(f"Адрес {pc}: команда содержит значение вне формата байта.") from error
        fields = decode(command)
        b, c = fields["B"], fields["C"]
        if opcode == 2:
            memory[b] = c
        elif opcode == 12:
            pointer = address(memory.get(c, 0))
            memory[b] = memory.get(pointer, 0)
        elif opcode == 1:
            pointer = address(memory.get(c, 0))
            memory[pointer] = memory.get(b, 0)
        else:
            source = address(address(memory.get(b, 0)) + fields["D"])
            value = memory.get(source, 0)
            if value < 0:
                raise ValueError(f"Адрес {pc}: отрицательный аргумент sqrt.")
            root = math.sqrt(value)
            memory[c] = int(root) if root.is_integer() else root
        pc = end
    return memory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, help="машинная программа")
    parser.add_argument("dump", type=Path, help="выходной CSV")
    parser.add_argument("start", type=int, help="первый адрес дампа")
    parser.add_argument("end", type=int, help="последний адрес дампа включительно")
    args = parser.parse_args()
    try:
        address(args.start)
        address(args.end)
        if args.start > args.end:
            raise ValueError("Начало диапазона больше конца.")
        memory = execute(args.binary.read_bytes())
        with args.dump.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["address", "value"])
            for index in range(args.start, args.end + 1):
                writer.writerow([index, memory.get(index, 0)])
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
