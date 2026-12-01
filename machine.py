"""Формат машинных команд УВМ варианта 8."""

ADDRESS_BITS = 28
CONSTANT_BITS = 29
OFFSET_BITS = 8
SIZES = {2: 8, 12: 8, 1: 8, 10: 9}


def encode(instruction):
    opcode = instruction["A"]
    word = opcode | (instruction["B"] << 4) | (instruction["C"] << 32)
    if opcode == 10:
        word |= instruction["D"] << 60
    return word.to_bytes(SIZES[opcode], "little")


def decode(command):
    word = int.from_bytes(command, "little")
    opcode = word & 15
    c_width = CONSTANT_BITS if opcode == 2 else ADDRESS_BITS
    result = {
        "A": opcode,
        "B": (word >> 4) & ((1 << ADDRESS_BITS) - 1),
        "C": (word >> 32) & ((1 << c_width) - 1),
    }
    if opcode == 10:
        result["D"] = (word >> 60) & ((1 << OFFSET_BITS) - 1)
    return result
