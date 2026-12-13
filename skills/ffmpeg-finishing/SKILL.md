---
name: ffmpeg-finishing
description: Finish a frame sequence into a 1080x1920 H.264 and AAC master. Use for the procedure-ad encode and for HyperFrames output that needs square pixels or a loudness pass.
---

# FFmpeg finishing

`examples/procedure-ad/encode.sh` is the master encode.

## Picture

- Input: `final/%04d.jpg` at 30 fps, full-range JPEGs from Chrome.
- `scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1`
- Color tags: bt709 primaries, matrix, and transfer.
- `libx264`, CRF 18, maxrate 18M, `+faststart`, 18.5 s, 30 fps.

The public preview in `media/preview.mp4` is a smaller encode (CRF 25, AAC around 128 kb/s) of that same timeline. Do not replace the master settings with the preview settings.

## HyperFrames output

The cinematic render copies the video stream and sets `h264_metadata=sample_aspect_ratio=1/1` so players do not stretch a non-square SAR. It does not re-encode the picture for that fix.

## Audio

Map the wav and the frames explicitly (`-map 0:v -map 1:a`). AAC at 48 kHz. After the mux, `verify.py` probes duration, frame count, pixel format, channel count, and loudness. A file that is 555 frames of picture and the wrong duration fails.

## Version

Production used FFmpeg 7.1. The scripts also run on FFmpeg 6 (`loudnorm` JSON, libx264, AAC). Check `ffmpeg -version` when a filter name fails rather than guessing a different command.
