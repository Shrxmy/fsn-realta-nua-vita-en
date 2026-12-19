# FSN Realta Nua (Vita, PCSG00122) English patch

Rule: every session ends with something visible in Vita3K or a number going up.

## Milestones
- [x] **M1 Hello English** - 2026-12-19: first line of Prologue Day 1 (entry 0237) shows in English in Vita3K (`docs/m1-hello-english.png`). Font renders ASCII but fixed-width and wide; proportional font is a later polish item.
- [x] **M2 First scene** - 2026-12-20: Prologue Day 1 (entry 0237) fully ported, 998/998 lines matched (`docs/m2-prologue-day1.png`). First pages checked in Vita3K; full read-through by a human still pending.
- [ ] **M3 Playable prologue** - all 3 prologue days, word-wrap tuned; first beta
- [ ] **M4 Full script** - every route auto-aligned; report of unmatched lines shrinks to zero
- [ ] **M5 Graphics** - menus, title cards, choice images; proportional/bolder font (eboot text renderer)
- [ ] **M6 Ship** - xdelta + rePatch package, tested on real hardware

## Layout
- Game (decrypted, test copy): `VitaConfigs/ux0/app/PCSG00122/image/` - original `allscr.mrg` backed up in `Work/FSN/`
- PC Ultimate Edition: `%USERPROFILE%/Downloads/Fate Stay Night Realta Nua Ultimte Edition/` (D: is out of space)
- Scripts: `allscr.mrg` = mrgd00 container, 767 entries, MZX0 + xor 0xFF, CP932. Entry 0 = scene names (same names as PC `.ks` files in `patch.xp3`).
- Dialogue: `_ZM<id>(text@n`, continuation `_MSAD(`, `^` = hard line break. Scene name i = entry i+3.
- Tools: `mrgd.py` (unpack/replace allscr.mrg; no-op rebuild is byte-identical), `xp3.py` (read PC archives, decodes `FE FE 02` scripts to UTF-8), `port.py` (Vita JP -> PC JP fuzzy match, PC JP -> PC EN by `*page` slot, wrap at 54 cols, native dash glyphs).
- Text facts: ASCII `,` is safe in text; `;` `^` `@` `<>` are syntax and get swapped. Dash = EC4A EC46.. EC48. Font is the Vita system font (libpvf), fixed grid.
- Vita3K: Circle (C key) = confirm, Cross = back. Title needs Start (Enter). The test copy currently has the M1 `allscr.mrg`; original is `Work/FSN/allscr.mrg`.

## Not doing
- 18+ content restoration.

## Credits
- Waku_Waku, Hintay, Nanashi3, Quibi - PS-HuneX_Tools (format specs, MZX codec)
- rschlaikjer - mangetsu
- Beast's Lair / Ultimate Edition team - English script (ask permission before release)
- waterflame321, Remonade - earlier Vita insertion attempts (thread 7839)
