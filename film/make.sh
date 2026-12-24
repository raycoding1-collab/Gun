#!/bin/bash
# Full film: ./make.sh WORKDIR [frames|finish]   (resumable: finished frames are skipped)
# Needs: pip install bpy numpy scipy numba opencv-python-headless scikit-image OpenEXR ; g++ ; ffmpeg
set -e; W=${1:?workdir}; STEP=${2:-all}; PY=${PY:-python3}; cd "$(dirname "$0")"; mkdir -p "$W"
export VOL_SO="$W/vol.so" OMP_NUM_THREADS=2; [ -f "$VOL_SO" ] || g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o "$VOL_SO" vol.cpp
N=$($PY -c "import timeline as T; print(T.TOTAL)")
if [ "$STEP" != finish ]; then
  for k in 0 1; do $PY -W ignore render.py "$W/hdr" --scale ${SCALE:-.85} --spp ${SPP:-10} --threads 2 --frames $k:$N:2 > "$W/render_$k.log" 2>&1 & done; wait
fi
if [ "$STEP" != frames ]; then
  $PY -W ignore post.py "$W/hdr" "$W/png"; $PY audio.py "$W/score.wav"
  ffmpeg -y -loglevel error -framerate 24 -i "$W/png/f%05d.png" -i "$W/score.wav" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -shortest "$W/gravemouth.mp4"
fi
