"""Выполнить двоичную программу УВМ и записать дамп памяти в CSV."""

import argparse
import csv
import math
from pathlib import Path

from . import machine as vm
from .paths import check_output_path

MEMORY_SIZE = 1 << vm.ADDRESS_BITS
FIRST_ADDRESS = 0
BYTE_MIN = 0
BYTE_MAX = 255


def address(value):
    """Проверить, что значение является целым адресом УВМ."""
    if int(value) != value or not FIRST_ADDRESS <= value < MEMORY_SIZE:
        raise ValueError(f"Недопустимый адрес памяти: {value}")
    return int(value)


def fetch(memory, pc, limit):
    """Прочитать очередную команду из общей памяти и вернуть следующий PC."""
    first = memory[pc]
    if not isinstance(first, int) or not BYTE_MIN <= first <= BYTE_MAX:
        raise ValueError(f"Адрес {pc}: ожидался байт команды.")
    opcode = first & vm.OPCODE_MASK
    if opcode not in vm.SIZES:
        raise ValueError(f"Адрес {pc}: неизвестный код операции {opcode}.")
    end = pc + vm.SIZES[opcode]
    if end > limit:
        raise ValueError(f"Адрес {pc}: неполная команда.")
    try:
        command = bytes(memory[i] for i in range(pc, end))
    except (ValueError, TypeError) as error:
        raise ValueError(f"Адрес {pc}: повреждены байты команды.") from error
    return vm.decode(command), end


def apply_command(memory, fields):
    """Выполнить команду по её полям в общей памяти."""
    opcode = fields["A"]
    b, c = fields["B"], fields["C"]
    if opcode == vm.LOAD_CONST:
        memory[b] = c
    elif opcode == vm.READ_MEMORY:
        pointer = address(memory.get(c, 0))
        memory[b] = memory.get(pointer, 0)
    elif opcode == vm.WRITE_MEMORY:
        pointer = address(memory.get(c, 0))
        memory[pointer] = memory.get(b, 0)
    elif opcode == vm.SQUARE_ROOT:
        pointer = address(memory.get(b, 0))
        source = address(pointer + fields["D"])
        root = math.sqrt(memory.get(source, 0))
        memory[c] = int(root) if root.is_integer() else root
    else:
        raise ValueError(f"Неизвестный код операции {opcode}.")


def execute(binary):
    """Исполнить программу, возвращая память после последней команды."""
    if len(binary) > MEMORY_SIZE:
        raise ValueError("Программа превышает адресное пространство УВМ.")
    memory = dict(enumerate(binary))
    pc = FIRST_ADDRESS
    while pc < len(binary):
        fields, pc = fetch(memory, pc, len(binary))
        apply_command(memory, fields)
    return memory


def write_dump(path, memory, start, end):
    """Записать в CSV запрошенные адреса, включая обе границы."""
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["address", "value"])
        for index in range(start, end + 1):
            writer.writerow([index, memory.get(index, 0)])


def main():
    """Разобрать аргументы интерпретатора и сформировать дамп."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, help="машинная программа")
    parser.add_argument("dump", type=Path, help="выходной CSV")
    parser.add_argument("start", type=int, help="первый адрес дампа")
    parser.add_argument("end", type=int, help="последний адрес включительно")
    args = parser.parse_args()
    try:
        address(args.start)
        address(args.end)
        if args.start > args.end:
            raise ValueError("Начало диапазона больше конца.")
        check_output_path(args.binary, args.dump)
        memory = execute(args.binary.read_bytes())
        write_dump(args.dump, memory, args.start, args.end)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
