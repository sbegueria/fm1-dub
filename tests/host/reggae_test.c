/* SPDX-License-Identifier: GPL-3.0-only */
/* (1.6.0, format 43, the user's, 2026-11-29: the reggae study, build/design/REGGAE-1.6.0.md 5) the four reggae dub
 * additions, on the engine alone (as amb_test): the chord's Skank figure (....|x...|....|x..., exact at Hold, within a
 * semicorchea of it under Vary); the bass's Steppers (a note on every negra) and riffs (Nile, Zion, Satta: their steps
 * bar by bar from the phrase's first, every note the key's in every mode, Zion's notes exactly the record's in D minor,
 * resting on the one, short); Tempo 160 (the grid's pace, the echo's 1/8 at 187.5 ms, sound, bounded); the kick's
 * Drop (3 alone at Hold, the rim with it on 3 in the Rim zone, its wander One and Half the most, a Thin sparser, a fill
 * keeping its drop). Existing values untouched: the 0..100 ladder's text, Four four at Hold.
 *   cc -O2 -ffp-contract=off -std=c99 -DEN_HOST -Ifirmware/src/dsp -o build/host/reggae_test tests/host/reggae_test.c \
 *      firmware/src/dsp/amb.c -lm */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
#include "amb.h"

static int fails;
#define CHECK(c, ...)                                                                                              \
    do {                                                                                                           \
        if (!(c)) {                                                                                                \
            printf("FAIL %s:%d: ", __FILE__, __LINE__);                                                            \
            printf(__VA_ARGS__);                                                                                   \
            printf("\n");                                                                                          \
            fails++;                                                                                               \
        }                                                                                                          \
    } while (0)

/* the bass's note-ons (channel 3): each with its step and its bar in the phrase; the kick's (36 on 10) and the rim's
 * (37) by step */
#define NN 4096
static int bn_note[NN], bn_st[NN], bn_pb[NN], bn_n;
static uint32_t blk, bn_on[NN], bn_off[NN];
static uint32_t kick_st, rim_st, kick_n;
static uint32_t kick_steps[16];
void en_midi_out(uint32_t st, uint32_t d1, uint32_t d2)
{
    if (st == 0x92u && d2 > 0u && bn_n < NN) {
        bn_note[bn_n] = (int)d1, bn_st[bn_n] = (int)(en_bars & 15u), bn_pb[bn_n] = en_phrase_bar;
        bn_on[bn_n] = blk, bn_off[bn_n] = 0;
        bn_n++;
    }
    if (st == 0x82u && bn_n > 0 && !bn_off[bn_n - 1])
        bn_off[bn_n - 1] = blk;
    if (st == 0x99u && d2 > 0u && d1 == 36u)
        kick_st |= 1u << (en_bars & 15u), kick_steps[en_bars & 15u]++, kick_n++;
    if (st == 0x99u && d2 > 0u && d1 == 37u)
        rim_st |= 1u << (en_bars & 15u);
}

static int32_t buf[2 * 256];
static float peak;
static int bad;
static void run(float secs)
{
    int blocks = (int)(secs * 44100.0f / 256.0f), b, j;
    for (b = 0; b < blocks; b++) {
        en_render(buf, 256, 2048);
        blk++;
        for (j = 0; j < 512; j++) {
            float x = (float)buf[j] / 8388608.0f;
            if (x != x)
                bad++;
            if (fabsf(x) > peak)
                peak = fabsf(x);
        }
    }
}
static void fresh(void)
{
    en_play(0);
    run(0.01f);
    en_init();
    en_bars = 0;
    bad = 0, peak = 0.0f;
    bn_n = 0;
    kick_st = rim_st = kick_n = 0;
    memset(kick_steps, 0, sizeof kick_steps);
}
static uint32_t pat(const char *s)               /* "x...|x..." as bits (the bars' "|" skipped) */
{
    uint32_t m = 0;
    int i, k = 0;
    for (i = 0; s[i]; i++) {
        if (s[i] == '|')
            continue;
        if (s[i] == 'x' || s[i] == 'X')
            m |= 1u << k;
        k++;
    }
    return m;
}
static void next_bar(void)                       /* to just after the next bar's start */
{
    const int last = en_phrase_bar;
    int k;
    for (k = 0; k < 4000 && en_phrase_bar == last; k++)
        run(0.006f);
    run(0.1f);
}

/* the riffs as written (amb.c's RIFF, from the profiles): the steps of each bar */
static const char *const RIFF_NAME[3] = {"Nile", "Zion", "Satta"};
static const int RIFF_BARS[3] = {2, 4, 4};
static const char *const RIFF_STEPS[3][4] = {
    {"....|x...|x.x.|....", "....|x...|x.x.|....", "", ""},
    {"....|....|x.x.|x.x.", "x...|x.x.|x...|....", "....|....|x.x.|xxx.", "x...|x.x.|x...|...."},
    {"....|...x|.x.x|.x..", ".x..|...x|.x.x|.x..", "....|..xx|xx.x|.x..", "....|...x|.x.x|.x.."},
};

int main(void)
{
    int i, k;
    char t[16];

    /* the knobs' new values, named; the old ones as they were */
    en_param_text(P_STABS, EN_STAB_SKANK, t);
    CHECK(!strcmp(t, "Skank") && en_param_info(P_STABS)->hi == EN_STAB_SKANK, "Density 9: %s", t);
    en_param_text(P_GROOVE, EN_GROOVE_STEP, t);
    CHECK(!strcmp(t, "Steppers") && en_groove(en_groove_pat(EN_GROOVE_STEP)) == pat("x...|x...|x...|x..."),
          "Groove 6: %s", t);
    for (i = 0; i < 3; i++) {
        en_param_text(P_GROOVE, EN_GROOVE_RIFF + i, t);
        CHECK(!strcmp(t, RIFF_NAME[i]), "Groove %d: %s", EN_GROOVE_RIFF + i, t);
        for (k = 0; k < 8; k++)
            CHECK(en_groove_bar(en_groove_pat(EN_GROOVE_RIFF + i), k) == pat(RIFF_STEPS[i][k % RIFF_BARS[i]]),
                  "%s's bar %d", RIFF_NAME[i], k);
    }
    CHECK(en_param_info(P_GROOVE)->hi == 9, "Groove's range 0..%d", en_param_info(P_GROOVE)->hi);
    CHECK(en_param_info(P_TEMPO)->hi == 160 && en_param_info(P_TEMPO)->lo == 40, "Tempo 40..%d", en_param_info(P_TEMPO)->hi);
    en_param_text(P_KDENS, EN_KDROP, t);
    CHECK(!strcmp(t, "Drop") && en_param_info(P_KDENS)->lo == EN_KDROP, "Kick density -1: %s", t);
    en_param_text(P_KDENS, 50, t);
    CHECK(!strcmp(t, "50"), "Kick density 50: %s", t);
    en_init();

    /* 1. Skank: ....|x...|....|x... every bar at Hold; under Vary, each stab the figure's or a semicorchea off one,
     * the first (on 2) kept */
    {
        const uint32_t S = pat("....|x...|....|x...");
        int b, ok = 0, n = 0, nv = 0, near = 0, diff = 0;
        fresh();
        en_set(P_MOTION, 0);
        en_set(P_CVARY, -50);
        en_set(P_STABS, EN_STAB_SKANK);
        en_set(P_TEMPO, 136);
        en_play(1);
        run(1.0f);
        for (b = 0; b < 24; b++) {
            next_bar();
            ok += en_stab_pat == S, n++;
        }
        CHECK(ok == n, "Skank at Hold: ....|x...|....|x... every bar (%d of %d)", ok, n);
        en_set(P_CVARY, 50);
        en_set(P_VARY, 100);
        for (b = 0; b < 64; b++) {
            next_bar();
            if (!en_stab_pat)
                continue;
            nv++;
            diff += en_stab_pat != S;
            near += (en_stab_pat & 0x10u) && !(en_stab_pat & ~(S | S << 1 | S >> 1));
        }
        printf("  Skank: Hold %d of %d bars exact; Vary 100: %d of %d changed, all near the figure: %d\n", ok, n, diff,
               nv, near);
        CHECK(nv > 20 && diff > 0 && near == nv, "Skank under Vary: %d of %d near, %d changed", near, nv, diff);
    }

    /* 2a. Steppers: a note on every negra, nothing else (Hold, Density 100, no Breaks); the fifth placed as every
     * groove's (never on the bar's first) */
    {
        uint32_t steps = 0;
        int b, fifths = 0, firsts_root = 1, root;
        fresh();
        en_set(P_DRIFT, 6);
        en_set(P_MOTION, 0);
        en_set(P_BVARY, -50);
        en_set(P_BNOTES, 100);
        en_set(P_FIFTH, 60);
        en_set(P_GROOVE, EN_GROOVE_STEP);
        en_play(1);
        run(2.0f);
        bn_n = 0;
        run(30.0f);
        root = en_chord_root;
        for (b = 0; b < bn_n; b++) {
            steps |= 1u << bn_st[b];
            fifths += bn_note[b] % 12 != root;
            if (bn_st[b] == 0 && bn_note[b] % 12 != root)
                firsts_root = 0;
        }
        printf("  Steppers: %d notes, steps %04x, %d on the fifth (Fifth 60)\n", bn_n, steps, fifths);
        CHECK(bn_n > 40 && steps == pat("x...|x...|x...|x...") && fifths > 0 && firsts_root,
              "Steppers: steps %04x, %d fifths, the bar's first the root %d", steps, fifths, firsts_root);
    }

    /* 2b. the riffs: at Hold (no octave note), Density 100, the chord held, no Breaks: each bar's steps the riff's
     * bar for the phrase's bar; every note in the key's scale, in every mode and on several roots; short notes */
    {
        static const int MODES[6] = {MODE_DORIAN, MODE_AEOLIAN, MODE_IONIAN, MODE_MIXOLYDIAN, MODE_PENT_MIN, MODE_PHRYGIAN};
        int r, m, b;
        for (r = 0; r < 3; r++) {
            int steps_ok = 1, inkey = 1, notes = 0, one = 0;
            float gsum = 0.0f;
            int gn = 0;
            for (m = 0; m < 6; m++) {
                const int root = (m * 5 + r * 2) % 12;
                int sc[12], ns = en_scale(EN_MODE_POOL[MODES[m]], sc), j;
                uint32_t inpool = 0, seen[8] = {0};
                for (j = 0; j < ns; j++)
                    inpool |= 1u << ((root + sc[j]) % 12);
                fresh();
                en_set(P_ROOT, root);
                en_set(P_MODE, MODES[m]);
                en_pool(EN_MODE_POOL[MODES[m]]);
                en_set(P_DRIFT, 6);
                en_set(P_MOTION, 0);
                en_set(P_BVARY, -50);
                en_set(P_BNOTES, 100);
                en_set(P_GROOVE, EN_GROOVE_RIFF + r);
                en_play(1);
                run(1.0f);
                bn_n = 0;
                run(40.0f);
                for (b = 0; b < bn_n; b++) {
                    seen[bn_pb[b]] |= 1u << bn_st[b];
                    if (!(inpool >> (bn_note[b] % 12) & 1u))
                        inkey = 0;
                    one += bn_st[b] == 0;
                    if (bn_off[b] > bn_on[b])
                        gsum += (float)(bn_off[b] - bn_on[b]), gn++;
                }
                notes += bn_n;
                for (j = 0; j < 8; j++)
                    if (seen[j] && seen[j] != pat(RIFF_STEPS[r][j % RIFF_BARS[r]])) {
                        steps_ok = 0;
                        printf("  %s, mode %d: bar %d steps %04x\n", RIFF_NAME[r], MODES[m], j, seen[j]);
                    }
            }
            printf("  %s: %d notes in six modes, the steps as written %d, all in key %d, on the one %d, its notes %.0f ms\n",
                   RIFF_NAME[r], notes, steps_ok, inkey, one, gn ? (double)(gsum / (float)gn * 256.0f / 44.1f) : 0.0);
            CHECK(notes > 100 && steps_ok && inkey, "%s: the steps %d, in key %d", RIFF_NAME[r], steps_ok, inkey);
            CHECK(gn && gsum / (float)gn * 256.0f / 44.1f < 320.0f, "%s: notes short (the records' 52-313 ms)", RIFF_NAME[r]);
            if (r == 0 || r == 2)
                CHECK(one < notes / 20, "%s rests on the one (%d notes there)", RIFF_NAME[r], one);
        }
    }

    /* 2c. Zion in D minor (Aeolian, the record's Bb) on its tonic chord: the record's notes exactly, bar by bar:
     * A1 A1 C2 C2 / A1 A1 C2 D2 / D2 C2 Bb1 Bb1 A1 / G1 G1 A1 D2 */
    {
        static const int Z[4][5] = {{33, 33, 36, 36, 0}, {33, 33, 36, 38, 0}, {38, 36, 34, 34, 33}, {31, 31, 33, 38, 0}};
        static const int ZN[4] = {4, 4, 5, 4};
        int b, ok = 1, bars = 0, cur = -1, idx = 0, okbar = 1;
        fresh();
        en_set(P_ROOT, 2);
        en_set(P_MODE, MODE_AEOLIAN);
        en_pool(EN_MODE_POOL[MODE_AEOLIAN]);
        en_set(P_DRIFT, 6);
        en_set(P_MOTION, 0);
        en_set(P_BVARY, -50);
        en_set(P_BNOTES, 100);
        en_set(P_GROOVE, EN_GROOVE_RIFF + 1);
        en_play(1);
        run(1.0f);
        CHECK(en_chord_root == 2, "Zion's test: the chord on D (%d)", en_chord_root);
        bn_n = 0;
        run(45.0f);
        for (b = 1; b < bn_n && !(bn_pb[b] == 0 && bn_pb[b - 1] != 0); b++)
            ;                                    /* (from a phrase's first bar, whole) */
        for (i = b; b < bn_n; b++) {
            const int zb = bn_pb[b] & 3;
            if (b == i || bn_pb[b] != bn_pb[b - 1]) {
                if (cur >= 0 && idx != ZN[cur & 3])
                    okbar = 0;
                cur = bn_pb[b], idx = 0, bars++;
            }
            if (idx < 5 && bn_note[b] != Z[zb][idx])
                ok = 0;
            idx++;
        }
        printf("  Zion in D minor: %d bars, the record's notes %d (bars whole %d)\n", bars, ok, okbar);
        CHECK(bars >= 12 && ok && okbar, "Zion in D minor: the record's notes (%d bars, %d %d)", bars, ok, okbar);
    }

    /* 3. Tempo 160: the grid at its pace (a semicorchea 93.75 ms), the echo's 1/8 187.5 ms, sound, never NaN, bounded */
    {
        uint32_t s0;
        float ms;
        fresh();
        en_set(P_TEMPO, 160);
        en_set(P_ETIME, 0);
        en_play(1);
        run(1.0f);
        s0 = en_bars;
        run(30.0f);
        ms = en_echo_ms;
        printf("  Tempo 160: %u semicorcheas in 30 s (320 due), the echo's 1/8 %.1f ms, peak %.3f\n", en_bars - s0,
               (double)ms, (double)peak);
        CHECK(en_bars - s0 >= 318u && en_bars - s0 <= 322u, "Tempo 160: %u semicorcheas in 30 s", en_bars - s0);
        CHECK(fabsf(ms - 187.5f) < 2.0f, "Tempo 160: the echo's 1/8 %.1f ms", (double)ms);
        CHECK(!bad && peak > 0.05f && peak < 0.95f, "Tempo 160: NaN %d, peak %.3f", bad, (double)peak);
    }

    /* 4. Drop: the kick on 3 alone at Hold (a B bar's ghost before the next aside), the rim with it on 3 from Hits 70;
     * on Four the rim on 2 and 4 as before; under Vary, Drop the commonest, One and Half its neighbours; in a Thin, One
     * or None; a fill keeps the drop */
    {
        uint32_t laneset = 0;
        int b;
        fresh();
        en_set(P_MOTION, 0);
        en_set(P_DVARY, -50);
        en_set(P_HITS, 80);
        en_play(1);
        run(1.0f);
        en_set(P_KDENS, EN_KDROP);               /* (turned: from the next bar, no opening on four) */
        run(2.0f);
        kick_st = rim_st = 0;
        for (b = 0; b < 24; b++) {
            next_bar();
            laneset |= en_lane[1];
        }
        printf("  Drop at Hold: the kick's lanes %04x, its hits %04x, the rim %04x, the rim lane %04x\n", laneset,
               kick_st, rim_st, en_drum_pat[3]);
        CHECK((laneset & ~(1u << 14)) == pat("....|....|x...|....") && (kick_st & ~(1u << 14)) == pat("....|....|x...|...."),
              "Drop at Hold: the kick %04x (hits %04x)", laneset, kick_st);
        CHECK(en_drum_pat[3] == pat("....|....|x...|....") && rim_st == pat("....|....|x...|...."),
              "Drop's rim on 3: %04x, heard %04x", en_drum_pat[3], rim_st);
        fresh();
        en_set(P_MOTION, 0);
        en_set(P_DVARY, -50);
        en_set(P_HITS, 80);
        en_set(P_KDENS, 100);
        en_play(1);
        run(4.0f);
        CHECK(en_drum_pat[3] == pat("....|x...|....|x...") && en_drum_pat[0] == pat("x...|x...|x...|x..."),
              "Four: the rim on 2 and 4 as before (%04x)", en_drum_pat[3]);
    }
    {   /* the wander, a phrase at a time (its second bar: an A bar, the shape as drawn), Vary 82 (Form's default),
         * past the piece's opening (the knob turned: none), four seeds */
        int b, n = 0, cnt[6] = {0}, thin_n = 0, thin_sparse = 0, sd;
        for (sd = 0; sd < 4; sd++) {
            fresh();
            en_seed(7u + (uint32_t)sd);
            en_set(P_MOTION, 55);                /* (Sections: Thin phrases) */
            en_play(1);
            run(1.0f);
            en_set(P_KDENS, EN_KDROP);
            run(2.0f);
            for (b = 0; b < 480; b++) {
                uint16_t p;
                next_bar();
                if (en_phrase_bar != 1)
                    continue;
                p = en_lane[1];
                if (en_section == 3) {           /* (Thin) */
                    thin_n++;
                    thin_sparse += p == 0 || p == 0x0001u || p == 0x0100u;
                    continue;
                }
                if (en_section != 0)
                    continue;
                n++;
                cnt[p == 0 ? 0 : p == 0x0001u ? 1 : p == 0x0100u ? 2 : p == 0x0101u ? 3 : p == 0x1111u ? 4 : 5]++;
            }
        }
        printf("  Drop at Vary 82, Full phrases: none %d, One %d, Drop %d, Half %d, four %d, else %d of %d; Thin: %d of %d "
               "sparser\n", cnt[0], cnt[1], cnt[2], cnt[3], cnt[4], cnt[5], n, thin_sparse, thin_n);
        CHECK(n > 100 && cnt[2] > cnt[1] && cnt[2] > cnt[3] && cnt[2] > cnt[4] && cnt[1] + cnt[3] > cnt[4] && !cnt[5],
              "Drop's wander: none %d, One %d, Drop %d, Half %d, four %d, else %d", cnt[0], cnt[1], cnt[2], cnt[3], cnt[4],
              cnt[5]);
        CHECK(thin_n > 5 && thin_sparse * 10 >= thin_n * 6, "Drop in a Thin: %d of %d sparser", thin_sparse, thin_n);
    }
    {   /* a phrase's last bar (a fill now and then at Motion 60: the kick out from halfway; Drop's kept, nothing after
         * it but a busy B's ghost): after a Drop phrase, the drop on 3 always there */
        int b, fills = 0, kept = 0;
        uint16_t prev = 0;
        fresh();
        en_seed(3);
        en_set(P_MOTION, 60);
        en_set(P_DVARY, -50);
        en_play(1);
        run(1.0f);
        en_set(P_KDENS, EN_KDROP);
        run(2.0f);
        for (b = 0; b < 240; b++) {
            next_bar();
            if (en_phrase_bar == 7 && prev == 0x0100u && en_section == 0) {
                fills++;
                kept += (en_lane[1] & 0x0100u) && !(en_lane[1] & ~0x4100u);
            }
            if (en_phrase_bar == 6)
                prev = en_lane[1];
        }
        printf("  Drop's last bars: %d after a Drop phrase, the drop there in %d\n", fills, kept);
        CHECK(fills > 5 && kept == fills, "Drop's fills: %d of %d kept the drop", kept, fills);
    }

    printf(fails ? "reggae: %d FAILED\n" : "reggae: all passed\n", fails);
    return fails != 0;
}
