import sys, struct; sys.path.insert(0, ".")
from lpfinal import *
import openpyxl
wb = openpyxl.load_workbook(sys.argv[1], data_only=True); ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
xh = rows[0][2:]; xs = [float(v) for v in rows[1][2:] if v]
grid = [(r[0], float(r[1]), r[2:]) for r in rows[2:] if r[1]]
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)]); g.save("/dev/shm/_lpf0.m64")
def h2f(h): return struct.unpack(">f", bytes.fromhex(h))[0]
agree = disagree = 0
for zh, z, cells in grid[::2]:
    line = ""
    for j, xhx in enumerate(xh):
        if not xhx: continue
        x = h2f(xhx); zz = h2f(zh)
        place(g, x, zz, 0x0400); ok = final(g, 0)
        sheet = cells[j] == "Yes"
        line += ("#" if ok else ".") + ("" if ok == sheet else "!")
        agree += ok == sheet; disagree += ok != sheet
    print(f"{z:.5f} {line}", flush=True)
print("agree", agree, "disagree", disagree)
place(g, h2f("C4B3A704"), h2f("43BE5D01"), 0x0400); print("current setup end point clips:", final(g, 0))
