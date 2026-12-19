# FSN Realta Nua (Vita, PCSG00122) English patch

Rule: every session ends with something visible in Vita3K or a number going up.

## Milestones
- [x] **M1 Hello English** - 2026-12-19: first line of Prologue Day 1 (entry 0237) shows in English in Vita3K (`docs/m1-hello-english.png`). Font renders ASCII but fixed-width and wide; proportional font is a later polish item.
- [x] **M2 First scene** - 2026-12-20: Prologue Day 1 (entry 0237) fully ported, 998/998 lines matched (`docs/m2-prologue-day1.png`). First pages checked in Vita3K; full read-through by a human still pending.
- [x] **M3 Playable prologue** - 2026-12-20: all 3 prologue days ported (2318/2318 lines). Word-wrap tuning waits on a human read-through.
- [ ] **M4 Full script** - every route auto-aligned; report of unmatched lines shrinks to zero
  - 2026-12-20: **719/744 scenes, 78596/78707 lines (99.9%)**; full build (`allscr.mrg` 7.2 -> 10.0 MB) boots and plays in Vita3K. Simultaneous speech (`@doublecolumn` <-> `@u..^@l..`) and the Vita-only Tiger Dojo prompt handled. Wrap set to 52 cols: ruler test says the engine hard-breaks at 55, but 53- and 54-col lines spilled in play-testing (cursor room).
  - Left: 111 unmatched lines (mostly poem/chant fragments laid out differently per platform). 22 unpaired Vita scenes have no dialogue at all. Real gaps: entries `0119` (204 lines) and `0315` (282 lines), the console's all-ages rewrites of PC adult scenes; no English exists, they need a fresh translation.
- [ ] **M5 Graphics** - menus, title cards, choice images; proportional/bolder font (eboot text renderer)
  - 2026-12-20: pipeline proven in Vita3K. Menu text is all images (`allpac.mrg` UI groups 1-43), patched in place.
    - Done: every Config page (`CONF_PARTS`), checked tab by tab in Vita3K; in-game notices, banners, zoom keys and name tags (`DISP_PARTS`). MENU/TITLE art was already English.
    - Rule: when English doesn't fit, re-translate shorter; `ui.py` prints `too long:` instead of quietly shrinking the font.
    - Left JP on purpose: hint bubbles ("...を調整します"; likely eboot strings, and the PS2 fan translation left them too).
    - Fonts: Pop and Rounded clip wide Latin glyphs in play ("lunch" -> "lurch"); `fonts.py` slides/squeezes each letter that passes Mincho's right edge back inside it (page 1 of 22, 21x36 cells; the game advances 14 px and the next letter overwrites the overhang). Checked in-game, outline on and off. Mincho (default) and Gothic stay original.
    - Scene titles (Save/Load, flowchart): `port.py` swaps every `f.scripttitle=` / `_LVSV(` from the PC `translation.po` (724, 0 missed). Staged; open question whether spaces and 50+ char titles display right.
    - Still JP: Save/Load dialogs ("ロードしますか？") in WARNING/SAVE_PARTS; save-slot chapter names.
  - Gotchas found the hard way: (1) relocating an allpac entry crashes the game at boot, so `allpac.py` writes in place and edited groups must fit their slot; (2) the Vita's MZX decoder differs from PS-HuneX's: it keeps the ring buffer between tiles, so a stream must never read a ring slot it hasn't written. `lz.py` mimics every habit of the original encoder; `test_lz.py` asserts them. A forced re-encode of all 30 CONF images renders clean.
  - Next: the other CONF labels (04/05/07/08/09 option names, 03 values, 21 button help, 26 character names, 29 BGM), then MENU/SAVE/TITLE hints.
- [ ] **M6 Ship** - xdelta + rePatch package, tested on real hardware

## Layout
- Game (decrypted, test copy): `VitaConfigs/ux0/app/PCSG00122/image/` - original `allscr.mrg` backed up in `Work/FSN/`
- PC Ultimate Edition: `%USERPROFILE%/Downloads/Fate Stay Night Realta Nua Ultimte Edition/` (D: is out of space)
- Scripts: `allscr.mrg` = mrgd00 container, 767 entries, MZX0 + xor 0xFF, CP932. Entry 0 = scene names, 32-byte records; long names are cut from the front (`セイバールート十一日目-00` -> `一日目-00`), so `port.py` pairs those by name suffix + shared text.
- Dialogue: `_ZM<id>(text@n`, continuation `_MSAD(`, `^` = hard line break. Scene name i = entry i+3.
- Run: `python -I -X utf8 port.py Work/FSN/allscr Work/FSN/pc Work/FSN/edit` then `mrgd.py replace Work/FSN/allscr.mrg Work/FSN/edit out.mrg`.
- Tools: `mrgd.py` (unpack/replace allscr.mrg; no-op rebuild is byte-identical), `xp3.py` (read PC archives, decodes `FE FE 02` scripts to UTF-8), `port.py` (Vita JP -> PC JP fuzzy match, PC JP -> PC EN by `*page` slot, wrap at 52 cols, native dash glyphs).
- Text facts: ASCII `,` is safe in text; `;` `^` `@` `<>` are syntax and get swapped. Dash = EC4A EC46.. EC48. Font is the Vita system font (libpvf), fixed grid.
- Vita3K: Circle (C key) = confirm, Cross = back. Title needs Start (Enter). Boot takes ~30 s; wait for the title before pressing Start. The test copy has the full-game build; original is `Work/FSN/allscr.mrg`.

## Not doing
- 18+ content restoration.

## Credits
- Waku_Waku, Hintay, Nanashi3, Quibi - PS-HuneX_Tools (format specs, MZX codec)
- rschlaikjer - mangetsu
- Beast's Lair / Ultimate Edition team - English script (ask permission before release)
- waterflame321, Remonade - earlier Vita insertion attempts (thread 7839)
