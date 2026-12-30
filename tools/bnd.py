"""BND archive reader for Fate/tiger colosseum Upper (PSP, ULJM05360).

Unlike the first game, Upper's BND has no name table: each entry only stores the
CRC-32 of its path. Names are recovered by tools/names.py. See docs/formats.md.
"""
import io
import os
import struct
import sys

from . import tzip

MAGIC = b"BND\0"
PREFIX = "/prj/tigeru/data/builded/"

# Content signature -> extension, used for unnamed files and to reject bad name guesses.
SIGNATURES = [
    (b"BND\0", "bnd"),
    (b"OMG.00.1PSP", "gmo"),
    (b"MIG.00.1PSP", "gim"),
    (b"PXG.00.1OMG", "gmp"),
    (b"RIFF", "at3"),
    (b"VAGp", "vag"),
    (b"PPHD", "phd"),
    (b"PSMF", "pmf"),
    (b"\x89PNG", "png"),
    (b"EFFECT2", "bin"),
    (b"COl\0", "col"),
    (b"PCL\0", "pcl"),
    (b"FNTL", "ftl"),
    (b"FMAP", "dat"),
]


def guess_ext(head):
    for sig, ext in SIGNATURES:
        if head.startswith(sig):
            return ext
    if len(head) >= 4 and head[0] == 0x25 and head[3] == 0:   # script marker "% GG OO 00"
        return "pac"
    return ""


class Entry:
    """One file of an archive. `offset` is absolute in the file that holds it."""
    __slots__ = ("hash", "offset", "size", "parent", "source", "head", "compressed",
                 "name", "nested", "partial")

    def __init__(self, h, offset, size, parent, source):
        self.hash, self.offset, self.size = h, offset, size
        self.parent = parent      # Entry of the nested BND holding it, None at top level
        self.source = source      # file object (or BytesIO for a compressed nested BND)
        self.head = b""           # first bytes of the decompressed contents
        self.compressed = False
        self.name = None          # recovered path, relative to /prj/tigeru/data/builded/
        self.nested = None        # list of child entries if this is a BND
        self.partial = None       # path inside an unnamed BND (folder unknown)

    def read_raw(self):
        self.source.seek(self.offset)
        data = self.source.read(self.size)
        if len(data) != self.size:
            raise IOError("truncated entry %08x (%d of %d bytes)" % (self.hash, len(data), self.size))
        return data

    def read(self):
        """Contents, decompressed if the file is TZIP."""
        data = self.read_raw()
        return tzip.decompress(data) if tzip.is_tzip(data) else data

    @property
    def ext(self):
        return guess_ext(self.head)

    def container_dir(self):
        """Folder every child path must start with (battle.bnd -> 'battle/')."""
        if self.name and self.name.lower().endswith(".bnd"):
            return self.name[:-4] + "/"
        return None


def _parse(source, base, parent, total_size, depth=0):
    source.seek(base)
    hdr = source.read(0x28)
    if hdr[:4] != MAGIC:
        raise ValueError("not a BND archive at 0x%x" % base)
    count = struct.unpack_from("<I", hdr, 0x20)[0]
    raw = source.read(16 * count)
    entries = []
    for i in range(count):
        h, _, off, size = struct.unpack_from("<4I", raw, 16 * i)
        e = Entry(h, base + off, size, parent, source)
        if e.offset + e.size > total_size:
            _missing[0] += 1
            continue
        source.seek(e.offset)
        first = source.read(min(size, 0x40))
        if tzip.is_tzip(first):
            e.compressed = True
            source.seek(e.offset)
            # The beginning of an aPLib stream is enough to read the signature.
            try:
                e.head = tzip.decompress_head(source.read(min(size, 0x400)), 16)
            except Exception:
                e.head = b""
        else:
            e.head = first[:16]
        entries.append(e)
        if e.head.startswith(MAGIC):
            if e.compressed:
                data = e.read()
                e.nested = _parse(io.BytesIO(data), 0, e, len(data), depth + 1)
            else:
                e.nested = _parse(source, e.offset, e, total_size, depth + 1)
    return entries


_missing = [0]


def load(f):
    """Parse an open BUILDED.BND. Returns the list of top-level entries."""
    f.seek(0, os.SEEK_END)
    total = f.tell()
    _missing[0] = 0
    top = _parse(f, 0, None, total)
    if _missing[0]:
        print("  ! %d entries point past the end of the file (incomplete copy of the BND?)"
              % _missing[0], file=sys.stderr)
    return top


def iter_entries(entries):
    for e in entries:
        yield e
        if e.nested:
            yield from iter_entries(e.nested)
