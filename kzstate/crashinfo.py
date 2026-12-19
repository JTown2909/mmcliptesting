"""Load a .kzs through kz-lite, let it crash, and report faulted libultra threads (pc, cause, badvaddr, ra, sp)."""
import sys, os, struct; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "emu"))
from kzload import *
def faulted(ram):
    out = []
    for a in range(0, len(ram) - 0x1B0, 4):
        state, flags = struct.unpack_from(">HH", ram, a + 0x10)
        if state not in (1, 8) or flags not in (1, 2, 3): continue
        pri, = struct.unpack_from(">i", ram, a + 4)
        if not 0 < pri <= 255: continue
        pc, cause, bad = struct.unpack_from(">III", ram, a + 0x11C)
        if not 0x80000000 <= pc < 0x80800000: continue
        ra = struct.unpack_from(">I", ram, a + 0x20 + 0xE0 + 4)[0]; sp = struct.unpack_from(">I", ram, a + 0x20 + 0xD0 + 4)[0]
        tid, = struct.unpack_from(">i", ram, a + 0x14)
        regs = {n: struct.unpack_from(">I", ram, a + 0x20 + i * 8 + 4)[0] for i, n in enumerate(
            "at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 gp sp s8 ra".split())}
        out.append((0x80000000 + a, tid, state, flags, pc, cause, bad, regs))
    return out
if __name__ == "__main__":
    rom, kzs = sys.argv[1], sys.argv[2]
    try:
        e = boot_and_load(rom, kzs); e.step(60); print("no crash; link", link_pos(e))
    except TimeoutError as ex:
        print("hang:", ex); e = None
    import kzload
    em = kzload._last if hasattr(kzload, "_last") else None
    em = kzload._last; ram = em.rdram_bytes()
    for a, tid, st, fl, pc, cause, bad, regs in faulted(ram):
        print(f"thread @{a:08X} id {tid} state {st} flags {fl} pc {pc:08X} cause {cause:08X} (exc {(cause >> 2) & 0x1F}) badvaddr {bad:08X}")
        print("   ", " ".join(f"{k}={v:08X}" for k, v in regs.items()))
    open(os.path.join(os.environ.get("SP", "."), "crash.rdram"), "wb").write(ram)
