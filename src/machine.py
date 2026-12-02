"""Коды операций и разрядность полей УВМ варианта 8."""

LOAD_CONST = 2
READ_MEMORY = 12
WRITE_MEMORY = 1
SQUARE_ROOT = 10

ADDRESS_BITS = 28
CONSTANT_BITS = 29
OFFSET_BITS = 8

OPCODE_BITS = 4
OPCODE_MASK = (1 << OPCODE_BITS) - 1
C_SHIFT = OPCODE_BITS + ADDRESS_BITS
D_SHIFT = C_SHIFT + ADDRESS_BITS
SIZES = {LOAD_CONST: 8, READ_MEMORY: 8, WRITE_MEMORY: 8, SQUARE_ROOT: 9}


def encode(fields):
    """Упаковать поля одной команды от младшего байта к старшему."""
    opcode = fields["A"]
    word = opcode | (fields["B"] << OPCODE_BITS) | (fields["C"] << C_SHIFT)
    if opcode == SQUARE_ROOT:
        word |= fields["D"] << D_SHIFT
    return word.to_bytes(SIZES[opcode], "little")
