#!/bin/zsh
# The podium, the garage and the track-limits replay, start to finish: rooms.sh /path/to/Blender [scale] [samples]. About three minutes on an M-series Mac.
# Makes winner.webp, winner-phone.webp, pit.webp, pit-car.webp, pit-wheels.webp and limits-*.webp in the folder above.
set -e
cd "${0:A:h}"; export PYTHONDONTWRITEBYTECODE=1
B=${1:?path to Blender}; K=${2:-1}; S=${3:-280}
[[ -f tex/side_L.png ]] || python3 tex.py
[[ -f tex/p1.png ]] || python3 props.py
rm -rf out/rooms; mkdir -p out/rooms
run() { "$B" -b --python-exit-code 1 -P $1.py -- out=out/rooms/$2.exr s=$S ${@:3} | grep '^frame'; }
run podium winner scale=$((2 * K))
run podium winner-phone phone=1 scale=$((1.2 * K))
run garage bg layer=bg scale=$((2 * K))
run garage all layer=all scale=$((2 * K))
run garage spin layer=all spin=1 scale=$((2 * K))
run garage mask layer=mask scale=$((2 * K))
run replay wide-bg layer=bg scale=$((2 * K))
run replay wide-all layer=all scale=$((2 * K))
run replay wide-mask layer=mask scale=$((2 * K))
for i in 1 2 3 4; do run replay wide-turn$i layer=all turn=$i scale=$((2 * K)); done
run replay edge view=edge scale=$((1.4 * K))
"$B" -b --python-exit-code 1 -P carlayer.py -- out/rooms/mask.exr out/rooms/mask out/rooms/wide-mask.exr out/rooms/wide-mask > /dev/null
"$B" -b --python-exit-code 1 -P finish.py -- in=out/rooms out=out/rooms > /dev/null
python3 cutout.py
