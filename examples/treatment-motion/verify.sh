#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
video="$OUT_DIR/C_treatment_motion.mp4"
folder=qa/${1:-final}
mkdir -p "$folder"
ffprobe -v error -show_entries stream=codec_name,codec_type,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames,duration:format=size,duration -of json "$video" | tee "$folder/probe.json"
frames=(0 87 136 193 257 288 324 366 438 467 493 563 600 650 693 716 752 778 811 824 834 837 859 899)
filters=""
for frame in "${frames[@]}"; do filters+="eq(n\\,$frame)+"; done
ffmpeg -v error -y -i "$video" -vf "select=${filters%+}" -fps_mode passthrough -start_number 0 "$folder/%02d.png"
for group in 0 1 2 3; do
 ffmpeg -y -loglevel error -start_number "$((group*6))" -i "$folder/%02d.png" -vf 'scale=432:768:flags=lanczos,tile=3x2:padding=4:color=0x465d64' -frames:v 1 "$folder/grid$group.png"
done
printf "%s\n" "${frames[@]}" > "$folder/frames.txt"
# The footer and the three lines of credits are static. Compare their decoded
# pixels with the final frame across their entire expected display times.
python3 - "$video" "$folder" <<'PY' | tee "$folder/holds.txt"
from pathlib import Path
import sys,json,subprocess
video,folder=sys.argv[1:]
data=json.loads((Path(folder)/'probe.json').read_text())
s,=data['streams']
assert (s['codec_name'],s['width'],s['height'],s['pix_fmt'],s['avg_frame_rate'],s['nb_frames'])==('h264',1080,1920,'yuv420p','30/1','900')
assert float(s['duration'])==30.0
for name,x,y,w,h,first in [('Footer',100,1672,880,72,0),('Credits',200,1212,680,204,834)]:
    frame_size=w*h
    raw=subprocess.check_output(['ffmpeg','-loglevel','error','-i',video,'-vf',f'trim=start_frame={first},crop={w}:{h}:{x}:{y},extractplanes=y','-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','-'])
    assert len(raw)==(900-first)*frame_size
    ref=raw[-frame_size:]
    ink=[i for i,luma in enumerate(ref) if luma<130]
    assert len(ink)>2000
    worst=max(sum(abs(raw[i+offset]-ref[i]) for i in ink)/len(ink) for offset in range(0,len(raw),frame_size))
    print(f'{name} frames {first}–899, {(900-first)/30:.2f} s. Maximum mean text luma difference vs. frame 899 = {worst:.2f} of 255.')
    assert worst<6
PY
