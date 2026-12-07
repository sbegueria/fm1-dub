#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# (1.6.0) A long video with the final screen at its end (YouTube's end-screen elements: tools/end_screen.py in the
# vidlong worktree, its --lead + --dur seconds): the final screen fading in over the video's last LEAD seconds and
# running DUR seconds past its end, the video's last frame held under it; the sound the master's, untouched, and DUR
# seconds of silence after it (AAC 320 kb/s). The picture is encoded again whole (H.264 CRF 16, slow), in one pass:
# a stream-copied head joined to an encoded tail put frames out of order at the seam (a copy cut goes by the decoding
# order), so there is no seam.
#   append_endscreen.sh VIDEO.mp4 ENDSCREEN.mp4 MASTER.wav OUT.mp4      LEAD=1.0 DUR=10 (end_screen.py's)
#   (VIDEO: tools/make_longset.sh's or composite_bg.sh's, 30 fps; under nice, ffmpeg with 2 threads)
set -e
V=$1; E=$2; M=$3; OUT=$4
[ -f "$V" ] && [ -f "$E" ] && [ -f "$M" ] && [ -n "$OUT" ] || { sed -n 3,10p "$0"; exit 1; }
LEAD="${LEAD:-1.0}"; DUR="${DUR:-10}"
NF=$(nice -n 19 ffmpeg -nostats -i "$V" -map 0:v -c copy -f null - 2>&1 | grep -o "frame= *[0-9]*" | tail -1 | grep -o "[0-9]*")
LEN=$(echo "scale=6; $NF / 30" | bc)
T=$(echo "$LEN + $DUR" | bc)
echo "  $V: $NF frames ($LEN s); the final screen from $(echo "$LEN - $LEAD" | bc) s, to $T s"
nice -n 19 ffmpeg -nostats -loglevel error -threads 2 -y -i "$V" -i "$E" -i "$M" -filter_complex \
    "[0:v]tpad=stop_mode=clone:stop_duration=$DUR[m];[1:v]format=yuva420p,fade=t=in:st=0:d=$LEAD:alpha=1,setpts=PTS+($LEN-$LEAD)/TB[e];[m][e]overlay=0:0:eof_action=pass,format=yuv420p[v];[2:a]apad[a]" \
    -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -r 30 -threads 2 \
    -c:a aac -b:a 320k -ar 48000 -movflags +faststart -t "$T" "$OUT"
NO=$(nice -n 19 ffmpeg -nostats -i "$OUT" -map 0:v -c copy -f null - 2>&1 | grep -o "frame= *[0-9]*" | tail -1 | grep -o "[0-9]*")
echo "  $OUT: $NO frames ($(echo "scale=2; $NO / 30" | bc) s; the video's $NF and $(echo "$DUR * 30" | bc | cut -d. -f1) of the final screen)"
