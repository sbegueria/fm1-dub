#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""(1.6.0) The Basic Channel set's eight pieces as one WORK (build/bcset/bcset-work.dub1), for tests/film/40-bcset.amb
and tools/make_sets.sh (ONLY=bc) to make sets/b-channel.dub1 from (build/design/BCSET-1.6.0.md explains each piece).

  1-2  the user's own two, as saved on the FM-1 (a Sets-page backup: Q-Loop in piece 1, still named Basic; Quadrant Dub
       I, the reworked Concrete, in piece 5), taken whole: every value, the ping loops, the recipe, the seed
  3-8  six drafts, each after one record's profile (dubtechno-analysis, classics/): a stock recipe's piece as a fresh
       FM-1 has it (Basic's or Steppers', the simulator's own `pardump`), then the values below; the user tunes them
       on the FM-1

  tools/make_bcset.py BACKUP [OUT]      (BACKUP: dub1-backup-20261126-2103.dub1; OUT: build/bcset/bcset-work.dub1)
  tools/make_bcset.py --tuned BACKUP [OUT]
                                        (the user's tuning, 2026-12-01: the B-Channel set as stored on the FM-1 after
                                        tuning, from a backup holding it, dub1-backup-20261201-0946.dub1, taken whole
                                        as the WORK; the drafts below are where it started)
  tools/make_bcset.py --retune [WORK]   (1.6.1, the owner's beta1 test, 2026-12-07: RETUNE's values into the WORK, in
                                        place; --tuned applies them too)

The values are the parameters' own (firmware/src/dsp/amb.h, en_param_info: the names `pardump` writes); a comment says
what the knob shows. Rhythms beat-separated, x a hit, X an accent. Needs build/host/amb_host (host/build_host.sh).
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dub1_container as D  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HOST = ROOT / "build/host/amb_host"
NPAR = 235                                       # (format 42's P_NPARAMS)
P_TUNE, P_MIDI, P_SMODE = 16, 17, 158
P_DSTEP0 = 171                                   # (the drum steps' 55 words: 11 bits a step, lane d's step s at bit
                                                 # 11 (16d + s))
TRANS_MIX = 2                                    # (EN_TRANS_NAME: LP, Segue, Mix)
SET_MODE = 2                                     # (EN_SMODE_NAME: Endless, Song, Set)
P_DECAY, P_NWIDTH = 13, 121
# (1.6.1) the owner's values after the noise's Width fix (BETA1-1.6.1-HOWTO): Q-Loop's noise from near the middle (its
# glide Rise 100 opening it out) and its chords' Decay up so that the Decay glide is heard; Quadrant Dub's ping-pong wider
RETUNE = {"Q-Loop": {P_NWIDTH: 10, P_DECAY: 60}, "Quadrant Dub": {P_NWIDTH: 40}}
LANES = ("Kick", "Shaker", "Open", "Rim", "Clap")


def steps(fig):
    """'x...|x.x.|X...|x.x.' -> (the steps' bits, the accents' bits)"""
    f = fig.replace("|", "")
    assert len(f) == 16, fig
    return sum(1 << i for i, c in enumerate(f) if c in "xX"), sum(1 << i for i, c in enumerate(f) if c == "X")


def i16(v):
    return v - 65536 if v >= 32768 else v


def fresh_dumps():
    """a fresh simulator's pieces (a new FM-1's), each as `pardump` writes it: {piece: [(index, name, value)]}"""
    out = {}
    with tempfile.TemporaryDirectory() as t:
        amb = Path(t) / "fresh.amb"
        amb.write_text("wait 600\n" + "".join("piece %d\nwait 50\npardump %s/p%d.txt\n" % (p, t, p) for p in range(8)))
        subprocess.run([str(HOST), str(amb), t], check=True, capture_output=True)
        for p in range(8):
            rows, i = [], 0
            for line in (Path(t) / ("p%d.txt" % p)).read_text().split("\n"):
                if not line or line.startswith("pool="):
                    continue
                k, v = line.split("=")
                if k.startswith("#"):
                    i = int(k[1:])
                else:
                    while i in (P_TUNE, P_MIDI):
                        i += 1
                rows.append((i, k, int(v)))
                i += 1
            assert rows[-1][0] == NPAR - 1, rows[-1]
            out[p] = rows
    return out


# (Mode's scale as a pool: bit i, semitone i over the root; amb.c's MODES, the ones used here)
POOL = {"Major": 0xAB5, "Dorian": 0x6AD, "Minor": 0x5AD}
MODE = {"Major": 0, "Dorian": 1, "Minor": 5}
KIND = {"Major": 1, "Minor": 2}
TYPE = {"7": 2, "Maj7": 3}
PC = {n: i for i, n in enumerate("C C# D Eb E F F# G Ab A Bb B".split())}

# Every draft: no pings (none in these records: PROFILES-INDEX-2, the open questions, 1), the loop held (Form's Vary
# low, the layers' trims on Hold, Motion low), the drums written out (Pattern: the same bar every bar), a light duck.
COMMON = dict(Pings=0, Density=0, Pings_vary=-50, Vary=5, Motion=3, Chord_vary=-50, Bass_vary=-50, Drums_vary=-50,
              Noise_vary=-50, Drum_play=1, Kick_chance=100, Shaker_chance=100, Open_chance=100, Rim_chance=100,
              Clap_chance=100, Play=4, Hits=0)

DRAFTS = [
    # 3. Phylyps Trak (Basic Channel BC-02, 1993; basic-channel/02-phylyps-trak): 144 BPM, four sevenths (Gm7 BbM7
    # EbM7 AbM7, 0.40 changes a minute, held 57 bars), open hats on the "ands" (92% open), an even kick (lean 0.9 dB),
    # a negra con puntillo (dotted quarter) echo in the middle, hiss (45% of the noise over 2 kHz), the chord's
    # brightness moving the most of the label (2.82 oct over 8 s, drift 0.97), 64 stabs a minute (1.8 a bar), 93 ms
    # (the bass on the "ands", Offbeat: Roller's notes on 1 and 3 made the low end lean 24 dB, measured; the record is
    # even. The Rim on the negras from Dusty)
    dict(name="Phylyps Trak", base=0, key=("G", "Minor"), chords=[("G", "Minor", "7"), ("Bb", "Major", "Maj7"),
                                                                  ("Eb", "Major", "Maj7"), ("Ab", "Major", "Maj7")],
         lanes=dict(Kick="x...|x...|x...|x...", Open="..x.|..x.|..x.|..x.", Rim="x...|x...|x...|x..."),
         lane_kit=dict(Rim=4),                   # (the rim from Dusty: the snare lane on the negras, the kick's click)
         set=dict(Tempo=140, Change=5, Stabs=2, Decay=20, Env_amount=-40, Chord=60, Echo_time=3, Echo=55,
                  Feedback=45, Blur=15, Width=15, Kit=0, Kick_len=-30, Punch=15, Rumble=0, Kick_level=55,
                  Accent=0, Hats_level=55, Hat_len=10, Groove=1, Fifth=0, Bass=40, Noise=1, Crackle=65, Air=85,
                  Noise_density=25, Swing=15, Duck=3, Drift=75, Chord_wave=10, Chord_rate=3, Chord_LFO=20,
                  Chord_glide_to=0, Chord_glide=30, Chord_glide_dir=2, Chord_glide_span=2,
                  Intro=2, Main=30, Outro=2, Intro_kind=0)),
    # 4. Radiance III (BCD's edit, 1995; bcd/11-radiance-iii; the Topic upload calls it Radiance II): 137.8 BPM, the
    # kick x...|x.x.|x...|x.x. even (lean 0.2 dB), long and loud (104 ms, 0.0 LU), the clearest echo measured (a
    # corchea con puntillo (dotted 8th), 372 ms, likeness 0.217), swing 17.7 ms (58/42), Gm7-EbM7 every 17 bars, no
    # hats, almost no bass (-36.5 LU), the chord loud (-4.8 LU), 64 stabs a minute (1.9 a bar), 157 ms, the noise
    # loud (-12.5 LU) and dark
    # (the four kicks accented over the "ands"' two, so 2 and 4 don't outweigh 1 and 3; the echo unblurred)
    dict(name="Radiance III", base=0, key=("G", "Minor"), chords=[("G", "Minor", "7"), ("Eb", "Major", "Maj7")],
         lanes=dict(Kick="X...|X.x.|X...|X.x."),
         set=dict(Tempo=138, Change=3, Stabs=2, Decay=35, Env_amount=-40, Chord=70, Cutoff_ofs=-8, Echo_time=1,
                  Echo=65, Chord_echo=70, Feedback=65, Blur=0, Width=25, Kit=1, Kick_len=15, Punch=0, Rumble=10,
                  Kick_level=62, Accent=50, Hats_level=0, Groove=0, Fifth=0, Bass=10, Noise=0, Crackle=90,
                  Air=40, Noise_density=15, Swing=40, Duck=3, Drift=45, Intro=2, Main=16, Outro=2, Intro_kind=0)),
    # 5. Inversion (Cyrus, BC-05, 1994; basic-channel/03-inversion): 132 BPM, running semicorchea (16th) hats (95% of
    # the hat bars, loud: -7.7 LU), the snare lane on every negra (83%), an even kick (1.2 dB), a rolling semicorchea
    # bass (Ab2-A2, 10.6 a bar), Gm7 Cm7 Dm7 (0.62 changes a minute, 26 bars), few long stabs (6 a minute, 221 ms), a
    # corchea con puntillo (dotted 8th) echo (360 ms), hiss (73% of the noise at 2-6 kHz), the widest filter (2.48 oct
    # of slow sweep), swing 15 ms (57/43), narrow (-10.8 dB)
    # (DUB-1 has no rolling semicorchea bass: Offbeat, an octave up, keeps the four beats even; Roller leaned 20 dB)
    dict(name="Inversion", base=0, key=("G", "Minor"), chords=[("G", "Minor", "7"), ("C", "Minor", "7"),
                                                               ("G", "Minor", "7"), ("D", "Minor", "7")],
         lanes=dict(Kick="x...|x...|x...|x...", Shaker="xxxx|xxxx|xxxx|xxxx", Rim="x...|x...|x...|x..."),
         set=dict(Tempo=132, Change=4, Stabs=1, Decay=50, Chord=60, Echo_time=1, Echo=55, Feedback=50, Blur=10,
                  Width=20, Kit=0, Kick_len=-10, Rumble=5, Kick_level=55, Accent=0, Hats_level=85, Hat_len=-20,
                  Groove=1, Fifth=0, Bass_oct=1, Bass=55, Noise=1, Crackle=75, Air=85, Noise_density=10, Swing=35,
                  Duck=4, Drift=80, Chord_wave=20, Chord_rate=4, Chord_LFO=25,
                  Chord_glide_to=0, Chord_glide=40, Chord_glide_dir=2, Chord_glide_span=3,
                  Intro=2, Main=30, Outro=2, Intro_kind=0)),
    # 6. M05a (Maurizio M-5, 1995, the full length; maurizio/11-m05a): 126.9 BPM, Em7 for the whole track, the
    # stillest kind of record (lows, mids, highs 0.02 / 0.04 / 0.04 phrase to phrase; M-4 to M-7 0.006 in the lows),
    # LRA 1.0, kick on the four negras leaning 11.3 dB, closed hats on the "ands" (79%), swing 27 ms (61/39), 92 short
    # stabs a minute (2.9 a bar, 41 ms) in the sides (+12.8 dB), a negra con puntillo (dotted quarter) echo (795 ms,
    # one repeat), the bass on the "ands" of 2 and 4 when it plays, crackle 12.8 a second, no duck (1.2 dB)
    dict(name="M05a", base=2, key=("E", "Minor"), chords=[("E", "Minor", "7")],
         lanes=dict(Kick="X...|x...|X...|x...", Shaker="..x.|..x.|..x.|..x."),
         lane_kit=dict(Shaker=0),                # (the closed hat from Tight: Punch's shaker hardly reads as a hat)
         set=dict(Tempo=127, Change=6, Stabs=3, Decay=8, Chord=45, Cutoff_ofs=-12, Throws=50, Echo_time=3,
                  Echo=45, Feedback=35, Blur=20, Width=80, Accent=100, Kick_level=70, Hats_level=65, Hat_tone=10,
                  Groove=1, Notes=50, Fifth=0, Bass=50, Noise=0, Crackle=85, Noise_density=60, Swing=55, Duck=5,
                  Drift=25, Vary=0, Motion=0, Chord_LFO=-20, Intro=1, Main=28, Outro=1, Intro_kind=1)),
    # 7. Mo7b (Maurizio M-7, 1997, Mø7b; maurizio/16-mo7b): 124 BPM, the clearest stereo echo of any record (the right
    # at 3 and 5 semicorcheas, the left at 2: 615 ms blind), C#M7-CM7 (0.59 changes a minute, 30 bars), a loud low bass
    # (-2.3 LU, B0-F#1, 95% of the energy under 60 Hz) on x.x.|....|x.x.|...., kick leaning 14.2 dB, closed hats on
    # the "ands" (99%), 35 stabs a minute (1.1 a bar, 134 ms), straight (51/49), a light dip (2.5 dB)
    # (one echo time on DUB-1, its repeats spread both ways by Width: 1/8. as the "3", the throws to the second head)
    dict(name="Mo7b", base=2, key=("C#", "Major"), chords=[("C#", "Major", "Maj7"), ("C", "Major", "Maj7")],
         lanes=dict(Kick="X...|x...|X...|x...", Shaker="..x.|..x.|..x.|..x."),
         lane_kit=dict(Shaker=0),
         set=dict(Tempo=124, Change=4, Stabs=1, Decay=30, Chord=65, Throws=60, Echo_time=1, Echo=55, Feedback=50,
                  Blur=10, Width=100, Accent=100, Kick_level=48, Hats_level=90, Hat_tone=10, Groove=2, Fifth=0,
                  Bass_oct=-1, Bass=85, Bass_voice=0, Noise=0, Crackle=80, Noise_density=45, Swing=5, Duck=6,
                  Drift=30, Intro=1, Main=26, Outro=1, Intro_kind=1)),
    # 8. Outward (Rhythm & Sound, 2001; rs-rhythm-and-sound/06-outward): 121 BPM on the grid, felt at 60 (the low band's
    # period), no hats at all, a mono corchea con puntillo (dotted 8th) echo (383 ms) with five audible repeats falling
    # 0.9 dB each, F#7-DM7 (held 76 bars), the bass loud and long (-3.0 LU, 186 ms, B0) on x.....x..x...... (24%),
    # stabs on steps 6 and 9 (47 a minute, 17 ms), the snare on step 6, no pump (2.1 dB, the same off the beat), dark
    # (2-16 kHz 35.9 dB under the total)
    dict(name="Outward", base=0, key=("B", "Major"), chords=[("F#", "Major", "7"), ("D", "Major", "Maj7")],
         lanes=dict(Kick="X...|x...|X.x.|x...", Rim="....|..x.|....|...."),
         pitch=dict(Kick={4: -3, 10: -3, 12: -3}),   # (the felt half time: the beats between a minor third down)
         lane_kit=dict(Rim=4),
         set=dict(Tempo=121, Change=5, Stabs=2, Decay=20, Env_amount=-35, Chord=65, Cutoff_ofs=-10, Echo_time=1,
                  Echo=75, Chord_echo=85, Feedback=85, Blur=0, Width=0, Kit=3, Punch=-70, Kick_len=10, Rumble=15,
                  Kick_level=60, Accent=80, Hats_level=30, Groove=3, Fifth=0, Bass_oct=-1, Bass=85, Bass_voice=0,
                  Gate=20, Noise=1, Crackle=85, Air=30, Noise_density=10, Swing=15, Duck=0, Drift=30, Chord_LFO=-20,
                  Intro=2, Main=18, Outro=2, Intro_kind=1)),
]


# the set's order after the user's two: the tempo rising (124, 127, 132, 138, 140), then Rhythm & Sound's half time
# to close (121, felt 60)
ORDER = ["Mo7b", "M05a", "Inversion", "Radiance III", "Phylyps Trak", "Outward"]


def draft(d, dumps):
    rows = dumps[d["base"]]
    names = {k: i for i, k, v in rows if not k.startswith("#")}
    par = [0] * NPAR
    for i, k, v in rows:
        par[i] = v
    par[P_TUNE], par[P_MIDI] = 0, 1

    def put(k, v):
        if k not in names:
            raise SystemExit("make_bcset: %s: no parameter %r" % (d["name"], k))
        par[names[k]] = v

    for k, v in COMMON.items():
        put(k, v)
    root, mode = d["key"]
    put("Root", PC[root])
    put("Mode", MODE[mode])
    for k in range(8):                           # (the Chords page's slots: written chords, then gaps; Play Loop)
        c = d["chords"][k] if k < len(d["chords"]) else None
        put("Root_%d" % (k + 1), PC[c[0]] if c else 0)
        put("Kind_%d" % (k + 1), KIND[c[1]] if c else 0)
        put("Type_%d" % (k + 1), TYPE[c[2]] if c else 0)
    snd = 0
    for li, lane in enumerate(LANES):
        b, a = steps(d["lanes"].get(lane, "....|....|....|...."))
        put(lane + "_steps", i16(b))
        put(lane + "_acc", i16(a))
        if lane in d.get("lane_kit", {}):
            snd |= (d["lane_kit"][lane] + 1) << (3 * li)
    put("Drum_sounds", snd)
    bits = 0                                      # (each step's own: its pitch, EN_DS_MAKE(p, 0, 0))
    for lane, ps in d.get("pitch", {}).items():
        li = LANES.index(lane)
        for s, p in ps.items():
            bits |= (p & 31) << (11 * (16 * li + s))
    for w in range(55):
        par[P_DSTEP0 + w] = i16(bits >> (16 * w) & 0xFFFF)
    for k, v in d["set"].items():
        put(k, v)
    return par, POOL[mode]


def main(backup, out):
    objs = D.unbundle(Path(backup).read_bytes())
    work = next(b for k, i, b in objs if k == 1)
    c = D.parse(work)
    pieces = [ch for ch in c["chunks"] if ch["id"] == b"PIEC"]
    glob = next(ch for ch in c["chunks"] if ch["id"] == b"GLOB")
    meta = next(ch for ch in c["chunks"] if ch["id"] == b"META")
    # the user's two, whole (their names given: the FM-1 saved them as Basic and Concrete)
    qloop, quad = dict(pieces[0]), dict(pieces[4])
    assert D.name(qloop["name"]) == "Basic" and D.name(quad["name"]) == "Concrete", "not the backup expected"
    qloop["name"], quad["name"] = D.name_field("Q-Loop"), D.name_field("Quadrant Dub")
    dumps = fresh_dumps()
    new = [qloop, quad]
    for d in sorted(DRAFTS, key=lambda d: ORDER.index(d["name"])):
        par, pool = draft(d, dumps)
        b = pieces[d["base"]]
        new.append(dict(id=b"PIEC", index=0, kind=D.FULL, recipe=d["base"], screen=0, pings_ok=0, flags=0,
                        nparams=NPAR, pool=pool, seed=b["seed"], name=D.name_field(d["name"]), pings=b["pings"],
                        par=par))
    for i, p in enumerate(new):
        p["index"] = i
    g = dict(glob)
    g["piece"], g["screen"], g["setlen"], g["trans"], g["pool"] = 0, 0, 0, TRANS_MIX, qloop["pool"]
    gp = list(qloop["par"])
    gp[P_TUNE], gp[P_MIDI], gp[P_SMODE] = glob["par"][P_TUNE], glob["par"][P_MIDI], SET_MODE
    g["par"] = gp
    m = dict(meta)
    m["name"], m["saves"], m["migrated"] = D.name_field("B-Channel"), 0, 0
    chunks = [m, g] + new                         # (no cues: the user's pieces have none)
    data = D.build(dict(header=dict(c["header"], npieces=8), chunks=chunks))
    D.parse(data)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(data)
    print("make_bcset: %s (%d B): %s" % (out, len(data), ", ".join(D.name(p["name"]) for p in new)))


def retune(chunks):
    """RETUNE's values into the pieces named, and into the GLOB's live values when that piece is the chosen one"""
    pieces = [ch for ch in chunks if ch["id"] == b"PIEC"]
    out = []
    for ch in chunks:
        if ch["id"] in (b"PIEC", b"GLOB"):
            name = D.name(ch["name"] if ch["id"] == b"PIEC" else pieces[ch["piece"]]["name"])
            if name in RETUNE:
                par = list(ch["par"])
                for k, v in RETUNE[name].items():
                    par[k] = v
                ch = dict(ch, par=par)
        out.append(ch)
    return out


def retune_file(path):
    c = D.parse(Path(path).read_bytes())
    data = D.build(dict(header=c["header"], chunks=retune(c["chunks"])))
    D.parse(data)
    Path(path).write_bytes(data)
    print("make_bcset: %s retuned: %s" % (path, "; ".join("%s %s" % (n, v) for n, v in RETUNE.items())))


def tuned(backup, out):
    """the B-Channel set as the user stored it on the FM-1 (a set in the backup), as a WORK: its own chunks whole"""
    objs = D.unbundle(Path(backup).read_bytes())
    work = D.parse(next(b for k, i, b in objs if k == 1))
    sets = [D.parse(b) for k, i, b in objs if k == 2]
    c = next(s for s in sets if D.name(s["chunks"][0]["name"]) == "B-Channel")
    # (piece 1 chosen: the GLOB's values are the chosen piece's live ones, so piece 1's with the set's own globals,
    # as main() does; the FM-1 stored the set with piece 8 chosen)
    first = next(ch for ch in c["chunks"] if ch["id"] == b"PIEC")
    g = next(ch for ch in c["chunks"] if ch["id"] == b"GLOB")
    gp = list(first["par"])
    gp[P_TUNE], gp[P_MIDI], gp[P_SMODE] = g["par"][P_TUNE], g["par"][P_MIDI], g["par"][P_SMODE]
    g = dict(g, piece=0, screen=0, pool=first["pool"], par=gp)
    chunks = retune([g if ch["id"] == b"GLOB" else ch for ch in c["chunks"]])
    data = D.build(dict(header=dict(work["header"], npieces=c["header"]["npieces"], format=c["header"]["format"]),
                        chunks=chunks))
    D.parse(data)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(data)
    print("make_bcset: %s (%d B, the tuned set): %s" % (out, len(data), ", ".join(
        D.name(ch["name"]) for ch in c["chunks"] if ch["id"] == b"PIEC")))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--retune":
        retune_file(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / "build/bcset/bcset-work.dub1"))
        sys.exit(0)
    if len(sys.argv) > 1 and sys.argv[1] == "--tuned":
        tuned(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else str(ROOT / "build/bcset/bcset-work.dub1"))
        sys.exit(0)
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else str(ROOT / "build/bcset/bcset-work.dub1"))
