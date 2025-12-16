from uvm26.isa import Instr, decode_instr, OP_LOAD_CONST, OP_READ_MEM, OP_WRITE_MEM, OP_BITREVERSE

def test_vectors_from_spec():
    assert Instr(OP_LOAD_CONST, (60, 167)).encode() == bytes([0xE2,0x9D,0x02,0x00,0x00])
    assert Instr(OP_READ_MEM, (16, 50)).encode() == bytes([0x81,0xC8,0x00,0x00,0x00])
    assert Instr(OP_WRITE_MEM, (91, 101)).encode() == bytes([0xDE,0x96,0x01,0x00,0x00])
    assert Instr(OP_BITREVERSE, (74, 41, 726)).encode() == bytes([0x50,0xA6,0xAC,0x05,0x00])

def test_decode_roundtrip():
    ins = Instr(OP_BITREVERSE, (74, 41, 726))
    assert decode_instr(ins.encode()) == ins
