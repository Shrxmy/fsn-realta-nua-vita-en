# Fate/stay night [Réalta Nua] — PS Vita English Patch

A fan translation of the Japanese PS Vita release of **Fate/stay night
[Réalta Nua]** (PCSG00122). It puts the Beast's Lair *Ultimate Edition*
English script into the Vita version, so you can read it on the handheld with
the Vita's voice acting, art and presentation.

**Status:** every line of the story has English (79,193 of 79,193), the menus
are redrawn in English, and it runs on a real PS Vita (and in Vita3K). Download
from [Releases (latest)](https://github.com/Shrxmy/fsn-realta-nua-vita-en/releases/latest).

## Screenshots

<table>
  <tr>
    <td width="50%"><img src="docs/saber-prologue.png" alt="Saber: I ask of you. Are you my Master?"></td>
    <td width="50%"><img src="docs/sakura-beat-line.png" alt="Sakura on the walk home"></td>
  </tr>
  <tr>
    <td align="center"><sub>The prologue's opening flash-forward</sub></td>
    <td align="center"><sub>Story text, with a line written for the Vita ("So she says.")</sub></td>
  </tr>
  <tr>
    <td><img src="docs/config-menu.png" alt="The Config menu in English"></td>
    <td><img src="docs/load-menu.png" alt="The load menu with English save previews"></td>
  </tr>
  <tr>
    <td align="center"><sub>Config menu, redrawn in English</sub></td>
    <td align="center"><sub>Save previews show the English text</sub></td>
  </tr>
  <tr>
    <td><img src="docs/m2-prologue-day1.png" alt="Prologue day 1 in English"></td>
    <td><img src="docs/m1-hello-english.png" alt="The first English line running on the Vita engine"></td>
  </tr>
  <tr>
    <td align="center"><sub>Prologue, day 1</sub></td>
    <td align="center"><sub>Where it started: the first English line on the Vita engine</sub></td>
  </tr>
</table>

## Ultimate Edition vs Steam REMASTERED

v2.0 (coming soon) adds the official *Fate/stay night REMASTERED* script from
Steam as a second option, and an English `eboot.bin` for the menu hover text.
The same moments in each:

<table>
  <tr>
    <th width="50%">Ultimate Edition (v1.0.1)</th>
    <th width="50%">Steam REMASTERED (v2.0)</th>
  </tr>
  <tr>
    <td><img src="docs/saber-prologue.png" alt="UE: I ask of you. Are you my Master?"></td>
    <td><img src="docs/steam-saber-prologue.png" alt="Steam: I ask of you: Are you my Master?"></td>
  </tr>
  <tr>
    <td><img src="docs/ue-choice.png" alt="UE: Right now, I should"></td>
    <td><img src="docs/steam-choice.png" alt="Steam: What I need to do now is"></td>
  </tr>
  <tr>
    <td><img src="docs/ue-title-tooltip.png" alt="v1.0.1 title menu with a Japanese hover tip"></td>
    <td><img src="docs/v2-title-tooltip.png" alt="v2.0 title menu: Start new game"></td>
  </tr>
  <tr>
    <td align="center" colspan="2"><sub>Menu hover text is Japanese in v1.0.1 and English in v2.0</sub></td>
  </tr>
</table>

## Why this exists

*Fate/stay night [Réalta Nua]* came out on PS Vita in 2012, in Japan only. It
never got an English release on the handheld.

Most English readers play the PC version with the Beast's Lair fan
"Ultimate Edition" patch. It's an excellent translation, but setting it up can
be fiddly (guides tell you to switch Windows to a Japanese locale), and the
official 2024 Steam release, *Fate/stay night REMASTERED*, launched with a
badly broken English script. It was fixed later, but it left a lot of fans
wanting another way to read it.

A great English script already existed, so the idea was simple: bring it to
the Vita. Others tried English on the Vita before, and this project builds on
their groundwork (see Credits).

Honestly, I just love the PS Vita and I love *Fate*. I wanted this to exist,
so I made it.

This project is not vibecoded or machine-translated. The script is the human
Beast's Lair Ultimate Edition translation, every container tool has
byte-identical round-trip tests (`tests/`), and both 1.00 and 1.01 builds have
been verified on real PS Vita hardware.

## What was translated

- **Story:** almost every line is the Ultimate Edition script, word for word.
  Some sentences are split or joined where the Vita breaks them differently.
- **Written for the Vita:** 62 lines have no English in the PC script (mostly
  Nasu's short beat lines like 「と。」, plus a few console-only lines), so I
  translated them by hand in the same style. Another 87 are UE lines re-split
  or moved to the line they belong to.
- **Menus:** the Config screens, button help, character voice list and
  in-game notices are redrawn in English. When a label was too long, it got a
  shorter translation instead of a smaller font.
- **Left in Japanese on purpose:** the small pink hint bubbles (the PS2 fan
  translation left these too).
- **Content:** all-ages, the same as the Vita release. Nothing is added back.

Every hand-made line is listed, with its Japanese, in
**[docs/translations.md](docs/translations.md)**.

### Known issues

- Lines that are red in Japanese show in white.
- Some menu art is still Japanese (the title screen's hint bar, a few
  save-screen parts).

## Installing

You'll need a hacked Vita with the rePatch plugin, and the game installed
(PCSG00122). It works with or without the official 1.01 update.

**Paste-in (easiest):** download `fsn-vita-en-v1.0.1-rePatch.zip` from
Releases and copy its `rePatch` folder to `ux0:` on your Vita. If you
installed the 1.01 update, also copy the small
`fsn-vita-en-v1.0.1-update-1.01-addon.zip` over it (1.01 re-voices a few lines,
so it needs its own script).

**Small download:** `fsn-vita-en-v1.0.1.zip` (7 MB) patches the 7 files from
your own copy of the game into the same `rePatch` folder on your PC, and asks
whether you have the update. Steps are in
[release/README.txt](release/README.txt).

## Credits

- **Mirror Moon:** the original 2008 English fan translation of *Fate/stay night*
  that forms the base of the script
- **The Beast's Lair Ultimate Edition team:** the *Réalta Nua* additions,
  script edits, and Ultimate Edition English patch this project builds on
- **Waku_Waku, Hintay, Nanashi3, Quibi:**
  [PS-HuneX_Tools](https://github.com/Hintay/PS-HuneX_Tools) (MIT), the format
  specs and MZX codec everything here stands on
- **Ross Schlaikjer:** [mangetsu](https://github.com/rschlaikjer/mangetsu),
  HuneX tooling for Tsukihime Remake
- **waterflame321 and Remonade:** the earlier Vita English attempts
  ([Beast's Lair thread 7839](https://forums.nrvnqsr.com/showthread.php/7839))
- **Alyinghood:** [fsnrnue-multiplatform](https://github.com/Alyinghood/fsnrnue-multiplatform),
  the KiriKiri Vita port
- **Joshua MacDonald:** [xdelta](https://github.com/jmacd/xdelta), which the
  patch uses

*Fate/stay night [Réalta Nua]* is © TYPE-MOON. This is an unofficial fan
project; please support the official releases.

## For developers

```
tools/        the Python tools (Python 3 + Pillow)
tests/        self-checks
translation/  manual.tsv: the hand-written lines, checked against the Japanese
release/      the patch kit's apply scripts and readme
docs/         screenshots and the line-by-line translation list
```

| Tool | Does |
|---|---|
| `tools/port.py` | Moves the PC English onto every Vita scene: pairs scenes, matches the Vita Japanese to the PC Japanese, takes the English from the same spot, and lines up pages where the PC merged or split lines. Applies `translation/manual.tsv` and reports anything left over. |
| `tools/mrgd.py` | Unpacks and rebuilds `allscr.mrg` (HuneX `mrgd00` container of MZX-compressed scripts). A no-op rebuild is byte-identical. |
| `tools/xp3.py` | Lists and extracts KiriKiri XP3 archives (the PC release). |
| `tools/mzp.py`, `tools/lz.py` | MZP UI images to PNG and back, with an MZX compressor that really compresses so edited art fits its old slot. |
| `tools/ui.py` | Redraws Japanese UI labels in English in the game's glow style. |
| `tools/fonts.py` | Pulls the Pop and Rounded fonts' wide Latin letters in so the game stops clipping them. |
| `tools/allpac.py` | Writes an entry into `allpac.mrg` in place (the game preloads UI parts as one block); `restore` undoes it. |
| `tools/jump.py` | Test-only build where New Game jumps straight to any scene. |

The MZX codec comes from a clone of
[PS-HuneX_Tools](https://github.com/Hintay/PS-HuneX_Tools), passed as the
first argument:

```sh
python -I tools/mrgd.py <PS-HuneX_Tools> unpack  allscr.mrg out/
python -I tools/port.py <vita scripts> <pc scripts> <out>
python -I tools/mrgd.py <PS-HuneX_Tools> replace allscr.mrg out/ allscr.new.mrg
python tests/test_mrgd.py
```

This repo holds tools and notes only, and never game data.
