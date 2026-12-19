# FSN Realta Nua (Vita, PCSG00122) English patch

Rule: every session ends with something visible in Vita3K or a number going up.

## Milestones
- [x] **M1 Hello English** - 2026-12-19: first line of Prologue Day 1 (entry 0237) shows in English in Vita3K (`docs/m1-hello-english.png`). Font renders ASCII but fixed-width and wide; proportional font is a later polish item.
- [x] **M2 First scene** - 2026-12-20: Prologue Day 1 (entry 0237) fully ported, 998/998 lines matched (`docs/m2-prologue-day1.png`). First pages checked in Vita3K; full read-through by a human still pending.
- [x] **M3 Playable prologue** - 2026-12-20: all 3 prologue days ported (2318/2318 lines). Word-wrap tuning waits on a human read-through.
- [ ] **M4 Full script** - every route auto-aligned; report of unmatched lines shrinks to zero
  - 2026-12-20: **719/744 scenes, 78596/78707 lines (99.9%)**; full build (`allscr.mrg` 7.2 -> 10.0 MB) boots and plays in Vita3K. Simultaneous speech (`@doublecolumn` <-> `@u..^@l..`) and the Vita-only Tiger Dojo prompt handled. Wrap set to 52 cols: ruler test says the engine hard-breaks at 55, but 53- and 54-col lines spilled in play-testing (cursor room).
  - 2026-12-20 (latest): **79193/79193 lines.** Four root causes, not patches: (1) `[if exp=...]` branches were both printed (~800 lines like "my leftright shoulder"); `resolve_if` keeps the realta branch. (2) PC centred/indented lines (poems, chants, flashbacks) keep their words inside `[align text="..."]`, which the tag stripper deleted; ~86 UE lines recovered (0459 Shadow poem verified in Vita3K). (3) Pages where UE merged or split lines are now paired by length (`page_align`, Gale-Church style) and split at sentence/clause ends, instead of leaving later lines blank or shifted. (4) `[lineNN]` (two digits) was stripped, eating long dashes. Wordless dash/silence lines are echoed mechanically; the ~120 lines UE has no text for (Nasu's 「と。」/「ぐらり、と。」 beat lines, a few shifted neighbours) are hand-translated in `manual.tsv` (entry, line, crc of the JP, EN; a stale row fails loudly). Continuation pieces join without a space when the cue fell mid-word. Layout sim: no page over 12 rows, no row over 55 cols.
  - 2026-12-20 (QA): independent review (agy gemini-4-neon high) found a real `page_align` backtrack bug (joined lines overwritten: e.g. 0030 lost a sentence) and glued words at mid-line cues; both fixed, plus tag-safe sentence splitting, `[block]`/`[align]` excluded from cues, stale `manual.tsv` rows now fail loudly. QA sweep: no Japanese left in any line, ~25 one-line shifts found by length-ratio checks and fixed in `manual.tsv` (157 rows). In Vita3K: 0459 poem, 0475 staggered 'Projection, start.', 0016 beat line all read right.
  - 2026-12-20 (later): **722 scenes, 79089/79193 lines.** The console-only scenes turned out to be PC text after all: `0119` is the all-ages cut of `セイバールート十一日目-00` and `0315` a copy of `桜ルート四日目-10`, so `resolve()` now lets leftovers reuse any PC script by shared text. The matcher also stops dropping sentences when one Vita line joins several PC lines (~100 lines in 67 scenes, e.g. Archer's 'zanshin' speech had lost its first half): a contained PC line counts as a match and the Vita line absorbs its unpaired neighbours, capped by length so PC repeats aren't said twice. Hand translations for the 7 Vita-only lines in 0119/0315 live in `FIXED`. Checked in Vita3K via a 0119 jump build.
  - Text box overflow (seen in play on Saber's Caliburn dream): English pages outgrew the 12-row box. `port.paginate` now lays every page out row by row: a line that continues on the same row (no leading `^`) is rewrapped from the column it starts at (else the engine force-breaks mid-word, 'tha|t'), and a line that would pass row 12 starts a fresh box as a `_ZM` reusing its page's id. `_TPG0` only ends a page; only `_ZM` clears the box (learned in Vita3K). 278 splits, all right after a click; every page now fits 12 rows x 52 cols except one 13-row chant line in 0139 and rows where untranslated JP continues English text.
  - Left (old note): 111 unmatched lines (mostly poem/chant fragments laid out differently per platform). 22 unpaired Vita scenes have no dialogue at all. (`0119`/`0315` since solved, see above.)
- [ ] **M5 Graphics** - menus, title cards, choice images; proportional/bolder font (eboot text renderer)
  - 2026-12-20: pipeline proven in Vita3K. Menu text is all images (`allpac.mrg` UI groups 1-43), patched in place.
    - Done: every Config page (`CONF_PARTS`), checked tab by tab in Vita3K; in-game notices, banners, zoom keys and name tags (`DISP_PARTS`). MENU/TITLE art was already English.
    - Rule: when English doesn't fit, re-translate shorter; `ui.py` prints `too long:` instead of quietly shrinking the font.
    - Left JP on purpose: hint bubbles ("...を調整します"; likely eboot strings, and the PS2 fan translation left them too).
    - Fonts: Pop and Rounded clip wide Latin glyphs in play ("lunch" -> "lurch"); `fonts.py` slides/squeezes each letter that passes Mincho's right edge back inside it (page 1 of 22, 21x36 cells; the game advances 14 px and the next letter overwrites the overhang). Checked in-game, outline on and off. Mincho (default) and Gothic stay original.
    - Scene titles (Save/Load, flowchart): `port.py` swaps every `f.scripttitle=` / `_LVSV(` from the PC `translation.po` (724, 0 missed). Checked on new saves in Vita3K: spaces are safe, the engine auto-squishes long titles so they never collide with the date, and two real quirks were found and fixed: (1) ASCII `,` is an argument separator in `_LVSV(` and silently truncated 58 titles (fixed by swapping `, ` -> full-width `，`, same 2-byte cost, looks identical in-game); (2) the save-slot title buffer hard-caps at 60 CP932 bytes (fixed by trimming the 35 longer titles at a word boundary with `...`). Verified `0709.bin` in Vita3K (`8th Day: Lunchtime，student council room/Suspicion...`).
    - Scene-jump test tool: `jump.py` builds a test-only `allscr.mrg` in ~0.5 s where New Game jumps straight to any entry number, scene-name glob, or `debug` (the game's built-in `*debug_mode` menu in `0004.bin`). Verified in Vita3K (`0709.bin` and `0037.bin`).
    - Still JP: Save/Load/System Save/Return-to-title dialogs ("ロードしますか？" etc.), which are engine text in the encrypted eboot like the hint bubbles; leave unless eboot patching starts.
  - Gotchas found the hard way: (1) relocating an allpac entry crashes the game at boot, so `allpac.py` writes in place and edited groups must fit their slot; (2) the Vita's MZX decoder differs from PS-HuneX's: it keeps the ring buffer between tiles, so a stream must never read a ring slot it hasn't written. `lz.py` mimics every habit of the original encoder; `test_lz.py` asserts them; (3) mrgd entry sizes: the high bits come from the sector count (`mrgd.real_size`); the old formula misread entries just under 64K. Every container in the game now rebuilds byte-identically.
- [ ] **M6 Ship** - xdelta + rePatch package, tested on real hardware

## Layout
- Game (decrypted, test copy): `VitaConfigs/ux0/app/PCSG00122/image/` - original `allscr.mrg` backed up in `Work/FSN/`
- PC Ultimate Edition: `%USERPROFILE%/Downloads/Fate Stay Night Realta Nua Ultimte Edition/` (D: is out of space)
- Scripts: `allscr.mrg` = mrgd00 container, 767 entries, MZX0 + xor 0xFF, CP932. Entry 0 = scene names, 32-byte records; long names are cut from the front (`セイバールート十一日目-00` -> `一日目-00`), so `port.py` pairs those by name suffix + shared text.
- Dialogue: `_ZM<id>(text@n`, continuation `_MSAD(`, `^` = hard line break. Scene name i = entry i+3.
- Run: `python -I -X utf8 port.py Work/FSN/allscr Work/FSN/pc Work/FSN/edit` then `mrgd.py replace Work/FSN/allscr.mrg Work/FSN/edit out.mrg`.
- Tools: `mrgd.py` (unpack/replace allscr.mrg; no-op rebuild is byte-identical), `xp3.py` (read PC archives, decodes `FE FE 02` scripts to UTF-8), `port.py` (Vita JP -> PC JP fuzzy match, PC JP -> PC EN by `*page` slot, wrap at 52 cols, native dash glyphs).
- Text facts: ASCII `,` is safe in text; `;` `^` `@` `<>` are syntax and get swapped. Dash = EC4A EC46.. EC48. Fonts are game files `image/{got,sei,mar,pop}{n,f}.mrg` (n = outline off, f = on): 22 glyph pages each, page 1 = half-width set in 21x36 cells; text advances 14 px per half-width letter.
- Vita3K: Circle (C key) = confirm, Cross (X) = back, Square (Z) = in-game menu, Start (Enter) on the title. Boot to "press START" takes ~60 s. In Config, focus an arrow with Left/Right before pressing C. Saves: one file `ux0/user/00/savedata/PCSG00122/data000.bin` (undocumented format).

## Handoff (2026-12-20)
- Installed in the Vita3K test copy (`VitaConfigs/ux0/app/PCSG00122/image/`): full English script with English scene titles (`allscr.mrg`), English Config + notice art (`allpac.mrg` + `allpac.hed`, in place), fitted Pop/Rounded fonts (`popn/popf/marn/marf.mrg`).
- Backups: JP script `Work/FSN/allscr.mrg`; allpac originals `image/allpac.orig/` (`allpac.py restore`); fonts `image/font.orig/`.
- Rebuild: `port.py` -> `mrgd.py replace` (script); `ui.py` per UI group -> `allpac.py put` (art); `fonts.py <tools> Work/FSN/fonts/src Work/FSN/fonts` (fonts; `src` holds the original got/sei/mar/pop files).
- The user play-tests in their own Vita3K; test in a separate instance, kill only your own PID, and ask before overwriting files they're reading.
- Next, in order: (1) keep red `@c(...)` text red in English (now drawn white); play-test hand lines in `manual.tsv`; (2) remaining UI groups with JP art (`SAVE_PARTS` etc.); (3) M6 packaging: xdelta + rePatch, real-hardware test; ask the UE team before release.

## Not doing
- 18+ content restoration.

## Credits
- Waku_Waku, Hintay, Nanashi3, Quibi - PS-HuneX_Tools (format specs, MZX codec)
- rschlaikjer - mangetsu
- Beast's Lair / Ultimate Edition team - English script (ask permission before release)
- waterflame321, Remonade - earlier Vita insertion attempts (thread 7839)
