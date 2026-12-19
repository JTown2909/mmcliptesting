# kz-lite state tools

- `kzs.py` - read a kz-lite `.kzs` header and decompress its LZ stream (`python3 kzs.py state.kzs out.raw`).
- `crashinfo.py` - load a `.kzs` through kz-lite in the headless emulator; if the game dies, find the faulted
  libultra thread and print pc / cause / badvaddr / registers.

## wom.kzs (Woods of Mystery, Zora Link, day 4) crash

Faulted thread 18 (DmaMgr): `HungUp ../z_std_dma.c:551` - a DMA request for VROM 0x01EEFF30, size 0x510, which is
exactly the end of file 1126 (JP 1.0 `clock_face_days`, 3 x 0x510 day textures).

kz-lite `load_state()` (src/state.c) reloads the HUD day texture as
`clock_face_days.vrom_start + (day == 0 ? 0 : day - 1) * 0x510`, which on day 4 points past the end of the file.
The game itself (Interface_NewDay) clamps: `i = day - 1; if (i < 0 || i >= 3) i = 0;`.

Fix (kz-lite src/state.c):

    int day_idx = z2_file.day - 1;
    if(day_idx < 0 || day_idx >= 3) day_idx = 0;
    uint32_t vrom = z2_file_table[z2_clock_face_days].vrom_start + day_idx * 0x510;

Tested by patching the built JP 1.0 kz-lite in RAM (0x800593BC `lw a0, 0x18(s5)` -> `addiu a0, zero, 1`):
the unmodified wom.kzs then loads and plays (day 4, Zora form, Woods of Mystery).
