// SPDX-License-Identifier: GPL-3.0-only
// (1.5.0) The Sets page's "Make a set" (web/dub1makeset.js) in Node, and its twin tools/dub1_set.py make:
//  - sources read: a set, the pieces (WORK), a whole backup's objects; Mode and Transition the first's;
//  - a set made from three pieces of two sets, in a new order, renamed: its pieces the sources' byte for byte (only their
//    place and name new), each piece's cues with it under its new place, a piece left out without its cues, the
//    reversed order's cues reversed; the set's name, Mode, Transition, setlen; the sirens' knobs and Tune the first's;
//  - refused: 0 or 9 pieces, a name too wide, too long, with a space in front or a mark the FM-1 hasn't (the set's and
//    a piece's), pieces of two formats; a first source with no GLOB: none written, Mode and Transition left alone;
//  - read back by both codecs (dub1container.js and tools/dub1_container.py: the same dump), by the cue editor (no
//    problems), made the same by dub1_set.py make (byte for byte, a backup's set too), loaded by the simulator as the
//    FM-1 loads a set (its names, Mode, Transition, setlen, the cues piece by piece), and sent over the set protocol
//    (COMMIT's check: kept);
//  - (format 38) 37's pieces and 38's together: a 38 set, the 37 ones lifted (the drums' own 0), the same in Python,
//    loaded by the simulator; (format 39) with a 39 piece (its DJ filter set): a 39 set, the others' filter Off;
//    (format 40) a 40 piece (a value 40 added: the Quadrant groove) with 39's and 37's: a 40 set, nothing lifted;
//    (format 41) a 41 piece (a glide set) with 40's and 37's: a 41 set, the others' glides 0.
//    (format 42) a 42 piece (Punch in its Soft zone) with 41's and 37's: a 42 set.
//    (format 43) a 43 piece (Groove Zion, Kick Drop, Tempo 160) with 42's and 37's: a 43 set.
//   node tests/host/make_set_test.mjs     (from the repo root; needs build/host/amb_host: host/build_host.sh)
import { execFileSync } from "child_process";
import fs from "fs";
import path from "path";
import * as M from "../../web/dub1makeset.js";
import { parse, build, dump, bundle, name as fieldText } from "../../web/dub1container.js";
import { describe } from "../../web/dub1sets.js";
import { Edit, place, T } from "../../web/dub1cues.js";

const HOST = "build/host/amb_host", PY = process.env.PYTHON || "python3";
let failed = 0;
const ok = (c, what) => { console.log(`${what.padEnd(76)} ${c ? "ok" : "FAIL"}`); if (!c) failed++; };
const same = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);
const throws = (fn, code, check = () => true) => { try { fn(); return false; } catch (e) { return e.code === code && check(e); } };
if (!fs.existsSync(HOST)) { console.log("no build/host/amb_host: run host/build_host.sh"); process.exit(1); }
fs.mkdirSync("build/host", { recursive: true });
const tmp = fs.mkdtempSync("build/host/mk-");   // (short: the simulator's file arguments are 64 bytes)
const host = (script) => {
  const f = path.join(tmp, "s.amb");
  fs.writeFileSync(f, script);
  return execFileSync(HOST, [f, tmp], { encoding: "latin1", maxBuffer: 1 << 26 });
};
const py = (...a) => execFileSync(PY, a, { encoding: "utf8" });
const put = (name, b) => { const f = path.join(tmp, name); fs.writeFileSync(f, b); return f; };
const chunks = (b, id) => parse(b).chunks.filter((c) => c.id === id);
const pieceBody = (c) => JSON.stringify({ ...c, index: 0, name: 0, pings: Array.from(c.pings) });

// ---------------------------------------------------------------------------------------------------- sources
const winterB = new Uint8Array(fs.readFileSync("sets/winter-set.dub1")), fourB = new Uint8Array(fs.readFileSync("sets/four-to-five.dub1"));
const workB = new Uint8Array(fs.readFileSync("tests/host/work-1.5.0.dub1"));
const winter = M.readSource(winterB), four = M.readSource(fourB), work = M.readSource(workB);
ok(winter.name === "Winter Set" && winter.pieces.length === 5 && winter.mode === 2 && winter.trans === 2 &&
   winter.pieces.map((p) => p.cues ? p.cues.cues.length : 0).join() === "4,9,8,12,6", "the Winter Set: 5 pieces, Set mode, Mix, its cues");
ok(four.mode === 0 && four.trans === 0 && four.pieces.every((p) => !p.cues) && work.kind === 1 && work.pieces.length === 8,
   "4 to 5 a.m.: Endless, LP, no cues; the pieces (WORK): eight");
ok(M.P_SMODE === T.song[0] && T.params[M.P_SMODE].name === "Song mode" && M.MODES.join() === T.smodes.join(),
   "Mode's place in GLOB: the firmware's (Song mode, Endless / Song / Set)");
ok(throws(() => M.readSource(bundle([{ kind: 1, index: 0, bytes: workB }])), "file") && throws(() => M.readSource(new Uint8Array(64)), "file"),
   "a whole backup or not a .dub1: not a source (its objects are)");

// ------------------------------------------------------------------------------------- a set made: three pieces
const made = M.makeSet({ name: "Mix", mode: 1, trans: 1, pieces: [
  { src: winter, slot: 3, name: "Aurora 2" }, { src: four, slot: 1, name: "Pressure" }, { src: winter, slot: 0, name: "Hoarfrost" }] });
const mc = parse(made), mp = chunks(made, "PIEC"), mq = chunks(made, "CUES"), mg = chunks(made, "GLOB")[0], mm = chunks(made, "META")[0];
ok(mc.header.kind === 2 && mc.header.npieces === 3 && mc.header.format === 37 && mp.map((p) => p.index).join() === "0,1,2",
   "made: a set of 3 pieces, format 37, its pieces in places 1 to 3");
ok(mp.map((p) => fieldText(p.name)).join("|") === "Aurora 2|Pressure|Hoarfrost" && fieldText(mm.name) === "Mix" && mm.source === 1,
   "its names: the set's, each piece's as typed; META's source the web");
const srcPiec = (s, slot) => s.pieces.find((p) => p.slot === slot).chunk;
ok(pieceBody(mp[0]) === pieceBody(srcPiec(winter, 3)) && pieceBody(mp[1]) === pieceBody(srcPiec(four, 1)) &&
   pieceBody(mp[2]) === pieceBody(srcPiec(winter, 0)), "each piece its source's, value for value (its sound untouched)");
ok(mq.length === 2 && mq[0].index === 0 && mq[1].index === 2 &&
   JSON.stringify(mq[0].cues) === JSON.stringify(winter.pieces[3].cues.cues) &&
   JSON.stringify(mq[1].cues) === JSON.stringify(winter.pieces[0].cues.cues), "the cues with their pieces: Aurora's at 1, Hoarfrost's at 3, none at 2");
ok(mg.trans === 1 && mg.par[M.P_SMODE] === 1 && mg.setlen === 3 && JSON.stringify(mg.sir) === JSON.stringify(winter.glob.sir) &&
   mg.par[T.song[4] - 0] === winter.glob.par[T.song[4]] && mg.par.length === winter.glob.par.length,
   "GLOB: Mode Song, Transition Segue, setlen 3; the sirens' knobs and the rest the first's");
const ed = new Edit(made);
ok(!ed.problems.length && ed.pieces.map((p) => p.cues.length).join() === "12,0,4" && ed.mode === 1 && ed.trans === 1,
   "the cue editor reads it: no problems, 12, 0, 4 cues, Song, Segue");
const def = M.makeSet({ name: "Mix", pieces: [{ src: winter, slot: 1 }, { src: four, slot: 0 }] }), dg = chunks(def, "GLOB")[0];
ok(dg.trans === 2 && dg.par[M.P_SMODE] === 2 && dg.setlen === 2 && chunks(def, "PIEC")[0].name.every((x, i) => x === srcPiec(winter, 1).name[i]),
   "Mode and Transition not chosen: the first source's; a name not typed: its own");
const rev = M.makeSet({ name: "Reversed", pieces: [4, 3, 2, 1, 0].map((slot) => ({ src: winter, slot })) });
ok(new Edit(rev).pieces.map((p) => p.cues.length).join() === "6,12,8,9,4" && chunks(rev, "GLOB")[0].setlen === 5,
   "the Winter Set reversed: its cues reversed with their pieces");
const one = M.makeSet({ name: "Thaw", pieces: [{ src: winter, slot: 4 }] });
ok(chunks(one, "CUES").length === 1 && chunks(one, "CUES")[0].index === 0 && chunks(one, "CUES")[0].cues.length === 6,
   "Thaw alone: its 6 cues at place 1, the others' left out with their pieces");
const eight = M.makeSet({ name: "", pieces: work.pieces.map((p) => ({ src: work, slot: p.slot, name: "" })) });
ok(parse(eight).header.npieces === 8 && chunks(eight, "GLOB")[0].setlen === 0 && chunks(eight, "META")[0].name.every((x) => !x),
   "eight from the pieces now, no names: setlen 0 (all eight), empty names kept empty");

// --------------------------------------------------------------------------------------------------- refused
const p1 = [{ src: winter, slot: 0 }];
ok(throws(() => M.makeSet({ name: "x", pieces: [] }), "count") &&
   throws(() => M.makeSet({ name: "x", pieces: [...work.pieces.map((p) => ({ src: work, slot: p.slot })), ...p1] }), "count", (e) => e.n === 9),
   "0 pieces or 9: refused (a set takes 1 to 8)");
for (const bad of ["Woodward Dub", "ABCDEFGHIJKLM", " Lead", "Café", "a*b"]) {
  ok(throws(() => M.makeSet({ name: bad, pieces: p1 }), "name", (e) => e.which === -1) &&
     throws(() => M.makeSet({ name: "ok", pieces: [p1[0], { src: winter, slot: 1, name: bad }] }), "name", (e) => e.which === 1) &&
     !M.nameCheck(bad).ok, `a name the FM-1 wouldn't take refused (the set's, a piece's): "${bad}"`);
}
ok(M.nameCheck("Hoarfrost").ok && M.nameCheck("Hoarfrost").width > 0 && M.nameCheck("").ok && M.nameCheck("#2 (a/b),_!").ok,
   "names it takes: letters, marks, empty");
const old = (() => { const c = parse(fourB); c.header.format = 36; return M.readSource(build(c)); })();
ok(throws(() => M.makeSet({ name: "x", pieces: [p1[0], { src: old, slot: 0 }] }), "format", (e) => e.format === 36 && e.want === 37) &&
   old.mode === null && old.trans === 0, "pieces of two formats: refused; an older one's Mode not read (its place unknown)");
const noglob = M.readSource((() => { const c = parse(fourB); c.chunks = c.chunks.filter((x) => x.id !== "GLOB"); return build(c); })());
const ng = M.makeSet({ name: "Plain", pieces: [{ src: noglob, slot: 0 }, { src: noglob, slot: 2 }] });
ok(noglob.mode === null && noglob.trans === null && !chunks(ng, "GLOB").length && parse(ng).header.npieces === 2,
   "a source without a GLOB: none written (the FM-1 keeps its own Mode, Transition)");
const mixed = M.makeSet({ name: "M", pieces: [{ src: noglob, slot: 0 }, { src: winter, slot: 0 }] });
ok(chunks(mixed, "GLOB")[0].trans === 2, "the first with a GLOB gives it, when the first has none");
ok(M.makeFileName("Night (dub) #2") === "dub1-set-Night-dub-2.dub1" && M.makeFileName("") === "dub1-set-new.dub1", "its file name");

// ------------------------------------------------- both codecs, the Python twin, the simulator, the set protocol
const mf = put("mix.dub1", made);
ok(py("tools/dub1_container.py", "dump", mf) === dump(mc), "the made set's dump: the same in Python and JS");
const backup = put("bk.dub1", bundle([{ kind: 1, index: 0, bytes: workB }, { kind: 2, index: 2, bytes: winterB }], "DUB-1 1.5.0"));
const bd = describe(new Uint8Array(fs.readFileSync(backup)));
const fromBk = M.readSource(bd.objs[1].bytes), fromWork = M.readSource(bd.objs[0].bytes);
const jsTwin = M.makeSet({ name: "Mix", mode: 1, trans: 1, pieces: [{ src: fromBk, slot: 3, name: "Aurora 2" }, { src: four, slot: 1, name: "Pressure" },
  { src: fromBk, slot: 0, name: "Hoarfrost" }, { src: fromWork, slot: 5 }] });
const pyOut = path.join(tmp, "py.dub1");
py("tools/dub1_set.py", "make", pyOut, "--from", `${backup}@3:4`, "--from", "sets/four-to-five.dub1:2", "--from", `${backup}@3:1`,
   "--from", `${backup}@pieces:6`, "--name", "Mix", "--piece-names", "Aurora 2||Hoarfrost", "--mode", "song", "--transition", "segue");
ok(same(new Uint8Array(fs.readFileSync(pyOut)), jsTwin), "dub1_set.py make (a backup's set 3 and its pieces): the same bytes as the page");
py("tools/dub1_set.py", "make", pyOut, "--from", "sets/winter-set.dub1:5,4,3,2,1", "--name", "Reversed");
ok(same(new Uint8Array(fs.readFileSync(pyOut)), rev), "dub1_set.py make, the Winter Set reversed: the same bytes");
let refused = false;
try { execFileSync(PY, ["tools/dub1_set.py", "make", pyOut, "--from", "sets/winter-set.dub1:1", "--name", "Woodward Dub"], { stdio: "pipe" }); }
catch (e) { refused = e.status === 2 && /name/.test(String(e.stderr)); }
ok(refused, "dub1_set.py make: a name too wide refused (exit 2)");

const out = host(`setin ${mf}\nexpect setlen 3\nexpect trans 1\nexpect par${M.P_SMODE} 1\nexpectname 0 Aurora 2\nexpectname 1 Pressure\n` +
  "expectname 2 Hoarfrost\n" + [0, 1, 2].map((k) => `cuelist ${k}`).join("\n") + "\n");
const listed = [...out.matchAll(/cues of piece (\d): (\d+)\n((?: {4}.*\n)*)/g)].map((m) => m[3].trim().split("\n").filter(Boolean)
  .map((ln) => ln.trim().split(" ")));
const want = ed.pieces.map((p) => p.cues.map((q) => {
  const pl = place(q.pos);
  return ["imob"[pl.part], `${pl.bar}.${pl.step}`, T.ops[q.op], String(q.arg), String(q.val), String(q.len)];
}));
ok(/ok setin/.test(out) && !/FAIL/.test(out), "the simulator loads it as the FM-1 loads a set: its names, Mode Song, Segue, 3 pieces");
ok(JSON.stringify(listed) === JSON.stringify(want) && listed.map((l) => l.length).join() === "12,0,4", "its cues there, piece by piece: 12, 0, 4");
const wire = host(`wait 300\ntap PLAY\nwait 300\nsetsdelete\nsetsend 4 ${mf}\nwait 100\nsetstate asking\ntap GLO\nwait 100\nsetstate yes\nsethas 4 Mix\n`);
ok(!/FAIL/.test(wire), "sent over the set protocol: COMMIT's check passes, kept as set 5");
// (format 38) 37's pieces and 38's in one set: the 37 ones given the drums' own as 0, the set 38; the Python twin the
// same bytes; the simulator plays the 38 piece's pitched step (lane 0's step 5 at -2: P_DSTEP0's words 2, 3). (Format 39)
// a 39 piece (the DJ filter set) with them: the set 39, the others' filter 0 (Off); the simulator sets its filter
if (M.FORMAT >= 38) {
  const N38 = M.FORMAT === 38 ? T.npar : M.LIFT[38], D0 = M.LIFT[37] + 1;
  const c38 = parse(fourB);
  c38.header.format = 38;
  for (const ch of c38.chunks) if ((ch.id === "PIEC" && ch.kind === 0) || ch.id === "GLOB") ch.par = ch.par.concat(new Array(N38 - ch.par.length).fill(0));
  const p0 = c38.chunks.find((ch) => ch.id === "PIEC" && ch.index === 0);
  p0.par[D0 + 2] = -8192, p0.par[D0 + 3] = 1;
  const b38 = build(c38), s38 = M.readSource(b38), f38 = put("f38.dub1", b38);
  const lift = M.makeSet({ name: "Lift", pieces: [{ src: winter, slot: 0 }, { src: s38, slot: 0 }] });
  const lp = chunks(lift, "PIEC");
  ok(parse(lift).header.format === 38 && lp.every((x) => x.par.length === N38) && lp[0].par.slice(D0 - 1).every((v) => v === 0) &&
     lp[1].par[D0 + 2] === -8192 && chunks(lift, "GLOB")[0].par.length === N38 && M.mixes(37, 38) && !M.mixes(36, 38),
     "37's and 38's pieces: a 38 set, the 37 ones' drums' own 0, the 38 one's kept");
  ok(parse(M.makeSet({ name: "Old", pieces: [{ src: winter, slot: 0 }, { src: four, slot: 1 }] })).header.format === 37,
     "37's pieces alone: still a 37 set (1.5.0 reads it)");
  const pyLift = path.join(tmp, "lift.dub1");
  py("tools/dub1_set.py", "make", pyLift, "--from", "sets/winter-set.dub1:1", "--from", `${f38}:1`, "--name", "Lift");
  ok(same(new Uint8Array(fs.readFileSync(pyLift)), lift), "dub1_set.py make, 37's and 38's pieces: the same bytes as the page");
  const lo = host(`setin ${put("lift2.dub1", lift)}\npiece 1\nexpect dpitch0_4 -2\nexpect dpitch0_0 0\npiece 0\nexpect dpitch0_4 0\n`);
  ok(/ok setin/.test(lo) && !/FAIL/.test(lo), "the simulator loads it: the 38 piece's step pitched, the 37 one's not");
  if (M.FORMAT >= 39) {
    const c39 = parse(fourB), DJF = N38, N39 = M.FORMAT === 39 ? T.npar : M.LIFT[39];
    c39.header.format = 39;
    for (const ch of c39.chunks) if ((ch.id === "PIEC" && ch.kind === 0) || ch.id === "GLOB") ch.par = ch.par.concat(new Array(N39 - ch.par.length).fill(0));
    c39.chunks.find((ch) => ch.id === "PIEC" && ch.index === 1).par[DJF] = -40;
    const b39 = build(c39), s39 = M.readSource(b39), f39 = put("f39.dub1", b39);
    const l39 = M.makeSet({ name: "Lift Two", pieces: [{ src: winter, slot: 0 }, { src: s38, slot: 0 }, { src: s39, slot: 1 }] });
    const q = chunks(l39, "PIEC");
    ok(parse(l39).header.format === 39 && q.every((x) => x.par.length === N39) && q[0].par[DJF] === 0 && q[1].par[DJF] === 0 &&
       q[1].par[D0 + 2] === -8192 && q[2].par[DJF] === -40 && M.mixes(38, 39) && M.mixes(37, 39),
       "37's, 38's and 39's pieces: a 39 set, the others' filter 0 (Off), the 39 one's -40 kept");
    const py39 = path.join(tmp, "lift39.dub1");
    py("tools/dub1_set.py", "make", py39, "--from", "sets/winter-set.dub1:1", "--from", `${f38}:1`, "--from", `${f39}:2`,
       "--name", "Lift Two");
    ok(same(new Uint8Array(fs.readFileSync(py39)), l39), "dub1_set.py make, 37's, 38's and 39's pieces: the same bytes");
    const l3 = host(`setin ${put("lift3.dub1", l39)}\nexpect filter 0\npiece 2\nexpect filter -40\npiece 1\nexpect filter 0\nexpect dpitch0_4 -2\n`);
    ok(/ok setin/.test(l3) && !/FAIL/.test(l3), "the simulator loads it: the 39 piece's filter -40, the others Off");
    if (M.FORMAT >= 40) {                        // (format 40: new values of 39's, no new ones: a 39 piece and a 40 one
      //                                            (Quadrant, the Groove's 5) a 40 set, the 39 one's values as they were)
      const c40 = parse(b39), GRV = T.params.findIndex((x) => x.name === "Groove"), N40 = M.FORMAT === 40 ? T.npar : M.LIFT[40];
      c40.header.format = 40;
      c40.chunks.find((ch) => ch.id === "PIEC" && ch.index === 0).par[GRV] = 5;
      const b40 = build(c40), s40 = M.readSource(b40), f40 = put("f40.dub1", b40);
      const l40 = M.makeSet({ name: "Lift Four", pieces: [{ src: s39, slot: 1 }, { src: s40, slot: 0 }, { src: winter, slot: 0 }] });
      const r = chunks(l40, "PIEC");
      ok(parse(l40).header.format === 40 && r.every((x) => x.par.length === N40) && r[0].par[DJF] === -40 &&
         r[1].par[GRV] === 5 && r[2].par[GRV] !== 5 && M.mixes(39, 40) && M.mixes(37, 40) && M.LIFT[39] === N40,
         "39's, 40's and 37's pieces: a 40 set, the 39 one's filter kept, the 40 one's Quadrant groove");
      const py40 = path.join(tmp, "lift40.dub1");
      py("tools/dub1_set.py", "make", py40, "--from", `${f39}:2`, "--from", `${f40}:1`, "--from", "sets/winter-set.dub1:1",
         "--name", "Lift Four");
      ok(same(new Uint8Array(fs.readFileSync(py40)), l40), "dub1_set.py make, 39's, 40's and 37's pieces: the same bytes");
      ok(parse(M.makeSet({ name: "Old", pieces: [{ src: s39, slot: 1 }, { src: winter, slot: 0 }] })).header.format === 39,
         "39's and 37's pieces: still a 39 set (the betas read it)");
      const l4 = host(`setin ${put("lift4.dub1", l40)}\nexpect filter -40\npiece 1\nexpect par${GRV} 5\npiece 2\nexpect filter 0\n`);
      ok(/ok setin/.test(l4) && !/FAIL/.test(l4), "the simulator loads it: the 40 piece's groove Quadrant, the 39 one's filter");
      if (M.FORMAT >= 41) {                      // (format 41: the glides, eight values after 40's 227: a 40 piece and
        //                                          a 41 one (its chord glide on Decay, 80) a 41 set, the 40 one's 0)
        const c41 = parse(b40), CGT = T.params.findIndex((x) => x.name === "Chord glide to"),
              CGA = T.params.findIndex((x) => x.name === "Chord glide"),
              NGT = T.params.findIndex((x) => x.name === "Noise glide to"),
              NGD = T.params.findIndex((x) => x.name === "Noise glide dir");
        c41.header.format = 41;
        for (const ch of c41.chunks) if ((ch.id === "PIEC" && ch.kind === 0) || ch.id === "GLOB") ch.par = ch.par.concat(new Array(T.npar - ch.par.length).fill(0));
        const g = c41.chunks.find((ch) => ch.id === "PIEC" && ch.index === 1);
        g.par[CGT] = 3, g.par[CGA] = 80;
        g.par[NGT] = 4, g.par[NGD] = 2, g.par[NGD + 1] = 3;   // (the user's, 2026-11-25: the noise's Width, a Wander, Period
        //                                                       64 bars, its Amount 0: kept, as every glide knob)
        const b41 = build(c41), s41 = M.readSource(b41), f41 = put("f41.dub1", b41);
        const l41 = M.makeSet({ name: "Glides", pieces: [{ src: s40, slot: 0 }, { src: s41, slot: 1 }, { src: winter, slot: 0 }] });
        const u = chunks(l41, "PIEC");
        ok(parse(l41).header.format === 41 && u.every((x) => x.par.length === T.npar) && u[0].par[GRV] === 5 &&
           u[0].par[CGA] === 0 && u[1].par[CGT] === 3 && u[1].par[CGA] === 80 && u[2].par[CGA] === 0 && M.mixes(40, 41) &&
           u[1].par[NGT] === 4 && u[1].par[NGD] === 2 && u[1].par[NGD + 1] === 3 && u[0].par[NGD] === 0 &&
           M.mixes(37, 41) && M.LIFT[40] === N40 && CGT === N40,
           "40's, 41's and 37's pieces: a 41 set, the 41 one's glide kept, the others' none");
        const py41 = path.join(tmp, "lift41.dub1");
        py("tools/dub1_set.py", "make", py41, "--from", `${f40}:1`, "--from", `${f41}:2`, "--from", "sets/winter-set.dub1:1",
           "--name", "Glides");
        ok(same(new Uint8Array(fs.readFileSync(py41)), l41), "dub1_set.py make, 40's, 41's and 37's pieces: the same bytes");
        ok(parse(M.makeSet({ name: "Old", pieces: [{ src: s40, slot: 0 }, { src: winter, slot: 0 }] })).header.format === 40,
           "40's and 37's pieces: still a 40 set");
        const l5 = host(`setin ${put("lift5.dub1", l41)}
expect par${CGT} 0
expect par${GRV} 5
piece 1
expect par${CGT} 3
expect par${CGA} 80
expect par${NGT} 4
expect par${NGD} 2
expect par${NGD + 1} 3
piece 2
expect par${CGA} 0
`);
        ok(/ok setin/.test(l5) && !/FAIL/.test(l5), "the simulator loads it: the 41 piece's glide, the others none");
        if (M.FORMAT >= 42) {                    // (format 42: Punch's Soft zone, new values of an old knob: a 41 piece
          //                                        and a 42 one (Punch -70: 20 ms) a 42 set, the 41 one's glide kept)
          const PU = T.params.findIndex((x) => x.name === "Punch");
          const c42 = parse(b41);
          c42.header.format = 42;
          c42.chunks.find((ch) => ch.id === "PIEC" && ch.index === 1).par[PU] = -70;
          const b42 = build(c42), s42 = M.readSource(b42), f42 = put("f42.dub1", b42);
          const l42 = M.makeSet({ name: "Soft", pieces: [{ src: s41, slot: 1 }, { src: s42, slot: 1 }, { src: winter, slot: 0 }] });
          const v = chunks(l42, "PIEC");
          ok(parse(l42).header.format === 42 && v.every((x) => x.par.length === T.npar) && v[0].par[PU] === 0 &&
             v[0].par[CGA] === 80 && v[1].par[PU] === -70 && v[2].par[PU] === 0 && M.mixes(41, 42) && M.mixes(37, 42) &&
             M.LIFT[41] === T.npar && T.params[PU].lo === -90,
             "41's, 42's and 37's pieces: a 42 set, the 42 one's Punch -70 kept, the 41 one's glide");
          const py42 = path.join(tmp, "lift42.dub1");
          py("tools/dub1_set.py", "make", py42, "--from", `${f41}:2`, "--from", `${f42}:2`, "--from", "sets/winter-set.dub1:1",
             "--name", "Soft");
          ok(same(new Uint8Array(fs.readFileSync(py42)), l42), "dub1_set.py make, 41's, 42's and 37's pieces: the same bytes");
          ok(parse(M.makeSet({ name: "Old", pieces: [{ src: s41, slot: 1 }, { src: winter, slot: 0 }] })).header.format === 41,
             "41's and 37's pieces: still a 41 set");
          const l6 = host(`setin ${put("lift6.dub1", l42)}\nexpect par${PU} 0\npiece 1\nexpect par${PU} -70\npiece 2\nexpect par${PU} 0\n`);
          ok(/ok setin/.test(l6) && !/FAIL/.test(l6), "the simulator loads it: the 42 piece's Punch -70, the others 0");
          if (M.FORMAT >= 43) {                  // (format 43: the reggae study's values, new values of old knobs: a 42
            //                                      piece and a 43 one (Groove Zion, Kick Drop, Tempo 160) a 43 set)
            const GR = T.params.findIndex((x) => x.name === "Groove"), KD = T.params.findIndex((x) => x.name === "Kick density"),
                  TP = T.params.findIndex((x) => x.name === "Tempo");
            const c43 = parse(b42);
            c43.header.format = 43;
            const p43 = c43.chunks.find((ch) => ch.id === "PIEC" && ch.index === 1).par;
            p43[GR] = 8, p43[KD] = -1, p43[TP] = 160;
            const b43 = build(c43), s43 = M.readSource(b43), f43 = put("f43.dub1", b43);
            const l43 = M.makeSet({ name: "Zion", pieces: [{ src: s42, slot: 1 }, { src: s43, slot: 1 }, { src: winter, slot: 0 }] });
            const w = chunks(l43, "PIEC");
            ok(parse(l43).header.format === 43 && w.every((x) => x.par.length === T.npar) && w[0].par[PU] === -70 &&
               w[1].par[GR] === 8 && w[1].par[KD] === -1 && w[1].par[TP] === 160 && w[2].par[GR] !== 8 &&
               M.mixes(42, 43) && M.mixes(37, 43) && M.LIFT[42] === T.npar && T.params[KD].lo === -1 && T.params[TP].hi === 160,
               "42's, 43's and 37's pieces: a 43 set, the 43 one's Zion, Drop and 160 kept, the 42 one's Punch");
            const py43 = path.join(tmp, "lift43.dub1");
            py("tools/dub1_set.py", "make", py43, "--from", `${f42}:2`, "--from", `${f43}:2`, "--from", "sets/winter-set.dub1:1",
               "--name", "Zion");
            ok(same(new Uint8Array(fs.readFileSync(py43)), l43), "dub1_set.py make, 42's, 43's and 37's pieces: the same bytes");
            ok(parse(M.makeSet({ name: "Old", pieces: [{ src: s42, slot: 1 }, { src: winter, slot: 0 }] })).header.format === 42,
               "42's and 37's pieces: still a 42 set");
            const l7 = host(`setin ${put("lift7.dub1", l43)}\npiece 1\nexpect par${GR} 8\nexpect par${KD} -1\nexpect par${TP} 160\n`);
            ok(/ok setin/.test(l7) && !/FAIL/.test(l7), "the simulator loads it: the 43 piece's Zion, Drop and 160");
          }
        }
      }
    }
  }
}
fs.rmSync(tmp, { recursive: true, force: true });
console.log(failed ? `make a set: ${failed} FAILED` : "make a set: all ok");
process.exit(failed ? 1 : 0);
