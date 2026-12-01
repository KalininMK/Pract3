"""Ассемблер учебной виртуальной машины, вариант 8."""

import argparse
import re
from pathlib import Path

from machine import ADDRESS_BITS, CONSTANT_BITS, OFFSET_BITS, encode


def field(name):
    return rf"(?P<{name}>[0-9]+)"


def memory(address):
    return rf"M\s*\[\s*{address}\s*\]"


b = field("B")
c = field("C")
d = field("D")
assign = r"\s*=\s*"
rules = [
    (2, re.compile(memory(b) + assign + c)),
    (12, re.compile(memory(b) + assign + memory(memory(c)))),
    (1, re.compile(memory(memory(c)) + assign + memory(b))),
    (10, re.compile(memory(c) + assign + r"sqrt\s*\(\s*"
                    + memory(memory(b) + r"\s*\+\s*" + d) + r"\s*\)")),
]


def assemble(source):
    instructions = []
    for line_number, line in enumerate(source.splitlines(), start=1):
        statement = line.partition("#")[0].strip()
        if not statement:
            continue
        for opcode, rule in rules:
            match = rule.fullmatch(statement)
            if match:
                break
        else:
            raise ValueError(f"Строка {line_number}: неизвестная форма команды: {statement}")

        instruction = {"A": opcode}
        for name in sorted(match.groupdict()):
            width = OFFSET_BITS if name == "D" else ADDRESS_BITS
            if opcode == 2 and name == "C":
                width = CONSTANT_BITS
            maximum = (1 << width) - 1
            digits = match[name].lstrip("0") or "0"
            if len(digits) > len(str(maximum)) or int(digits) > maximum:
                raise ValueError(f"Строка {line_number}: поле {name} вне диапазона 0..{maximum}")
            instruction[name] = int(digits)
        instructions.append(instruction)
    return instructions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="исходный файл программы")
    parser.add_argument("output", type=Path, help="путь для двоичного результата")
    parser.add_argument("--test", action="store_true", help="показать байты команд")
    args = parser.parse_args()
    try:
        program = assemble(args.source.read_text(encoding="utf-8-sig"))
        commands = [encode(instruction) for instruction in program]
        binary = b"".join(commands)
        args.output.write_bytes(binary)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")
    print(f"Размер двоичного файла: {len(binary)} байт")
    if args.test:
        for command in commands:
            print(", ".join(f"0x{byte:02X}" for byte in command))


if __name__ == "__main__":
    main()
