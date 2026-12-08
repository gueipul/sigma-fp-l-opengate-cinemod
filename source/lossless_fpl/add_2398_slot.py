#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Gueipul
"""Turn the 23.98 Frame Rate slot of an hfps list into its own speed (default 33 fps), run AFTER build_wkw_slot.py.

    python3 add_2398_slot.py IN_PATCH OUT_PATCH [FPS [LABEL]]      (default 33 "33")
    LABEL "-" keeps the menu row on string id 0316; then rename its text with
    set_fps_strings.py "23.98 fps=33 fps" (menu then reads "33 fps" like "24 fps"; card 223)

Stock and all our cards send 23.98 to sensor mode 143 (zoomed + brighter picture). This script:
  1. maps the five FHD23_98FPS record entries of the picker table to mode 204 (like 24/25/29.97);
  2. adds a pre-check cave at 0xC072FFA8 (0xC072FEA4 now branches there): the descriptor's profile id [r4]
     is one of the 23.98 profiles (391, 2291, 2621, 2951, 3311; their +0x30 fps float is 24.0, so the hfps
     wrapper cannot tell them from 24) -> own timing, else -> hfps wrapper 0xC072F940 as before;
  3. rewrites the nominal-fps (shutter angle) table at 0xC072FC90: default 24 (was the stock 57) and the new
     slot added, so it still fits in 112 bytes;
  4. menu row 1 ("23.98 fps") -> LABEL (4 characters, space-padded) in the six Frame Rate CSVs;
  5. DNG FrameRate tag of the 23.976 case (0xC00C63C0) -> FPS*1000/1000.
Run add_cinegate.py after it.
"""
import sys, struct, pathlib, capstone
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv, sys.argv = sys.argv, sys.argv[:1]
from build_wkw_patch import asm, b, B, WRAP, REC204_NOM, CAVE_EXIT
from build_wkw_slot import timing, HFPS, CSVS, CSV_LEN
sys.argv = _argv

PICK_2398 = (0xC0CBE8AC, 0xC0CBE9CC, 0xC0CBEA9C, 0xC0CBEB6C, 0xC0CBEC3C)   # +0x08 of the FHD23_98FPS kind 3/5 entries
IDS_2398 = (391, 2291, 2621, 2951, 3311)
HOOK, PRE, PRE_END, STORE = 0xC072FEA4, 0xC072FFA8, 0xC0730000, 0xC072FEF8
ROW = b'\n1,0316,'
DNG = 0xC00C63C0


def main():
    src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    f = float(sys.argv[3]) if len(sys.argv) > 3 else 33.0
    lab = (sys.argv[4] if len(sys.argv) > 4 else f'{f:g}').ljust(4)
    keep = lab.strip() == '-'
    assert len(lab) == 4, lab
    lines = src.read_text().rstrip('\n').split('\n')
    m = {int(l.split()[2], 16): int(l.split()[3], 16) for l in lines if l.startswith('mem set')}
    stock = (HERE.parent / 'fpl_302_unpacked_c0000000.bin').read_bytes()
    word = lambda a: m.get(a, struct.unpack_from('<I', stock, a - B)[0])
    assert word(HOOK) == b(HOOK, HFPS), 'not an hfps list'
    assert all(word(p) == 0x8F for p in PICK_2398), '23.98 entries are not on mode 143'
    assert not any(PRE <= a < PRE_END for a in m) and stock[PRE - B:PRE_END - B] == bytes(PRE_END - PRE), 'pre-cave busy'
    t = timing(f)
    new = {p: 0xCC for p in PICK_2398}
    # 2. pre-check cave
    cmp = '\n'.join(f'    movw r0, #{i}\n    cmp r2, r0\n    beq hit' for i in IDS_2398)
    code = asm(f""".syntax unified
.arm
.text
    ldr r2, [r4]
{cmp}
    b   . + ({HFPS:#x} - {PRE:#x} - 4 * 17)
hit:
    movw r0, #{t[0] & 0xFFFF:#x}
    movt r0, #{t[0] >> 16:#x}
    movw r3, #{t[1] & 0xFFFF:#x}
    movt r3, #{t[1] >> 16:#x}
    nop
""")
    ws = list(struct.unpack(f'<{len(code) // 4}I', code))
    assert PRE + 4 * len(ws) <= PRE_END, len(ws)
    ws[16] = b(PRE + 64, HFPS)                       # fall-through to the hfps wrapper
    ws[-1] = b(PRE + 4 * (len(ws) - 1), STORE)       # store timing -> nominal fix -> exit, as the wrapper does
    new.update({PRE + 4 * i: v for i, v in enumerate(ws)})
    new[HOOK] = b(HOOK, PRE)
    # 3. nominal table: read the one build_wkw_slot wrote, default 24, add the new slot
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
    wb = b''.join(struct.pack('<I', word(WRAP + 4 * i)) for i in range(28))
    ins = [(i.mnemonic, i.op_str) for i in md.disasm(wb, WRAP)]
    table, k = {}, 0
    for j, (mn, op) in enumerate(ins):
        if mn == 'movw' and op.startswith('ip'): k = int(op.split('#')[1], 0)
        if mn == 'movt' and op.startswith('ip'): k |= int(op.split('#')[1], 0) << 16
        if mn == 'moveq': table[k] = int(op.split('#')[1], 0)
    assert len(table) == 5 and table.get(0x000C1434) == 24, table
    del table[0x000C1434]
    assert t[1] not in table, 'vmax collides'
    table = {t[1]: round(f), **table}
    body = '\n'.join(f'    movw ip, #{k & 0xFFFF:#x}\n    movt ip, #{k >> 16:#x}\n    cmp r3, ip\n    moveq r0, #{v}'
                     for k, v in table.items())
    code = asm(f""".syntax unified
.arm
.text
    movw r2, #{REC204_NOM & 0xFFFF:#x}
    movt r2, #{REC204_NOM >> 16:#x}
    mov  r0, #24
{body}
    str  r0, [r2]
    nop
""")
    assert len(code) <= 0x70, len(code)
    ws = list(struct.unpack(f'<{len(code) // 4}I', code))
    ws[-1] = b(WRAP + 4 * (len(ws) - 1), CAVE_EXIT)
    new.update({WRAP + 4 * i: v for i, v in enumerate(ws)})
    # 4. menu row 1
    fl = bytearray(stock)
    for a, v in {**m, **new}.items():
        fl[a - B:a - B + 4] = struct.pack('<I', v)
    words = set()
    for s in CSVS if not keep else ():
        cur = bytes(fl[s - B:s - B + CSV_LEN])
        assert cur.count(ROW) == 1, f'{s:#x}: 23.98 row not found'
        i = s - B + cur.index(ROW)
        rep = ROW[:3] + lab.encode() + b','
        fl[i:i + len(rep)] = rep
        words.update(range((B + i) & ~3, (B + i + len(rep) + 3) & ~3, 4))
    for a in words:
        new[a] = struct.unpack_from('<I', fl, a - B)[0]
    # 5. DNG tag of the 23.976 case: movw r2,#FPS*1000 / str r2,[r4] / mov r2,#1000 / b (str r2,[r4,#4]; b end)
    assert word(DNG) == 0xE5845000 and word(DNG + 4) == 0xE30023E9, 'DNG 23.976 case differs'
    n = round(f * 1000)
    assert n < 0x10000
    new[DNG] = 0xE3000000 | (n >> 12) << 16 | 2 << 12 | (n & 0xFFF)
    new[DNG + 4] = 0xE5842000
    new[DNG + 8] = 0xE3A02FFA
    new[DNG + 12] = b(DNG + 12, DNG + 0x18)
    out = [l for l in lines if not (l.startswith('mem set') and int(l.split()[2], 16) in new)]
    out += [f'mem set 0x{a:08x} 0x{v:08x}' for a, v in sorted(new.items())]
    dst.write_text('\n'.join(out) + '\n')
    print(f'23.98 slot -> {72e6 / ((t[0] & 0xFFFF) * ((t[1] & 0xFFFF) - 1) + (t[0] >> 16)):.4f} fps ("{lab}"), '
          f'DNG {n}/1000, nominal {sorted(table.values())} default 24, {len(words)} menu words')


if __name__ == '__main__':
    main()
