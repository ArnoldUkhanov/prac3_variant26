from uvm26.assembler import parse_csv_asm, assemble
from uvm26.interpreter import UVM
from uvm26.isa import bitreverse32

def run_csv(src: str) -> UVM:
    prog = assemble(parse_csv_asm(src))
    vm = UVM(mem_size=4096)
    vm.run(prog)
    return vm

def test_stage3_copy_array_examples():
    from pathlib import Path
    text = Path("examples/stage3_copy_array.csv").read_text(encoding="utf-8")
    vm = run_csv(text)
    assert vm.mem[100:104] == [11,22,33,44]
    assert vm.mem[120:124] == [11,22,33,44]

def test_stage4_bitreverse_demo():
    from pathlib import Path
    text = Path("examples/stage4_bitreverse_demo.csv").read_text(encoding="utf-8")
    vm = run_csv(text)
    assert vm.mem[200] == 13
    assert vm.mem[201] == bitreverse32(13)

def test_stage5_vector_len6():
    from pathlib import Path
    text = Path("examples/stage5_bitreverse_vector_len6.csv").read_text(encoding="utf-8")
    vm = run_csv(text)
    expected = [bitreverse32(i) for i in [1,2,3,4,5,6]]
    assert vm.mem[300:306] == expected
