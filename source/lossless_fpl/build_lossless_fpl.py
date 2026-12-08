#!/usr/bin/env python3
"""Build Bei's fpLossless (card.S launcher + C, Loader-v2 style, run in place) for the SIGMA fp L 3.02.

    python3 build_lossless_fpl.py OUTDIR [--noarm] [--switch-on]

Sources: src/lossless (copied from fpSup_ref, addresses rewritten by retarget.py, menu row stubbed:
the ON/OFF switch is the word FPL_SWITCH=0xC072EFF0 == "LOSS").
Output: OUTDIR/OPENGATE.BIN (VBIN for lossless_fpl/loader_echo_fpl.S) + OUTDIR/AutoRun.txt + build.json.
Diagnostics: FPL_MARK=0xC072EFE0 gets {init result, resident block, state}; stage2 copies 1 KiB of the
state to 0xC072F000 for `mem save`.
"""
import sys, pathlib, struct, json, tempfile, hashlib, subprocess, os
HERE = pathlib.Path(__file__).resolve().parent
REF = HERE.parent / 'fpSup_ref' / 'fpSup' / 'lossless'
sys.path.insert(0, str(REF))
import build_card as C
SRC = HERE / 'src'
C.HERE = SRC / 'lossless'; C.NATIVE = SRC / 'lossless' / 'native'; C.UISHARE = SRC / 'uishare'
C.UNITS = [u for u in C.UNITS if not u.startswith('uishare/')]
C.FIELDS += ['flush.' + f for f in ('calls', 'shape', 'no_promise', 'why', 'd_payload', 'd_sum', 'd_tiles', 'd_capacity',
             'd_chead', 'd_thead', 'd_magic', 'd_entries_file', 'd_entries_tag', 'd_off_tag', 'd_cnt_tag',
             'd_ifd_at', 'd_offsets_at', 'd_bytes_at', 'd_max_tiles', 'd_file', 'd_tb0', 'd_tb1')]
from armasm import assemble, symbols
import elf_text

FPL_MARK = 0xC072EFE0
SNAP = 0xC072F000
LOADER_BASE = 0xC072EC00
LOADER_MARK = 0xC072EF80
POOL_DESC = 0xC072EFC0
CAVE_BUMP_WORD = 0xC072E060      # card.S reads its veneer block address from here
CAVE_BLOCK = 0xC072EE00          # 112 bytes, ends 0xC072EE70 < CAVE_END 0xC072EFB4
SWITCH = 0xC072EFF0
BIN_NAME = 'OPENGATE.BIN'      # 8.3 name the loader reads from the SD root
POOL_BYTES = 0x40000
READLEN = 0x3F000

def build_blob(tmp, extra_defs):
    tree = tmp / 'tree'; tree.mkdir()
    unit = C.unity(tree)
    text = elf_text.load_text(C.compile_c(tree, unit))
    missing = [f for f in C.ENTRIES.values() if f not in text.functions]
    if missing: raise SystemExit(f'entries missing: {missing}')
    probe = '\nchar fpl_card_size_probe[sizeof(struct fpl_card)];\n' + ''.join(
        f'char fpl_off_{i}[__builtin_offsetof(struct fpl_card, {f}) + 1];\n' for i, f in enumerate(C.FIELDS))
    probed = C.compile_c(tree, unit, probe)
    state = C.symbol_size(probed, 'fpl_card_size_probe')
    layout = {f: C.symbol_size(probed, f'fpl_off_{i}') - 1 for i, f in enumerate(C.FIELDS)}
    card = C.NATIVE / 'card.S'
    pr = ['BLOB_LEN=0x4', f'BLOCK_BYTES=0x{C.BLOCK_BYTES:X}', 'STATE_OFF=0x4'] + [f'{k}=0x1' for k in C.ENTRIES] + extra_defs
    c_base = symbols(card, pr)['c_base']
    blob_len = c_base + len(text.code); blob_len += -blob_len % 8
    state_off = (blob_len + 63) & ~63
    if state_off + state > C.BLOCK_BYTES: raise SystemExit('block too small')
    defs = [f'BLOB_LEN=0x{blob_len:X}', f'BLOCK_BYTES=0x{C.BLOCK_BYTES:X}', f'STATE_OFF=0x{state_off:X}'] + \
           [f'{k}=0x{text.functions[v]:X}' for k, v in C.ENTRIES.items()] + extra_defs
    launcher = assemble(card, defs)
    if symbols(card, defs)['c_base'] != c_base: raise SystemExit('card.S moved')
    blob = launcher[:c_base] + text.code
    blob += b'\0' * (blob_len - len(blob))
    return blob, dict(c_base=c_base, c_text=len(text.code), blob_len=blob_len, state_off=state_off,
                      state_bytes=state, block_bytes=C.BLOCK_BYTES, layout=layout,
                      entries={v: text.functions[v] for v in C.ENTRIES.values()})

STAGE2 = r'''
.syntax unified
.arm
.text
@ stage2 for the fp L echo loader: r0 = staging buffer (VBIN). Calls the lossless launcher (card.S entry,
@ the blob right after this stub, 8-aligned), then snapshots 1 KiB of the card state for mem save.
s2:
    push {r4, r5, r6, lr}
    adr  r4, blob
    blx  r4
    movw r1, #:lower16:FPL_MARK
    movt r1, #:upper16:FPL_MARK
    str  r0, [r1, #12]
    ldr  r4, [r1, #8]
    cmp  r4, #0
    beq  9f
    movw r5, #:lower16:SNAP
    movt r5, #:upper16:SNAP
    mov  r6, #256
1:  ldr  r2, [r4], #4
    str  r2, [r5], #4
    subs r6, r6, #1
    bne  1b
    ldr  r4, [r1, #8]
    movw r2, #:lower16:SNAP2_OFF
    movt r2, #:upper16:SNAP2_OFF
    add  r4, r4, r2
    mov  r6, #64
2:  ldr  r2, [r4], #4
    str  r2, [r5], #4
    subs r6, r6, #1
    bne  2b
9:  movw ip, #:lower16:0xC000E91C
    movt ip, #:upper16:0xC000E91C
    blx  ip
    pop  {r4, r5, r6, pc}
    .balign 8
blob:
'''

RESNAP = r"""
.syntax unified
.arm
.text
@ re-snapshot card state windows (TABLE: {offset, words}..., 0) into SNAP; run via the echo slot.
resnap:
    push {r4, r5, r6, r7, lr}
    movw r0, #:lower16:FPL_MARK
    movt r0, #:upper16:FPL_MARK
    ldr  r4, [r0, #8]
    cmp  r4, #0
    beq  9f
    movw r5, #:lower16:SNAP
    movt r5, #:upper16:SNAP
    movw r6, #:lower16:TABLE
    movt r6, #:upper16:TABLE
1:  ldr  r1, [r6], #4
    ldr  r2, [r6], #4
    cmp  r2, #0
    beq  9f
    cmp  r1, #0xC0000000            @ offsets are small; >= 0xC0000000 is an absolute address
    addlo r3, r4, r1
    blo  2f
    bic  r3, r1, #3
    tst  r1, #1                     @ bit0: dereference -- copy from *(addr)
    beq  2f
    ldr  r3, [r3]
    cmp  r3, #0
    addeq r5, r5, r2, lsl #2
    beq  1b
2:  ldr  r7, [r3], #4
    str  r7, [r5], #4
    subs r2, r2, #1
    bne  2b
    b    1b
9:  mov  r0, #0
    pop  {r4, r5, r6, r7, pc}
"""
RESNAP_AT = 0xC072EE80
TABLE_AT = 0xC072EF00
WINDOWS = [(0, 0x100), ('hold.arrivals', 0x40), ('flush.applied', 0x100), ('rec_menu_off', 0x80),
           ('record_diag.writer_calls', 0x40), ('observer_calls', 0x20)]
# jalur B (2026-11-30): engine timing per lane -- job/submit/finish/poll/gap/cycle sums, lanes_full, tile grid
WINDOWS_TIME = [(0, 0x100), ('hold.arrivals', 0x40), ('hold.dma_failed', 0x48), ('hold_b.held', 0x30),
                ('hold_b.dma_failed', 0x48), ('hold.job.tiles', 0x10), ('take_frames', 0x4), ('flush.applied', 0x20)]
WINDOWS_TAG = WINDOWS + [('tag_live', 0x60), ('hold_b.magic', 0x40), ('ABS', 0xC358E9D8, 0x20), ('DEREF', 0xC358E9E8, 0x200)]

STAGE2_MERGE = r"""
.syntax unified
.arm
.text
@ stage2 (merged card): apply a mem-set patch list in two phases (cave first, then the rest -- hooks go live
@ only after the code they jump to is in memory), syncing caches after each, then run the lossless launcher.
s2:
#if POFF
    push {r4, r5, r6, r7, r8, r9, r10, r11, ip, lr}
    mov  r11, sp
    bic  sp, sp, #7
    @ 2026-12-08 power-off restore, ported from bei's loader v2 (fpSup HOOKS_AT_POWER_OFF.md / stage2.S lh_*):
    @ the power switch is a WARM restart -- the patched image + cave survive, the heap (lossless block, gyro pool)
    @ does not, so a hook left armed jumps into somebody else's memory on the next boot (the 2nd-power-on freeze).
    @ JTAB = { firmware address, its STOCK word (from the 3.02 image, by the builder) }..., 0: every word outside
    @ the cave this card changes + the lossless and gyro hook sites armed at run time. A callback registered with
    @ XC_PowerOffMgr (both lists) writes JTAB back at power-off. The same table is written once here first, so
    @ whatever a missed power-off left (frozen camera, battery pulled) is repaired before anything is placed.
    adr  r4, tab1
    movw r0, #:lower16:(TABBYTES)
    movt r0, #:upper16:(TABBYTES)
    add  r8, r4, r0                 @ r8 = JTAB
    adr  r3, poff_setup                @ adr+blx: clang emits a relocation for a local bl
    blx  r3
    cmp  r0, #0
    beq  99f                        @ no journal / no registration: place nothing, the camera stays stock
    mov  r0, r8
    adr  r3, jrestore                @ adr+blx: clang emits a relocation for a local bl
    blx  r3                   @ repair: every journaled word back to stock now
    adr  r4, tab1
#else
    push {r4, r5, r6, lr}
    adr  r4, tab1
#endif
    ldr  r5, n1
1:  cmp  r5, #0
    beq  2f
    ldr  r0, [r4], #4
    ldr  r1, [r4], #4
    str  r1, [r0]
    sub  r5, r5, #1
    b    1b
2:
    movw ip, #:lower16:0xC000E91C
    movt ip, #:upper16:0xC000E91C
    blx  ip
    movw ip, #:lower16:0xC000EABC
    movt ip, #:upper16:0xC000EABC
    blx  ip
    ldr  r5, n2
3:  cmp  r5, #0
    beq  4f
    ldr  r0, [r4], #4
    ldr  r1, [r4], #4
    str  r1, [r0]
    sub  r5, r5, #1
    b    3b
4:
    movw ip, #:lower16:0xC000E91C
    movt ip, #:upper16:0xC000E91C
    blx  ip
    movw ip, #:lower16:0xC000EABC
    movt ip, #:upper16:0xC000EABC
    blx  ip
#if POFF
    movw r0, #:lower16:(JBYTES)
    movt r0, #:upper16:(JBYTES)
    add  r4, r4, r0                 @ skip JTAB
#endif
    add  r4, r4, #7                 @ the launcher follows the tables, 8-aligned
    bic  r4, r4, #7
    blx  r4
#if GYRO_OFF
    mov  r6, r0                     @ gyro (2026-12-04): bei's fpGyroSup gsup_launch rides behind the
    movw r5, #:lower16:GYRO_OFF     @ lossless blob, 8-aligned; it takes its own pool + 0x20 B of cave
    movt r5, #:upper16:GYRO_OFF
    add  r5, r4, r5
    blx  r5
    mov  r0, r6
#endif
#if POFF
99: mov  sp, r11
    pop  {r4, r5, r6, r7, r8, r9, r10, r11, ip, pc}

@ r0 = JTAB: write every {address, word} back, then make it visible to fetch. Same loop as unhook.
jrestore:
    push {r4, lr}
    mov  r4, r0
1:  ldr  r0, [r4], #4
    cmp  r0, #0
    beq  2f
    ldr  r1, [r4], #4
    str  r1, [r0]
    b    1b
2:  movw r3, #:lower16:0xC000E91C
    movt r3, #:upper16:0xC000E91C
    blx  r3
    movw r3, #:lower16:0xC000EABC
    movt r3, #:upper16:0xC000EABC
    blx  r3
    pop  {r4, pc}

@ Block X (allocator, class 0 USER, never freed; still valid at power-off):
@   X+0 X-8 (vtable: the manager calls [vtbl+0xC] = [X+4])   X+4 X+12 (routine)   X+8 JTAB copy
@   X+12 unhook, copied   then the JTAB copy.   r8 = JTAB source. Returns r0 = 1 registered in both lists, else 0.
poff_setup:
    push {r4, r5, r6, r7, r8, lr}
    sub  sp, sp, #16                @ allocator descriptor (8-aligned: 6 regs pushed + 16)
    mov  r0, sp
    mov  r1, #0
    adr  r2, unhook
    adr  r3, unhook_end
    sub  r2, r3, r2                 @ routine bytes
    movw r3, #:lower16:(12 + JBYTES)
    movt r3, #:upper16:(12 + JBYTES)
    add  r2, r2, r3                 @ + header + JTAB
    mov  r3, #0
    movw ip, #:lower16:0xC001D740   @ H_GET (desc, class, size, 0)
    movt ip, #:upper16:0xC001D740
    blx  ip
    mov  r0, sp
    movw ip, #:lower16:0xC001D7F0   @ H_ADDR (desc) -> address
    movt ip, #:upper16:0xC001D7F0
    blx  ip
    add  sp, sp, #16
    movs r4, r0
    beq  8f
    tst  r4, #3
    bne  8f
    sub  r1, r4, #8
    str  r1, [r4]
    add  r1, r4, #12
    str  r1, [r4, #4]
    adr  r0, unhook
    adr  r2, unhook_end
1:  ldr  r3, [r0], #4
    str  r3, [r1], #4
    cmp  r0, r2
    blo  1b
    str  r1, [r4, #8]               @ the JTAB copy follows the routine
    mov  r0, r8
    movw r2, #:lower16:(JBYTES)
    movt r2, #:upper16:(JBYTES)
2:  ldr  r3, [r0], #4
    str  r3, [r1], #4
    subs r2, r2, #4
    bne  2b
    movw r3, #:lower16:0xC000E91C
    movt r3, #:upper16:0xC000E91C
    blx  r3
    movw r3, #:lower16:0xC000EABC
    movt r3, #:upper16:0xC000EABC
    blx  r3
    movw r3, #:lower16:POFF_MGR
    movt r3, #:upper16:POFF_MGR
    blx  r3
    cmp  r0, #0
    beq  8f
    mov  r1, r4
    mov  r2, #0                     @ the ordinary list
    movw r3, #:lower16:POFF_ADD
    movt r3, #:upper16:POFF_ADD
    blx  r3
    cmp  r0, #0
    beq  8f
    movw r3, #:lower16:POFF_MGR
    movt r3, #:upper16:POFF_MGR
    blx  r3
    cmp  r0, #0
    beq  8f
    mov  r1, r4
    mov  r2, #1                     @ the forced list (the manager's fast path runs only this one)
    movw r3, #:lower16:POFF_ADD
    movt r3, #:upper16:POFF_ADD
    blx  r3
    cmp  r0, #0
    beq  8f
    movw r3, #:lower16:POFF_SEEN    @ diag: the block, for a later mem save
    movt r3, #:upper16:POFF_SEEN
    str  r4, [r3]
    mov  r0, #1
    pop  {r4, r5, r6, r7, r8, pc}
8:  mov  r0, #0
    pop  {r4, r5, r6, r7, r8, pc}

@ The power-off routine, copied into X and run from there as vtbl[+0xC](X, reason), maybe twice (both lists):
@ position-independent, no literal pool. Writes JTAB back, then cleans/invalidates the caches.
unhook:
    push {r4, r5, r6, lr}
    mov  r6, sp
    bic  sp, sp, #7
    ldr  r4, [r0, #8]
1:  ldr  r0, [r4], #4
    cmp  r0, #0
    beq  2f
    ldr  r1, [r4], #4
    str  r1, [r0]
    b    1b
2:  movw r3, #:lower16:0xC000E91C
    movt r3, #:upper16:0xC000E91C
    blx  r3
    movw r3, #:lower16:0xC000EABC
    movt r3, #:upper16:0xC000EABC
    blx  r3
    mov  sp, r6
    pop  {r4, r5, r6, pc}
unhook_end:
    .balign 4
#else
    pop  {r4, r5, r6, pc}
#endif
n1: .word N1
n2: .word N2
tab1:
"""

# Power-off restore (bei's loader v2 rule: every firmware word a card changes is stock again at power-off).
# fp L 3.02 addresses by sigmatch from fp 5.02 (0xC0023A98 / 0xC0024118, delta -0xE0, 24/24).
POFF_MGR = 0xC00239B8           # () -> XC_PowerOffMgr
POFF_ADD = 0xC0024038           # (mgr, obj, forced) -> 1 registered
POFF_SEEN = 0xC072EFA8          # diag: the callback block once registered (loader MARK area +0x28)
LL_SITES = [0xC03A35E0, 0xC038C208, 0xC0398FA0, 0xC03A56A8, 0xC05BD084, 0xC05BD080, 0xC05B9B64, 0xC05B9F8C,
            0xC05BF070, 0xC05BEEF0, 0xC038BF20, 0xC037E110]     # src/lossless/native/card.S SITE_* (armed at run time)
GYRO_SITES = [0xC0055948, 0xC03792D0, 0xC038C69C, 0xC0509730]   # gyro_fpl imu_stream_deploy.PRODUCERS sites

def journal_list(rest, gyro):
    """{address, stock word} for every word outside the cave the card changes + the run-time hook sites."""
    fw = (HERE.parent / 'fpl_302_unpacked_c0000000.bin').read_bytes()
    seen, out = set(), []
    for a in [a for a, _ in rest] + LL_SITES + (GYRO_SITES if gyro else []):
        if a in seen: continue
        assert a % 4 == 0 and 0xC0000000 <= a < 0xC0000000 + len(fw) and not (0xC0720000 <= a < 0xC0730000), hex(a)
        seen.add(a); out.append((a, struct.unpack_from('<I', fw, a - 0xC0000000)[0]))
    return out

def patch_list(path):
    import re
    keep, cave, rest = [], [], []
    for l in open(path).read().splitlines():
        m = re.match(r'mem set 0x([0-9a-fA-F]+) 0x([0-9a-fA-F]+)\s*$', l.strip())
        if m:
            a, v = int(m[1], 16), int(m[2], 16)
            (cave if 0xC0720000 <= a < 0xC0730000 else rest).append((a, v))
        elif l.strip():
            keep.append(l.strip())
    return keep, cave, rest

def asm_text(src, defs):
    with tempfile.TemporaryDirectory() as t:
        s = pathlib.Path(t) / 's.S'; s.write_text(src); o = pathlib.Path(t) / 's.o'
        subprocess.run(['clang', '-x', 'assembler-with-cpp', '-target', 'armv7a-none-eabi', '-c', '-o', str(o), str(s)] +
                       [f'-D{d}' for d in defs], check=True)
        return elf_text_raw(o.read_bytes())

def elf_text_raw(e):
    shoff = struct.unpack_from('<I', e, 0x20)[0]; shentsize, shnum, shstrndx = struct.unpack_from('<HHH', e, 0x2E)
    secs = [struct.unpack_from('<10I', e, shoff + i * shentsize) for i in range(shnum)]
    st = secs[shstrndx]; name = lambda s: e[st[4] + s[0]:e.index(b'\0', st[4] + s[0])].decode()
    assert not any(name(s).startswith('.rel') and s[5] for s in secs), 'relocations'
    t = [s for s in secs if name(s) == '.text'][0]; return e[t[4]:t[4] + t[5]]

def main():
    global BIN_NAME
    if '--bin' in sys.argv:            # payload file name on the SD root (8.3), e.g. FPX.BIN for the public release
        BIN_NAME = sys.argv[sys.argv.index('--bin') + 1].upper()
        assert len(BIN_NAME.split('.')[0]) <= 8 and BIN_NAME.endswith('.BIN'), 'payload name must be 8.3 .BIN'
    if '--only12' in sys.argv: C.CFLAGS.append('-DFPL_ONLY_12BIT')
    if '--ll10' in sys.argv: C.CFLAGS.append('-DFPL_ALSO_10BIT')   # with --only12: 10 bit LL + 12 bit LL
    out = pathlib.Path(sys.argv[1]); noarm = '--noarm' in sys.argv; on = '--switch-on' in sys.argv
    extra = [f'FPL_MARK=0x{FPL_MARK:X}'] + (['FPL_NOARM=1'] if noarm else [])
    with tempfile.TemporaryDirectory() as t:
        blob, facts = build_blob(pathlib.Path(t), extra)
    snap2 = (facts['layout']['hold_init_failed'] - 8) & ~3
    og = sys.argv[sys.argv.index('--og') + 1] if '--og' in sys.argv else None
    gyro = gyro_blob() if '--gyro' in sys.argv else b''
    if gyro:
        facts['gyro'] = dict(blob=len(gyro), gyro_off=len(blob))
    if og or gyro:
        keep, cave, rest = patch_list(og) if og else ([], [], [])
        tab = b''.join(struct.pack('<II', a, v) for a, v in cave + rest)
        poff = '--poff' in sys.argv     # 2026-12-08: bei's power-off restore (2nd power-on freeze fix)
        assert not (poff and '--warmskip' in sys.argv), '--poff and --warmskip exclude each other'
        defs = [f'N1={len(cave)}', f'N2={len(rest)}', f'GYRO_OFF=0x{len(blob) if gyro else 0:X}']
        jtab = b''
        if poff:
            jl = journal_list(rest, bool(gyro))
            jtab = b''.join(struct.pack('<II', a, v) for a, v in jl) + struct.pack('<II', 0, 0)
            defs += ['POFF=1', f'TABBYTES=0x{len(tab):X}', f'JBYTES=0x{len(jtab):X}', f'POFF_MGR=0x{POFF_MGR:X}',
                     f'POFF_ADD=0x{POFF_ADD:X}', f'POFF_SEEN=0x{POFF_SEEN:X}']
            facts['poff'] = dict(entries=len(jl), jbytes=len(jtab), sites=len(LL_SITES) + (len(GYRO_SITES) if gyro else 0))
        code = asm_text(STAGE2_MERGE, defs)
        s2 = code + tab + jtab
        s2 += b'\0' * (-len(s2) % 8)
        if og: facts['og'] = dict(file=og, cave=len(cave), rest=len(rest), keep=keep)
    else:
        s2 = asm_text(STAGE2, [f'FPL_MARK=0x{FPL_MARK:X}', f'SNAP=0x{SNAP:X}', f'SNAP2_OFF=0x{snap2:X}'])
    facts['snap2_off'] = snap2
    assert len(s2) % 8 == 0
    assert len(blob) % 8 == 0
    sec = s2 + blob + gyro
    sec += b'\0' * (-len(sec) % 8)
    # VBIN: header 16 + table 8 = 24 -> section data at +24; card.S needs nothing aligned in staging,
    # but keep the blob 8-aligned: pad the table so data starts at +32? data offset is fixed by the loader
    # (buf + 16 + 8*count), so with count=1 it is +24: make s2 start 8-aligned by using count=2 (dummy).
    vbin = struct.pack('<4sIII', b'VBIN', 2, 0, len(sec)) + struct.pack('<2I', 0, len(sec)) + struct.pack('<2I', 0, 0) + sec
    assert (16 + 8 * 2) % 8 == 0
    if len(vbin) > READLEN: raise SystemExit(f'VBIN {len(vbin)} > read cap {READLEN}')
    vbin += b'\0' * (-len(vbin) % 0x1000)
    out.mkdir(parents=True, exist_ok=True)
    (out / BIN_NAME).write_bytes(vbin)
    # loader with bigger pool/read cap
    sys.path.insert(0, str(HERE))
    warm = '--warmskip' in sys.argv     # 2026-12-08: skip the load on a warm start (2nd power-on freeze fix)
    ldr = loader_bytes(warm, bool(gyro))
    assert LOADER_BASE + len(ldr) <= GYRO_POOL_PTR, hex(LOADER_BASE + len(ldr))
    L = []
    for a in range(LOADER_MARK, 0xC072F000, 4): L.append(f'mem set 0x{a:08X} 0x00000000')
    L.append(f'mem set 0x{CAVE_BUMP_WORD:08X} 0x{CAVE_BLOCK:08X}')
    if gyro and not warm: L.append(f'mem set 0x{GYRO_POOL_PTR:08X} 0x00000000')   # with --warmskip the loader does it (cold start only)   # gsup_launch: 0 = ask the allocator
    if on: L.append(f'mem set 0x{SWITCH:08X} 0x53534F4C')
    for i in range(0, len(ldr), 4): L.append(f'mem set 0x{LOADER_BASE + i:08X} 0x{struct.unpack_from("<I", ldr, i)[0]:08X}')
    L += ['mem set 0xC0BD2544 0xC000E91C', 'echo', 'mem set 0xC0BD2544 0xC000EABC', 'echo',
          f'mem set 0xC0BD2544 0x{LOADER_BASE:08X}', 'echo', 'mem set 0xC0BD2544 0xC03D9BB8', 'echo',
          'mem save \\LL1.BIN 0xC072EF80,,0x80', 'mem save \\LLSTATE.BIN 0xC072F000,,0x500',
          f'mem save \\LLCAVE.BIN 0x{CAVE_BUMP_WORD:08X},,0x4', f'mem save \\LLVEN.BIN 0x{CAVE_BLOCK:08X},,0x70']
    watch = int(sys.argv[sys.argv.index('--watch') + 1]) if '--watch' in sys.argv else 0
    if watch:
        lay = facts['layout']; tab = []; total = 0
        wins = WINDOWS_TAG if '--tagdiag' in sys.argv else WINDOWS_TIME if '--timediag' in sys.argv else WINDOWS
        for ent in wins:
            if ent[0] == 'ABS': off, n = ent[1], ent[2]     # absolute (top bit set, bit30 clear)
            elif ent[0] == 'DEREF': off, n = ent[1] | 1, ent[2]
            else:
                w, n = ent; off = (w if isinstance(w, int) else lay[w] - 8) & ~3
            tab += [off, n // 4]; total += n
        assert total <= 0x800
        tab += [0, 0]
        rs = asm_text(RESNAP, [f'FPL_MARK=0x{FPL_MARK:X}', f'SNAP=0x{SNAP:X}', f'TABLE=0x{TABLE_AT:X}'])
        assert RESNAP_AT + len(rs) <= TABLE_AT and TABLE_AT + 4 * len(tab) <= LOADER_MARK
        W = [f'mem set 0x{RESNAP_AT + i:08X} 0x{struct.unpack_from("<I", rs, i)[0]:08X}' for i in range(0, len(rs), 4)]
        W += [f'mem set 0x{TABLE_AT + 4 * i:08X} 0x{v:08X}' for i, v in enumerate(tab)]
        call = ['mem set 0xC0BD2544 0xC000E91C', 'echo', 'mem set 0xC0BD2544 0xC000EABC', 'echo',
                f'mem set 0xC0BD2544 0x{RESNAP_AT:08X}', 'echo', 'mem set 0xC0BD2544 0xC03D9BB8', 'echo']
        L = L[:-4] + W + L[-4:]          # code before the saves
        L += call + [f'mem save \\LLBOOT.BIN 0x{SNAP:08X},,0x{total:X}', f'ctrl sleep {watch * 1000}'] + \
             call + [f'mem save \\LLREC.BIN 0x{SNAP:08X},,0x{total:X}', 'mem save \\LL2.BIN 0xC072EF80,,0x80']
        facts['windows'] = [list(map(str, e)) for e in wins]
    if '--clean' in sys.argv:
        L = [x for x in L if not x.startswith('mem save')]
        L = [x for x in L if not (x.startswith('mem set 0xC072EF') and x.endswith(' 0x00000000'))]   # marker zeroing
    if og:
        L = facts['og']['keep'] + L
    if gyro and '--gyrodiag' in sys.argv:   # ~2.5 min after boot: pool ptr, cave bump, both veneer blocks
        L += ['ctrl sleep 150000', r'mem save \GYPOOL.BIN 0xC072EDF8,,0x8', r'mem save \GYCAVE.BIN 0xC072E060,,0x4',
              r'mem save \GYVEN.BIN 0xC072EE00,,0xA0', r'mem save \GYMARK.BIN 0xC072EFE0,,0x20']
    (out / 'AutoRun.txt').write_text('\n'.join(L) + '\n')
    facts2 = {k: v for k, v in facts.items() if k != 'layout'}
    facts2.update(noarm=noarm, switch_on=on, vbin_bytes=len(vbin), sha256=hashlib.sha256(vbin).hexdigest(),
                  lines=len(L), fpl_mark=hex(FPL_MARK), snap=hex(SNAP))
    (out / 'build.json').write_text(json.dumps(facts2, indent=1))
    (out / 'layout.json').write_text(json.dumps(facts['layout'], indent=1))
    print(json.dumps(facts2, indent=1))

GYRO_POOL_PTR = 0xC072EDF8     # gyro_fpl/gsup_launch.S POOL_PTR

def gyro_blob():
    """gyro_fpl gcsv edition: gsup_launch + writer, one position-independent blob (same bytes as card 171)."""
    g = str(HERE.parent / 'gyro_fpl')
    if g not in sys.path: sys.path.insert(0, g)
    import build_base_card as BB
    b, _ = BB.launch('gcsv')
    return b + b'\0' * (-len(b) % 8)

def loader_bytes(warm=False, gyro=False):
    src = (HERE / 'loader_echo_fpl.S').read_text()
    src = src.replace('.equ READLEN, 0x8000', f'.equ READLEN, 0x{READLEN:X}')
    src = src.replace('mov  r2, #0x10000', f'LDA  r2, 0x{POOL_BYTES:X}')
    defs = [f'MARK=0x{LOADER_MARK:X}', f'POOL_DESC=0x{POOL_DESC:X}', f'BIN_PATH="\\\\{BIN_NAME}"']
    if warm: defs += ['WARMSKIP=1'] + ([f'GYRO_PTR=0x{GYRO_POOL_PTR:X}'] if gyro else [])
    return asm_text(src, defs)

if __name__ == '__main__':
    main()
