from __future__ import annotations

import argparse
import csv
import json
from dataclasses import asdict
from pathlib import Path
from typing import List, Dict, Any, Tuple

from .isa import Instr, MNEMONICS, OP_LOAD_CONST, OP_READ_MEM, OP_WRITE_MEM, OP_BITREVERSE


def _strip_comment(cell: str) -> str:
    # allow inline comments with '#'
    if "#" in cell:
        cell = cell.split("#", 1)[0]
    return cell.strip()


def parse_csv_asm(text: str) -> List[Instr]:
    """
    CSV assembly format (variant 26):
      - One instruction per line
      - Columns: mnemonic, arg1, arg2, ...
      - Blank lines allowed
      - Comments:
          * full-line: line starting with '#'
          * inline: everything after '#' is ignored (before CSV parsing)
    Examples:
      LOAD, 60, 167
      READ, 16, 50
      WRITE, 91, 101
      BITREV, 74, 41, 726
    """
    # Preprocess lines to handle comments that contain commas.
    cleaned_lines: List[str] = []
    for line in text.splitlines():
        stripped = line.lstrip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            continue
        if "#" in line:
            line = line.split("#", 1)[0]
        if line.strip():
            cleaned_lines.append(line)

    program: List[Instr] = []
    reader = csv.reader(cleaned_lines)
    for row in reader:
        if not row:
            continue
        row = [c.strip() for c in row]
        row = [c for c in row if c != ""]
        if not row:
            continue

        mnem = row[0].upper()
        if mnem not in MNEMONICS:
            raise ValueError(f"Unknown mnemonic: {mnem}")
        op = MNEMONICS[mnem]
        args = [int(x, 0) for x in row[1:]]  # allow 0x.. etc

        if op == OP_LOAD_CONST:
            if len(args) != 2:
                raise ValueError("LOAD expects 2 args: B,C")
            instr = Instr(op, (args[0], args[1]))
        elif op in (OP_READ_MEM, OP_WRITE_MEM):
            if len(args) != 2:
                raise ValueError(f"{mnem} expects 2 args: B,C")
            instr = Instr(op, (args[0], args[1]))
        elif op == OP_BITREVERSE:
            if len(args) != 3:
                raise ValueError("BITREVERSE expects 3 args: B,C,D")
            instr = Instr(op, (args[0], args[1], args[2]))
        else:
            raise ValueError(f"Unsupported opcode: {op}")

        program.append(instr)

    return program



def assemble(program: List[Instr]) -> bytes:
    out = bytearray()
    for ins in program:
        out += ins.encode()
    return bytes(out)


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="uvm26-asm", description="Assembler for UVM variant 26 (CSV source).")
    ap.add_argument("src", type=Path, help="Path to CSV assembly source")
    ap.add_argument("out", type=Path, help="Path to output binary file")
    ap.add_argument("--test", action="store_true", help="Print intermediate representation and bytes")
    args = ap.parse_args(argv)

    text = args.src.read_text(encoding="utf-8")
    program = parse_csv_asm(text)
    blob = assemble(program)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(blob)

    if args.test:
        ir = [{"op": ins.op, "args": list(ins.args)} for ins in program]
        print(json.dumps(ir, ensure_ascii=False, indent=2))
        print("bytes:", ", ".join(f"0x{b:02X}" for b in blob))
    else:
        print(f"OK: {len(program)} instr, {len(blob)} bytes written to {args.out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
