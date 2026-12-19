# FSN Realta Nua (Vita, PCSG00122) English patch

Rule: every session ends with something visible in Vita3K or a number going up.

## Milestones
- [x] **M1 Hello English** - 2026-12-19: first line of Prologue Day 1 (entry 0237) shows in English in Vita3K (`docs/m1-hello-english.png`). Font renders ASCII but fixed-width and wide; proportional font is a later polish item.
- [ ] **M2 First scene** - Prologue Day 1 fully in English from the PC Ultimate Edition script
- [ ] **M3 Playable prologue** - all 3 prologue days, word-wrap tuned; first beta
- [ ] **M4 Full script** - every route auto-aligned; report of unmatched lines shrinks to zero
- [ ] **M5 Graphics** - menus, title cards, choice images
- [ ] **M6 Ship** - xdelta + rePatch package, tested on real hardware

## Layout
- Game (decrypted, test copy): `VitaConfigs/ux0/app/PCSG00122/image/` - original `allscr.mrg` backed up in `Work/FSN/`
- PC Ultimate Edition: `%USERPROFILE%/Downloads/Fate Stay Night Realta Nua Ultimte Edition/` (D: is out of space)
- Scripts: `allscr.mrg` = mrgd00 container, 767 entries, MZX0 + xor 0xFF, CP932. Entry 0 = scene names (same names as PC `.ks` files in `patch.xp3`).
- Dialogue: `_ZM<id>(text@n`, continuation `_MSAD(`, `^` = hard line break. Scene name i = entry i+3.
- Tools: `mrgd.py` (unpack/replace allscr.mrg; no-op rebuild is byte-identical), `xp3.py` (read PC archives).
- Vita3K: Cross = confirm. The test copy currently has the M1 `allscr.mrg`; original is `Work/FSN/allscr.mrg`.

## Not doing
- 18+ content restoration.

## Credits
- Waku_Waku, Hintay, Nanashi3, Quibi - PS-HuneX_Tools (format specs, MZX codec)
- rschlaikjer - mangetsu
- Beast's Lair / Ultimate Edition team - English script (ask permission before release)
- waterflame321, Remonade - earlier Vita insertion attempts (thread 7839)
