#!/bin/sh
# Same as apply.bat for macOS/Linux; needs xdelta3 (brew/apt install xdelta3).
set -e
src="${1:?usage: ./apply.sh <path to your game's image folder> [1.01 if you installed the update]}"
# The 1.01 update re-voices a few lines and fixes route flags, so it needs its own script.
script=allscr.mrg; [ "$2" = "1.01" ] && script=allscr-1.01.mrg
out="$(dirname "$0")/rePatch/PCSG00122/image"
mkdir -p "$out"
fail() { echo "This file is still encrypted, or isn't PCSG00122 (copy the files from ux0:app). Nothing was changed."; rm -rf "$(dirname "$0")/rePatch"; exit 1; }
echo "Patching allscr.mrg ($script) ..."
xdelta3 -d -f -s "$src/allscr.mrg" "$(dirname "$0")/patches/$script.xdelta" "$out/allscr.mrg" || fail
for f in allpac.mrg allpac.hed marf.mrg marn.mrg popf.mrg popn.mrg; do
  echo "Patching $f ..."
  xdelta3 -d -f -s "$src/$f" "$(dirname "$0")/patches/$f.xdelta" "$out/$f" || fail
done
echo 'Done. Copy the "rePatch" folder onto ux0: of your Vita.'
