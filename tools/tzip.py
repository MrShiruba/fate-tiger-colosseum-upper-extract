"""TZIP decompression for Fate/tiger colosseum Upper (PSP, ULJM05360).

TZIP = "TZIP" + u32 uncompressed size + aPLib stream (no aPLib header).
Ported from the game's own depacker (EBOOT 0x08924328).
"""
import struct

MAGIC = b"TZIP"


def is_tzip(data):
    return data[:4] == MAGIC


def aplib_depack(src, pos=0, out_size=None):
    """aPLib decompression (raw stream, no header). Written with the bit reader
    inlined because this loop is where extraction spends its time."""
    dst = bytearray()
    append = dst.append
    limit = out_size if out_size is not None else 1 << 62
    append(src[pos])
    pos += 1
    tag = 0
    bits = 0
    lwm = 0
    r0 = 0
    while len(dst) < limit:
        # --- getbit
        if not bits:
            tag = src[pos]; pos += 1; bits = 8
        bits -= 1
        if not (tag >> bits) & 1:                       # 0: literal
            append(src[pos]); pos += 1
            lwm = 0
            continue
        if not bits:
            tag = src[pos]; pos += 1; bits = 8
        bits -= 1
        if not (tag >> bits) & 1:                       # 10: gamma match
            # offset gamma
            v = 1
            while True:
                if not bits:
                    tag = src[pos]; pos += 1; bits = 8
                bits -= 1
                v = (v << 1) | ((tag >> bits) & 1)
                if not bits:
                    tag = src[pos]; pos += 1; bits = 8
                bits -= 1
                if not (tag >> bits) & 1:
                    break
            if lwm == 0 and v == 2:
                off = r0
                extra = 0
            else:
                off = ((v - (3 if lwm == 0 else 2)) << 8) | src[pos]; pos += 1
                extra = (off >= 32000) + (off >= 1280) + (2 if off < 128 else 0)
                r0 = off
            # length gamma
            n = 1
            while True:
                if not bits:
                    tag = src[pos]; pos += 1; bits = 8
                bits -= 1
                n = (n << 1) | ((tag >> bits) & 1)
                if not bits:
                    tag = src[pos]; pos += 1; bits = 8
                bits -= 1
                if not (tag >> bits) & 1:
                    break
            n += extra
            lwm = 1
        else:
            if not bits:
                tag = src[pos]; pos += 1; bits = 8
            bits -= 1
            if not (tag >> bits) & 1:                   # 110: short match / end
                b = src[pos]; pos += 1
                off = b >> 1
                if not off:
                    break
                n = 2 + (b & 1)
                r0 = off
                lwm = 1
            else:                                       # 111: one byte, 4-bit offset
                off = 0
                for _ in range(4):
                    if not bits:
                        tag = src[pos]; pos += 1; bits = 8
                    bits -= 1
                    off = (off << 1) | ((tag >> bits) & 1)
                append(dst[-off] if off else 0)
                lwm = 0
                continue
        # --- copy n bytes from off back
        if off > len(dst) or off <= 0:
            raise ValueError("bad aPLib offset %d at %d" % (off, len(dst)))
        start = len(dst) - off
        if off >= n:
            dst += dst[start:start + n]
        else:                                           # overlapping: repeat pattern
            pat = dst[start:]
            q, r = divmod(n, off)
            dst += pat * q + pat[:r]
    return bytes(dst)


def decompress_head(data, n):
    """Decompress only the first `n` bytes (enough to read a file signature)."""
    try:
        return aplib_depack(data, 8, n)[:n]
    except IndexError:          # `data` was cut short on purpose
        return b""


def decompress(data):
    """Return the decompressed contents of a TZIP blob."""
    if data[:4] != MAGIC:
        raise ValueError("not a TZIP file")
    size = struct.unpack_from("<I", data, 4)[0]
    out = aplib_depack(data, 8, size)
    if len(out) != size:
        raise ValueError("TZIP size mismatch: got %d, expected %d" % (len(out), size))
    return out
