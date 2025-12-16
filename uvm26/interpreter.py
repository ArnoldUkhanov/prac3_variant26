from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List, Dict, Any

from .isa import (
    INSTR_SIZE_BYTES,
    decode_instr,
    OP_LOAD_CONST,
    OP_READ_MEM,
    OP_WRITE_MEM,
    OP_BITREVERSE,
    bitreverse32,
)

DEFAULT_MEM_SIZE = 4096  # cells (32-bit words)


class UVM:
    def __init__(self, mem_size: int = DEFAULT_MEM_SIZE):
        self.reg = [0] * 128  # "registers by address" (0..127)
        self.mem = [0] * mem_size  # memory cells (32-bit words)
        self.pc = 0

    def run(self, program: bytes) -> None:
        self.pc = 0
        prog_len = len(program)
        if prog_len % INSTR_SIZE_BYTES != 0:
            raise ValueError("Program length must be a multiple of 5 bytes")

        while self.pc < prog_len:
            raw = program[self.pc : self.pc + INSTR_SIZE_BYTES]
            ins = decode_instr(raw)

            if ins.op == OP_LOAD_CONST:
                B, C = ins.args
                self._check_reg(B)
                self.reg[B] = int(C)  # keep as Python int

            elif ins.op == OP_READ_MEM:
                B, C = ins.args
                self._check_reg(B)
                self._check_reg(C)
                addr = self.reg[B]
                self._check_mem(addr)
                self.reg[C] = int(self.mem[addr])

            elif ins.op == OP_WRITE_MEM:
                B, C = ins.args
                self._check_reg(B)
                self._check_reg(C)
                addr = self.reg[C]
                self._check_mem(addr)
                self.mem[addr] = int(self.reg[B]) & 0xFFFFFFFF

            elif ins.op == OP_BITREVERSE:
                B, C, D = ins.args
                self._check_reg(B)
                self._check_reg(C)
                base = self.reg[B]
                addr = base + int(D)
                self._check_mem(addr)
                self.reg[C] = bitreverse32(int(self.mem[addr]))

            else:
                raise ValueError(f"Unknown opcode: {ins.op}")

            self.pc += INSTR_SIZE_BYTES

    def dump_memory(self, start: int, end: int) -> Dict[str, Any]:
        if start < 0 or end < start or end >= len(self.mem):
            raise ValueError("Invalid memory dump range")
        cells = {str(i): int(self.mem[i]) for i in range(start, end + 1)}
        return {"from": start, "to": end, "cells": cells}

    def _check_reg(self, idx: int) -> None:
        if not (0 <= idx < len(self.reg)):
            raise ValueError(f"Register address out of range: {idx}")

    def _check_mem(self, addr: int) -> None:
        if not (0 <= addr < len(self.mem)):
            raise ValueError(f"Memory address out of range: {addr}")


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="uvm26-run", description="Interpreter for UVM variant 26.")
    ap.add_argument("program", type=Path, help="Path to binary program")
    ap.add_argument("dump", type=Path, help="Path to JSON memory dump output")
    ap.add_argument("--mem-from", type=int, default=0, dest="mem_from", help="Dump range start (inclusive)")
    ap.add_argument("--mem-to", type=int, default=127, dest="mem_to", help="Dump range end (inclusive)")
    ap.add_argument("--mem-size", type=int, default=DEFAULT_MEM_SIZE, help="Memory size in 32-bit cells")
    args = ap.parse_args(argv)

    program = args.program.read_bytes()
    vm = UVM(mem_size=args.mem_size)
    vm.run(program)

    dump = vm.dump_memory(args.mem_from, args.mem_to)
    args.dump.parent.mkdir(parents=True, exist_ok=True)
    args.dump.write_text(json.dumps(dump, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK: executed {len(program)//INSTR_SIZE_BYTES} instr, dump saved to {args.dump}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
