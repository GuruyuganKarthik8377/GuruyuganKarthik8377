#!/bin/zsh
# The two indoor scenes, start to finish: rooms.sh /path/to/Blender [scale] [samples]. About three minutes on an M-series Mac.
# Makes winner.webp, winner-phone.webp, pit.webp, pit-car.webp and pit-wheels.webp in the folder above.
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
"$B" -b --python-exit-code 1 -P carlayer.py -- out/rooms/mask.exr out/rooms/mask > /dev/null
"$B" -b --python-exit-code 1 -P finish.py -- in=out/rooms out=out/rooms > /dev/null
python3 cutout.py
