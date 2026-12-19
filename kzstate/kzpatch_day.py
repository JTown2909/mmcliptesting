"""Binary-patch kz-lite NZSJ10 kz.bin: clamp the day index used to reload the clock day texture
(same fix as kz commit 9191954). usage: kzpatch_day.py kz.bin out.bin"""
import sys, struct, capstone, keystone
SITE = 0x1B45C                       # kz.bin offset of `lw a0, 0x18(s5)` (RAM 0x800593BC)
ORIG = bytes.fromhex(                # 18 original instructions at SITE
    "8ea40018" "10800005" "8ec24660" "24030510" "00830018" "00002012" "2484faf0" "8e256b3c"
    "00442021" "24060510" "0c016c84" "24a50780")
NEW = """
.set noreorder
lw    $a0, 0x18($s5)
addiu $a0, $a0, -1
sltiu $v1, $a0, 3
subu  $v1, $zero, $v1
and   $a0, $a0, $v1
addiu $a2, $zero, 0x510
multu $a0, $a2
lw    $v0, 0x4660($s6)
lw    $a1, 0x6b3c($s1)
mflo  $a0
addu  $a0, $v0, $a0
jal   0x8005b210
addiu $a1, $a1, 0x780
lbu   $v0, 0x6812($s1)
lui   $v1, 0x801d
sll   $v0, $v0, 1
addu  $v0, $v0, $v1
lh    $v0, -0x56c8($v0)
"""
def assemble(base):
    ks = keystone.Ks(keystone.KS_ARCH_MIPS, keystone.KS_MODE_MIPS32 + keystone.KS_MODE_BIG_ENDIAN)
    enc, _ = ks.asm(NEW, base); return bytes(enc)
if __name__ == "__main__":
    b = bytearray(open(sys.argv[1], "rb").read())
    base = 0x800593BC - SITE
    tail_orig = b[SITE + 48:SITE + 72]
    assert b[SITE:SITE + 48] == ORIG, "kz.bin does not match the expected build"
    assert tail_orig == bytes.fromhex("92226812" "3c03801d" "2463a938" "00021040" "00431021" "84420000"), tail_orig.hex()
    new = assemble(0x800593BC); assert len(new) == 72, len(new)
    b[SITE:SITE + 72] = new
    md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS64 + capstone.CS_MODE_BIG_ENDIAN)
    for ins in md.disasm(bytes(b[SITE - 8:SITE + 80]), 0x800593BC - 8): print(f"  {ins.address:08X}: {ins.mnemonic} {ins.op_str}")
    open(sys.argv[2], "wb").write(b); print("patched ->", sys.argv[2])
