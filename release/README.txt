Fate/stay night [Realta Nua] - PS Vita English Patch
====================================================

Puts the Ultimate Edition English script into the Japanese PS Vita release
(PCSG00122), with English menus. You keep the Vita's voice acting, art and
presentation. Nothing from the game is included here: the patch turns YOUR
OWN copy of the game's files into English ones.

Project page: https://github.com/Shrxmy/fsn-realta-nua-vita-en


What you need
-------------
- A hacked Vita (HENkaku / Enso) with the rePatch plugin installed
- Your own copy of PCSG00122 (with or without the official 1.01 update)
- A PC (Windows: everything is included; macOS/Linux: install xdelta3)


Install
-------
1. Back up your save: with VitaShell, copy ux0:user/00/savedata/PCSG00122
   somewhere safe.

2. Get decrypted copies of these 7 files from the game:
     allscr.mrg  allpac.mrg  allpac.hed  marf.mrg  marn.mrg  popf.mrg  popn.mrg
   Take them from ux0:app even if you installed the 1.01 update.
   Installed games are encrypted, so copying them straight over USB won't
   work. In VitaShell:
     a. Go to ux0:app, highlight PCSG00122, press Triangle and choose
        "Open decrypted".
     b. Open the image folder, mark the 7 files with Square, press
        Triangle and choose "Copy".
     c. Go to ux0:data, make a new folder (e.g. fsn), open it, press
        Triangle and choose "Paste". (allpac.mrg is 1.5 GB, so you need
        about 1.6 GB free.)
     d. Move that folder to your PC (USB or FTP).
   You can delete ux0:data/fsn once the patch is made.

3. Windows: run apply.bat, drag that folder onto its window, then answer
   whether you installed the official 1.01 update.
   macOS/Linux: ./apply.sh <that folder>   (add 1.01 at the end if you
   installed the update)
   It makes a "rePatch" folder next to apply.bat. If it says a file doesn't
   match, the file is still encrypted (redo step 2) or your copy is a
   different version; compare with the list at the bottom.

4. Copy the "rePatch" folder to ux0: on your Vita (merge it if you already
   have one), so you end up with ux0:rePatch/PCSG00122/image/allscr.mrg etc.

5. Start the game.

Uninstall: delete ux0:rePatch/PCSG00122.


What's translated
-----------------
- Story: the Beast's Lair "Ultimate Edition" English script, word for word,
  fitted to the Vita's pacing.
- About 160 lines that only exist on the Vita (or that the PC script handles
  differently) were translated by hand in the same style. They are listed
  openly on the project page (manual.tsv).
- Menus and system screens are redrawn in English.
- Left in Japanese on purpose: the small pink hint bubbles.
- Known: a few lines that are red in Japanese show in white.
- All-ages, the same content as the Vita release.


Credits
-------
- The Beast's Lair Ultimate Edition team: the English translation
- Waku_Waku, Hintay, Nanashi3, Quibi: PS-HuneX_Tools, the format work this
  stands on
- Ross Schlaikjer: mangetsu (HuneX tooling)
- waterflame321 and Remonade: earlier Vita English attempts
- Alyinghood: fsnrnue-multiplatform
- Fate/stay night [Realta Nua] is (c) TYPE-MOON / KADOKAWA. This is an
  unofficial fan project. Please support the official releases.

tools/xdelta3.exe is xdelta 3.0.11 by Joshua MacDonald, under the GNU GPL v2.
Its full source is included as tools/xdelta3-3.0.11.tar.gz
(https://github.com/jmacd/xdelta).


Expected original files (SHA-1)
-------------------------------
fb42fa26d67a43a70d2fde39436dddd1b768fc6c  allscr.mrg
624c188d7ef8f7507a092cf3d1deaeadfcdb7f20  allpac.mrg
7fa0881aada347e6c33ff8b1726ec20fe55cd53c  allpac.hed
492be6a9e71267c966b7f61ff85da5c3a51e836a  marf.mrg
9b8f13641a27494dac6c0755ff84cb2b1c64c0b1  marn.mrg
2caed7b7efed1ff0edb70880e5fc39416bdc8df4  popf.mrg
41e82b7d5604a04eff4f747d6e3320b8c2f10527  popn.mrg
