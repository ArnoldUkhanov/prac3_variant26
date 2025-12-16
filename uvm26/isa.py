from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple, Union, Optional, Dict, Any

INSTR_SIZE_BYTES = 5
MASK7 = (1 << 7) - 1
MASK12 = (1 << 12) - 1
MASK30 = (1 << 30) - 1
MASK32 = (1 << 32) - 1

# Variant 26 instruction set (fixed 5-byte instructions)
# Bit numbering: bit 0 is the least significant bit of byte 0 (little-endian bitstream).
# Encoding examples are given in the assignment spec.

OP_LOAD_CONST = 2
OP_READ_MEM = 1
OP_WRITE_MEM = 6
OP_BITREVERSE = 0


@dataclass(frozen=True)
class Instr:
    op: int
    args: Tuple[int, ...]

    def encode(self) -> bytes:
        op = self.op & 0x7

        if op == OP_LOAD_CONST:
            # A B C: bits 0-2 op, 3-9 B (7b), 10-39 C (30b)
            if len(self.args) != 2:
                raise ValueError("LOAD_CONST expects (B, C)")
            B, C = self.args
            v = op | ((B & MASK7) << 3) | ((C & MASK30) << 10)
            return int(v).to_bytes(INSTR_SIZE_BYTES, "little")

        if op == OP_READ_MEM:
            # A B C: bits 0-2 op, 3-9 B (7b), 10-16 C (7b)
            if len(self.args) != 2:
                raise ValueError("READ_MEM expects (B, C)")
            B, C = self.args
            v = op | ((B & MASK7) << 3) | ((C & MASK7) << 10)
            return int(v).to_bytes(INSTR_SIZE_BYTES, "little")

        if op == OP_WRITE_MEM:
            # A B C: bits 0-2 op, 3-9 B (7b), 10-16 C (7b)
            if len(self.args) != 2:
                raise ValueError("WRITE_MEM expects (B, C)")
            B, C = self.args
            v = op | ((B & MASK7) << 3) | ((C & MASK7) << 10)
            return int(v).to_bytes(INSTR_SIZE_BYTES, "little")

        if op == OP_BITREVERSE:
            # A B C D: bits 0-2 op, 3-9 B (7b), 10-16 C (7b), 17-28 D (12b)
            if len(self.args) != 3:
                raise ValueError("BITREVERSE expects (B, C, D)")
            B, C, D = self.args
            v = op | ((B & MASK7) << 3) | ((C & MASK7) << 10) | ((D & MASK12) << 17)
            return int(v).to_bytes(INSTR_SIZE_BYTES, "little")

        raise ValueError(f"Unknown opcode: {op}")


def decode_instr(raw5: bytes) -> Instr:
    if len(raw5) != INSTR_SIZE_BYTES:
        raise ValueError("Instruction must be exactly 5 bytes")

    v = int.from_bytes(raw5, "little")
    op = v & 0x7

    if op == OP_LOAD_CONST:
        B = (v >> 3) & MASK7
        C = (v >> 10) & MASK30
        return Instr(op, (B, C))

    if op == OP_READ_MEM:
        B = (v >> 3) & MASK7
        C = (v >> 10) & MASK7
        return Instr(op, (B, C))

    if op == OP_WRITE_MEM:
        B = (v >> 3) & MASK7
        C = (v >> 10) & MASK7
        return Instr(op, (B, C))

    if op == OP_BITREVERSE:
        B = (v >> 3) & MASK7
        C = (v >> 10) & MASK7
        D = (v >> 17) & MASK12
        return Instr(op, (B, C, D))

    raise ValueError(f"Unknown opcode in stream: {op}")


def bitreverse32(x: int) -> int:
    """Reverse bits in a 32-bit word (unsigned)."""
    x &= MASK32
    # classic bit-twiddling
    x = ((x & 0x55555555) << 1) | ((x >> 1) & 0x55555555)
    x = ((x & 0x33333333) << 2) | ((x >> 2) & 0x33333333)
    x = ((x & 0x0F0F0F0F) << 4) | ((x >> 4) & 0x0F0F0F0F)
    x = ((x & 0x00FF00FF) << 8) | ((x >> 8) & 0x00FF00FF)
    x = ((x & 0x0000FFFF) << 16) | ((x >> 16) & 0x0000FFFF)
    return x & MASK32


MNEMONICS: Dict[str, int] = {
    "LOAD": OP_LOAD_CONST,
    "LOAD_CONST": OP_LOAD_CONST,
    "READ": OP_READ_MEM,
    "READ_MEM": OP_READ_MEM,
    "WRITE": OP_WRITE_MEM,
    "WRITE_MEM": OP_WRITE_MEM,
    "BITREVERSE": OP_BITREVERSE,
    "BITREV": OP_BITREVERSE,
}

