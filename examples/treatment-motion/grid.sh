set -eu
name=$1
columns=$2
size=$3
shift 3
rows=$(( ($# + columns - 1) / columns ))
printf "file '%s'\n" "$@" > qa/list
ffmpeg -loglevel error -y -f concat -safe 0 -i qa/list -vf "scale=$size:-1,tile=${columns}x${rows}:padding=2" -frames:v 1 "qa/$name.jpg" -q:v 2
