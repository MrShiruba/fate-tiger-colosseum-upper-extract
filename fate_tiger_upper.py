#!/usr/bin/env python3
"""Fate/tiger colosseum Upper (PSP, ULJM05360) extraction toolkit.

Commands:
  list     List the files inside BUILDED.BND (with recovered names)
  extract  Extract and decompress every file, nested BNDs included
  names    Only recover the names and write them to a text file
  text     Dump the dialogue of .pac scripts (with voice file names)
  disasm   Disassemble .pac scripts
  all      extract, then text and disasm on the extracted script/ folder

Examples:
  python3 fate_tiger_upper.py extract PSP_GAME/USRDIR/BUILDED.BND
  python3 fate_tiger_upper.py extract BUILDED.BND -o extracted --eboot EBOOT_decrypted.BIN
  python3 fate_tiger_upper.py list BUILDED.BND > filelist.txt
"""
import argparse
import os
import sys
import time

from tools import bnd, names, pac_disasm, pac_text, tzip

# Files worth scanning for path strings: tables, scripts, unknown binaries.
MINE_EXTS = {"", "pac", "dat", "bin"}
MINE_MAX = 4 << 20


def build_index(bnd_path, eboot=None, extra=(), verbose=True):
    f = open(bnd_path, "rb")
    t = time.time()
    top = bnd.load(f)
    entries = list(bnd.iter_entries(top))
    if verbose:
        print("%d files (%d nested BND) indexed in %.1fs"
              % (len(entries), sum(1 for e in entries if e.nested is not None), time.time() - t))

    r = names.Resolver(entries)
    n = r.add_file(names.BUILTIN, "built-in")
    if verbose:
        print("built-in name list: %d names" % n)
    for p in extra:
        n = r.add_file(p)
        if verbose:
            print("%s: %d names" % (p, n))
    if eboot:
        with open(eboot, "rb") as e:
            n = r.add_strings("EBOOT", e.read())
        if verbose:
            print("EBOOT: %d names" % n)
    t = time.time()
    r.solve(verbose)

    # The game's own tables and scripts name many more files: each one is a source.
    scanned = 0
    for e in entries:
        if e.ext in MINE_EXTS and e.nested is None and e.size <= MINE_MAX:
            try:
                scanned += r.add_strings(e.name or "file %08x" % e.hash, e.read()) > 0
            except Exception as x:
                print("  ! %08x: %s" % (e.hash, x), file=sys.stderr)
    if verbose:
        print("tables/scripts holding file names: %d" % scanned)
    r.solve(verbose)

    # Unnamed pictures often still carry their source file's name (GimConv metadata).
    gims = set()
    for e in entries:
        if e.name is None and e.ext == "gim":
            try:
                g = names.gim_source_name(e.read())
            except Exception:
                g = None
            if g:
                gims.add(g)
    for g in gims:
        r.add("GIM metadata", g)
    if gims:
        r.solve(verbose)
    n = r.name_inside_unknown(sorted(gims))
    if verbose and n:
        print("  names: +%d inside unnamed archives (their folder is still unknown)" % n)
    names.unify_case(entries, r)
    if verbose:
        named = sum(1 for e in entries if e.name or e.partial)
        print("names recovered: %d / %d (%.1f%%) in %.0fs"
              % (named, len(entries), 100.0 * named / max(1, len(entries)), time.time() - t))
    return f, top, entries, r


def out_path(e):
    return e.name if e.name else names.fallback_name(e)


def write_name_list(entries, r, path):
    with open(path, "w", encoding="utf-8") as o:
        o.write("# crc32    parent    path    # where the name comes from (source @ folder)\n")
        o.write("# crc32 = crc32 of /prj/tigeru/data/builded/<path> in lower case;"
                " parent = the nested BND holding the file (-------- = top level)\n")
        # tables mined before they had a name are called "file <hash>": show their name
        label = {"file %08x" % e.hash: e.name for e in entries if e.name}
        for e in sorted(entries, key=lambda e: out_path(e).lower()):
            how = r.method.get(id(e), "unnamed")
            src, sep, base = how.partition(" @ ")
            how = label.get(src, src) + sep + base
            o.write("%08x %s %s   # %s\n" % (
                e.hash, "%08x" % e.parent.hash if e.parent is not None else "--------",
                out_path(e), how))


def write_rejected(entries, r, path):
    """Guesses that hit a file but were turned down as possible CRC collisions."""
    label = {"file %08x" % e.hash: e.name for e in entries if e.name}
    named = {e.hash for e in entries if e.name or e.partial}
    with open(path, "w", encoding="utf-8") as o:
        o.write("# Groups of guesses that matched hashes but were not trusted (see docs/formats.md).\n")
        o.write("# hits/tried  source @ folder [sub-folder]: matching paths still unnamed\n")
        for key, k, paths in r.rejected:
            left = [p for p in paths if names.path_hash(p) not in named]
            if not left:
                continue
            src = label.get(key[0], key[0]) if isinstance(key[0], str) else str(key[0])
            where = " @ %s [%s]" % (key[1] or "/", key[2]) if len(key) >= 3 and isinstance(key[1], str) else ""
            o.write("%d/%d  %s%s: %s\n" % (len(paths), k, src, where, " ".join(left[:20])))


def cmd_list(a):
    f, top, entries, r = build_index(a.bnd, a.eboot, a.names, verbose=False)
    print("# crc32    offset      size   Z=TZIP  path")
    for e in sorted(entries, key=lambda e: out_path(e).lower()):
        print("%08x 0x%08x %10d %s %s" % (e.hash, e.offset, e.size,
                                          "Z" if e.compressed else " ", out_path(e)))


def cmd_names(a):
    f, top, entries, r = build_index(a.bnd, a.eboot, a.names)
    write_name_list(entries, r, a.output)
    print("written to %s" % a.output)


def _extract_one(job):
    """Worker: (bnd_path, offset, size, compressed, keep_compressed, dst)."""
    path, offset, size, compressed, keep, dst = job
    try:
        with open(path, "rb") as f:
            f.seek(offset)
            data = f.read(size)
        if compressed and not keep:
            data = tzip.decompress(data)
        os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
        with open(dst, "wb") as o:
            o.write(data)
        return None
    except Exception as x:
        return "%s: %s" % (dst, x)


def cmd_extract(a):
    f, top, entries, r = build_index(a.bnd, a.eboot, a.names)
    os.makedirs(a.output, exist_ok=True)
    t = time.time()
    jobs, local = [], []
    for e in entries:
        if e.nested is not None and a.drop_nested:
            continue
        dst = os.path.join(a.output, *names.safe_parts(out_path(e)))
        if e.source is f:
            jobs.append((a.bnd, e.offset, e.size, e.compressed, a.keep_compressed, dst))
        else:                      # inside a compressed nested BND: only in memory
            local.append((e, dst))
    errors = []
    for e, dst in local:
        try:
            data = e.read_raw()
            if e.compressed and not a.keep_compressed:
                data = tzip.decompress(data)
            os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
            with open(dst, "wb") as o:
                o.write(data)
        except Exception as x:
            errors.append("%s: %s" % (dst, x))
    # biggest first, so the slow ones do not end up alone at the end
    jobs.sort(key=lambda j: -j[2])
    done = 0
    if a.jobs > 1:
        import multiprocessing
        with multiprocessing.Pool(a.jobs) as pool:
            for err in pool.imap_unordered(_extract_one, jobs, chunksize=8):
                done += 1
                if err:
                    errors.append(err)
                if done % 1000 == 0:
                    print("  %d / %d" % (done, len(jobs)))
    else:
        for job in jobs:
            err = _extract_one(job)
            done += 1
            if err:
                errors.append(err)
            if done % 1000 == 0:
                print("  %d / %d" % (done, len(jobs)))
    for err in errors:
        print("  ! " + err, file=sys.stderr)
    write_name_list(entries, r, os.path.join(a.output, "names_found.txt"))
    write_rejected(entries, r, os.path.join(a.output, "names_rejected.txt"))
    print("%d files extracted to %s in %.0fs (%d errors)"
          % (len(jobs) + len(local) - len(errors), a.output, time.time() - t, len(errors)))
    print("name list: %s" % os.path.join(a.output, "names_found.txt"))


def cmd_text(a):
    results, voices = pac_text.dump(a.source, a.output)
    print("voiceIdTable: %d voices" % voices)
    for name, n in sorted(results.items()):
        print("  %-36s %5d lines" % (name, n))
    print("%d scripts with dialogue -> %s" % (len(results), a.output))


def cmd_disasm(a):
    done = pac_disasm.dump(a.source, a.output)
    print("%d scripts disassembled -> %s" % (len(done), a.output))


def cmd_all(a):
    cmd_extract(a)
    script = os.path.join(a.output, "script")
    if os.path.isdir(script):
        a.source = script
        out = a.output
        a.output = os.path.join(out, "_text")
        cmd_text(a)
        a.output = os.path.join(out, "_disasm")
        cmd_disasm(a)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)

    def common(p):
        p.add_argument("bnd", help="PSP_GAME/USRDIR/BUILDED.BND")
        p.add_argument("--eboot", help="decrypted EBOOT.BIN, scanned for extra file names")
        p.add_argument("--names", action="append", default=[], metavar="FILE",
                       help="extra name list (one path per line), can be repeated")

    p = sub.add_parser("list", help="list the files inside the archive")
    common(p)
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("names", help="recover the names and write them to a text file")
    common(p)
    p.add_argument("-o", "--output", default="names_found.txt")
    p.set_defaults(func=cmd_names)

    p = sub.add_parser("extract", help="extract and decompress every file")
    common(p)
    p.add_argument("-o", "--output", default="extracted")
    p.add_argument("--keep-compressed", action="store_true",
                   help="write TZIP files as they are, without decompressing them")
    p.add_argument("--drop-nested", action="store_true",
                   help="do not write the nested .bnd files themselves, only their contents")
    p.add_argument("-j", "--jobs", type=int, default=os.cpu_count() or 1,
                   help="number of processes used to decompress (default: all cores)")
    p.set_defaults(func=cmd_extract)

    p = sub.add_parser("text", help="dump the dialogue of .pac scripts")
    p.add_argument("source", help="a .pac file or the extracted script/ folder")
    p.add_argument("-o", "--output", default="text")
    p.set_defaults(func=cmd_text)

    p = sub.add_parser("disasm", help="disassemble .pac scripts")
    p.add_argument("source", help="a .pac file or the extracted script/ folder")
    p.add_argument("-o", "--output", default="disasm")
    p.set_defaults(func=cmd_disasm)

    p = sub.add_parser("all", help="extract everything, then dump the dialogue and disassemble the scripts")
    common(p)
    p.add_argument("-o", "--output", default="extracted")
    p.add_argument("--keep-compressed", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--drop-nested", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("-j", "--jobs", type=int, default=os.cpu_count() or 1, help=argparse.SUPPRESS)
    p.set_defaults(func=cmd_all)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
