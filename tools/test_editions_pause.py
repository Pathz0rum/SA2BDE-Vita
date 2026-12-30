from unicorn import *
from unicorn.arm_const import *
from pathlib import Path
import struct


def run(d, main, custom, skip):
    u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    state = 0x10000000
    g = 0x20000000
    sp = 0x10015000
    for addr, size in [(0x130000, 0x10000), (0x3FB000, 0x1000), (0x2627000, 0x2000)]:
        u.mem_map(addr, size)
        u.mem_write(addr, bytes(d[addr : addr + size]))
    u.mem_map(state, 0x20000)
    u.mem_map(g, 0x3000000)
    u.mem_map(0x84F30000, 0x20000)
    u.mem_map(0x846D0000, 0x10000)
    u.mem_map(0x87050000, 0x10000)
    for addr in [0x201045C, 0x29334E4, 0x27C4168, 0x27C6878]:
        try:
            u.mem_map(addr & ~4095, 4096)
        except UcError:
            pass

    def wr(addr, v):
        u.mem_write(addr, struct.pack("<I", v))

    def rd(addr):
        return struct.unpack("<I", u.mem_read(addr, 4))[0]

    wr(state + 0x908, 0x8000)
    wr(g + 0x1934B06, skip)
    wr(g + 0x1A55808, 1)
    wr(g + 0x17472BC, 0)
    wr(g + 0x1933EB1, 0x602)
    wr(sp + 0xC, 4)
    wr(sp + 0x14, custom)
    wr(sp + 0x1C, 0x43D310)
    wr(sp + 0x24, g + 0x1933000)
    for j in range(6):
        wr(sp + 0x28 + j * 4, j)
        wr(g + 0x1A558C4 + j * 4, 100 + j)
    u.reg_write(UC_ARM_REG_SP, sp)
    for reg, v in [
        (UC_ARM_REG_R4, g if main else 4),
        (UC_ARM_REG_R5, state if main else custom),
        (UC_ARM_REG_R6, state),
        (UC_ARM_REG_R7, g),
        (UC_ARM_REG_R0, state),
        (UC_ARM_REG_R1, 0x440AD0),
        (UC_ARM_REG_R2, g + 0x1933000 if main else g),
        (UC_ARM_REG_R12, sp + 0x28),
    ]:
        u.reg_write(reg, v)
    visits = []

    def hook(u, a, size, user):
        if a in (0x13EFCE, 0x13F0BC):
            u.emu_stop()
        if a == 0x2627AA0:
            visits.append(u.reg_read(UC_ARM_REG_R1))
        if a in (0x13E880, 0x29334E4, 0x27C4168, 0x27C6878, 0x201045C):
            if a != 0x13E880:
                wr(state + 0x908, rd(state + 0x908) + 4)
            else:
                visits.append("custom")
            u.reg_write(UC_ARM_REG_PC, u.reg_read(UC_ARM_REG_LR))

    u.hook_add(UC_HOOK_CODE, hook)
    try:
        u.emu_start(0x13EF9D if main else 0x13F089, 0, count=4000)
    except Exception:
        print("pc", hex(u.reg_read(UC_ARM_REG_PC)))
        raise
    assert u.reg_read(UC_ARM_REG_PC) in (0x13EFCE, 0x13F0BC)
    assert rd(g + 0x1933EB1) == 0x602
    assert [rd(g + 0x1A558C4 + j * 4) for j in range(6)] == list(range(100, 106))
    return rd(state + 0x908) - 0x8000, visits


if __name__ == "__main__":
    import sys, zipfile, zlib

    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    with zipfile.ZipFile(sys.argv[1]) as z:
        for mode in ["de", "sa2", "settings"]:
            binary = z.read(mode + ".self")

            def segment(j):
                a, n = struct.unpack_from("<QQ", binary, 320 + 32 * j)
                return zlib.decompress(binary[a : a + n])

            data = segment(0)
            assert struct.unpack_from("<III", segment(2), 0x115698) == (
                0xA00,
                0x13B071,
                0x13EFC4,
            )
            for m, c, n in [
                (1, 0, 0),
                (0, 0, 0),
                (1, 1, 0),
                (0, 1, 0),
                (1, 0, 128),
                (1, 0, 64),
            ]:
                assert run(data, m, c, n) == (
                    4,
                    ["custom"] if c else [] if n == 128 else [0x440AD0],
                )
            print(mode, "passed")
