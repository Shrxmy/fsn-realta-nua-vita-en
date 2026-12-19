#!/bin/sh
# Same as apply.bat for macOS/Linux; needs xdelta3 (brew/apt install xdelta3).
set -e
src="${1:?usage: ./apply.sh <path to your game's image folder>}"
out="$(dirname "$0")/rePatch/PCSG00122/image"
mkdir -p "$out"
for f in allscr.mrg allpac.mrg allpac.hed marf.mrg marn.mrg popf.mrg popn.mrg; do
  echo "Patching $f ..."
  xdelta3 -d -f -s "$src/$f" "$(dirname "$0")/patches/$f.xdelta" "$out/$f" || {
    echo "This file is still encrypted, or isn't PCSG00122 app 1.00 (no updates). Nothing was changed."; rm -rf "$(dirname "$0")/rePatch"; exit 1; }
done
echo 'Done. Copy the "rePatch" folder onto ux0: of your Vita.'
