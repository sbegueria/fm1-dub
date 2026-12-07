#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""(1.6.0) The reggae dub set's six pieces ("Uptown", a working name) as one WORK (build/reggaeset/reggaeset-work.dub1),
for tests/film/41-reggae.amb and tools/make_sets.sh (ONLY=reggae) to make sets/uptown.dub1 from
(build/design/REGGAESET-1.6.0.md explains each piece).

  1-6  six drafts, each after one record's reggae profile (dubtechno-analysis, classics/<album>/<track>/PROFILE.md;
       REGGAE-INDEX.md): a stock recipe's piece as a fresh FM-1 has it (the simulator's own `pardump`), then the values
       below; the user tunes them on the FM-1
  7-8  a fresh FM-1's Night Drive and Haze, as they are (a set of six: the set file holds pieces 1-6 only)

  tools/make_reggaeset.py [OUT]      (OUT: build/reggaeset/reggaeset-work.dub1)
  tools/make_reggaeset.py --tuned BACKUP [OUT]
                                     (the user's tuning, 2026-12-01: pieces 1-6 as the user tuned them on the FM-1,
                                     taken whole from a backup's WORK, the pieces playing then: dub1-backup-20261201-0946.dub1, then
                                     dub1-backup-20261201-1221.dub1 (its set 5 the same); since then the stored set
                                     named Uptown, if the backup holds one (else the WORK, as before);
                                     the drafts below are where they started)

Written at the records' own pulse (REGGAE-1.6.0.md, section 2: the fast writing), with beta6's additions (format 43:
DUB-1 1.6 or 1.5.1-beta6): the chord's Skank figure (Density past Loop), the bass's Steppers and the riffs Nile, Zion
and Satta, Tempo to 160. The drums written on the Pattern page (each bar the record's), the rim on 3 accented and the
Hats strip's echo send low (the study: the rim read in 15-26% of the test renders' bars against the records' 80-99%,
DUB-1's rim mostly in the echo). Unlike B-Channel, the pieces move: the records' mix is their variation (a median 12
changes a minute), so Motion is up (sections, Breaks: the drums and the bass out for a phrase) and Drift high, while
the grooves hold (the bass's and the drums' Vary on Hold; the chord's low, so the skank stays and the throws come).

The values are the parameters' own (firmware/src/dsp/amb.h, en_param_info: the names `pardump` writes); a comment says
what the knob shows. Rhythms beat-separated, x a hit, X an accent. Needs build/host/amb_host (host/build_host.sh).
"""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dub1_container as D  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HOST = ROOT / "build/host/amb_host"
NPAR = 235                                       # (format 43's P_NPARAMS, as 42's)
FORMAT = 43                                      # (PROJ_FORMAT: the riffs, Skank, Drop, Tempo over 140)
P_TUNE, P_MIDI, P_SMODE = 16, 17, 158
P_DSTEP0 = 171                                   # (the drum steps' 55 words: 11 bits a step, lane d's step s at bit
                                                 # 11 (16d + s))
TRANS_MIX = 2                                    # (EN_TRANS_NAME: LP, Segue, Mix)
SET_MODE = 2                                     # (EN_SMODE_NAME: Endless, Song, Set)
LANES = ("Kick", "Shaker", "Open", "Rim", "Clap")
CHANCE = {10: 1, 25: 2, 33: 3, 50: 4, 66: 5, 75: 6, 100: 7}   # (a step's own chance, %: its code, EN_DS_CH)


def steps(fig):
    """'x...|x.x.|X...|x.x.' -> (the steps' bits, the accents' bits)"""
    f = fig.replace("|", "")
    assert len(f) == 16, fig
    return sum(1 << i for i, c in enumerate(f) if c in "xX"), sum(1 << i for i, c in enumerate(f) if c == "X")


def i16(v):
    return v - 65536 if v >= 32768 else v


def fresh():
    """a fresh simulator (a new FM-1): its WORK as `dub1out` writes it, and each piece as `pardump` writes it:
    (container, {piece: [(index, name, value)]})"""
    out = {}
    with tempfile.TemporaryDirectory() as t:
        amb = Path(t) / "fresh.amb"
        amb.write_text("wait 600\ndub1out %s/fresh.dub1\n" % t +
                       "".join("piece %d\nwait 50\npardump %s/p%d.txt\n" % (p, t, p) for p in range(8)))
        subprocess.run([str(HOST), str(amb), t], check=True, capture_output=True)
        work = D.parse((Path(t) / "fresh.dub1").read_bytes())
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
    return work, out


# (Mode's scale as a pool: bit i, semitone i over the root; amb.c's MODES, the ones used here)
POOL = {"Major": 0xAB5, "Mixolyd.": 0x6B5, "Minor": 0x5AD}
MODE = {"Major": 0, "Mixolyd.": 4, "Minor": 5}
KIND = {"Major": 1, "Minor": 2}
TYPE = {"Triad": 0}
PC = {n: i for i, n in enumerate("C C# D Eb E F F# G Ab A Bb B".split())}
VOICE = {"Keys": 1, "Organ": 2, "Tonewheel": 5}
GROOVE = {"Dotted": 2, "Sync": 3, "Quadrant": 5, "Steppers": 6, "Nile": 7, "Zion": 8, "Satta": 9}
KIT = {"Tight": 0, "Deep": 1, "Punch": 2, "Soft": 3, "Dusty": 4}
ETIME = {"1/8": 0, "1/8.": 1, "1/4": 2, "1/4.": 3, "1/2": 4, "1 bar": 5}

# Every piece: no pings unless said; the chord on Skank (Density 9: ....|x...|....|x...), Play Loop over the written
# triads; the drums written (Play Pattern), each lane's chance 100, the rim (and, where the record has a snare, the
# clap: a louder snare, into the plate) on 3 accented, Accent on the rest; the Vary of every layer but the noise on
# Hold, so the skank, the riff and the drum bar are exact (a figure's Vary leaves a chop out or moves it until its
# next turn: at a low Vary that is a hundred bars or more; the throws then come from fills and from your hand, the
# black keys); Form's Vary 30 for the noise; the Hats strip's echo low (the rim dry), the kick out of the echo, a light
# duck (the records don't pump), the noise a quiet tape hiss. The movement is Motion's and Drift's (each piece's).
COMMON = dict(Pings=0, Density=0, Pings_vary=-50, Bass_vary=-50, Drums_vary=-50, Noise_vary=0, Vary=30,
              Chord_vary=-50, Stabs=9, Drums=95, Play=4, Drum_play=1, Kick_chance=100, Shaker_chance=100,
              Open_chance=100, Rim_chance=100, Clap_chance=100, Hits=0, Fifth=0, Notes=100, Hats_echo=12,
              Hats_plate=30, Kick_echo=0, Bass_echo=0, Duck=5, Swing=0, Echo_time=ETIME["1/8."], Blur=10,
              Noise=1, Crackle=30, Air=60, Noise_density=20, Reverb=20, Intro_kind=1)

PIECES = [
    # 1. Zion (Mad Professor, Dub Me Crazy, 1982; mad-professor-dub-me-crazy/05-zion): 115.4 BPM; the kick on 1
    # (96%), the snare on 3 (90%, loud: -3.3 LU), the hats x.x.|x.x.|..x.|x.x. (83-93%), the skank on 4 alone (weak,
    # 64 ms, 1038 Hz); the bass A1 (G1-D2), the set's most repeated riff (likeness 0.83 at four bars), resting on the
    # one in 43% of the bars, loud (-2.1 LU), 192 ms; the kick quiet (-15.3 LU); the echo 360 ms (a corchea con
    # puntillo, dotted 8th; four audible repeats); straight (50.7%); the mix 12.0 changes a minute, the drums out in 31%
    # of the bars (5 bars at a time), the chords in 45%
    # (the riff Zion is this record's, as degrees of D minor round A, the fifth under; one chord, Dm, held: the riff
    # makes the harmony. The skank on 2 and 4: DUB-1's figure; the record's 4 alone is Vary leaving the 2 out now and
    # then, or by hand)
    dict(name="Zion", base=2, key=("D", "Minor"), chords=[("D", "Minor", "Triad")],
         lanes=dict(Kick="x...|....|....|....", Shaker="x.x.|x.x.|..x.|x.x.", Rim="....|....|X...|....",
                    Clap="....|....|X...|...."),
         lane_kit=dict(Clap=KIT["Punch"], Rim=KIT["Punch"]),        # (a snapping rim on a loud click: the record's snare is loud)
         set=dict(Tempo=115, Change=6, Chord_voice=VOICE["Keys"], Decay=8, Chord=88, Cutoff_ofs=10, Chord_echo=65,
                  Throws=60, Echo=60, Feedback=65, Width=40, Kit=KIT["Tight"], Kick_level=15, Accent=60,
                  Hats_level=95, Hat_len=-15, Groove=GROOVE["Zion"], Bass=66, Bass_voice=0, Bass_oct=0,
                  Motion=95, Drift=70, Intro=1, Main=14, Outro=1)),
    # 2. In My Empire (Rhythm & Sound, "King In My Empire", With the Artists, 2003; rs-with-the-artists/
    # 01-king-in-my-empire): 125.0 BPM; the kick on 1 and 2 (94%, 68%), loud (-3.1 LU); the rim on 3 (100%); the hats
    # on 1, 2 and 4 (54-92%); the skank ....|X...|....|x... (the accent on 2), dark (centroid 274 Hz, 75 ms); the bass
    # very low (D1; C1-F#1), a riff C#1 Eb1 F#1 on x.x.|x...|....|.... (likeness 0.66), 244 ms, loud (-3.2 LU); the
    # echo 412 ms; straight; a still mix (3.6 changes a minute)
    # (the name: the device's 12 letters. The bass: no riff of DUB-1's has the record's x.x.|x...|....|....; Dotted,
    # an octave down, the nearest that rests in the bar's second half part of the time, Fifth for a second note)
    dict(name="In My Empire", base=2, key=("C#", "Minor"), chords=[("C#", "Minor", "Triad")],
         lanes=dict(Kick="X...|x...|....|....", Shaker="x...|x...|....|x...", Rim="....|....|X...|...."),
         lane_kit=dict(Rim=KIT["Soft"], Shaker=KIT["Dusty"]),
         set=dict(Tempo=125, Change=6, Chord_voice=VOICE["Organ"], Decay=8, Chord=88, Cutoff_ofs=-10, Chord_echo=55,
                  Throws=35, Echo=55, Feedback=55, Width=30, Kit=KIT["Soft"], Kick_level=42, Accent=50,
                  Hats_level=95, Groove=GROOVE["Dotted"], Fifth=30, Bass=76, Bass_voice=0, Bass_oct=-1,
                  Motion=55, Drift=40, Intro=2, Main=22, Outro=1)),
    # 3. Keep Dubbing (Augustus Pablo, "Keep On Dubbing", King Tubbys Meets Rockers Uptown, 1976; pablo-rockers-uptown/
    # 01-keep-on-dubbing): 136.4 BPM; the one drop, the kick on 3 (87%) and on 1 in 38% of the bars, the snare on 3
    # (81%); the hats x...|x...|....|x... (54-90%); the skank on 2 and 4 (66%, 52%), 128 ms, 1144 Hz; the bass on
    # x...|....|x...|x... (A1, E1-E2, two notes a bar, a two-bar riff), loud (-1.2 LU), 163 ms; the kick quiet (-11.7
    # LU); the echo 354 ms (a corchea con puntillo, dotted 8th); the "ands" at 58.5% (a light shuffle, 48% triplet);
    # the mix 11.3 changes a minute, the chords out 5.5 times a minute
    # (the kick's step 1 at chance 33; the chords the study's sketch, Am Dm G Am, every 4 bars; the bass Quadrant,
    # x...|..x.|x...|..x., its notes shortened, Fifth for the E: the record's notes on the beats and some "ands")
    dict(name="Keep Dubbing", base=2, key=("A", "Minor"), chords=[("A", "Minor", "Triad"), ("D", "Minor", "Triad"),
                                                                 ("G", "Major", "Triad"), ("A", "Minor", "Triad")],
         lanes=dict(Kick="x...|....|X...|....", Shaker="x...|x...|....|x...", Rim="....|....|X...|....",
                    Clap="....|....|X...|...."),
         chance=dict(Kick={0: 33}),
         lane_kit=dict(Clap=KIT["Tight"], Rim=KIT["Tight"]),
         set=dict(Tempo=136, Change=1, Chord_voice=VOICE["Keys"], Decay=14, Chord=88, Cutoff_ofs=10, Chord_echo=60,
                  Throws=55, Echo=55, Feedback=45, Width=40, Kit=KIT["Deep"], Kick_level=30, Accent=60,
                  Hats_level=95, Groove=GROOVE["Quadrant"], Gate=-35, Fifth=40, Bass=74, Bass_voice=0, Bass_oct=0,
                  Swing=20, Motion=90, Drift=65, Intro=1, Main=14, Outro=1)),
    # 4. Verse 1 (Jah Shaka, Commandments of Dub, 1982; jah-shaka-commandments/01-verse-1): 139.5 BPM; steppers, the
    # kick on every beat (read on 1, 2 and 4: the third under the snare), the snare on 3 (83%); the hats
    # x...|x...|..x.|x... (open 11%); the skank on 4 (87 ms, 1709 Hz); the bass on every negra (quarter), B1 B1 B1 D2
    # D2 / F#2 x4 (likeness 0.61), 244 ms, loud (-2.9 LU); the clearest echo (372 ms, a corchea con puntillo); horns
    # and leads, 44 notes a minute; straight; the mix 10.1 changes a minute
    # (Steppers, Fifth for the F#; the horns: Glass pings an octave up, quiet, their loops left to wander)
    dict(name="Verse 1", base=2, key=("B", "Minor"), chords=[("B", "Minor", "Triad")],
         lanes=dict(Kick="X...|x...|X...|x...", Shaker="x...|x...|..x.|x...", Rim="....|....|X...|....",
                    Clap="....|....|X...|...."),
         lane_kit=dict(Clap=KIT["Punch"], Rim=KIT["Punch"]),
         set=dict(Tempo=140, Change=6, Chord_voice=VOICE["Organ"], Decay=9, Chord=88, Cutoff_ofs=15, Chord_echo=60,
                  Throws=50, Echo=60, Feedback=55, Blur=0, Width=45, Kit=KIT["Tight"], Kick_level=35, Accent=55,
                  Hats_level=95, Groove=GROOVE["Steppers"], Fifth=40, Bass=72, Bass_voice=0, Bass_oct=0,
                  Pings=30, Density=40, Pings_vary=0, Ping_voice=2, Ping_oct=1,
                  Motion=85, Drift=60, Intro=1, Main=14, Outro=1)),
    # 5. Voodoo Curse (Scientist, "The Voodoo Curse", Scientist Rids the World of the Evil Curse of the Vampires, 1981;
    # scientist-vampires/01-the-voodoo-curse): 142.9 BPM; rockers, the kick on 1 and 3 (87%, 90%), the snare on 3
    # (86%); the hats on 2 and 4 (78%, 83%; open 10%); the skank on 4 alone (139 ms, 1022 Hz), the chords in 41% of the
    # bars; the bass D2 (F#1-G2) on x...|..x.|....|x... (G2 E2 D2 F#1, two bars), 157 ms; a long echo (1533 ms, nearly
    # a bar), two audible repeats; a little swing (24% triplet); the most cut-up mix measured, 17.8 changes a minute,
    # the drums out 3.9 times a minute
    # (Tempo 143 now that it goes to 160; the bass Sync, x...|...x|..x.|.... (the firmware's 0x0481; corrected
    # 2026-12-05 from x..x|..x.|x..x|..x., which is Roller); the record's bass on 1, 4, 7 and 9 at 71, 38, 55 and 44%;
    # the echo a bar; Motion and Drift the set's most, Throws 80)
    dict(name="Voodoo Curse", base=2, key=("D", "Major"), chords=[("D", "Major", "Triad"), ("G", "Major", "Triad")],
         lanes=dict(Kick="x...|....|X...|....", Shaker="....|x...|....|x...", Rim="....|....|X...|....",
                    Clap="....|....|X...|....",
                    Open="....|....|....|..x."),
         chance=dict(Open={14: 25}),
         lane_kit=dict(Clap=KIT["Punch"], Rim=KIT["Punch"]),
         set=dict(Tempo=143, Change=1, Chord_voice=VOICE["Keys"], Decay=12, Chord=88, Cutoff_ofs=5, Chord_echo=70,
                  Throws=80, Echo_time=ETIME["1 bar"], Echo=60, Feedback=50, Width=55, Kit=KIT["Deep"],
                  Kick_level=45, Accent=55, Hats_level=95, Groove=GROOVE["Sync"], Fifth=35, Gate=-30, Bass=72, Bass_voice=0,
                  Bass_oct=0, Swing=15,
                  Motion=100, Drift=85, Intro=1, Main=16, Outro=1)),
    # 6. Satta (Augustus Pablo, King Tubbys Meets Rockers Uptown, 1976; pablo-rockers-uptown/12-satta): 160.0 BPM (felt
    # 80); the purest one drop, the kick and the snare on 3 in 97-99% of the bars, never on 1; the hats on 1 (87%); a
    # light hit on the "and" of 1 (58%); the bass resting on the one (silent there in half the bars), its phrase in the
    # bar's second half, ....|...x|.x.x|.x.. on A1 and E, 116 ms, the loudest (-0.6 LU); the skank unclear, the low
    # chord ....|xx..|....|x...; the echo 354 ms (about a negra (quarter) at 160); the drums out for long stretches
    # (in 72% of the bars, 7.5 bars at a time), the bass with them; the mix 12.1 changes a minute
    # (Tempo 160 and the riff Satta, at the record's own pulse; on A, Mixolydian for the riff's G; the echo 1/4: 375
    # ms. Breaks take the drums and the bass out for a phrase, as the record does)
    dict(name="Satta", base=2, key=("A", "Mixolyd."), chords=[("A", "Major", "Triad")],
         lanes=dict(Kick="....|....|X...|....", Shaker="x...|....|....|....", Rim="....|....|X...|....",
                    Clap="....|....|X...|....",
                    Open="..x.|....|....|...."),
         chance=dict(Open={2: 50}),
         lane_kit=dict(Clap=KIT["Tight"], Rim=KIT["Tight"]),
         set=dict(Tempo=160, Change=6, Chord_voice=VOICE["Organ"], Decay=22, Chord=88, Cutoff_ofs=5, Chord_echo=60,
                  Throws=60, Echo_time=ETIME["1/4"], Echo=55, Feedback=55, Width=45, Kit=KIT["Deep"], Kick_level=35,
                  Accent=55, Hats_level=95, Groove=GROOVE["Satta"], Bass=76, Bass_voice=0, Bass_oct=0,
                  Motion=95, Drift=60, Intro=1, Main=22, Outro=1)),
]

# the set's order: the tempo rising (115, 125, 136, 140, 143, 160), the minor keys first, the major last; the movement
# from Zion's riff and In My Empire's still dark loop to Voodoo Curse's cut-up mix, and Satta's one drop to close
ORDER = ["Zion", "In My Empire", "Keep Dubbing", "Verse 1", "Voodoo Curse", "Satta"]
REST = [5, 7]                                    # (pieces 7 and 8: a fresh FM-1's Night Drive and Haze)


def draft(d, dumps):
    rows = dumps[d["base"]]
    names = {k: i for i, k, v in rows if not k.startswith("#")}
    par = [0] * NPAR
    for i, k, v in rows:
        par[i] = v
    par[P_TUNE], par[P_MIDI] = 0, 1

    def put(k, v):
        if k not in names:
            raise SystemExit("make_reggaeset: %s: no parameter %r" % (d["name"], k))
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
    bits = 0                                      # (each step's own: its chance, EN_DS_MAKE(0, c, 0))
    for lane, cs in d.get("chance", {}).items():
        li = LANES.index(lane)
        for s, pc in cs.items():
            bits |= (CHANCE[pc] << 5) << (11 * (16 * li + s))
    for w in range(55):
        par[P_DSTEP0 + w] = i16(bits >> (16 * w) & 0xFFFF)
    for k, v in d["set"].items():
        put(k, v)
    return par, POOL[mode]


def plain(p, dumps, work):
    """a fresh FM-1's piece p, whole (its values as `pardump` reads them, its ping loops as the WORK has them)"""
    par = [0] * NPAR
    for i, k, v in dumps[p]:
        par[i] = v
    par[P_TUNE], par[P_MIDI] = 0, 1
    b = [ch for ch in work["chunks"] if ch["id"] == b"PIEC"][p]
    return dict(id=b"PIEC", index=0, kind=D.FULL, recipe=b["recipe"], screen=0, pings_ok=0, flags=0, nparams=NPAR,
                pool=b["pool"], seed=b["seed"], name=bytes(16), pings=b["pings"], par=par)


def main(out, backup=None):
    work, dumps = fresh()
    pieces = [ch for ch in work["chunks"] if ch["id"] == b"PIEC"]
    glob = next(ch for ch in work["chunks"] if ch["id"] == b"GLOB")
    meta = next(ch for ch in work["chunks"] if ch["id"] == b"META")
    new = []
    for d in sorted(PIECES, key=lambda d: ORDER.index(d["name"])):
        par, pool = draft(d, dumps)
        b = pieces[d["base"]]
        new.append(dict(id=b"PIEC", index=0, kind=D.FULL, recipe=d["base"], screen=0, pings_ok=0, flags=0,
                        nparams=NPAR, pool=pool, seed=b["seed"], name=D.name_field(d["name"]), pings=b["pings"],
                        par=par))
    new += [plain(p, dumps, work) for p in REST]
    if backup:                                   # (the user's tuning: their six whole, the one playing as it played)
        objs = D.unbundle(Path(backup).read_bytes())
        st = [D.parse(b) for k, i, b in objs if k == 2]
        st = [c for c in st if D.name(c["chunks"][0]["name"]) == "Uptown"]
        u = st[0] if st else D.parse(next(b for k, i, b in objs if k == 1))   # (the stored set first, else the WORK)
        up = [ch for ch in u["chunks"] if ch["id"] == b"PIEC"]
        ug = next(ch for ch in u["chunks"] if ch["id"] == b"GLOB")
        assert [D.name(ch["name"]) for ch in up[:6]] == [D.name(p["name"]) for p in new[:6]], "not the backup expected"
        for i in range(6):
            new[i] = dict(up[i])
            if ug["piece"] == i:                 # (the piece playing: its live values are the GLOB's)
                new[i]["par"], new[i]["pool"] = list(ug["par"]), ug["pool"]
                new[i]["par"][P_TUNE], new[i]["par"][P_MIDI] = 0, 1
    for i, p in enumerate(new):
        p["index"] = i
    g = dict(glob)
    g["piece"], g["screen"], g["setlen"], g["trans"], g["pool"] = 0, 0, 0, TRANS_MIX, new[0]["pool"]
    gp = list(new[0]["par"])
    gp[P_TUNE], gp[P_MIDI], gp[P_SMODE] = 0, 1, SET_MODE
    g["par"] = gp
    m = dict(meta)
    m["name"], m["saves"], m["migrated"] = D.name_field("Uptown"), 0, 0
    data = D.build(dict(header=dict(work["header"], format=FORMAT, npieces=8), chunks=[m, g] + new))
    D.parse(data)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(data)
    print("make_reggaeset: %s (%d B): %s" % (out, len(data), ", ".join(D.name(p["name"]) or "-" for p in new)))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--tuned":
        main(sys.argv[3] if len(sys.argv) > 3 else str(ROOT / "build/reggaeset/reggaeset-work.dub1"), sys.argv[2])
        sys.exit(0)
    if len(sys.argv) > 2:
        raise SystemExit(__doc__)
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "build/reggaeset/reggaeset-work.dub1"))
