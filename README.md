# fsn-tl

Tools for an English fan translation of the Japanese PS Vita release of
**Fate/stay night [Réalta Nua]** (PCSG00122), built by moving the existing PC
Ultimate Edition English script onto the Vita's HuneX engine.

**Status:** every line of the script has English (79,193 of 79,193) and it plays in Vita3K; play-testing now. Config screens and in-game notices are in English; other menu art is in progress. See [PROGRESS.md](PROGRESS.md).

![Prologue Day 1 in English](docs/m2-prologue-day1.png)

## Why this exists

*Fate/stay night [Réalta Nua]* came out on PS Vita in 2012 in Japan only, and never got an official English release on the handheld.

Most English readers play PC *Réalta Nua* with the Beast's Lair community's fan "Ultimate Edition" English patch. It's excellent, though setting it up can be fiddly—guides tell you to switch Windows to a Japanese locale or use locale tools, and install paths can cause trouble. The official 2024 Steam release, *Fate/stay night REMASTERED*, also launched with a badly broken English script; it was patched later, but left many fans wanting other options.

A great English script already exists in the Ultimate Edition, so the idea was simple: bring it to the Vita version so people can play it on the handheld, in the Vita's own presentation. Others have tried English on the Vita before, and this project builds on their groundwork (credited below).

Personally, I just love the PS Vita and I love *Fate*. I wanted to see this exist, so I made it.

## What was translated, and how (transparency)

- **Story text:** Almost every line comes straight from the Ultimate Edition English script, unchanged in wording. I did not rewrite their translation.
- **Pacing:** The Vita sometimes breaks sentences into pieces at different points than the PC does, so some sentences are split or joined to fit the Vita's pacing. The words stay the same.
- **Hand-translated lines:** About 160 lines exist on the Vita with no English in the PC script (short dramatic beat lines, a few console-only lines, or lines folded into neighbouring sentences), or had their English land one line off. I translated these by hand, trying to match the Ultimate Edition's style and the original Japanese tone. Every one of them is listed openly in `manual.tsv` (plus a handful inside `port.py`) so anyone can check or improve them.
- **Menus and screens:** Menu and system screens were redrawn in English. When an English label was too long, I used a shorter translation with the same meaning instead of a smaller font.
- **Left in Japanese:** The small pink hint bubbles are left in Japanese on purpose (even the earlier PS2 fan translation left those alone).
- **Known limit:** Some lines shown in red in Japanese currently appear in white in English.
- **All-ages content:** Content stays the same as the all-ages Vita release; no adult content is added back.
- **No game files & permissions:** Nothing from the game is included in this repository; the patch only works on your own copy. I will ask the Ultimate Edition team for permission before any public release.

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
