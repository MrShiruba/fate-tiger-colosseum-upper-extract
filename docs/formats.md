# File formats — Fate/tiger colosseum Upper (PSP, ULJM05360)

All integers are little-endian. Addresses `0x08xxxxxx` are in the decrypted EBOOT
(ELF loaded at `0x08804000`).

Upper keeps the first game's archive idea but changes three things:

| | Fate/tiger colosseum (ULJM05266) | Upper (ULJM05360) |
|---|---|---|
| Root folder | `/prj/tiger/data/builded/` | `/prj/tigeru/data/builded/` |
| BND name table | present | **absent**: only CRC-32 hashes |
| BND header | version 1, sizes filled in | version 0, most fields zero |
| File contents | stored as is | most files **TZIP**-compressed (aPLib) |

---

## BND (archive)

`PSP_GAME/USRDIR/BUILDED.BND` (834 MB) holds 13 181 entries. Some of them are nested BNDs in
the same format (`battle.bnd`, `bullet.bnd`, `script.bnd`, `character/c150_kir_c1.bnd`…).

### Header (0x28 bytes)

| Offset | Type | Top-level | Nested | Meaning |
|---|---|---|---|---|
| 0x00 | char[4] | `BND\0` | `BND\0` | magic (the game does not check it) |
| 0x04 | u32 | 0 | 0 | version |
| 0x08 | u32 | 0x800 | 4 | data alignment |
| 0x0C | u32 | 0 | 0 | |
| 0x10 | u32 | 0 | 0 | name table offset: **none** |
| 0x14 | u32 | 0x33800 | e.g. 0x1D8 | start of the data |
| 0x18 | u32[2] | 0 | 0 | |
| 0x20 | u32 | 13181 | | file count |
| 0x24 | u32 | 13181 | | entry count (same: no directory entries) |

### Entry table (at 0x28, 16 bytes per entry, sorted by hash)

| Offset | Type | Meaning |
|---|---|---|
| +0x0 | u32 | CRC-32 of the full path (see below) |
| +0x4 | u32 | 0 (was the name-table offset in the first game) |
| +0x8 | u32 | data offset, relative to the start of this BND |
| +0xC | u32 | stored size (compressed size for TZIP files) |

### Path hash

```
hash = zlib.crc32(lower("/prj/tigeru/data/builded/" + path))
```

Standard CRC-32 (table at `0x0894F66C`, init `0xFFFFFFFF`, final NOT), computed by
`0x08846290`. The path is lower-cased first (`0x08817408`). A relative path gets the
`/prj/tigeru/data/builded/` prefix; a path starting with `/` is hashed as it is
(`0x08845F94`). The lookup is a binary search over the sorted table (`0x0884608C` returns the
offset, `0x08846190` the size). The game only ever loads the header and the entry table
(`0x28 + 16 × count` bytes, `0x08845EC4`).

Nested BNDs use the same full paths: the entry for `battle/cursor_01.gmp` inside `battle.bnd`
is `crc32("/prj/tigeru/data/builded/battle/cursor_01.gmp")`. A nested BND is named after its
folder: `xxx/yyy.bnd` holds the files of `xxx/yyy/`.

### Recovering the names

Since no name is stored, `tools/names.py` guesses them, and has to be careful: a 32-bit hash
is weak evidence. With ~15 000 files, one random guess in ~290 000 hits some file, and
CRC-32 is linear, which makes false hits come in families:

- the hash of `folder/file` only depends on the CRC state after `folder/`: a wrong folder
  whose state equals a real folder's would name that folder's whole contents;
- if two names collide, changing the same character at the same distance from the end in
  both keeps them colliding (`sound/extra/se/rin/rin000008.at3` has the same hash as
  `interface/i007NetEntly/c_stage8/21BAZ/kir211610.at3`, and so `rin000028` matches
  `kir211630`): one chance collision between two regular families (voices…) spreads.

A first version that tried every name under every folder it had seen named ~90% of the
files, a good part of them wrongly. The method now:

1. **Sources.** Candidates come from sources: `tools/names_upper.txt`, each `--names` file,
   the EBOOT, and each table or script of the game. A candidate is a relative path, used as it
   is (no sub-paths taken from it).
2. **Bases.** A candidate is tried at the root, and also under the folders already confirmed
   that are at most 2 levels deep. Folders are never taken from the candidates. A complete path
   (with the `prj/tiger…/data/builded/` prefix, or starting with a known top-level folder)
   is only tried as it is.
3. **Groups.** Hits are kept by group, never one at a time: at the root, one group per source;
   under another folder, one group per (source, folder, sub-folder of the candidate). A group
   is kept if its hit count is one that random hits would reach with probability under 1%
   over every group tried (Poisson). A group under another folder must also find at least 20% of
   its candidates: a real table under its real folder finds most of them, a chance family only a
   few. Once a source has a sub-folder accepted under a folder, its other hits under that
   folder are kept too (they can only be chance hits, ~1e-4 in total): this keeps sub-folders
   whose listed files were mostly cut from the game.
4. **Variants.** The names found are varied (other character code: `cmd_sir.pac` →
   `cmd_arc.pac`; numbers ±20, at one place or wherever the same number occurs:
   `e_small7n/e_small7n.gmo` → `e_small8n/e_small8n.gmo`; another character, number and code
   together: `g_name150kir/g_name150kir.gmo` → `g_name300pon/g_name300pon.gmo`; a file moved to sibling folders of the same shape, with what
   depends on the folder renamed: `character/c001_sbw_c2/sbw.phd` → `character/c300_pon_c1/pon.phd`)
   and the variants are grouped by template the same way.
5. **Templates.** Each known name becomes a template whose numbers and character codes are
   slots (equal values stay tied), and the combinations near the known values are tried:
   `adv/t{a}{x}/t{b}/t{b}{x}.gmo` for every character `x`. One group per template.
6. **Inside a named BND.** A path in the folder of a named nested BND can only hit that BND's
   few unnamed files (chance ~1e-9 per guess), so such hits are kept on their own. A nested
   BND name that misses its group threshold is kept if one of its own files is then found under
   its folder (two independent hashes): `character/c211_avg_c2.bnd` with
   `cut000_c211_01.gmo`.
7. **Picture names.** GimConv leaves the source picture's name at the end of a `.gim`
   (`thum03.tm2 kudo Mon Jul 14 20:53:32 2008 GimConv 1.41`): the unnamed pictures name
   themselves (`thum03.gim`) and these names are tried like the others.
8. **Inside an unnamed BND.** CRC-32 can be run backwards: from `crc32(D + ".bnd")`, removing
   `.bnd` gives `crc32(D)` without knowing `D`. The files of that BND are then tried relative to
   `D` and only its own files can match, so they are named for certain, under
   `_unknown/<hash of the BND>/`: `_unknown/f22262ed/thum03.gim`,
   `_unknown/f22262ed/name/name_temp_04.gim`. Only the folder's own name is missing. (`f22262ed`
   is the Extra gallery menu: `event_back`, `movie_back`, `tab_name`, `thum_face`…; its name
   was later inferred as `interface/i9992DGly`, see 10c.)
9. **Full-range searches** (done once, results in `tools/names_upper.txt`): every voice
   folder × every speaker × numbers 0000–9999, the extra sound effects, the BGM names, and the
   `adv/` scene and tarot patterns with complete number ranges.
10. **Checks.** Every hit must fit the archive: a file inside a nested BND lives in that BND's
   folder, and the extension agrees with the contents (a `.gmo` starts with `OMG.00.1PSP`, an
   `.at3` with `RIFF`…, and a file with such a signature cannot have another extension).
10a. **i021mNetEntly.** The archive `2acd4426` (only `num.gim`, a byte-identical copy of
   `i007NetEntly/num.gim`) was found by brute force: `interface/i021` + 1–10 letters gave
   `mnetently`, the only hit among ~6 million that contains a real menu name.
10b. **Alternate takes.**
   The last voices were named this way: listening to them (two series of logo calls, "Type-Moon",
   "Capcom", "Cavia", the title, "Pyramid"), matching each voice to a speaker, and noticing that the
   hash differences between them are exactly those of the Sound Player numbers 46–50 of
   `script/extra_se_player.pac` plus a two-character suffix. They are unused alternate takes of
   the Sound Player voices (`sound/extra/se/iri/iri000048_a.at3`, `sbw003000a.at3`…).
10c. **`f22262ed` = `interface/i9992DGly.bnd` (inferred, case assumed).** The prototype gallery
   BND (its files are named, see 8). Its own textures show the menu's title, "Gallery Mode /
   イラスト鑑賞モード", tabs 甲冑 / 私服 / ライオン / スーツ (Saber's outfits) and the names セイバー,
   アヴェンジャー, 衛宮切嗣, アイリ. Its name was found like `i021mNetEntly` (10a), by brute force,
   and cannot be proven further: its files' hashes follow from its own hash, so any string with
   the same CRC would name them too. Why this one:
   - `interface/i999` + every string of 1–8 characters `[a-z0-9_]` gives a single hit of 5
     characters or fewer: `2dgly`. Over all prefixes `i022`–`i999` there are ~20 such 5-character
     collisions, and it is the only one that reads as anything;
   - it reads as "2D gallery", the designer's own folder for it:
     `C:\mori\works\Tiger_Up\design_data\2D\extra_mode\2D_Gallery_mode\data\` (in its `.gim`);
   - the team abbreviates this way (`stg_chc`, `rule_btl`, `rule_nml`, `g_main_stry`,
     `g_main_optn`, `f_cate_dlod`) and uses 999/99 for out-of-series entries (`c999_sdw_c1`,
     `g_icon999unk`, `chr999rnd`, and `name_temp_99`, `thum_face_99` inside this very BND),
     which fits an unused prototype (no reference in the EBOOT, a model named `a_map_labo`);
   - it fits both orders seen in the archive: data stored right after `i022NetJoin` and before
     `sound/`, textures converted between `i013FreeBattleMap` and `map/`;
   - 1,130 spellings of "2D gallery mode" (`2d_gallery_mode`, `gallerymode2d`, `2dglry`…, with
     optional `_`, `m` and suffixes) on every `interface/iNNN`, the root and `extra/` give this
     one hit only.
   The upper/lower case is not in the hash; `i9992DGly` follows the CamelCase of the other
   menus. The searches below found nothing else that reads like a name, on
   `interface/iNNN` for N = 000–999 (and `interface/iNNN_`, the root, `extra/` and
   `interface/` where noted). Each search gives random collisions in proportion to its size,
   so "no hit" means "no hit that reads like a name"; every GPU search contained a planted
   name and found it:
   - 1–10 arbitrary characters `[a-z0-9_]` (i000–i040), 1–10 letters (i041–i999),
     11–12 pronounceable letters with `_` (i000–i040);
   - one word (English dictionary, game vocabulary, romaji, `zzz`, `dummy`, `tmp`, `test`…,
     58,128 words) with 0–3 arbitrary characters before and after (also `iNNN_`);
   - two words: game word + any word (both orders, also `iNNN_`) and any word + any word,
     with an optional `_` and 0–2 characters after; game word + vowel-less abbreviation
     (`gllry`, `vwr`…); one letter + game word + any word, both orders (the `m` of
     `i021mNetEntly`), with nothing, a digit or `_digit` after;
   - three game words (1,398, incl. romaji such as `kansyou`, `shiryou`, `zukan`, character
     names, `preview`, `concept`…) with optional `_` and nothing, a digit or `_digit` after;
   - an optional letter + 2–3 of 65 words taken from the menu's own texts (`gallerymode`,
     `illust`, `irasuto`, `kansho`/`kanshou`/`kansyou`, `kacchu`, `shifuku`, `raion`, `suutsu`,
     `saber`, `kiritsugu`, `iri`…) + 0–2 arbitrary characters;
   - every string of the first game's EBOOT (ULJM05266, which has no gallery: menus i000–i013
     only) and of Fate/unlimited codes PSP, which does not use `BUILDED.BND`.
   GPU searches used hashcat mode 11500 (CRC32) with the CRC of
   `/prj/tigeru/data/builded/<prefix>` as salt. The search tools live outside this repository.
11. **Case.** The game ignores case (it lower-cases every path before hashing it, and asks for
   `sound/advvoice/00vse/…`, `interface/i011option/…`). Each folder gets one spelling, so that
   `05CAS` and `05cas` do not end up as two folders: the mixed spellings found in the EBOOT are
   kept (`interface/i009NetChr/`, `NameFilterList.dat`), and names written all in capitals
   (`05CAS`, `SE_ADV_210.vag`) are put in lower case.

`names_found.txt` gives, for each file, its hash, its parent BND, its path and the group that
named it (`source @ folder`). Unnamed files are written as `_unknown/<crc32>.<ext>` (or
`<folder>/_unknown/…` inside a named nested BND), with the extension taken from the signature.

---

## TZIP (compression)

| Offset | Type | Meaning |
|---|---|---|
| 0x0 | char[4] | `TZIP` |
| 0x4 | u32 | uncompressed size |
| 0x8 | … | aPLib stream (raw, no `AP32` header) |

The game checks the magic at `0x0884E4A0`, then calls the depacker at `0x08924328`. This is the
standard aPLib algorithm:

- the first byte is copied as is;
- then, with tag bits read MSB first from 8-bit tag bytes:
  - `0` + byte: literal;
  - `10` + gamma(offset) + [byte] + gamma(length): match. If no match came just before and
    gamma = 2, the last offset is reused. Otherwise
    `offset = ((gamma − 3, or − 2 right after a match) << 8) | byte`, and the length gets +1 if
    offset ≥ 32000, +1 if offset ≥ 1280, +2 if offset < 128;
  - `110` + byte: short match, offset = byte >> 1, length = 2 + (byte & 1); offset 0 = end of
    stream;
  - `111` + 4 bits: one byte copied from 1–15 bytes back (0 = write a zero byte).

`tools/tzip.py` is a port of it; on every TZIP file of the sample it gives exactly the declared
size.

---

## Contents seen so far

From the first 8 MB of the archive (9 nested BNDs, ~960 files). Once decompressed, the files are
the same kinds as in the first game (see the first game's `docs/formats.md`):

| Signature | Ext. | Contents |
|---|---|---|
| `OMG.00.1PSP` | `.gmo` | 3D models |
| `MIG.00.1PSP` | `.gim` | textures |
| `PXG.00.1OMG.` | `.gmp` | precompiled models |
| `EFFECT2\0` | `*eff*.bin` | particle effects |
| `25 GG OO 00` | `.pac` | compiled scripts (`setup_xxx.pac`, `battle_main_jp.pac`…) |
| `4C 11 00 00` | `cmd_xxx.pac` | per-character tables (31 files) |
| `PPHD` / — | `.phd` / `.pbd` | Sony sound bank |
| `RIFF` | `.at3` | ATRAC3 voices and music |
| `PSMF` | `.pmf` | movies |
| `\x89PNG` | `.png` | images |
| `FMAP` | `NameFilterList.dat` | banned-word filter |
| — | `font/font_00.ftl` | glyph table for `font_00.gim`: 65536 × u16 (UCS-2 → glyph index, `FFFF` = none), then 12 bytes per glyph (2247 glyphs). Unlike the first game it has no `FNTL` header. |

## Scripts (.pac)

Same bytecode as the first game (marker `25 GG OO 00`, typed operands, Shift-JIS strings; see the
first game's `docs/formats.md`). The command table differs and was rebuilt from Upper's EBOOT:
names from the registration records (`FFFFFFFF`, handler address, inline name), argument layouts
from the operand reads in each handler (`getOperand(ctx, index, typed, size)` at `0x08855ECC`,
inline strings at `0x088561F4`). Full list: [`pac_opcodes.md`](pac_opcodes.md).

- Groups 0–3 unchanged; new commands at the end of group 1 (window animations, `getMoney` /
  `setMoney` / `addMoney` for the shop currency, `addSelectOptionMenuItem`…) and group 2.
- Group 4 (`CharacterSetup`): `setStruggleJointlyPersonality` inserted at 0x20 (the following
  commands move by one), new commands at the end (`setStruggleJointly…`, `setTigerCommandMantra`,
  `setKeenCompetition`…); `createAttackInfo` takes 15 arguments, `setCounterbalanceTiming` 10.
- Group 5 (`StageSetup`): `addNpcEx` inserted at 0x03; `addTimerEventSwitch`, `enableMetamorphose`
  added.
- Group 6 (new, Extra menus): `registerFixResource(…, path)`, `faceViewer_…`, `sePlayer_…`,
  `bgmPlayer_…`, `eventViewer_…`, `characterViewer_…`, `scenarioPlayer_…`.

The game reads the files of sounds and adventure models through four ID tables, each with its
folder prefix: `script/voiceIdTable.pac` (`sound/advvoice/`), `script/bgmIdTable.pac`
(`sound/bgm/`), `script/modelIdTable.pac` (`adv/`), `script/advseIdTable.pac` (`sound/advse/`):
32-byte records (u32 id, char[28] path); the loader at `0x08862B44` copies the prefix and appends
the path.
