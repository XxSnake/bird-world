#!/bin/bash
# render.sh outdir [first last] - full-quality frames, coarse to fine; safe to stop and restart (finished frames are skipped)
cd "$(dirname "$0")"; O=${1:-out/final}; A=${2:-0}; B=${3:-2591}
for s in "0 8" "4 8" "2 4" "1 2"; do set -- $s; ./bin/${BIN:-film} "$O" 1280 720 8 $((A+$1)) "$B" "$2" >> "$O.log" 2>&1 || exit 1; done
echo done >> "$O.log"
