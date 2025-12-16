from __future__ import annotations

import argparse
from typing import List

from .assembler import main as asm_main
from .interpreter import main as run_main


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="uvm26", description="UVM variant 26 toolkit")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_asm = sub.add_parser("asm", help="Assemble CSV -> binary")
    p_asm.add_argument("src")
    p_asm.add_argument("out")
    p_asm.add_argument("--test", action="store_true")

    p_run = sub.add_parser("run", help="Run binary program and dump memory to JSON")
    p_run.add_argument("program")
    p_run.add_argument("dump")
    p_run.add_argument("--mem-from", type=int, default=0, dest="mem_from")
    p_run.add_argument("--mem-to", type=int, default=127, dest="mem_to")
    p_run.add_argument("--mem-size", type=int, default=4096)

    ns, rest = ap.parse_known_args(argv)

    if ns.cmd == "asm":
        return asm_main([ns.src, ns.out] + (["--test"] if ns.test else []))
    if ns.cmd == "run":
        return run_main([ns.program, ns.dump, "--mem-from", str(ns.mem_from), "--mem-to", str(ns.mem_to), "--mem-size", str(ns.mem_size)])
    raise SystemExit(2)


if __name__ == "__main__":
    raise SystemExit(main())
