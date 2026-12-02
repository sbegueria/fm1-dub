/* SPDX-License-Identifier: GPL-3.0-only */
/* (1.5.1, the user's notes from auditioning beta6, build/design/AUDITIONS-BETA6.md) the fixes, on the engine alone (as
 * amb_test):
 *   - Open (the Arrangement page's white 9, EN_PF_OPEN) takes the noise into its high-pass (it went round it, as the
 *     kick does: in the sets' pieces, Crackle 50-80, it carried most of the highs). Shut (white 10) leaves the noise
 *     and the kick out, as in beta6 (beta7 took them in; the user, by ear: "beta6 was enough").
 *   - Echo (white 12, EN_PF_ECHO) throws every part but the kick at a fifth of a throw: the echo's output well over what the
 *     send pushed to full gave (the grid's Swell, unchanged, the measure).
 *   - A song's outro (Song and Set modes) lands on the key's own chord, the I, by its half, and ends there; Change on
 *     Hold keeps its one chord; Loop's slots too.
 *   cc -O2 -ffp-contract=off -std=c99 -DEN_HOST -Ifirmware/src/dsp -o build/host/moves_test tests/host/moves_test.c \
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

void en_midi_out(uint32_t st, uint32_t d1, uint32_t d2) { (void)st, (void)d1, (void)d2; }

static int16_t par[P_NPARAMS];
static void fresh(int piece)
{
    uint16_t pool;
    int i;
    en_init();
    en_piece(piece, par, &pool);
    for (i = 0; i < P_NPARAMS; i++)
        if (i != P_TUNE && i != P_MIDI)
            en_set(i, par[i]);
    en_pool(pool);
}
static void set(int p, int v)
{
    par[p] = (int16_t)v;
    en_set(p, v);
}
static void start(void)
{
    en_regrow();
    en_play(1);
}

/* a biquad (RBJ); three in a row: the highs over 2 kHz, the lows under 150 Hz (steep: a resonant low-pass's peak
 * kept out of the highs' measure) */
typedef struct { double b0, b1, b2, a1, a2, x1, x2, y1, y2; } bq_t;
static void bq_init(bq_t *f, int hp, double fc)
{
    const double w = 2.0 * M_PI * fc / 44100.0, al = sin(w) / (2.0 * 0.7071), c = cos(w), a0 = 1.0 + al;
    memset(f, 0, sizeof *f);
    f->b0 = (hp ? (1.0 + c) / 2.0 : (1.0 - c) / 2.0) / a0;
    f->b1 = (hp ? -(1.0 + c) : 1.0 - c) / a0;
    f->b2 = f->b0;
    f->a1 = -2.0 * c / a0;
    f->a2 = (1.0 - al) / a0;
}
static double bq(bq_t *f, double x)
{
    const double y = f->b0 * x + f->b1 * f->x1 + f->b2 * f->x2 - f->a1 * f->y1 - f->a2 * f->y2;
    f->x2 = f->x1, f->x1 = x, f->y2 = f->y1, f->y1 = y;
    return y;
}

/* secs of sound: the energy over 2 kHz and under 150 Hz (dB), the echo's output peak, block by block, averaged (dB) */
static double e_hi, e_lo, e_echo;
static void run(float secs, int measure)
{
    static int32_t buf[2 * 256];
    static bq_t hi[3], lo[3];
    const int blocks = (int)(secs * 44100.0f / 256.0f);
    double sh = 0.0, sl = 0.0, se = 0.0;
    int b, j;
    if (measure)
        for (j = 0; j < 3; j++)
            bq_init(&hi[j], 1, 2000.0), bq_init(&lo[j], 0, 150.0);
    for (b = 0; b < blocks; b++) {
        en_echo_pk = 0.0f;
        en_render(buf, 256, 2048);
        se += 20.0 * log10((double)en_echo_pk + 1e-9);
        for (j = 0; j < 256; j++) {
            const double m = 0.5 * ((double)buf[2 * j] + (double)buf[2 * j + 1]) / 8388608.0;
            double h, l;
            if (!measure)
                continue;
            h = bq(&hi[2], bq(&hi[1], bq(&hi[0], m))), l = bq(&lo[2], bq(&lo[1], bq(&lo[0], m)));
            sh += h * h, sl += l * l;
        }
    }
    e_hi = 10.0 * log10(sh + 1e-20), e_lo = 10.0 * log10(sl + 1e-20), e_echo = se / (double)blocks;
}

/* a piece played 6 s, then the move (perf, the grid's fx, the Filter knob) held: measured over 6 s from a second on */
static void take(int piece, uint32_t mutes, int crackle, uint32_t perf, uint32_t fx, int filt)
{
    fresh(piece);
    if (crackle >= 0)
        set(P_CRACKLE, crackle);
    en_mute(mutes);
    start();
    run(6.0f, 0);
    en_perf(perf);
    en_fx(fx);
    en_macro(EN_MAC_FILTER, filt);
    run(1.0f, 0);                                /* (the sweep in, ~0.4 s) */
    run(6.0f, 1);
}

static void test_shut(void)
{
    /* the noise alone (Crackle 80, as the sets' pieces): Open moves it; Shut leaves it (as beta6) */
    {
        double h0, h1, h2, l1;
        take(0, 0x3Fu & ~(uint32_t)EN_M_NOISE, 80, 0, 0, 0);
        h0 = e_hi;
        take(0, 0x3Fu & ~(uint32_t)EN_M_NOISE, 80, EN_PF_CLOSE, 0, 0);
        h1 = e_hi, l1 = e_lo;
        take(0, 0x3Fu & ~(uint32_t)EN_M_NOISE, 80, EN_PF_OPEN, 0, 0);
        h2 = e_hi;
        printf("  the noise alone: over 2 kHz %.1f dB, Shut held %+.1f dB, Open held %+.1f dB (under 150 Hz %.1f)\n", h0,
               h1 - h0, h2 - h0, l1);
        CHECK(fabs(h1 - h0) < 3.0, "Shut on the noise: its highs %+.1f dB (want about as they were)", h1 - h0);
        CHECK(fabs(h2 - h0) > 0.5, "Open on the noise: its highs moved %+.1f dB (want some change)", h2 - h0);
    }
    /* the kick alone: Shut's key leaves it whole, click and thump (as beta6) */
    {
        double h0, l0, h1, l1;
        take(0, 0x3Fu & ~(uint32_t)EN_M_KICK, -1, 0, 0, 0);
        h0 = e_hi, l0 = e_lo;
        take(0, 0x3Fu & ~(uint32_t)EN_M_KICK, -1, EN_PF_CLOSE, 0, 0);
        h1 = e_hi, l1 = e_lo;
        printf("  the kick alone: over 2 kHz %+.1f dB, under 150 Hz %+.1f dB with Shut held\n", h1 - h0, l1 - l0);
        CHECK(fabs(h1 - h0) < 3.0, "Shut on the kick: its click %+.1f dB (want as it was)", h1 - h0);
        CHECK(fabs(l1 - l0) < 3.0, "Shut on the kick: its thump %+.1f dB (want within 3 dB)", l1 - l0);
        /* the Filter knob alone (shut far down): the kick left out, as before */
        take(0, 0x3Fu & ~(uint32_t)EN_M_KICK, -1, 0, 0, -50);
        printf("  the kick alone: over 2 kHz %+.1f dB with the Filter knob shut far down\n", e_hi - h0);
        CHECK(fabs(e_hi - h0) < 3.0, "the Filter knob shut: the kick's click %+.1f dB (want as it was)", e_hi - h0);
    }
}

static void test_echo(void)
{
    static const int PC[3] = {0, 3, 6};
    int i;
    for (i = 0; i < 3; i++) {
        double e0, e1, e2;
        take(PC[i], 0, -1, 0, 0, 0);
        e0 = e_echo;
        take(PC[i], 0, -1, EN_PF_ECHO, 0, 0);
        e1 = e_echo;
        take(PC[i], 0, -1, 0, 1u << EN_FX_SWELL, 0);
        e2 = e_echo;
        printf("  piece %d: the echo's output %+.1f dB with Echo held, %+.1f dB with the grid's Swell\n", PC[i], e1 - e0,
               e2 - e0);
        /* (beta9: a fifth of a throw, the user's ear: a little over the Swell's push alone, not far over it) */
        CHECK(e1 > e0 + 4.0, "piece %d: Echo held, the echo %+.1f dB (want over +4)", PC[i], e1 - e0);
        CHECK(e1 > e2 + 0.3, "piece %d: Echo held %+.1f dB, not over the Swell's %+.1f", PC[i], e1 - e0, e2 - e0);
    }
    /* the kick alone: Echo held throws nothing of it (the kick's own throw is its black key) */
    {
        double e0, e1;
        take(0, 0x3Fu & ~(uint32_t)EN_M_KICK, -1, 0, 0, 0);
        e0 = e_echo;
        take(0, 0x3Fu & ~(uint32_t)EN_M_KICK, -1, EN_PF_ECHO, 0, 0);
        e1 = e_echo;
        take(0, 0x3Fu & ~(uint32_t)EN_M_KICK, -1, EN_PF_KTHROW, 0, 0);
        printf("  the kick alone: the echo %+.1f dB with Echo held, %+.1f with its throw\n", e1 - e0, e_echo - e0);
        CHECK(e1 < e_echo - 6.0, "the kick alone: Echo held %+.1f dB, near its throw's %+.1f", e1 - e0, e_echo - e0);
    }
}

/* a song: Intro 1, Main 4, Outro OUT (phrases of 8 bars); the chord bar by bar through the outro */
static int song(int piece, int change, int out, int loop, int *root_at_end, int *homed_at, int *changes_before)
{
    static int16_t ch[512];
    int last = -1, n = 0, b, homed = -1;
    uint32_t bars_was = 0xFFFFFFFFu;
    static int32_t buf[2 * 256];
    fresh(piece);
    set(P_SMODE, 1), set(P_SINTRO, 1), set(P_SMAIN, 4), set(P_SOUTRO, out), set(P_DRIFT, change);
    if (loop) {                                  /* Loop: four of the walk's degrees written in (II, IV, III, VI) */
        set(P_PMODE, EN_PLOOP);
        set(P_CR0, 2), set(P_CR0 + 1, 4), set(P_CR0 + 2, 3), set(P_CR0 + 3, 6);
        set(P_CQ0, 0), set(P_CQ0 + 1, 0), set(P_CQ0 + 2, 0), set(P_CQ0 + 3, 0);
    }
    start();
    *changes_before = 0;
    for (b = 0; b < (int)(400.0 * 44100.0 / 256.0); b++) {
        en_render(buf, 256, 2048);
        if (en_bars / 16u != bars_was && (en_bars & 15u) == 8u) {   /* (mid-bar: the bar's chord) */
            const int bar = (int)(en_bars / 16u);
            bars_was = en_bars / 16u;
            if (en_song_ph == EN_SG_MAIN && last >= 0 && en_chord_root != last)
                (*changes_before)++;
            if (en_song_ph == EN_SG_OUTRO) {
                if (en_chord_root == (par[P_ROOT] % 12) && homed < 0)
                    homed = bar - (int)en_song_bo;
                if (en_chord_root != (par[P_ROOT] % 12))
                    homed = -1;          /* (left home again: not landed) */
                if (n < 512)
                    ch[n++] = en_chord_root;
            }
            last = en_chord_root;
            if (en_song_ph == EN_SG_END)
                break;
        }
    }
    *root_at_end = n ? ch[n - 1] : -1;
    *homed_at = homed;
    return n;
}

static void test_outro(void)
{
    static const int PC[4] = {0, 1, 3, 7};
    int i, c, o;
    for (i = 0; i < 4; i++)
        for (c = 0; c <= 4; c++)                 /* (Change: 2, 4, 8, 16, 32 bars) */
            for (o = 1; o <= 2; o++) {
                int end, homed, chg, n = song(PC[i], c, o, 0, &end, &homed, &chg);
                CHECK(n > 0, "piece %d Change %d Outro %d: no outro heard", PC[i], c, o);
                CHECK(end == par[P_ROOT] % 12, "piece %d Change %d Outro %d: ends on %d, not the key's %d", PC[i], c, o,
                      end, par[P_ROOT] % 12);
                CHECK(homed >= 0 && homed <= n / 2, "piece %d Change %d Outro %d: home from the outro's bar %d of %d",
                      PC[i], c, o, homed, n);
                if (c == 0)
                    CHECK(chg > 0, "piece %d Change 2 bars: the main never changed chord", PC[i]);
            }
    /* Loop: the slots' chords in the main, home in the outro */
    for (i = 0; i < 4; i++) {
        int end, homed, chg, n = song(PC[i], 1, 2, 1, &end, &homed, &chg);
        CHECK(chg > 0, "piece %d Loop: the main never changed chord", PC[i]);
        CHECK(n > 0 && end == par[P_ROOT] % 12 && homed >= 0 && homed <= n / 2,
              "piece %d Loop: the outro ends on %d (home from %d of %d), not the key's %d", PC[i], end, homed, n,
              par[P_ROOT] % 12);
    }
    /* Change on Hold: the one chord kept, whatever it is */
    {
        int end, homed, chg, n = song(1, 6, 2, 0, &end, &homed, &chg);
        CHECK(n > 0 && chg == 0, "Hold: the chord changed (%d)", chg);
    }
    printf("  the outros: 40 songs (4 pieces, Change 2 to 32 bars, Outro 8 and 16 bars) and 4 in Loop end on the I\n");
}

int main(void)
{
    printf("moves_test: Shut and Open, the noise and the kick\n");
    test_shut();
    printf("moves_test: Echo\n");
    test_echo();
    printf("moves_test: the outro home\n");
    test_outro();
    if (fails) {
        printf("moves_test: %d FAILED\n", fails);
        return 1;
    }
    printf("moves_test: all passed\n");
    return 0;
}
