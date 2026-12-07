#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# (1.6.0) The long listening videos of a ready-made set, played whole in Set mode with a ghost performer's moves on
# top (tests/film/42-bchannel-hour.amb, B-Channel, an hour; tests/film/43-uptown-30.amb, Uptown, 30 minutes): 1920x1080,
# the screen alone (tools/film.py --layout center). tools/make_set.sh's pipeline (the Winter Set hour), for any take:
# the songs found by their cues ("bar 0 N NAME: ..." at each downbeat, NAME in capitals, digits and hyphens allowed:
# MO7B, Q-LOOP, VERSE 1), their names for the captions and the chapters given as the set names them (NAMES).
# tools/make_set.sh is left as it was (21-set's own script).
#   1. the film to /dev/null: the WAV, the cue sheet and the song log; each song's loudness measured, its gain set to
#      bring it near TARGET (-16 LUFS), ramped over 8 s from each downbeat; the Mix's held echo ridden down DIP dB;
#      fades, a true-peak limiter; the levels after, the limiter's work, the longest quiet stretch and the tempo
#      across each Mix (levels.txt); the captions and the chapters from the cues
#   (PAGECHECK=1) the take again with every page change taken out (the Arrangement page from the film's start, the
#      HOME, EDIT and SEL taps and the ALGORITHM turns replaced by waits as long): its WAV the first's, sample for
#      sample (a page changes the picture only)
#   2. the film into a named pipe, tools/film.py encoding the picture alone; its WAV compared with the first; the
#      mastered audio muxed in; a thumbnail
#   3. (STEMS) the stems: each of the screen's pictures alone a video of its own, frame for frame with the film
#   TAKE=42-bchannel-hour NAMES="Q-Loop|Quadrant Dub|.." B=DUB-1-bchannel-1h OUT=dir WORK=dir tools/make_longset.sh
#   GAINS="g1 .. gn"    the songs' gains (dB) by hand, in place of the measured ones
#   PASS1=1             stop after the master (no picture)
#   PAGECHECK=1         with PASS1: the page check after pass 1
#   STEMS=1 | STEMS=name,name    pass 3 after the rest; STEMS_ONLY=1 the stems without pass 2
#   THUMB_T=s THUMB_TITLE= THUMB_SUB= THUMB_BADGE=     the thumbnail's frame and words
set -e
cd "$(dirname "$0")/.."
PY="${PYTHON:-.venv/bin/python3}"
N="${TAKE:?TAKE=the take name in tests/film, no .amb}"
SCRIPT="${SCRIPT:-tests/film/$N.amb}"
OUT="${OUT:?OUT=the output directory}"
WORK="${WORK:?WORK=the work directory}"
B="${B:?B=the base name of the videos}"
NAMES="${NAMES:?NAMES=the piece names, separated by |}"
TARGET="${TARGET:--16}"
DIP="${DIP:-5}"
LIMIT="${LIMIT:-0.84}"
FF="nice -n 19 ffmpeg -threads 2"
mkdir -p "$OUT" "$WORK/p1" "$WORK/p2"

echo "== pass 1: the audio, the cue sheet, the song log"
rm -f "$WORK/p1/$N.film"
ln -sf /dev/null "$WORK/p1/$N.film"
nice -n 19 build/host/amb_host "$SCRIPT" "$WORK/p1" > "$WORK/cues.log" || true
if grep -q FAIL "$WORK/cues.log" || ! grep -q '^host:' "$WORK/cues.log"; then
    grep -E 'FAIL|^line' "$WORK/cues.log" || tail -3 "$WORK/cues.log"
    exit 1
fi
grep '^line' "$WORK/cues.log" && { echo "(a line of the take not run as written: above)"; exit 1; }
grep '^@' "$WORK/cues.log" > "$OUT/cues.txt"

# each cue's bar as asked against the bar it came on (a `bar` already past doesn't wait: a timing slip)
"$PY" - "$SCRIPT" "$OUT/cues.txt" <<'EOF'
import re, sys
asked = [int(m[1]) for l in open(sys.argv[1], encoding="utf-8") if (m := re.match(r"bar (\d+) ", l))]
got = [int(m[1]) for l in open(sys.argv[2], encoding="utf-8") if (m := re.match(r"@ \S+\s+bar (\d+) ", l))]
bad = [(i, a, g) for i, (a, g) in enumerate(zip(asked, got)) if a != g]
assert len(asked) == len(got) - sum(1 for l in open(sys.argv[2]) if re.match(r"@ \S+\s+bar \d+\s+(THE )?END:", l)), (len(asked), len(got))
print("  the cues: %d, each on its bar%s" % (len(asked), "" if not bad else ": NOT %s" % bad))
sys.exit(1 if bad else 0)
EOF

"$PY" - "$OUT/cues.txt" "$WORK" "$WORK/p1/$N.wav" "$OUT/chapters.txt" "$TARGET" "$DIP" "$NAMES" $GAINS <<'EOF'
import re, subprocess, sys
cues, work, wav, chap, target, DIP, names = sys.argv[1:8]
target, DIP, names = float(target), float(DIP), names.split("|")
hand = [float(g) for g in sys.argv[8:]]
S, end = [], None
for line in open(cues, encoding="utf-8"):
    m = re.match(r"@ (\d+):(\d+\.\d)\s+bar \d+\s+(\d) ([A-Z0-9][A-Z0-9 \-]*?):", line)
    t = lambda: int(m[1]) * 60 + float(m[2])
    if m:
        k = int(m[3])
        assert names[k - 1].upper() == m[4].strip(), (k, names[k - 1], m[4])
        S.append([max(t() - 0.6, 0.0), k, names[k - 1]])
    m = re.match(r"@ (\d+):(\d+\.\d)\s+bar \d+\s+THE END:", line)
    if m:
        end = t()
assert S and end and [s[1] for s in S] == list(range(1, len(names) + 1)), (S, end)
S[0][0] = 0.0
def lufs(a, b):
    o = subprocess.run(["nice", "-n", "19", "ffmpeg", "-threads", "2", "-nostats", "-ss", "%.2f" % a, "-to", "%.2f" % b,
                        "-i", wav, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    o = o[o.rindex("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", o)[1]), float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", o)[1])
G, rows = [], []
for i, (t, k, name) in enumerate(S):
    b = S[i + 1][0] if i + 1 < len(S) else end
    I, pk = lufs(t, b)
    g = hand[i] if i < len(hand) else round(target - I, 1)
    G.append(g)
    rows.append("%d %-13s %7.1f-%7.1f s  raw %6.1f LUFS  peak %5.1f dBTP  gain %+5.1f dB" % (k, name, t, b, I, pk, g))
open(work + "/songs.txt", "w").write("\n".join(rows) + "\n")
print("\n".join(rows))
with open(work + "/captions.tsv", "w", encoding="utf-8") as f:
    for i, (t, k, name) in enumerate(S):
        f.write("%.1f\t%d of %d \u00b7 %s\n" % (3.0 if i == 0 else t + 4.5, k, len(S), name))
with open(chap, "w", encoding="utf-8") as f:
    for t, k, name in S:
        s = int(t)
        f.write("%d:%02d %d \u00b7 %s\n" % (s // 60, s % 60, k, name))
X, R = [s[0] for s in S[1:]], 4.0
def env(i):
    if i == len(X):
        return "%.2f" % G[i]
    a, b = X[i] + 0.5, X[i] + 0.5 + 2 * R
    return "if(lt(t,%.2f),%.2f,if(lt(t,%.2f),%.2f+(%.2f)*(t-%.2f)/%.1f,%s))" % (a, G[i], b, G[i], G[i + 1] - G[i], a, 2 * R, env(i + 1))
dip = "".join("-%.1f*max(0,min(min(1,(t-%.2f)/1.5),(%.2f-t)/1.5))" % (DIP, x - 7.5, x + 3.0) for x in X)
open(work + "/gain.txt", "w").write("pow(10,(%s%s)/20)\n%.1f\n%s\n" % (env(0), dip, end, " ".join("%.2f" % s[0] for s in S)))
EOF
cat "$OUT/chapters.txt"
E=$(sed -n 1p "$WORK/gain.txt")
FADE=$(sed -n 2p "$WORK/gain.txt")
echo "== mastering (fade-in 10 s, fade-out 20 s from $FADE s, the songs' gains, the limiter at $LIMIT)"
$FF -nostats -loglevel error -y -i "$WORK/p1/$N.wav" -af "volume='$E':eval=frame,afade=t=in:st=0:d=10,afade=t=out:st=$FADE:d=20,aresample=48000" \
    -c:a pcm_f32le "$WORK/gained.wav"
$FF -nostats -loglevel error -y -i "$WORK/gained.wav" -af "aresample=192000,alimiter=limit=$LIMIT:attack=5:release=300:level=disabled,aresample=48000" \
    -t "$(echo "$FADE + 20" | bc)" -c:a pcm_s24le "$OUT/$B-master.wav"
$FF -nostats -i "$OUT/$B-master.wav" -af ebur128=peak=true -f null - 2>&1 | grep -A14 Summary | grep -E ' I:| LRA:| Peak:'

echo "== the measurements (levels.txt)"
nice -n 19 "$PY" - "$WORK" "$OUT/$B-master.wav" "$WORK/p1/$N-tlog.txt" "$OUT/levels.txt" <<'EOF'
import re, subprocess, sys
import numpy as np
work, master, tlog, outf = sys.argv[1:5]
lines = open(work + "/gain.txt").read().split("\n")
end = float(lines[1])
X = [float(x) for x in lines[2].split()]
songs = open(work + "/songs.txt").read().strip().split("\n")
out = ["Raw, then mastered (each song from its downbeat to the next; the fades in the first and the last):"]
def lufs(a, b):
    o = subprocess.run(["ffmpeg", "-threads", "2", "-nostats", "-ss", "%.2f" % a, "-to", "%.2f" % b, "-i", master, "-af",
                        "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    o = o[o.rindex("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", o)[1]), float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", o)[1])
for i, row in enumerate(songs):
    a = X[i]
    b = X[i + 1] if i + 1 < len(X) else end
    I, pk = lufs(a, b)
    out.append("  %s  ->  %6.1f LUFS, peak %5.1f dBTP" % (row, I, pk))
o = subprocess.run(["ffmpeg", "-threads", "2", "-nostats", "-i", master, "-af", "ebur128=peak=true", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
o = o[o.rindex("Summary:"):]
out.append("The whole master: %s LUFS, LRA %s LU, true peak %s dBTP; %.1f s long" % (
    re.search(r"I:\s+(-?[\d.]+) LUFS", o)[1], re.search(r"LRA:\s+(-?[\d.]+) LU", o)[1],
    re.search(r"Peak:\s+(-?[\d.]+) dBFS", o)[1], end + 20))
def read(p):
    w = subprocess.run(["ffmpeg", "-threads", "2", "-nostats", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", "2",
                        "-ar", "48000", "-"], capture_output=True).stdout
    return np.frombuffer(w, dtype=np.float32).reshape(-1, 2)
pre, post = read(work + "/gained.wav"), read(master)[240:]
n = min(len(pre), len(post))
blk = 4800
k = n // blk
def blocks(a, f):
    a = a[:k * blk].reshape(k, blk, 2)
    return f(a)
pk_pre = blocks(pre, lambda a: np.abs(a).max(axis=(1, 2)))
pk_post = blocks(post, lambda a: np.abs(a).max(axis=(1, 2)))
gr = 20 * np.log10(np.maximum(pk_pre, 1e-9) / np.maximum(pk_post, 1e-9))
loud = pk_pre > 10 ** (-40 / 20)
out.append("The limiter (100 ms blocks, its gain reduction at the block's peak): over 0.5 dB in %.2f%%, over 1 dB in %.2f%%, "
           "over 2 dB in %.3f%%, over 3 dB in %.3f%% of the blocks; the most %.1f dB" %
           (100 * np.mean(gr > 0.5), 100 * np.mean(gr > 1), 100 * np.mean(gr > 2), 100 * np.mean(gr > 3), gr[loud].max()))
for i in range(len(X)):
    a = int(X[i] * 10)
    b = int((X[i + 1] if i + 1 < len(X) else end) * 10)
    g = gr[a:b]
    out.append("  song %d: over 1 dB in %.2f%%, over 2 dB in %.3f%%, the most %.1f dB" % (i + 1, 100 * np.mean(g > 1), 100 * np.mean(g > 2), g.max()))
w = 2400
m = int(end * 48000) // w
r = post[:m * w].reshape(m, w, 2)
db = 10 * np.log10(np.mean(r.astype(np.float64) ** 2, axis=(1, 2)) + 1e-20)
q = db < -60
run, best, at = 0, 0, 0
for j in range(20, m):
    run = run + 1 if q[j] else 0
    if run > best:
        best, at = run, j - run + 1
out.append("The longest stretch under -60 dBFS (50 ms RMS) from 1 s to the fade-out: %.2f s (at %.1f s)" % (best * w / 48000, at * w / 48000))
clip = int(np.sum(np.abs(post) >= 0.999))
out.append("Samples at full scale in the master: %d" % clip)
try:
    T = np.loadtxt(tlog, usecols=(1, 2, 3, 4, 12))
    out.append("The tempo across each Mix (the last 10 bars of each song, then the next's first 2, bar by bar):")
    for i in range(1, len(X)):
        sel = (T[:, 0] > X[i] - 25.0) & (T[:, 0] < X[i] + 5.0)
        seg = T[sel]
        bl = 240.0 / seg[-1, 1]
        bars = []
        for t0 in np.arange(X[i] - 10 * bl, X[i] + 2 * bl - 0.01, bl):
            j = np.argmin(np.abs(seg[:, 0] - t0))
            bars.append("%.1f" % seg[j, 1])
        out.append("  into song %d: %s" % (i + 1, " ".join(bars)))
except Exception as e:
    out.append("(no song log: %s)" % e)
open(outf, "w").write("\n".join(out) + "\n")
print("\n".join(out))
EOF

if [ -n "$PAGECHECK" ]; then
    echo "== the page check: the take with no page changes, its WAV against pass 1's"
    mkdir -p "$WORK/pc"
    # (the film's part: its first HOME, EDIT or SEL tap made SEL's, the Arrangement page from there to the end; every
    # later one a wait of a tap's 80 ms, an ALGORITHM turn a wait of its clicks' 80 ms each, a spin 1 ms; the page
    # expectations left out. The moves' keys are all played on the Arrangement page in the take too)
    awk '
        /^splashrun/ { film = 1 }
        film && /^tap (HOME|EDIT|SEL)$/ { if (!sel) { print "tap SEL"; sel = 1 } else print "wait 80"; next }
        film && /^turn ALGO / { n = $3; if (n < 0) n = -n; print "wait " n * 80; next }
        film && /^spin ALGO / { print "wait 1"; next }
        film && /^expect (view|screen) / { next }
        { print }
    ' "$SCRIPT" > "$WORK/pc/$N.amb"
    ln -sf /dev/null "$WORK/pc/$N.film"
    nice -n 19 build/host/amb_host "$WORK/pc/$N.amb" "$WORK/pc" > "$WORK/pc/cues.log" || true
    if grep -q FAIL "$WORK/pc/cues.log"; then grep FAIL "$WORK/pc/cues.log" | head; exit 1; fi
    if cmp "$WORK/p1/$N.wav" "$WORK/pc/$N.wav"; then
        echo "  the same, sample for sample: the pages change the picture only"
    else
        echo "  NOT the same: see $WORK/pc"
        exit 1
    fi
fi
[ -n "$PASS1" ] && exit 0

stems() {
    echo "== pass 3: the stems (${STEMS:-all}), into $OUT/stems"
    mkdir -p "$OUT/stems" "$WORK/p3"
    ln -sf /dev/null "$WORK/p3/$N.film"
    S=$STEMS
    [ "$S" = 1 ] || [ -z "$S" ] && S=all
    AMB_STEMS="$OUT/stems $S" nice -n 19 build/host/amb_host "$SCRIPT" "$WORK/p3" > "$WORK/cues3.log" || true
    cmp "$WORK/p1/$N.wav" "$WORK/p3/$N.wav"
    grep '^@' "$WORK/cues3.log" | cmp - "$OUT/cues.txt"
    echo "  the same run, sample for sample"
    ls -la "$OUT/stems"
}
[ -n "$STEMS_ONLY" ] && { stems; exit 0; }

echo "== pass 2: the picture, through a pipe"
rm -f "$WORK/p2/$N.film"
mkfifo "$WORK/p2/$N.film"
FILM_THREADS=2 nice -n 19 "$PY" tools/film.py "$WORK/p2/$N.film" - "$WORK/video.mp4" --layout center --captions "$WORK/captions.tsv" \
    --crf 16 --preset slow &
FP=$!
nice -n 19 build/host/amb_host "$SCRIPT" "$WORK/p2" > "$WORK/cues2.log" || true
wait $FP
rm -f "$WORK/p2/$N.film"
cmp "$WORK/p1/$N.wav" "$WORK/p2/$N.wav"
grep '^@' "$WORK/cues2.log" | cmp - "$OUT/cues.txt"
echo "  the two runs are the same, sample for sample"

echo "== mux"
$FF -nostats -loglevel error -y -i "$WORK/video.mp4" -i "$OUT/$B-master.wav" -map 0:v -map 1:a \
    -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart "$OUT/$B.mp4"

echo "== thumbnail"
TT="${THUMB_T:-60}"
$FF -nostats -loglevel error -y -ss "$TT" -i "$WORK/video.mp4" -frames:v 1 "$WORK/thumb-frame.png"
nice -n 19 "$PY" - "$WORK/thumb-frame.png" "$OUT/$B-thumb.jpg" "${THUMB_TITLE:-SET}" "${THUMB_SUB:-}" "${THUMB_BADGE:-}" <<'EOF'
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
src, dst, title, sub, badge = sys.argv[1:6]
F = "assets/fonts/BarlowSemiCondensed-"
W, H = 1280, 720
bg = Image.new("RGB", (W, H))
d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=(int(12 + 18 * t), int(16 + 30 * t), int(26 + 46 * t)))
glow = Image.new("RGB", (W, H), (0, 0, 0))
ImageDraw.Draw(glow).ellipse([700, 40, 1260, 600], fill=(60, 110, 150))
bg = Image.blend(bg, glow.filter(ImageFilter.GaussianBlur(120)), 0.35)
sc = Image.open(src).convert("RGB").crop((480, 60, 1440, 1020)).resize((560, 560), Image.LANCZOS)
mask = Image.new("L", sc.size, 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, 559, 559], 28, fill=255)
bg.paste(sc, (660, 80), mask)
d = ImageDraw.Draw(bg)
f = ImageFont.truetype(F + "Bold.ttf", 150)
while d.textlength(title, font=f) > 580:
    f = ImageFont.truetype(F + "Bold.ttf", f.size - 6)
d.text((60, 96), title, font=f, fill=(238, 242, 246))
d.text((64, 262), sub, font=ImageFont.truetype(F + "SemiBold.ttf", 52), fill=(176, 196, 216))
if badge:
    fb = ImageFont.truetype(F + "Bold.ttf", 64)
    w = d.textlength(badge, font=fb)
    d.rounded_rectangle([56, 440, 92 + w, 522], 10, fill=(92, 196, 204))
    d.text((74, 446), badge, font=fb, fill=(16, 20, 26))
d.text((60, 600), "generative dub for the M-VAVE FM-1", font=ImageFont.truetype(F + "SemiBold.ttf", 40), fill=(92, 196, 204))
bg.save(dst, quality=92)
EOF
[ -n "$STEMS" ] && stems
ls -la "$OUT"
