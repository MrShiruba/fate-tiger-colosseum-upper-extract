# Fate/tiger colosseum Upper — extraction tools

Tools and documentation to extract the files of **Fate/tiger colosseum Upper**
(PSP, 2008, cavia / TYPE-MOON / Capcom, product code ULJM05360).

> **No game files are included.** This repository only contains scripts and documentation.
> You need your own copy of the game.

For the first game (ULJM05266), see [`../fate-tiger-colosseum`](../fate-tiger-colosseum).
Upper's `BUILDED.BND` looks the same but is not: it has **no file names** (only CRC-32 hashes)
and most files are **compressed** (TZIP / aPLib). That is why the first game's tool finds nothing.

## Requirements

- Python 3.8+ (no external dependencies)
- The contents of your ISO, in particular `PSP_GAME/USRDIR/BUILDED.BND`

## Quick start

```bash
python3 fate_tiger_upper.py extract path/to/PSP_GAME/USRDIR/BUILDED.BND
```

On Windows: `python fate_tiger_upper.py extract C:\...\PSP_GAME\USRDIR\BUILDED.BND`
(keep `fate_tiger_upper.py` and the `tools/` folder together).

Every file (nested BNDs included) is decompressed and written to `extracted/`, under its real path
when the name was recovered (`extracted/battle/cursor_01.gmp`, `extracted/script/cmd_sir.pac`…),
otherwise under `_unknown/<crc32>.<ext>`. Everything is extracted either way; only the names are
missing for some files. `extracted/names_found.txt` lists the hash and path of every file.

## Commands

```bash
# List the files (hash, offset, size, Z = compressed, path)
python3 fate_tiger_upper.py list BUILDED.BND > filelist.txt

# Extract
python3 fate_tiger_upper.py extract BUILDED.BND -o extracted
python3 fate_tiger_upper.py extract BUILDED.BND --keep-compressed   # write TZIP files as they are
python3 fate_tiger_upper.py extract BUILDED.BND --drop-nested       # contents only, not the inner .bnd files
python3 fate_tiger_upper.py extract BUILDED.BND -j 1                # one process (default: all cores)

# Only recover the names
python3 fate_tiger_upper.py names BUILDED.BND -o names_found.txt

# Scripts: dialogue (with the voice file of each line) and disassembly
python3 fate_tiger_upper.py text extracted/script -o text
python3 fate_tiger_upper.py disasm extracted/script -o disasm

# Everything at once: extract, then text and disasm into extracted/_text and extracted/_disasm
python3 fate_tiger_upper.py all BUILDED.BND
```

### Finding more names

All commands accept extra name sources:

```bash
# a decrypted EBOOT (e.g. dumped with PPSSPP): every file name in it is tried
python3 fate_tiger_upper.py extract BUILDED.BND --eboot EBOOT_decrypted.BIN

# any text file with one path per line; the output of the first game's
# "fate_tiger.py list" works as it is (Upper reuses many of its paths)
python3 ../fate-tiger-colosseum/fate_tiger.py list TIGER/BUILDED.BND > tiger_list.txt
python3 fate_tiger_upper.py extract BUILDED.BND --names tiger_list.txt
```

A line can be a full path or a path relative to a folder (`c150_kir_c1/g150kir1.gmo` is found
under `character/`). Each source is checked as a whole against the hashes, so wrong lines are
ignored (see "Recovering the names" in [`docs/formats.md`](docs/formats.md)). Names that turn out
right can be added to [`tools/names_upper.txt`](tools/names_upper.txt).

`names_found.txt` shows where each name comes from (`source @ folder`), which helps to check them.
`names_rejected.txt` lists the guesses that matched a hash but were not trusted (possible CRC
collisions), with the paths that are still unnamed: worth a look when hunting the last names.

### Capturing the real names with PPSSPP

The game hashes every path it opens with the function at `0x08846290` (EBOOT of ULJM05360),
and register `a0` then points to the full path. A log-only breakpoint there prints the real
name of every file the game loads. With PPSSPP 1.19 on Windows:

1. Start PPSSPP with a log file, from a command prompt in PPSSPP's folder (this is what PPSSPP's
   own `DebugLog.bat` does):
   `PPSSPPWindows64.exe --log="ppsspplog.txt" -d`
2. Start the game. Menu **Debug → Disassembly**.
3. Right-click in the code → add a breakpoint (or the breakpoint list → add), and fill in:
   **Address** `08846290`, **Execute**, **Log fmt** `{a0:s}`, untick **Break**, tick **Log**, OK.
4. Play through what you want named (title screen, every menu, Extra gallery…). **Debug → Log
   Console** shows the lines as they come (`BKP PC=08846290 …: /prj/tigeru/data/builded/…`).
   If nothing shows, check that the `JIT` logging channel is at least at `Notice` level
   (Settings → Tools → Developer tools → Logging Channels).
5. Give the log file to the tool as it is (the path is the last word of each line):

```bash
python3 fate_tiger_upper.py extract BUILDED.BND --names ppsspplog.txt
```

Names seen this way are certain; files that never show up are probably never loaded by the
game (leftovers), and their names may simply not exist anywhere any more.

## Opening the extracted files

| Files | Tool |
|---|---|
| `.at3`, `.vag`, `.phd`/`.pbd` (audio) | [vgmstream](https://github.com/vgmstream/vgmstream), foobar2000 + vgmstream |
| `.gmo` (3D models), `.gim` (textures) | [Noesis](https://richwhitehouse.com/index.php?content=inc_projects.php), GimConv |
| `.pmf` (movies) | PMF tools / ffmpeg |
| everything else | see [`docs/formats.md`](docs/formats.md) and the first game's documentation |

## Research status

Details are in [`docs/formats.md`](docs/formats.md).

- BND: format, path hash and lookup checked in the game's code.
- TZIP: aPLib, ported from the game's own depacker; checked on every compressed file of a sample.
- Names: recovered from the EBOOT, the game's tables and scripts, the first game's file list and
  patterns, with statistical checks against CRC collisions. Still to do: the names that appear
  nowhere in plain text.
- Scripts: same bytecode as the first game; Upper's command table was rebuilt from its EBOOT
  ([`docs/pac_opcodes.md`](docs/pac_opcodes.md)). Checked on 78 scripts: 31 566 instructions decode
  exactly (the only exceptions are the data at the start of `param.pac` and jump tables, as in the
  first game).

## Layout

```
fate_tiger_upper.py   command-line entry point
tools/
  bnd.py              BND archive reader
  tzip.py             TZIP / aPLib decompression
  names.py            name recovery (hash guessing)
  names_upper.txt     built-in candidate names
  pac_disasm.py       .pac script disassembler
  pac_text.py         .pac dialogue dump
  pac_opcodes.json    Upper's script commands (names, arguments, handlers)
docs/
  formats.md          file format documentation
  pac_opcodes.md      script command reference
```

## Legal

Fate/tiger colosseum Upper © TYPE-MOON / Capcom / cavia. Fan project, not affiliated with the
rights holders. Do not publish game files.
