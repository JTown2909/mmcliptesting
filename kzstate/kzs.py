"""kz-lite (.kzs) save state tools: decompress the LZ stream and re-compress (literal-only or LZ)."""
import struct, sys
HDR = 72   # u16 z2_version, u16 state_version, u32 size, char name[64]
def header(d):
    zv, sv, size = struct.unpack_from(">HHI", d, 0); name = d[8:72].split(b"\0")[0].decode(errors="replace")
    return dict(z2_version=zv, state_version=sv, size=size, name=name)
def decompress(d, start=HDR):
    """decompress the whole token stream; returns (raw bytes, token list [(raw_off, raw_len, comp_off)])"""
    out = bytearray(); p = start; n = len(d)
    while p < n:
        t = d[p]; p += 1
        if t < 0x80:
            out += d[p:p + t + 1]; p += t + 1
        else:
            m = t & 0x7F; dist = (d[p] << 8) | d[p + 1]; p += 2
            if m == 0x7F:
                while True:
                    e = d[p]; p += 1; m += e
                    if e != 0xFF: break
            m += 3; s = len(out) - dist
            for i in range(m): out.append(out[s + i])
    return bytes(out)
def compress_literal(raw):
    """valid kz-lite stream made only of literal runs (bigger, but always decodes to raw)"""
    o = bytearray()
    for i in range(0, len(raw), 0x80):
        c = raw[i:i + 0x80]; o.append(len(c) - 1); o += c
    return bytes(o)
if __name__ == "__main__":
    d = open(sys.argv[1], "rb").read(); print(header(d)); r = decompress(d); print("raw", len(r))
    if len(sys.argv) > 2: open(sys.argv[2], "wb").write(r)
