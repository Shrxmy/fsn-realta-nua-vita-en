# fsn-tl

Tools for an English fan translation of the Japanese PS Vita release of
**Fate/stay night [Réalta Nua]** (PCSG00122), built by moving the existing PC
Ultimate Edition English script onto the Vita's HuneX engine.

**Status:** the whole script is machine-ported (99.9% of lines) and boots in Vita3K; play-testing now. Config screens and in-game notices are in English; other menu art is in progress. See [PROGRESS.md](PROGRESS.md).

![Prologue Day 1 in English](docs/m2-prologue-day1.png)

## What's here
| File | Does |
|---|---|
| `mrgd.py` | Unpack / rebuild `allscr.mrg` (HuneX `mrgd00` container of MZX-compressed scripts). A no-op rebuild is byte-identical. |
| `xp3.py` | List / extract KiriKiri XP3 archives (the PC release). Standard library only. |
| `port.py` | Move the PC English onto every Vita scene: pairs scenes (exact name, or name suffix + shared text), fuzzy-matches Vita JP to PC JP, then takes the EN line from the same `*page` slot. Writes a report of what didn't match. |
| `test_mrgd.py` | Container round-trip self-check, no game data needed: `python test_mrgd.py` |
| `mzp.py` | MZP image (indexed UI art) to PNG and back. |
| `lz.py` | MZX compressor that really compresses, so edited art fits its old slot. Follows the original encoder's habits the Vita's decoder depends on (see the docstring: e.g. the ring of recent words isn't cleared between tiles on hardware). |
| `ui.py` | Redraws Japanese UI labels in English in the game's glow style. |
| `fonts.py` | Pulls Pop's and Rounded's wide Latin letters inside Mincho's right edge, so the game stops clipping them; each keeps its own style. |
| `allpac.py` | Writes a new entry into `allpac.mrg` **in place** (the game preloads UI parts as one block, so entries can't move); `restore` undoes it. |
| `jump.py` | Builds a test-only `allscr.mrg` where New Game jumps straight to any scene number, scene-name glob, or `debug` (`*debug_mode` menu). |
| `test_mzp.py`, `test_lz.py` | Round-trip and decoder-rule checks against real UI art: `python test_lz.py <PS-HuneX_Tools> <dir of .mzp>` |

`mrgd.py` uses the MZX codec from [PS-HuneX_Tools](https://github.com/Hintay/PS-HuneX_Tools);
pass the path to a clone of it as the first argument.

```sh
python -I mrgd.py <PS-HuneX_Tools> unpack  allscr.mrg out/
python -I mrgd.py <PS-HuneX_Tools> replace allscr.mrg edited/ allscr.new.mrg
```

## No game files
This repo holds tools and notes only. It will never contain game data, and the
eventual patch will ship as diffs that only apply to your own copy of the game.

## Credits
- Waku_Waku, Hintay, Nanashi3, Quibi: [PS-HuneX_Tools](https://github.com/Hintay/PS-HuneX_Tools) (MIT), the format specs and MZX codec everything here stands on
- Ross Schlaikjer: [mangetsu](https://github.com/rschlaikjer/mangetsu), HuneX tooling for Tsukihime Remake
- The Beast's Lair Ultimate Edition team: the English script this project will use (permission to be asked before any release)
- waterflame321 and Remonade: the earlier Vita insertion attempts ([Beast's Lair thread 7839](https://forums.nrvnqsr.com/showthread.php/7839))
- Alyinghood: [fsnrnue-multiplatform](https://github.com/Alyinghood/fsnrnue-multiplatform), the KiriKiri Vita port
