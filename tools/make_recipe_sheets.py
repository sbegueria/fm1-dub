#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""The recipe cheat sheets (1.6.0's recipes: build/design/REPORT-recipes-1.6.0.md, section 4): one A4 page for each piece
of the Uptown and B-Channel sets, how to make it from its stock piece by hand, as its recipe short shows it.

The numbers can't drift from the set files: every value is read from the host simulator (build/host/amb_host, its
`partext`: each parameter's value and its text as the screen shows it):
  - the stock piece fresh (PRESETS to it, GLO held: its recipe), then the Pattern page's first tap (Auto's bar taken
    over: the lanes a viewer starts from);
  - the set file loaded as the FM-1 loads a set (`setin`), each piece chosen (`piece I`).
The diff between the two is the sheet's EVERY VALUE; the moves (their titles, order, the values each sets, the live
part) come from build/cheatsheets/src/recipes.json, hand-written after the shorts. A move whose values no longer match
the set file fails the build (a "short" entry names what an older short showed: the sheet keeps the file's value and
says so). The pages, knobs and labels are read from firmware/src/app/ui.c (VIEW_KNOB, KNOB_LABEL, STRIP_PAR,
page_pos), the parameters from firmware/src/dsp/amb.h, the grooves, riffs and figures from amb.c.

  tools/make_recipe_sheets.py            writes docs/cheatsheets/recipes/<set>-<n>-<slug>.html (then
                                         tools/make_cheatsheets.sh recipes/<name> prints each to its PDF)
Needs build/host/amb_host (host/build_host.sh)."""
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]
HOST = SRC / "build" / "host" / "amb_host"
OUT = SRC / "docs" / "cheatsheets" / "recipes"
TPL = SRC / "build" / "cheatsheets" / "src" / "recipe.tpl.html"
DATA = SRC / "build" / "cheatsheets" / "src" / "recipes.json"
STOCK = ["Basic", "Chamber", "Steppers", "Fog", "Concrete", "Night Drive", "Pressure", "Haze"]
LANES = ["Kick", "Shaker", "Open", "Rim", "Clap"]
BUTTONS = ["HOME", "ENV", "ARP", "LFO", "SEQ", "FX", "SAVE", "GLO", "EDIT"]   # (page_pos's SEQ groups, in order)
SKIP = {"P_TUNE", "P_MIDI", "P_SMODE"}                                         # (the player's)
# the note values, the English first, the Spanish after (the owner's rule, REPORT-recipes section 6, point 8)
ETIME_WORDS = {"1/8": "8th (corchea)", "1/8.": "dotted 8th (corchea con puntillo)", "1/4": "quarter (negra)",
               "1/4.": "dotted quarter (negra con puntillo)", "1/2": "half (blanca)", "1 bar": "a bar"}
KSHAPE = {100: "Four", 75: "Ghost", 50: "Half", 25: "One", -1: "Drop"}


def fail(msg):
    raise SystemExit("make_recipe_sheets: " + msg)


def strip_c(s):
    return re.sub(r"/\*.*?\*/", "", s, flags=re.S)


# ------------------------------------------------------------------------------------------- the sources ---
def params():
    """amb.h's parameters: index -> P_ name (the step words, P_DSTEP0's 55, as #N)"""
    m = re.search(r"enum \{\s*(P_CHORD.*?)P_NPARAMS", (SRC / "firmware/src/dsp/amb.h").read_text(), re.S)
    names = []
    for tok in [t.strip() for t in strip_c(m.group(1)).split(",") if t.strip()]:
        if "=" in tok:
            n, e = [x.strip() for x in tok.split("=")]
            i = names.index("P_DSTEP0") + int(re.search(r"\+\s*(\d+)", e).group(1))
            names += ["#%d" % k for k in range(len(names), i)]
            names.append(n)
        else:
            names.append(tok)
    return names


def c_array(src, name):
    """a C table's initialiser, its comments out"""
    m = re.search(name + r"\s*\[[^\]]*\](?:\[[^\]]*\])?\s*=\s*\{(.*?)\};", src, re.S)
    if not m:
        fail("no %s in the sources" % name)
    return strip_c(m.group(1))


def ui_tables(P):
    """each parameter's place: (button, its press count, the page's name, the knob's label) from ui.c, or a strip's
    (SEL, its white key held, the strip's name, the label)"""
    ui = (SRC / "firmware/src/app/ui.c").read_text()
    ui = re.sub(r"#if DUB1_CUES\n.*?#else\n(.*?)#endif\n", r"\1", ui, flags=re.S)   # (the release's)
    views = [v.strip() for v in strip_c(re.search(r"enum \{ (V_DUB.*?)NVIEWS", ui, re.S).group(1)).split(",") if v.strip()]
    views = [v.split("=")[0].strip() for v in views if v.strip() != "NPAGES"]
    vname = re.findall(r'"([^"]*)"', c_array(ui, r"static const char \*const VIEW_NAME"))
    rows = re.findall(r"\{([^{}]*)\}", c_array(ui, r"static const uint16_t VIEW_KNOB"))
    knob = [[t.strip() for t in r.split(",")] for r in rows]
    labels = [re.findall(r'"([^"]*)"', r) for r in re.findall(r"\{([^{}]*)\}", c_array(ui, r"static const char \*const KNOB_LABEL"))]
    seq = [[t.strip() for t in r.split(",") if t.strip()] for r in
           re.findall(r"\{([^{}]*)\}", re.search(r"SEQ\[9\]\[6\] = \{(.*?)\};", ui, re.S).group(1))]
    strip = [[t.strip() for t in r.split(",")] for r in re.findall(r"\{([^{}]*)\}", c_array(ui, r"static const uint16_t STRIP_PAR"))]
    sname = re.findall(r'"([^"]*)"', re.search(r"SN\[NSTRIP\] = \{(.*?)\};", ui, re.S).group(1))
    if not (len(views) == len(vname) == len(knob) == len(labels)) or len(seq) != 9 or len(strip) != 6:
        fail("ui.c's page tables not as expected (%d views, %d names, %d knob rows, %d label rows)" % (
            len(views), len(vname), len(knob), len(labels)))
    where = {}
    for b, group in enumerate(seq):
        for n, v in enumerate(group):
            vi = views.index(v)
            for k in range(4):
                p = knob[vi][k]
                if p.startswith("P_") and p not in where:
                    where[p] = (BUTTONS[b], n + 1, vname[vi], labels[vi][k], "KNOB %d" % (k + 1))
    vi = views.index("V_PERF")
    for k in range(4):
        if knob[vi][k].startswith("P_") and knob[vi][k] not in where:
            where[knob[vi][k]] = ("SEL", 1, vname[vi], labels[vi][k], "KNOB %d" % (k + 1))
    li = labels[views.index("V_STRIP")]
    for s, row in enumerate(strip):
        for k in range(4):
            if row[k] not in where:
                where[row[k]] = ("SEL, white %d held" % (s + 1), 0, sname[s], li[k], "KNOB %d" % (k + 1))
    # (knobs of the panel's own codes, and ALGORITHM)
    pat = views.index("V_PAT")
    extra = {"P_KDENS": ("SEQ", 1, "Drums", "Kick", "KNOB 1"), "P_MODE": ("HOME", 3, "Key", "Mode", "KNOB 3"),
             "P_PMODE": ("EDIT", 1, "Chords", "Play", "KNOB 4"), "P_DJF": ("SELECT", 0, "DJ filter", "Filter", ""),
             "P_CVOICE": ("ENV", 1, "Chord", "voice", "ALGORITHM"), "P_PVOICE": ("ARP", 1, "Pings", "voice", "ALGORITHM"),
             "P_BVOICE": ("LFO", 1, "Bass", "voice", "ALGORITHM"), "P_KIT": ("SEQ", 1, "Drums", "kit", "ALGORITHM"),
             "P_NCHAR": ("SAVE", 1, "Noise", "character", "ALGORITHM"),
             "P_DRUMS": ("SEQ", 1, "Drums", "level", "OCT- / OCT+"),
             "P_DSND": ("SEQ", 4, vname[pat], "lane sound", "ALGORITHM")}
    for p, w in extra.items():
        where.setdefault(p, w)
    for d in range(5):
        for p in ("P_DPAT%d" % d, "P_DACC%d" % d, "P_DCH%d" % d):
            where.setdefault(p, ("SEQ", 4, vname[pat], LANES[d], "keys"))
    for i in range(8):
        for p in ("P_CR%d" % i, "P_CQ%d" % i, "P_CX%d" % i):
            where.setdefault(p, ("EDIT", 1, "Chords", "slot %d" % (i + 1), "keys"))
    for i, n in enumerate(P):
        if n.startswith("#") or n == "P_DSTEP0":
            where.setdefault(n, ("SEQ", 4, vname[pat], "steps", "keys"))
    return where


def engine_tables():
    amb = (SRC / "firmware/src/dsp/amb.c").read_text()
    h = (SRC / "firmware/src/dsp/amb.h").read_text()
    ints = lambda s: [int(x, 0) for x in re.findall(r"-?(?:0x[0-9A-Fa-f]+|\d+)", s)]
    pools = []
    for args in re.findall(r"B\(([^)]*)\)", c_array(amb, r"const uint16_t EN_MODE_POOL")):
        pools.append(sum(1 << b for b in set(ints(args))))
    groove = [int(x, 16) for x in re.findall(r"0x([0-9A-Fa-f]+)u", c_array(amb, r"static const uint16_t GROOVE"))]
    gpat = [int(x) if x.isdigit() else int(re.search(r"#define GROOVE_QUAD (\d+)", amb).group(1))
            for x in [t.strip() for t in c_array(amb, r"static const uint8_t GROOVE_PAT").split(",")]]
    riff_src = re.search(r"\} RIFF\[NRIFF\] = \{(.*?)\n\};", amb, re.S).group(1)
    riffs = [(int(b), [int(x, 16) for x in re.findall(r"0x([0-9A-Fa-f]+)u", bars)])
             for b, bars in re.findall(r"\{(\d+), \{([^}]*)\}", strip_c(riff_src))]
    nriff_first = int(re.search(r"#define EN_GROOVE_RIFF (\d+)", h).group(1))
    fig_src = re.search(r"\} STAB_FIG\[STAB_NFIG\] = \{(.*?)\n\};", amb, re.S).group(1)
    figs = [(n, int(b), [int(x, 16) for x in re.findall(r"0x([0-9A-Fa-f]+)u", bars)])
            for n, b, bars in re.findall(r'\{"([^"]+)", (\d+), \{([^}]*)\}', fig_src)]
    ncount = int(re.search(r"#define EN_STAB_NCOUNT (\d+)", h).group(1))
    ds_ch = ints(c_array(amb, r"const uint8_t EN_DS_CH"))
    notes = re.findall(r'"([^"]*)"', c_array(amb, r"const char \*const EN_NOTE_NAME"))
    walk = re.findall(r'"([^"]*)"', c_array(amb, r"const char \*const EN_WALK_NAME"))
    gperiod = ints(c_array(amb, r"const uint8_t EN_GPERIOD"))
    kits = re.findall(r'"([^"]*)"', c_array(amb, r"const char \*const EN_KIT_NAME"))
    return dict(pools=pools, groove=groove, gpat=gpat, riffs=riffs, riff0=nriff_first, figs=figs, ncount=ncount,
                ds_ch=ds_ch, notes=notes, walk=walk, kits=kits, gperiod=gperiod)


# ---------------------------------------------------------------------------------------- the host's dumps ---
def host(script, tmp):
    f = tmp / ("run%d.amb" % len(list(tmp.glob("run*.amb"))))
    f.write_text(script)
    r = subprocess.run([str(HOST), str(f), str(tmp)], capture_output=True, text=True, cwd=str(tmp))
    if r.returncode or "FAIL" in r.stdout:
        fail("the host: %s\n%s" % (f, r.stdout[-2000:]))


def read_dump(f):
    pool, val, txt = None, {}, {}
    for ln in Path(f).read_text().splitlines():
        w = ln.split("\t")
        if w[0] == "pool":
            pool = int(w[1])
            continue
        val[int(w[0])], txt[int(w[0])] = int(w[2]), w[3]
    return pool, val, txt


def dumps(stocks, sets, tmp):
    """the stock pieces fresh and after the Pattern page's takeover; each set's pieces"""
    out = {}
    for s in stocks:
        n = STOCK.index(s)
        host("wait 1500\n" + ("turn PRESET %d 120\nwait 500\n" % n if n else "") + "expect piece %d\n" % n +
             "press GLO\nwait 1700\nrelease GLO\nwait 500\nbar 4\npartext stock-%d.tsv\n" % n +
             "tap SEQ\nwait 300\n" * 4 + "expect view 16\ntapkey w0\nwait 600\ntapkey w0\nwait 600\n"
             "expect par105 1\npartext auto-%d.tsv\n" % n, tmp)
        out[s] = read_dump(tmp / ("stock-%d.tsv" % n)), read_dump(tmp / ("auto-%d.tsv" % n))
    for f, k in sets:
        host("wait 600\nsetin %s\n" % (SRC / "sets" / f) +
             "".join("piece %d\nwait 50\npartext %s-%d.tsv\n" % (i, f, i) for i in range(k)), tmp)
        for i in range(k):
            out[(f, i)] = read_dump(tmp / ("%s-%d.tsv" % (f, i)))
    return out


# ---------------------------------------------------------------------------------------------- rhythms ---
def notation(steps, acc=0, n=16):
    s = "".join(("X" if acc >> k & 1 else "x") if steps >> k & 1 else "." for k in range(n))
    return "|".join(s[i:i + 4] for i in range(0, n, 4))


def step_word(val, P, d, s):
    """lane d's step s: its 11 bits (pitch, chance, sound)"""
    b0 = 11 * (16 * d + s)
    w0 = P.index("P_DSTEP0")
    f = 0
    for j in range(11):
        w = val[w0 + (b0 + j) // 16] & 0xFFFF
        f |= (w >> ((b0 + j) % 16) & 1) << j
    pitch = ((f & 31) ^ 16) - 16
    return pitch, f >> 5 & 7, f >> 8 & 7


def lane_info(val, P, E, d):
    st = val[P.index("P_DPAT%d" % d)] & 0xFFFF
    ac = val[P.index("P_DACC%d" % d)] & 0xFFFF
    ch = val[P.index("P_DCH%d" % d)]
    snd = val[P.index("P_DSND")] >> 3 * d & 7
    steps = [step_word(val, P, d, s) for s in range(16)]
    return dict(steps=st, acc=ac, chance=ch, sound=snd, words=steps)


def lane_svg(L, E, kit):
    """a lane's sixteen steps: a filled cell a hit, a taller one an accent, a ring a step with its own chance, a pitch
    number under a tuned step"""
    cw, gap, bgap, h = 9.0, 1.6, 4.0, 9.0
    x, parts = 0.0, []
    for k in range(16):
        if k and k % 4 == 0:
            x += bgap
        on, a = L["steps"] >> k & 1, L["acc"] >> k & 1
        pitch, chn, snd = L["words"][k]
        if on:
            y0 = 0 if a else 2.5
            parts.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.2" fill="var(--ink)"/>' %
                         (x, y0, cw, h + 2.5 - y0))
            if chn:
                parts.append('<circle cx="%.1f" cy="%.1f" r="2.6" fill="#fff"/>' % (x + cw / 2, 2.5 + (h) / 2))
        else:
            parts.append('<rect x="%.1f" y="2.5" width="%.1f" height="%.1f" rx="1.2" fill="none" stroke="#c4cdcd" '
                         'stroke-width=".7"/>' % (x + .35, cw - .7, h - .7))
        if on and pitch:
            parts.append('<text x="%.1f" y="%.1f" class="mono" font-size="6.2" text-anchor="middle" fill="var(--teal)">'
                         '%+d</text>' % (x + cw / 2, h + 9.5, pitch))
        x += cw + gap
    w = x - gap
    has_pitch = any(p for k, (p, c, s) in enumerate(L["words"]) if L["steps"] >> k & 1)
    hh = h + (11 if has_pitch else 3)
    return '<svg viewBox="0 0 %.1f %.1f" width="%.1fmm" role="img" aria-hidden="true">%s</svg>' % (
        w, hh, w * 0.21, "".join(parts))


def bars_svg(bars):
    """a bar's sixteen semicorcheas (16ths), each a hit or a rest (the bass, the chord's figure)"""
    out = []
    for b in bars:
        out.append(lane_svg(dict(steps=b, acc=0, words=[(0, 0, 0)] * 16), None, None))
    return out


# ------------------------------------------------------------------------------------------------- texts ---
def esc(s):
    return html.escape(s, quote=False)


def keys_html(s):
    """[w12] a white key, [b1] a black one, as small key icons; the rest escaped"""
    out, pos = [], 0
    for m in re.finditer(r"\[(w|b)(\d+)\]", s):
        out.append(esc(s[pos:m.start()]))
        out.append('<span class="key %s" title="%s %s">%s</span>' % (
            "kw" if m.group(1) == "w" else "kb", "white" if m.group(1) == "w" else "black", m.group(2), m.group(2)))
        pos = m.end()
    out.append(esc(s[pos:]))
    return "".join(out)


def fmt(s):
    """the json's text: *bold*, [w12] keys, the rhythms x.x.| in mono"""
    h = keys_html(s)
    h = re.sub(r"\*([^*]+)\*", r"<b>\1</b>", h)
    h = re.sub(r"(?<![\w.])([xX.]{4}(?:\|[xX.]{4}){3})", r'<span class="m">\1</span>', h)
    return h


class Piece:
    def __init__(self, spec, stock_dump, auto_dump, set_dump, P, W, E):
        self.spec, self.P, self.W, self.E = spec, P, W, E
        self.s_pool, self.s_val, self.s_txt = stock_dump
        self.a_pool, self.a_val, self.a_txt = auto_dump
        self.pool, self.val, self.txt = set_dump
        self.idx = {n: i for i, n in enumerate(P)}

    # the values ---------------------------------------------------------------------------------------------
    def text(self, p, side):
        i = self.idx[p]
        val, txt = (self.val, self.txt) if side == "set" else (self.s_val, self.s_txt)
        v = val[i]
        if p == "P_KDENS":
            return KSHAPE.get(v, str(v))
        if p == "P_PMODE":
            return ("Loop" if v & 4 else "Endless") + ", Walk " + self.E["walk"][(v & 3) % len(self.E["walk"])]
        if p == "P_ROOT":
            return self.E["notes"][v]
        if p == "P_DSND":
            return ", ".join("%s %s" % (LANES[d], self.E["kits"][(v >> 3 * d & 7) - 1] if v >> 3 * d & 7 else "the kit's")
                             for d in range(5) if (v ^ self.s_val[i]) >> 3 * d & 7 or side == "set")
        t = txt[i]
        if p in ("P_CGSPAN", "P_NGSPAN") and val[i - 1] == 2:     # (a Wander's Span is its Period, in bars)
            return "%d bars" % self.E["gperiod"][v]
        if p == "P_DJF":
            return "Off" if v == 0 else ("%+d" % v)
        return t

    def differs(self, p):
        i = self.idx[p]
        return self.val[i] != self.s_val[i]

    def label(self, p):
        w = self.W.get(p)
        return w[3] if w else p

    def place(self, p):
        b, n, page, lab, k = self.W[p]
        if b.startswith("SEL,"):
            return "SEL, %s (%s)" % (b[5:], page)
        if b in ("SELECT",):
            return "SELECT (DJ filter)"
        return "%s%s (%s)" % (b, " x%d" % n if n > 1 else "", page)

    # chord slots, scale, lanes ------------------------------------------------------------------------------
    def slots(self, side="set"):
        val = self.val if side == "set" else self.s_val
        out = []
        for i in range(8):
            r, q, x = (val[self.idx["P_%s%d" % (c, i)]] for c in ("CR", "CQ", "CX"))
            if q:
                kind = {"Major": "", "Minor": "m"}.get(self.s_q(q), " " + self.s_q(q))
                typ = self.s_x(x)
                out.append(self.E["notes"][r] + kind + ("" if typ == "Triad" else typ if typ.isdigit() or typ in ("Maj7", "Add9") else " " + typ))
            elif r == 0:
                out.append(None)
            else:
                out.append("walk %d" % r)
        return out

    def s_q(self, q):
        return ["Empty", "Major", "Minor", "Sus2", "Sus4", "Dim", "Aug"][q]

    def s_x(self, x):
        return ["Triad", "6", "7", "Maj7", "9", "11", "Add9"][x]

    def slots_text(self, side="set"):
        sl = self.slots(side)
        out, i = [], 0
        while i < 8:
            j = i
            while j + 1 < 8 and sl[j + 1] == sl[i] and (sl[i] is None or sl[i].startswith("walk")):
                j += 1
            name = "Empty" if sl[i] is None else sl[i]
            out.append(("%d" % (i + 1) if i == j else "%d-%d" % (i + 1, j + 1)) + " " + name)
            i = j + 1
        return ", ".join(out)

    def walk_slots(self):
        return [i for i, s in enumerate(self.slots()) if s and s.startswith("walk")]

    def scale_change(self):
        """the notes the set's scale adds to or takes from its mode's (the Key page's keys)"""
        mode = self.val[self.idx["P_MODE"]]
        root = self.val[self.idx["P_ROOT"]]
        base = self.E["pools"][mode]
        add = [self.E["notes"][(root + r) % 12] for r in range(1, 12) if (self.pool & ~base) >> r & 1]
        rem = [self.E["notes"][(root + r) % 12] for r in range(1, 12) if (base & ~self.pool) >> r & 1]
        return add, rem

    def lane(self, d, side="set"):
        val = {"set": self.val, "auto": self.a_val, "stock": self.s_val}[side]
        return lane_info(val, self.P, self.E, d)


def check_move(pc, mv, name):
    """each value the move names must be the set file's: else the build fails"""
    errs = []
    for p, v in mv.get("set", {}).items():
        if p not in pc.idx:
            errs.append("%s: no parameter %s" % (name, p))
            continue
        got = pc.val[pc.idx[p]]
        if got != v:
            errs.append("%s, move %r: %s is %d in the set file, the recipe says %d" % (name, mv["title"], p, got, v))
    for d, want in mv.get("lanes", {}).items():
        L = pc.lane(LANES.index(d))
        if notation(L["steps"], L["acc"]) != want:
            errs.append("%s, move %r: lane %s is %s in the set file, the recipe says %s" % (
                name, mv["title"], d, notation(L["steps"], L["acc"]), want))
    if "slots" in mv and not pc.slots_text().startswith(mv["slots"]):
        errs.append("%s, move %r: the slots are %r in the set file, the recipe says %r" % (
            name, mv["title"], pc.slots_text(), mv["slots"]))
    if "scale" in mv:
        add, rem = pc.scale_change()
        got = " ".join(["+" + a for a in add] + ["-" + r for r in rem])
        if got != mv["scale"]:
            errs.append("%s, move %r: the scale's keys are %r in the set file, the recipe says %r" % (
                name, mv["title"], got, mv["scale"]))
    return errs


# --------------------------------------------------------------------------------------------- the page ---
def move_html(pc, k, mv):
    groups, order = {}, []
    for p in mv.get("set", {}):
        pl = mv.get("at", {}).get(p) or pc.place(p)     # ("at": where the short sets it, when another way than its page)
        if pl not in groups:
            groups[pl] = []
            order.append(pl)
        shown = mv.get("short", {}).get(p)
        groups[pl].append('%s <span class="fr">%s</span><span class="ar">&#8250;</span><b>%s</b>%s' % (
            esc(pc.label(p)), esc(pc.text(p, "stock")), esc(pc.text(p, "set")),
            "" if shown is None else '<span class="sh"> (the short shows %s)</span>' % esc(shown)))
    vals = []
    for pl in order:
        vals.append('<span class="pl">%s</span> %s' % (esc(pl), ", ".join(groups[pl])))
    if "scale" in mv:
        add, rem = pc.scale_change()
        vals.append('<span class="pl">HOME x3 (Key)</span> the scale: %s' % esc(
            ", ".join(["%s added (its key tapped)" % a for a in add] + ["%s out (its key tapped)" % r for r in rem])))
    if "slots" in mv:
        vals.append('<span class="pl">EDIT (Chords)</span> slot%s %s' % ("s" if "," in mv["slots"] else "", esc(mv["slots"])))
    for d in mv.get("lanes", {}):
        i = LANES.index(d)
        a, s = pc.lane(i, "auto"), pc.lane(i)
        extra = []
        if s["chance"] != a["chance"]:
            extra.append("Chance %d%% &#8250; %d%%" % (a["chance"], s["chance"]))
        if s["sound"] != a["sound"]:
            extra.append("sound %s" % esc(pc.E["kits"][s["sound"] - 1] if s["sound"] else "the kit's"))
        pit = [(k2 + 1, w[0]) for k2, w in enumerate(s["words"]) if s["steps"] >> k2 & 1 and w[0]]
        own = [(k2 + 1, pc.E["ds_ch"][w[1]]) for k2, w in enumerate(s["words"]) if s["steps"] >> k2 & 1 and w[1]]
        if own:
            extra.append(", ".join("step %d its own chance %d%%" % q for q in own))
        if pit:
            extra.append("pitched: " + ", ".join("step %d %+d" % q for q in pit))
        vals.append('<span class="pl">%s</span> <span class="m">%s</span><span class="ar">&#8250;</span>'
                    '<span class="m"><b>%s</b></span>%s' % (
                        esc(d), notation(a["steps"], a["acc"]), notation(s["steps"], s["acc"]),
                        ("; " + "; ".join(extra)) if extra else ""))
    how = mv.get("how")
    note = mv.get("note")
    return ('<div class="mv"><span class="no">%d</span><div class="mvb"><div class="mt">%s</div>%s%s%s</div></div>' % (
        k, fmt(mv["title"]), "".join('<div class="mvv">%s</div>' % v for v in vals),
        '<div class="how">%s</div>' % fmt(how) if how else "",
        '<div class="how nt">%s</div>' % fmt(note) if note else ""))


def every_value(pc, spec):
    """the full diff against the stock piece, by button; the on-camera values bold with their move"""
    moved = {}
    for k, mv in enumerate(spec["moves"], 1):
        for p in mv.get("set", {}):
            moved.setdefault(p, k)
        for d in mv.get("lanes", {}):
            moved.setdefault("lane " + d, k)
        if "slots" in mv:
            moved.setdefault("slots", k)
        if "scale" in mv:
            moved.setdefault("scale", k)
    P, rows = pc.P, {}
    seen_lanes = set()
    count = 0

    def put(btn, page, text, mvno):
        rows.setdefault(btn, {}).setdefault(page, []).append(
            ("<b>%s</b> <sup>%d</sup>" % (text, mvno)) if mvno else text)

    hidden = []
    for i, p in enumerate(P):
        if p in SKIP or i not in pc.val:
            continue
        if pc.val[i] == pc.s_val[i]:
            continue
        count += 1
        w = pc.W.get(p)
        if p.startswith("#") or p == "P_DSTEP0" or re.match(r"P_D(PAT|ACC|CH)\d", p) or p == "P_DSND":
            seen_lanes.add(p)
            continue
        if re.match(r"P_C[RQX]\d", p):
            continue
        if not w:
            hidden.append(p)
            continue
        btn, n, page, lab, knob = w
        b = "SEL" if btn.startswith("SEL") else btn
        pg = page if (n > 1 or btn.startswith("SEL,") or b == "SELECT") else ""
        if b == "SELECT":
            b, pg = "SEL", "SELECT"
        if p == "P_ROOT":
            text = "Root %s&#8250;%s" % (pc.text(p, "stock"), pc.text(p, "set"))
        else:
            text = "%s %s&#8250;%s" % (esc(lab), esc(pc.text(p, "stock")), esc(pc.text(p, "set")))
        put(b, pg, text, moved.get(p))
    add, rem = pc.scale_change()
    if add or rem:
        count += 1
        put("HOME", "Key", "scale " + " ".join(["+" + a for a in add] + ["-" + r for r in rem]), moved.get("scale"))
    if any(pc.val[pc.idx["P_%s%d" % (c, i)]] != pc.s_val[pc.idx["P_%s%d" % (c, i)]] for c in ("CR", "CQ", "CX") for i in range(8)):
        put("EDIT", "", "slots %s" % esc(pc.slots_text()), moved.get("slots"))
    if seen_lanes:
        lane_moves = sorted(set(v for k2, v in moved.items() if k2.startswith("lane ")))
        txt = "lanes as drawn (The rhythms)"
        rows.setdefault("SEQ", {}).setdefault("Pattern", []).append(
            ("<b>%s</b> <sup>%s</sup>" % (txt, ",".join(map(str, lane_moves)))) if lane_moves else txt)
    if hidden:
        fail("%s: values with no knob differ from %s: %s (a hidden value: the stock piece is not this one's)" % (
            spec["name"], spec["stock"], ", ".join(hidden)))
    order = ["HOME", "ENV", "EDIT", "ARP", "LFO", "SEQ", "SAVE", "FX", "SEL"]
    out = []
    for b in order:
        if b not in rows:
            continue
        segs = []
        for pg, items in rows[b].items():
            segs.append(('<span class="pg">%s</span> ' % esc(pg) if pg else "") + ", ".join(items))
        out.append('<div class="ev"><span class="evb">%s</span><span class="evd">%s</span></div>' % (b, "; ".join(segs)))
    return "\n".join(out), count


def rhythms(pc, spec):
    E = pc.E
    out = []
    play = pc.val[pc.idx["P_DMODE"]]
    kit = E["kits"][pc.val[pc.idx["P_KIT"]]]
    if play:
        for d in range(5):
            L = pc.lane(d)
            notes = []
            if L["sound"]:
                notes.append("on " + E["kits"][L["sound"] - 1])
            if L["steps"] and L["chance"] != 100:
                notes.append("Chance %d%%" % L["chance"])
            own = [(k + 1, E["ds_ch"][w[1]]) for k, w in enumerate(L["words"]) if L["steps"] >> k & 1 and w[1]]
            if own:
                notes.append("own chance: " + ", ".join("step %d %d%%" % q for q in own))
            out.append('<div class="rr"><span class="rn">%s</span>%s<span class="m">%s</span><span class="rx">%s</span></div>' % (
                LANES[d], lane_svg(L, E, kit), notation(L["steps"], L["acc"]), esc("; ".join(notes))))
        out.append('<div class="rk">Kit %s; the drums on the Pattern page (Play: Pattern), Accent %s.</div>' % (
            esc(kit), esc(pc.text("P_DACCENT", "set"))))
    else:
        out.append('<div class="rk">The drums on Auto (Play: Auto): the kit %s plays its own bars, Hits %s.</div>' % (
            esc(kit), esc(pc.text("P_HITS", "set"))))
    # the bass
    g = pc.val[pc.idx["P_GROOVE"]]
    pat = E["gpat"][g]
    gname = pc.text("P_GROOVE", "set")
    if pat >= E["riff0"]:
        nb, bars = E["riffs"][pat - E["riff0"]]
        bars = bars[:nb]
    else:
        bars = [E["groove"][pat]]
    bt = spec.get("bass_text", "")
    if gname == "Drone":
        out.append('<div class="rh">The bass: Drone, a note a bar, held. %s</div>' % fmt(bt))
    else:
        out.append('<div class="rh">The bass: %s%s. %s</div>' % (
            esc(gname), ", a riff of %d bars in turn" % len(bars) if len(bars) > 1 else "", fmt(bt)))
        for k, b in enumerate(bars):
            out.append('<div class="rr"><span class="rn">%s</span>%s<span class="m">%s</span></div>' % (
                ("bar %d" % (k + 1)) if len(bars) > 1 else "Bass", bars_svg([b])[0], notation(b)))
    # the chord
    st = pc.val[pc.idx["P_STABS"]]
    if st > E["ncount"]:
        name, nb, bars = E["figs"][st - E["ncount"] - 1]
        out.append('<div class="rh">The chord: Density %s, a figure%s. %s</div>' % (
            esc(name), " of two bars, A and B in turn" if nb > 1 else "", fmt(spec.get("chord_text", ""))))
        for k, b in enumerate(bars[:nb]):
            out.append('<div class="rr"><span class="rn">%s</span>%s<span class="m">%s</span></div>' % (
                "A B".split()[k] if nb > 1 else "Chord", bars_svg([b])[0], notation(b)))
    else:
        out.append('<div class="rh">The chord: Density %d, %d stab%s a bar (where they fall, the piece\'s). %s</div>' % (
            st, st, "" if st == 1 else "s", fmt(spec.get("chord_text", ""))))
    et = pc.txt[pc.idx["P_ETIME"]]
    out.append('<div class="rh">The echo: %s, %s.</div>' % (esc(et), esc(ETIME_WORDS.get(et, et))))
    return "\n".join(out)


def page(pc, spec, setinfo, commit, tpl):
    name = spec["name"]
    tempo = pc.val[pc.idx["P_TEMPO"]]
    mode = pc.txt[pc.idx["P_MODE"]]
    mode = {"Mixolyd.": "Mixolydian"}.get(mode, mode)
    key = "%s %s" % (pc.E["notes"][pc.val[pc.idx["P_ROOT"]]], mode.lower() if mode in ("Major", "Minor") else mode)
    sub = "%s, piece %d · %s · %s · %d BPM · DUB-1 1.6 or later" % (setinfo["name"], spec["n"], spec["after"], key, tempo)
    stock = spec["stock"]
    start = ('<p><b>PRESETS</b> to <b>%s</b> (piece %d). <b>GLO held 1.5 s</b>: back to its recipe (the hidden values '
             'and the knobs as new). Then the moves, in order.</p>' % (stock, STOCK.index(stock) + 1))
    start += ('<p class="note">Or load the whole set: the Sets page, %s (sbegueria.github.io/fm1-dub/sets/). The moves '
              'make the piece\'s sound; "plus small tweaks" (every value, right) make it exact.</p>' % esc(setinfo["name"]))
    if spec.get("start_note"):
        start += '<p class="note">%s</p>' % fmt(spec["start_note"])
    moves = "\n".join(move_html(pc, k, mv) for k, mv in enumerate(spec["moves"], 1))
    live = "\n".join('<div class="lv"><span class="lb">%s</span><span class="ld">%s</span></div>' % (
        esc(b), fmt(t)) for b, t in spec["live"])
    ev, count = every_value(pc, spec)
    foot = ('Everything else as %s. Every value read from sets/%s (%s) by the host simulator, as the FM-1 loads the '
            'set; %d values differ from %s. Note values: 8th (corchea), dotted 8th (corchea con puntillo), quarter '
            '(negra), dotted quarter (negra con puntillo).' % (stock, setinfo["file"], commit, count, stock))
    short = ('The recipe short: "How to build a %s piece: %s", DUB-1 Recipes on YouTube. Its moves are numbered as '
             'here.' % (setinfo["genre"], name))
    rep = {"@@TITLE@@": esc(name), "@@SUB@@": esc(sub), "@@START@@": start, "@@MOVES@@": moves, "@@LIVE@@": live,
           "@@LIVE_INTRO@@": fmt(spec.get("live_intro", "")), "@@RHYTHMS@@": rhythms(pc, spec), "@@EVERY@@": ev,
           "@@COUNT@@": str(count), "@@STOCK@@": esc(stock), "@@FOOT@@": esc(foot), "@@SHORT@@": esc(short),
           "@@SRC@@": "sets/%s at %s; build/cheatsheets/src/recipes.json; tools/make_recipe_sheets.py" % (setinfo["file"], commit)}
    t = tpl
    for k, v in rep.items():
        t = t.replace(k, v)
    if "@@" in t:
        fail("the template has a mark left: " + re.search(r"@@\w+@@", t).group(0))
    return t


def main():
    if not HOST.exists():
        fail("no %s: run host/build_host.sh" % HOST)
    data = json.loads(DATA.read_text(encoding="utf-8"))
    P = params()
    W = ui_tables(P)
    E = engine_tables()
    sets = {s["file"]: s for s in data["sets"]}
    stocks = sorted(set(p["stock"] for p in data["pieces"]), key=STOCK.index)
    with tempfile.TemporaryDirectory() as td:
        D = dumps(stocks, [(f, len(s["pieces"])) for f, s in sets.items()], Path(td))
    tpl = TPL.read_text(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    errs, made = [], []
    for spec in data["pieces"]:
        s = sets[spec["file"]]
        if s["pieces"][spec["n"] - 1] != spec["name"]:
            errs.append("%s: piece %d of %s is %s in recipes.json's list" % (spec["name"], spec["n"], s["file"],
                                                                             s["pieces"][spec["n"] - 1]))
            continue
        (sd, ad) = D[spec["stock"]]
        pc = Piece(spec, sd, ad, D[(spec["file"], spec["n"] - 1)], P, W, E)
        e = []
        for mv in spec["moves"]:
            e += check_move(pc, mv, spec["name"])
        if e:
            errs += e
            continue
        commit = subprocess.run(["git", "log", "-1", "--format=%h", "--", "sets/" + spec["file"]], cwd=str(SRC),
                                capture_output=True, text=True).stdout.strip() or "uncommitted"
        f = OUT / ("%s-%d-%s.html" % (s["stem"], spec["n"], spec["slug"]))
        f.write_text(page(pc, spec, s, commit, tpl), encoding="utf-8")
        made.append(f.name)
    if errs:
        fail("the recipes don't match the set files:\n  " + "\n  ".join(errs))
    print("make_recipe_sheets: %d sheets in %s: %s" % (len(made), OUT.relative_to(SRC), ", ".join(made)))


if __name__ == "__main__":
    main()
