#!/bin/zsh
# Renders the opening film, from nothing to a folder that pitwall/film.py can pack.
#
#   BLENDER=/path/to/Blender pitwall/blender/render.sh        needs Blender 5.2, and Python with Pillow
#   python3 pitwall/film.py pitwall/blender/out/film && python3 pitwall/hero.py
#
# About an hour on an Apple M-series Mac. Finished frames are kept, so it can be stopped and started again.
# SCALE=.2 SAMPLES=.1 gives a quick, rough version in a few minutes.
set -e
cd "${0:a:h}"
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
O=$PWD/out
mkdir -p $O/film/{sweep,run,car,wheels,shine,sparks} $O/raw
export PYTHONDONTWRITEBYTECODE=1

blender() {        # shows the useful lines, and stops everything if a step fails
  "$B" -b --python-exit-code 1 -P "$@" 2>&1 | { grep --line-buffered -E '^(built|frame|darkest)|Error|Traceback|\.py"' || true }
  local code=${pipestatus[1]}
  (( code == 0 )) || { echo "Blender stopped with an error" >&2; exit 1 }
}
shoot() {          # folder, frames, width, samples, then what to film
  local w=$(( int($3 * ${SCALE:-1}) )) s=$(( $4 * ${SAMPLES:-1} < 4 ? 4 : int($4 * ${SAMPLES:-1}) ))
  blender film.py -- out=$O/raw/$1 frames=$2 w=$w s=$s ${@:5}
}
zmodload zsh/mathfunc

python3 tex.py

# 1. the camera swings round the car while the lights come on; sharper towards the end, where it settles
shoot sweep 0-69 1040 112 shot=sweep
shoot sweep 70-94 1300 112 shot=sweep
shoot sweep 95-99 1640 160 shot=sweep

# 2. lights out: the circuit runs past, without the car
shoot run 0-11 1300 112 shot=go layer=bg
shoot run 12-95 1000 112 shot=go layer=bg
blender finish.py -- in=$O/raw/sweep out=$O/film/sweep
blender finish.py -- in=$O/raw/run out=$O/film/run steady=75

# 3. the car alone: standing, then under every passing floodlight. The darkest of those becomes the car at speed, the rest the light on it
shoot grid 0 1700 220 shot=go layer=car wheels=0 surge=0
shoot lit 75-94 800 72 shot=go layer=car wheels=1 surge=0
blender carlayer.py -- $(for f in $O/raw/lit/*.exr; do echo $f ${f%.exr}; done)
blender shine.py -- $O/raw/lit 75 94 $(( int(800 * ${SCALE:-1}) )) $O/film/shine
dark=$(cat $O/film/shine/base.txt)
shoot speed $dark 1700 220 shot=go layer=car wheels=1 surge=0
for i in 0 1 2 3 4; do        # the wheels in five steps of an eighth of a turn, blurred just enough to see the spokes go round
  shoot wheel$i $dark 1700 220 shot=go layer=car wheels=1 surge=0 crop=.1,.645,.25,.45 turn=$(( 3.14159265 / 20 * i )) smear=.42
  blender carlayer.py -- $O/raw/wheel$i/0$dark.exr $O/film/wheels/$i
done
blender carlayer.py -- $O/raw/grid/000.exr $O/film/car/grid $O/raw/speed/0$dark.exr $O/film/car/speed

# 4. sparks from under the floor
blender sparks.py -- $O/film/sparks 18
echo "done: $O/film"
