"""Name recovery for Upper's BND archives.

Each entry is keyed by crc32(lower("/prj/tigeru/data/builded/" + path)); the archive holds
no names, so they are guessed. A 32-bit hash is weak evidence on its own: with ~15 000
files, one random guess in ~290 000 hits some file. Worse, CRC-32 is linear: the hash of
"folder/file" only depends on the CRC state after "folder/", so one folder guess whose
state happens to equal a real folder's names that folder's whole contents wrongly.

So names are accepted by groups, never one guess at a time:

  * Candidates come from sources: the built-in list, each --names file, the EBOOT, and each
    table or script of the game. A source is a set of relative paths, used as they are.
  * A path of a source is tried under each "base": the root, then only folders that are
    already confirmed (never folders taken from the candidates themselves).
  * The hits of one (source, base) pair are kept only if there are enough of them: the
    threshold is the smallest count that random hits would reach with probability
    < 1% over every pair tried (Poisson). A real table under its real folder gives hundreds
    of hits; a wrong folder gives zero or one.
  * Variants of confirmed names (other character code, nearby numbers) are grouped by
    template in the same way.
  * Every hit must also fit the archive: a file inside a nested BND lives in that BND's
    folder (battle.bnd -> battle/...), and the extension agrees with the contents.
"""
import itertools
import math
import os
import re
import zlib

from .bnd import PREFIX, SIGNATURES

# A name with one of these extensions must have the matching signature...
STRICT = {ext for _, ext in SIGNATURES if ext not in ("bin", "dat", "ftl")}
# ...and contents with one of these signatures must carry that extension.
# (.pac is one-way: tables such as cmd_xxx.pac do not start with the script marker;
#  .ftl too: Upper's font/font_00.ftl is a bare UCS-2 -> glyph table with no FNTL header.)
STRICT_CONTENT = STRICT | {"pac", "ftl"}

ROOT_RE = re.compile(r"(?i)/?prj/tigeru?/data/builded/")
COMP_RE = re.compile(r"[A-Za-z0-9_\-]+")
FILE_RE = re.compile(r"[A-Za-z0-9_\-]+(?:\.[A-Za-z0-9_\-]+)*\.[A-Za-z0-9]{2,4}")
STR_RE = re.compile(rb"[A-Za-z0-9_./\\\-]{5,160}")
HERE = os.path.dirname(os.path.abspath(__file__))
BUILTIN = os.path.join(HERE, "names_upper.txt")

FALSE_GROUPS = 0.01     # accepted number of wrong groups, summed over a whole batch
CODE_RE = re.compile(r"(?<=[_\d/])([a-z]{3})(?=[_.\d/]|$)")
NUM_RE = re.compile(r"\d+")
NEAR = 20
ENT_RE = re.compile(r"(?<!\d)(\d{3})(_?)([a-z]{3})(?![a-z])")
SLOT_RE = re.compile(r"\d+|(?<![a-z])[a-z]{3}(?![a-z])")
PAT_CODES = ("unk", "sdw", "vse", "nnn")
PATTERN_MAX = 400000     # most combinations tried for one template
TOKEN_RE = re.compile(r"[0-9]+|[a-z]+|[A-Z]+|[^A-Za-z0-9]+")


def _tok_kind(t):
    if t.isdigit():
        return "d%d" % len(t)
    if t.isalpha():
        return "a"
    return t


def _is_slot(t):
    return (t.isdigit() and len(t) >= 2) or (t.isalpha() and len(t) >= 3)
MAX_BASE_DEPTH = 2      # relative names are joined under folders at most this deep
MIN_SHARE = 0.2         # share of a folder family that must exist under a joined folder


_CRC_T = []
for _i in range(256):
    _c = _i
    for _ in range(8):
        _c = (_c >> 1) ^ 0xEDB88320 if _c & 1 else _c >> 1
    _CRC_T.append(_c)
_CRC_TOP = {t >> 24: j for j, t in enumerate(_CRC_T)}


def crc_unappend(h, suffix):
    """CRC-32 of A, given CRC-32 of A + suffix (CRC-32 can be run backwards)."""
    reg = h ^ 0xFFFFFFFF
    for b in reversed(suffix):
        j = _CRC_TOP[reg >> 24]
        reg = (((reg ^ _CRC_T[j]) << 8) & 0xFFFFFFFF) | (j ^ b)
    return reg ^ 0xFFFFFFFF


GIM_SOURCE_RE = re.compile(rb"([A-Za-z0-9_\-]{1,40})\.(?:tm2|png|bmp|tga|psd|dds)\x00[^\x00]{0,40}\x00[^\x00]{0,40}\x00?[^\x00]{0,20}GimConv")


def gim_source_name(data):
    """GimConv keeps the source picture's name at the end of a .gim: num.tm2 -> num.gim."""
    m = GIM_SOURCE_RE.search(data[-512:])
    return m.group(1).decode("latin-1") + ".gim" if m else None


def path_hash(path):
    return zlib.crc32((PREFIX + path.lstrip("/")).lower().encode("latin-1"))


def normalize(text):
    """Return (clean relative path, had the root prefix), or (None, False)."""
    s = text.replace("\\", "/").strip()
    m = None
    for m in ROOT_RE.finditer(s):
        pass
    rooted = m is not None
    if m:
        s = s[m.end():]
    s = s.strip("/")
    if not s or len(s) > 150:
        return None, False
    parts = s.split("/")
    if not FILE_RE.fullmatch(parts[-1]):
        return None, False
    for p in parts[:-1]:
        if not COMP_RE.fullmatch(p):
            return None, False
    return s, rooted


def _ext(path):
    i = path.rfind(".")
    return path[i + 1:].lower() if i > path.rfind("/") else ""


def _plausible(entry, path):
    parent = entry.parent
    if parent is not None:
        d = parent.container_dir()
        if d is None or not path.lower().startswith(d.lower()):
            return False
    ext, content = _ext(path), entry.ext
    if ext in STRICT and content != ext:
        return False
    if content in STRICT_CONTENT and ext != content:
        return False
    return True


def _plausible_ext(entry, path):
    ext, content = _ext(path), entry.ext
    if ext in STRICT and content != ext:
        return False
    if content in STRICT_CONTENT and ext != content:
        return False
    return True


def _min_hits(lam, groups):
    """Smallest m with groups * P(Poisson(lam) >= m) < FALSE_GROUPS."""
    if lam <= 0:
        return 1
    term = math.exp(-lam)       # P(X = 0)
    cdf = term
    m = 1
    while groups * (1.0 - cdf) >= FALSE_GROUPS and m < 50:
        term *= lam / m         # P(X = m)
        cdf += term
        m += 1
        if 1.0 - cdf < 1e-15:   # float limit: tail now ~ term * lam / m
            if groups * term * lam / m < FALSE_GROUPS:
                break
    return m


class Resolver:
    def __init__(self, entries):
        self.entries = list(entries)
        self.by_hash = {}
        for e in self.entries:
            self.by_hash.setdefault(e.hash, []).append(e)
        self.sources = {}          # source name -> {lower path: path}
        self.full = {}             # source name -> lower paths known to be complete
        self.bases = {""}          # confirmed folders ("" = root)
        self.accepted = set()      # (source, base) pairs proven right
        self._tested = set()       # (source, base) pairs already tried
        self._tested_variants = set()
        self.method = {}           # id(entry) -> "source @ base"
        self._group_count = 0
        self.case_hints = set()
        self.proven = set()        # (source, base) pairs with an accepted sub-folder
        self.rejected = []         # groups turned down, for names_rejected.txt
        self._tested_patterns = set()
        self._pattern_groups = 0

    # ---- candidates -------------------------------------------------------
    def add(self, source, text):
        t = text.replace("\\", "/").strip()
        if t.endswith("/") and all(COMP_RE.fullmatch(c) for c in t.strip("/").split("/")):
            self.case_hints.add(t)          # a folder spelling ("interface/i009NetChr/")
            return False
        s, rooted = normalize(text)
        if s is None:
            return False
        frags = self.sources.setdefault(source, {})
        low = s.lower()
        if rooted:
            self.full.setdefault(source, set()).add(low)
        old = frags.get(low)
        if old is None or (old == low and s != low):   # keep the spelling with capitals
            frags[low] = s
        # a folder may itself be a nested archive: a/b/c.gmo -> a.bnd, a/b.bnd
        parts = s.split("/")
        for i in range(1, len(parts)):
            b = "/".join(parts[:i]) + ".bnd"
            frags.setdefault(b.lower(), b)
            if rooted:
                self.full[source].add(b.lower())
        return True

    def add_strings(self, source, data):
        n = 0
        for m in STR_RE.finditer(data):
            n += self.add(source, m.group().decode("latin-1"))
        return n

    def add_file(self, path, source=None):
        if not os.path.exists(path):
            return 0
        source = source or os.path.basename(path)
        n = 0
        with open(path, "rb") as f:
            raw = f.read()
        # PowerShell's ">" writes UTF-16; Notepad may add a UTF-8 BOM
        if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
            text = raw.decode("utf-16", errors="replace")
        elif raw[1:2] == b"\0" and raw[3:4] == b"\0":
            text = raw.decode("utf-16-le", errors="replace")
        else:
            text = raw.decode("utf-8-sig", errors="replace")
        if True:
            for line in text.splitlines():
                line = line.split("#", 1)[0].strip()
                if line:
                    # plain paths, "hash path" (names_found.txt), or the first game's
                    # "fate_tiger.py list" output: the path is the last column
                    n += self.add(source, line.split()[-1])
        return n

    # ---- accepting --------------------------------------------------------
    def _unnamed_count(self):
        return sum(1 for e in self.entries if e.name is None)

    def _name(self, e, path, how):
        e.name = path
        self.method[id(e)] = how
        parts = path.split("/")
        for i in range(1, len(parts)):
            self.bases.add("/".join(parts[:i]) + "/")
        if e.nested is not None:
            self.bases.add(path[:-4] + "/")
            return True
        return False

    def _hits(self, base, frags):
        """[(entry, path)] for the frags of one source under one base."""
        dcrc = zlib.crc32((PREFIX + base).lower().encode("latin-1"))
        get = self.by_hash.get
        out = []
        self._confirmed = 0
        for low, path in frags:
            es = get(zlib.crc32(low, dcrc))
            if es:
                full = base + path
                for e in es:
                    if e.name is None and _plausible(e, full):
                        out.append((e, full))
                    elif e.name is not None and e.name.lower() == full.lower():
                        # already named the same way by another source: this guess is right
                        self._confirmed += 1
        return out

    def _accept_groups(self, groups, total_groups, unnamed, label):
        """groups: [(key, k_tests, hits)]. Keep the groups with enough hits."""
        new = nested = 0
        claimed = {}
        rate = unnamed / 4294967296.0
        groups = [g if len(g) == 4 else g + (0,) for g in groups]
        ordered = sorted(groups, key=lambda g: -(len(g[2]) + g[3]))
        # Folders where a table is already confirmed by names found elsewhere count as
        # proven for that table, even when nothing is left to name there.
        for key, k, hits, confirmed in ordered:
            if not hits and confirmed and len(key) >= 3 and key[0] not in ("variant", "pattern") \
                    and key[1] != "" and confirmed >= _min_hits(k * rate, total_groups) \
                    and (not key[2] or confirmed >= MIN_SHARE * k):
                self.proven.add((key[0], key[1]))
        for key, k, hits, confirmed in ordered:
            if not hits:
                continue
            # Matches that other sources already named the same way count as support:
            # a table whose other entries are all named already still proves its folder.
            support = len(hits) + confirmed
            proven = len(key) >= 3 and key[0] not in ("variant", "pattern") and key[1] != "" \
                and (key[0], key[1]) in self.proven
            if key not in self.accepted and proven:
                # This table was already proven right under this folder (another of its
                # sub-folders was accepted): its other hits there are only exposed to
                # chance collisions (~k * unnamed / 2^32 in total, ~1e-4), not to a wrong
                # folder. Keeps sub-folders where most listed files were cut from the game.
                self.accepted.add(key)
            if key not in self.accepted:
                if support < _min_hits(k * rate, total_groups):
                    # A file inside a named nested BND can only be hit by a path in that
                    # BND's folder, among its few unnamed files: chance hits there are
                    # ~1e-9 per guess, so such hits stand on their own.
                    self.rejected.append((key, k, [p for _, p in hits]))
                    for e, path in hits:
                        if e.parent is not None and e.name is None and id(e) not in claimed:
                            claimed[id(e)] = True
                            nested += self._name(e, path, label(key) + " (in its BND)")
                            new += 1
                    continue
                # A single CRC collision between two regular name families (voice
                # files...) spreads to the other members by linearity: such false
                # families only cover a few of the candidates. A real folder holds
                # most of them.
                if key[0] not in ("variant", "pattern") and key[1] != "" and key[2] and support < MIN_SHARE * k:
                    self.rejected.append((key, k, [p for _, p in hits]))
                    continue
                self.accepted.add(key)
            if len(key) >= 3 and key[0] not in ("variant", "pattern") and key[1] != "":
                self.proven.add((key[0], key[1]))
            for e, path in hits:
                if e.name is None and id(e) not in claimed:
                    claimed[id(e)] = True
                    nested += self._name(e, path, label(key))
                    new += 1
        return new, nested

    # ---- solving ----------------------------------------------------------
    def _round(self):
        """Try every (source, base) pair not tried yet. Returns (new names, new nested)."""
        # Complete paths are only tried as they are, and other paths only under shallow
        # folders: every extra folder tried is another chance of a CRC collision.
        top = {b.lower() for b in self.bases if b.count("/") == 1}
        enc, rel = {}, {}
        for s, fr in self.sources.items():
            full = self.full.get(s, ())
            fams = {}
            for low, p in fr.items():
                fam = p.rsplit("/", 1)[0] + "/" if "/" in p else ""
                item = (low.encode("latin-1"), p)
                fams.setdefault(fam, ([], []))[0].append(item)
                if low not in full and p.split("/")[0].lower() + "/" not in top:
                    fams[fam][1].append(item)
            enc[s] = fams
        pairs = [(s, b) for s in self.sources for b in self.bases
                 if b.count("/") <= MAX_BASE_DEPTH and (s, b) not in self._tested]
        if not pairs:
            return 0, 0
        unnamed = self._unnamed_count()
        groups = []
        for s, b in pairs:
            self._tested.add((s, b))
            if b == "":                 # as they are: the whole source is one group
                frags = [x for every, _ in enc[s].values() for x in every]
                hits = self._hits(b, frags)
                groups.append(((s, b, ""), len(frags), hits, self._confirmed))
                continue
            for fam, (_, relative) in enc[s].items():
                if relative:
                    hits = self._hits(b, relative)
                    groups.append(((s, b, fam), len(relative), hits, self._confirmed))
        self._group_count += len(groups)
        return self._accept_groups(groups, self._group_count, unnamed,
                                   lambda key: "%s @ %s" % (key[0], key[1] or "/"))

    def _retry_container(self, cdir):
        """A nested BND was just named: its files are new targets for old pairs."""
        low = cdir.lower()
        for s, b in list(self._tested):
            if low.startswith(b.lower()):
                self._tested.discard((s, b))

    def _variants(self):
        known = [(e, e.name) for e in self.entries if e.name]
        codes = set()
        for _, n in known:
            codes.update(CODE_RE.findall(n))
        templates = {}

        def add(key, paths):
            if key not in self._tested_variants:
                templates.setdefault(key, set()).update(paths)

        ents = set()
        for _, n in known:
            ents.update((m.group(1), m.group(3)) for m in ENT_RE.finditer(n))
        for _, n in known:
            low = n.lower()
            # one character code, at one place or at every place it occurs
            for m in CODE_RE.finditer(n):
                c = m.group()
                add(("code", n[:m.start()], n[m.end():]),
                    (n[:m.start()] + x + n[m.end():] for x in codes))
                if low.count(c) > 1:
                    add(("code*", n.replace(c, "\0")), (n.replace(c, x) for x in codes))
            # one number, at one place or at every place it occurs (e_small7n/e_small7n.gmo)
            for m in NUM_RE.finditer(n):
                g = m.group()
                w, v = len(g), int(g)
                rng = range(max(0, v - NEAR), min(10 ** w, v + NEAR + 1))
                add(("num", n[:m.start()], n[m.end():], w, v // 100),
                    (n[:m.start()] + "%0*d" % (w, x) + n[m.end():] for x in rng))
                if len(re.findall(r"(?<!\d)%s(?!\d)" % g, n)) > 1:
                    pat = re.compile(r"(?<!\d)%s(?!\d)" % g)
                    add(("num*", pat.sub("\0", n), w, v // 100),
                        (pat.sub("%0*d" % (w, x), n) for x in rng))
            # one character, number + code (g_name150kir/g_name150kir.gmo -> 300pon)
            for m in ENT_RE.finditer(n):
                num, sep, code = m.group(1), m.group(2), m.group(3)
                pat = re.compile(r"%s(_?)%s(?![a-z])" % (num, code))
                key = ("ent", pat.sub(lambda q: "\0" + q.group(1), n))
                add(key, (pat.sub(lambda q, a=a, b=b: a + q.group(1) + b, n) for a, b in ents))
        self._sibling_templates(known, templates)
        if not templates:
            return 0, 0
        unnamed = self._unnamed_count()
        total = len(self._tested_variants) + len(templates)
        groups = []
        for key, paths in templates.items():
            self._tested_variants.add(key)
            hits = []
            for p in paths:
                for e in self.by_hash.get(path_hash(p), ()):
                    if e.name is None and _plausible(e, p):
                        hits.append((e, p))
            groups.append((key, len(paths), hits))
        groups = [(("variant",) + key, k, hits) for key, k, hits in groups]
        return self._accept_groups(groups, total, unnamed, lambda key: "variant")

    def _sibling_templates(self, known, templates):
        """Move files to sibling folders of the same shape, renaming what depends on
        the folder: character/c001_sbw_c2/sbw.phd -> character/c300_pon_c1/pon.phd."""
        sibs = {}
        for b in self.bases:
            if b.count("/") >= 2:
                parent, comp = b[:-1].rsplit("/", 1)
                toks = TOKEN_RE.findall(comp)
                shape = tuple(_tok_kind(t) for t in toks)
                sibs.setdefault((parent.lower(), shape), {})[comp.lower()] = (parent, toks)
        for _, n in known:
            parts = n.split("/")
            for lvl in range(1, len(parts) - 1):
                parent = "/".join(parts[:lvl])
                comp = parts[lvl]
                rest = "/".join(parts[lvl + 1:])
                toks = TOKEN_RE.findall(comp)
                shape = tuple(_tok_kind(t) for t in toks)
                group = sibs.get((parent.lower(), shape))
                if not group or len(group) < 2:
                    continue
                slots = sorted((i for i, t in enumerate(toks) if _is_slot(t)),
                               key=lambda i: -len(toks[i]))
                tmpl = rest
                for i in slots:
                    tmpl = tmpl.replace(toks[i], "\0%d\0" % i)
                key = ("sibling", parent.lower(), shape, tmpl.lower(), len(group))
                if key in self._tested_variants or key in templates:
                    continue
                paths = set()
                for p2, toks2 in group.values():
                    r = tmpl
                    for i in slots:
                        r = r.replace("\0%d\0" % i, toks2[i])
                    paths.add(p2 + "/" + "".join(toks2) + "/" + r)
                templates[key] = paths

    # ---- templates: every number and character code of known names varied ------
    def _patterns(self):
        """Turn each known name into a template (numbers and character codes become
        slots, equal values stay tied) and try every combination near the known ones:
        adv/t{a}{x}/t{b}/t{b}{x}.gmo for every character x... One group per template."""
        known = [e.name for e in self.entries if e.name]
        codes = set(PAT_CODES)
        for n in known:
            m = re.match(r"character/c\d{3}_([a-z]{3})_c\d", n)
            if m:
                codes.add(m.group(1))
        codes = sorted(codes)
        tmpl = {}
        for n in known:
            stem, dot, ext = n.rpartition(".")
            out, last, cls = [], 0, {}
            for m in SLOT_RE.finditer(stem):
                t = m.group()
                if not (t.isdigit() or t in codes):
                    continue
                key = (len(t) if t.isdigit() else 0, t)
                if key not in cls:
                    cls[key] = len(cls)
                out.append(stem[last:m.start()])
                out.append((cls[key], key[0]))
                last = m.end()
            if not cls:
                continue
            out.append(stem[last:] + dot + ext)
            vals = [None] * len(cls)
            for (_, t), i in cls.items():
                vals[i] = t
            tmpl.setdefault(tuple(out), []).append(vals)
        todo = []
        for sig, inst in tmpl.items():
            state = (sig, len(inst))
            if state in self._tested_patterns:
                continue
            self._tested_patterns.add(state)
            kinds = {x[0]: x[1] for x in sig if not isinstance(x, str)}
            doms, size = [], 1
            for i in range(len(inst[0])):
                w = kinds[i]
                if w == 0:
                    d = codes
                else:
                    vs = [int(v[i]) for v in inst]
                    lo, hi = max(0, min(vs) - NEAR), min(10 ** w - 1, max(vs) + NEAR)
                    d = ["%0*d" % (w, x) for x in range(lo, hi + 1)]
                doms.append(d)
                size *= len(d)
            if size <= PATTERN_MAX:
                todo.append((sig, doms, size))
        if not todo:
            return 0, 0
        unnamed = self._unnamed_count()
        get = self.by_hash.get
        groups = []
        for sig, doms, size in todo:
            hits = []
            for combo in itertools.product(*doms):
                p = "".join(x if isinstance(x, str) else combo[x[0]] for x in sig)
                for e in get(path_hash(p), ()):
                    if e.name is None and _plausible(e, p):
                        hits.append((e, p))
            groups.append((("pattern", sig), size, hits))
        self._pattern_groups += len(todo)
        new, nested = self._accept_groups(groups, self._pattern_groups, unnamed, lambda k: "pattern")
        # A lone archive name that misses the threshold is still kept if one of its own
        # files is then found under its folder: two independent hashes agree.
        for key, size, hits in groups:
            for e, p in hits:
                if e.name is None and e.nested and p.lower().endswith(".bnd"):
                    if self._corroborate(e, p):
                        nested += self._name(e, p, "pattern + contents")
                        new += 1
        return new, nested

    def _corroborate(self, e, path):
        """Is one of the files of archive `e` found under `path`'s folder? Candidates:
        every known file name, and the files of sibling folders of the same shape with
        what depends on the folder renamed (c210_avg_c1/cut000_c210_01.gmo ->
        c211_avg_c2/cut000_c211_01.gmo)."""
        d = path[:-4] + "/"
        parent, comp = d[:-1].rsplit("/", 1) if "/" in d[:-1] else ("", d[:-1])
        toks = TOKEN_RE.findall(comp)
        shape = tuple(_tok_kind(t) for t in toks)
        cands = set()
        for x in self.entries:
            if not x.name:
                continue
            n = x.name
            cands.add(n.rsplit("/", 1)[-1])
            xp = n.split("/")
            for lvl in range(len(xp) - 1):
                if "/".join(xp[:lvl]).lower() != parent.lower():
                    continue
                t2 = TOKEN_RE.findall(xp[lvl])
                if tuple(_tok_kind(t) for t in t2) != shape:
                    continue
                rest = "/".join(xp[lvl + 1:])
                for i in sorted((i for i, t in enumerate(t2) if _is_slot(t)), key=lambda i: -len(t2[i])):
                    rest = rest.replace(t2[i], "\0%d\0" % i)
                for i in range(len(toks)):
                    rest = rest.replace("\0%d\0" % i, toks[i])
                cands.add(rest)
        for fr in self.sources.values():
            for p in fr.values():
                cands.add(p.rsplit("/", 1)[-1])
        dcrc = zlib.crc32((PREFIX + d).lower().encode("latin-1"))
        kids = {c.hash for c in e.nested}
        return any(zlib.crc32(c.lower().encode("latin-1"), dcrc) in kids for c in cands)

    # ---- files of an archive whose own name is unknown -----------------------
    def name_inside_unknown(self, extra=()):
        """The name of a nested BND is unknown, but the CRC state of its folder is not:
        hash(D.bnd) run backwards over ".bnd" gives crc(D). Its files can then be named
        relative to D, with certainty (only that BND's files can match):
        _unknown/f22262ed/thum03.gim. Returns the number of files named that way."""
        cands = set(extra)
        subs = set()
        for e in self.entries:
            if e.name:
                parts = e.name.split("/")
                cands.add(parts[-1])
                if len(parts) > 2:
                    cands.add("/".join(parts[-2:]))
                subs.update(parts[:-1])
        for fr in self.sources.values():
            for p in fr.values():
                cands.add(p.rsplit("/", 1)[-1])
                if p.count("/") == 1:           # relative names: thum_image/thum00.gim
                    cands.add(p)
        bare = [c for c in cands if "/" not in c]
        n = 0
        for e in self.entries:
            if e.name or not e.nested:
                continue
            kids = {}
            for k in e.nested:
                if k.name is None and k.partial is None:
                    kids.setdefault(k.hash, []).append(k)
            if not kids:
                continue
            state = zlib.crc32(b"/", crc_unappend(e.hash, b".bnd"))
            tries = set(cands)
            for sub in subs:                       # one sub-folder level: name/name_temp_04.gim
                for f in extra:
                    tries.add(sub + "/" + f)
            for f in extra:                        # sub-folder named after the file: map/map_01.gim
                stem = f.rsplit(".", 1)[0]
                tries.add(stem.rstrip("0123456789_") + "/" + f)
                tries.add(stem.split("_")[0] + "/" + f)
            for t in tries:
                for k in kids.get(zlib.crc32(t.lower().encode("latin-1"), state), ()):
                    if k.partial is None and _plausible_ext(k, t):
                        k.partial = t
                        self.method[id(k)] = "inside unnamed BND %08x" % e.hash
                        n += 1
        return n

    def solve(self, verbose=True):
        total = 0
        while True:
            before = {id(e) for e in self.entries if e.name and e.nested is not None}
            n, _ = self._round()
            if not n:
                n, _ = self._variants()
                if verbose and n:
                    print("  names: +%d (variants of known names)" % n)
            if not n:
                n, _ = self._patterns()
                if verbose and n:
                    print("  names: +%d (name templates)" % n)
            elif verbose:
                print("  names: +%d (%d sources, %d folders)" % (n, len(self.sources), len(self.bases)))
            for e in self.entries:
                if e.name and e.nested is not None and id(e) not in before:
                    self._retry_container(e.container_dir())
            total += n
            if not n:
                break
        return total


def unify_case(entries, resolver=None):
    """One spelling per folder name (05cas / 05CAS are the same folder for the game, but
    not for every file system): keep the one with the most capitals, which is the
    game's own (lists from the first game are often lower case). Every candidate is
    looked at, not only the accepted names. Names written all in capitals (00VSE, SIR,
    SE_ADV_210.vag) are then put in lower case, as the game itself asks for them; mixed
    spellings from the EBOOT (i011Option, NameFilterList.dat) are kept."""
    best = {}

    def see(path):
        for comp in path.split("/")[:-1]:
            low = comp.lower()
            old = best.get(low)
            if old is None or sum(c.isupper() for c in comp) > sum(c.isupper() for c in old):
                best[low] = comp

    for e in entries:
        if e.name:
            see(e.name)
    if resolver is not None:
        for frags in resolver.sources.values():
            for p in frags.values():
                see(p)
        for h in resolver.case_hints:
            see(h.rstrip("/") + "/x")
    for e in entries:
        if e.name:
            parts = e.name.split("/")
            last = parts[-1]
            if last.lower().endswith(".bnd") and last[:-4].lower() in best:
                last = best[last[:-4].lower()] + last[-4:]   # i010versus.bnd -> i010Versus.bnd
            e.name = "/".join(_no_caps(p) for p in [best[p.lower()] for p in parts[:-1]] + [last])


def _no_caps(comp):
    """05CAS -> 05cas, SE_ADV_210.vag -> se_adv_210.vag; i011Option stays as it is."""
    stem = comp.split(".")[0]
    if any(c.isupper() for c in stem) and not any(c.islower() for c in stem):
        return comp.lower()
    return comp


WIN_RESERVED = re.compile(r"(?i)^(con|prn|aux|nul|com\d|lpt\d)(\.|$)")


def safe_parts(path):
    """Split a path into components that every OS accepts."""
    out = []
    for p in path.split("/"):
        p = re.sub(r'[\x00-\x1f<>:"|?*\\]', "_", p).rstrip(" .") or "_"
        if WIN_RESERVED.match(p):
            p = "_" + p
        out.append(p)
    return out


def fallback_name(e):
    """Path for a file whose name was not recovered."""
    base = "%08x" % e.hash
    if e.ext:
        base += "." + e.ext
    if e.parent is None:
        return "_unknown/" + base
    if getattr(e, "partial", None) and not e.parent.name:
        return "_unknown/%08x/%s" % (e.parent.hash, e.partial)
    d = e.parent.container_dir()
    if d:                                   # battle/_unknown/1234abcd.gmo
        return d + "_unknown/" + base
    return "_unknown/%08x/%s" % (e.parent.hash, base)
