"""Трансляция программы на алгебраическом языке УВМ."""

import argparse
import re
from pathlib import Path

from . import machine as vm
from .paths import check_output_path


def field(name):
    """Построить шаблон именованного числового операнда."""
    return rf"(?P<{name}>[0-9]+)"


def memory(operand):
    """Описать обращение к ячейке памяти в грамматике."""
    return rf"M\s*\[\s*{operand}\s*\]"


B = field("B")
C = field("C")
D = field("D")
ASSIGN = r"\s*=\s*"
SQRT_OPERAND = memory(memory(B) + r"\s*\+\s*" + D)
RULES = (
    (vm.LOAD_CONST, re.compile(memory(B) + ASSIGN + C)),
    (vm.READ_MEMORY, re.compile(memory(B) + ASSIGN + memory(memory(C)))),
    (vm.WRITE_MEMORY, re.compile(memory(memory(C)) + ASSIGN + memory(B))),
    (vm.SQUARE_ROOT, re.compile(
        memory(C) + ASSIGN + r"sqrt\s*\(\s*" + SQRT_OPERAND + r"\s*\)"
    )),
)


def operand_value(opcode, name, digits):
    """Прочитать операнд и проверить границу его поля."""
    width = vm.OFFSET_BITS if name == "D" else vm.ADDRESS_BITS
    if opcode == vm.LOAD_CONST and name == "C":
        width = vm.CONSTANT_BITS
    maximum = (1 << width) - 1
    digits = digits.lstrip("0") or "0"
    if len(digits) > len(str(maximum)) or int(digits) > maximum:
        raise ValueError(f"поле {name} вне диапазона 0..{maximum}")
    return int(digits)


def parse_statement(statement):
    """Разобрать одну строку в поля команды."""
    for opcode, rule in RULES:
        match = rule.fullmatch(statement)
        if match:
            fields = {"A": opcode}
            for name in sorted(match.groupdict()):
                fields[name] = operand_value(opcode, name, match[name])
            return fields
    raise ValueError(f"неизвестная форма команды: {statement}")


def assemble(source):
    """Вернуть список команд с полями в порядке исходного текста."""
    instructions = []
    for number, line in enumerate(source.splitlines(), start=1):
        statement = line.partition("#")[0].strip()
        if statement:
            try:
                instructions.append(parse_statement(statement))
            except ValueError as error:
                raise ValueError(f"Строка {number}: {error}") from error
    return instructions


def main():
    """Прочитать исходный файл и обработать программу по параметрам CLI."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="исходный файл")
    parser.add_argument("output", type=Path, help="путь двоичного результата")
    parser.add_argument("--test", action="store_true", help="тестовый вывод")
    args = parser.parse_args()
    try:
        program = assemble(args.source.read_text(encoding="utf-8-sig"))
        check_output_path(args.source, args.output)
        commands = [vm.encode(fields) for fields in program]
        binary = b"".join(commands)
        args.output.write_bytes(binary)
        print(f"Размер двоичного файла: {len(binary)} байт")
        if args.test:
            for command in commands:
                print(", ".join(f"0x{byte:02X}" for byte in command))
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
