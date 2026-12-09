/* SPDX-License-Identifier: GPL-3.0-only */
/* (1.6.2, PLAN-encoder-1.6.2) hal/fm1_input.h's detent learning (fm1__frame) on slow turns with
 * pauses, as fingers make them: encoder 0, frames at the tick's ~900 a second (1.1 ms each).
 *   - A knob whose click is a full quadrature cycle (00 -> 01 -> 11 -> 10 -> 00), turned slowly and
 *     paused 30, 50, 100 or 500 ms at the half (11) or at a quarter (01, 10): one step a click,
 *     always. 1.6.1 learned the half (the rest's complement) as a second rest after 44 ms there, and
 *     then counted two steps a click: PRESETS jumping two pieces (the owner, 1.6.1-beta1).
 *   - A knob whose click is half a cycle (00 -> 01 -> 11, rests 00 and 11): one step a click once it
 *     has sat about a second at its other rest; before that, one step per two clicks.
 *   - Fast spins, flicks and a bounce at rest: as before (tests/host/encoder_test.c too).
 * Compiles against any fm1_input.h (it uses no 1.6.2 names), so 1.6.1's can be checked with it:
 *   git show v1.6.1:firmware/hal/fm1_input.h > /tmp/old/fm1_input.h
 *   cc -O2 -w -I/tmp/old -Ifirmware/hal -o /tmp/t tests/host/encoder_rest_test.c && /tmp/t */
#include <stdio.h>
#include <string.h>
#include "fm1_input.h"

#define MS(x) ((int)((x) * 10 / 11))                 /* ms -> frames (1.1 ms) */
static int fails, checks;

static void frame(uint32_t st)                       /* encoder 0: A = col 0 bit 0, B = col 1 bit 0 */
{
    fm1_in.raw[0] = (uint8_t)((st >> 1) & 1u);
    fm1_in.raw[1] = (uint8_t)(st & 1u);
    fm1__frame();
}
static void hold(uint32_t st, int n)
{
    while (n-- > 0)
        frame(st);
}
static int take(void)
{
    int s = fm1_in.enc_steps[0];
    fm1_in.enc_steps[0] = 0;
    return s;
}
/* boot: `seed` on the first frame (a matrix not yet settled can show anything), then still on 0 */
static void boot(uint32_t seed)
{
    int i;
    memset((void *)&fm1_in, 0, sizeof fm1_in);
    for (i = 0; i < (int)FM1_NENC; i++)
        fm1_in.enc_prev[i] = fm1_in.enc_last[i] = 0xFF;
    frame(seed);
    hold(0, MS(1300));
    take();
}

static const uint32_t CW[4] = {1, 3, 2, 0};          /* one full-cycle click clockwise, from 0 */
static const uint32_t CCW[4] = {2, 3, 1, 0};

#define CHECK(c, ...) do { checks++; if (!(c)) { printf("FAIL " __VA_ARGS__); printf("\n"); fails++; } \
                           else { printf("ok   " __VA_ARGS__); printf("\n"); } } while (0)

/* `clicks` full-cycle clicks, `dir`; in each, the states held 10 frames (~11 ms, a slow turn) but
 * those in `pause_mask` (bit k: the k-th state of the click, 0 = first quarter, 1 = the half,
 * 2 = third quarter) held `pause` frames; 110 ms on the detent between clicks. Returns the clicks
 * that did not count exactly one step; *total gets the steps. */
static int full_clicks(int clicks, int dir, int pause_mask, int pause, int *total)
{
    int c, k, bad = 0, s;
    *total = 0;
    for (c = 0; c < clicks; c++) {
        for (k = 0; k < 4; k++)
            hold(dir > 0 ? CW[k] : CCW[k], k < 3 && (pause_mask >> k & 1) ? pause : 10);
        hold(0, MS(110));
        s = take();
        *total += s;
        bad += s != dir;
    }
    return bad;
}

int main(void)
{
    static const int PAUSES[] = {30, 50, 100, 500};
    static const struct { int mask; const char *where; } AT[] = {
        {2, "the half"}, {1, "the first quarter"}, {4, "the third quarter"}, {7, "every quarter and the half"}};
    int p, a, dir, bad, total, k, c, s;

    /* 1. full-cycle knob, slow with pauses mid-click */
    for (a = 0; a < 4; a++)
        for (p = 0; p < 4; p++)
            for (dir = 1; dir >= -1; dir -= 2) {
                boot(0);
                bad = full_clicks(20, dir, AT[a].mask, MS(PAUSES[p]), &total);
                CHECK(bad == 0 && total == 20 * dir, "full cycle, 20 clicks %s, paused %d ms at %s: %d steps, "
                      "%d clicks not one step", dir > 0 ? "clockwise" : "counter-clockwise", PAUSES[p], AT[a].where,
                      total, bad);
            }
    /* the same knob after all that, a long mixed session: 20 clicks each way paused 100 ms at the half,
     * then 20 at 500 ms at the quarters, then a fast spin (one scan a state, 30 clicks) */
    boot(0);
    bad = full_clicks(20, 1, 2, MS(100), &total);
    bad += full_clicks(20, -1, 2, MS(100), &total);
    bad += full_clicks(20, 1, 5, MS(500), &total);
    for (c = 0; c < 30; c++)
        for (k = 0; k < 4; k++)
            frame(CW[k]);
    hold(0, MS(110));
    s = take();
    CHECK(bad == 0 && s == 30, "full cycle, a session (60 paused clicks, then a fast spin of 30): %d bad clicks, "
          "the spin %d steps", bad, s);
    /* a flick after paused clicks: one click whole at one scan a state, then 9 with every other state skipped */
    boot(0);
    full_clicks(5, 1, 2, MS(100), &total);
    for (k = 0; k < 4; k++)
        frame(CW[k]);
    for (c = 0; c < 9; c++)
        for (k = 1; k < 4; k += 2)
            frame(CW[k]);
    hold(0, MS(110));
    s = take();
    CHECK(s == 10, "full cycle, a flick after paused clicks (1 click whole, 9 skipping): %d steps", s);
    /* a bounce at rest, after a pause-learning session: nothing counts */
    boot(0);
    full_clicks(5, 1, 7, MS(500), &total);
    frame(1);
    frame(0);
    frame(2);
    frame(0);
    hold(0, MS(110));
    s = take();
    CHECK(s == 0, "full cycle, a bounce at rest (01 then 10 one scan each): %d steps", s);
    /* a bogus first frame at boot (state 2) then the knob on 0: learned in 44 ms, one step a click */
    boot(2);
    bad = full_clicks(20, 1, 2, MS(100), &total);
    CHECK(bad == 0 && total == 20, "full cycle, a bogus first frame at boot: %d steps, %d bad clicks", total, bad);

    /* 2. half-cycle knob: rests 00 and 11; clockwise 00 -> 01 -> 11 -> 10 -> 00, a click each half */
    boot(0);
    for (c = 0; c < 4; c++) {                        /* (the fix's design) before a second at 11 */
        hold(c & 1 ? 2 : 1, 10);
        hold(c & 1 ? 0 : 3, MS(100));
    }
    s = take();
    CHECK(s == 2, "half cycle, 4 clicks paused 100 ms before it ever sat 1 s at its other rest: %d steps "
          "(the fix's design: 2, one per two clicks; 1.6.1: 3)", s);
    hold(1, 10);                                     /* a click to 11, then still there 1.2 s */
    hold(3, MS(1200));
    take();
    for (dir = 1; dir >= -1; dir -= 2)
        for (p = 0; p < 4; p++) {
            bad = 0;
            total = 0;
            for (c = 0; c < 20; c++) {              /* from 11: cw 10, 00, then 01, 11; ccw 01, 00, then 10, 11 */
                static const uint32_t HCW[4] = {2, 0, 1, 3}, HCCW[4] = {1, 0, 2, 3};
                const uint32_t *q = dir > 0 ? HCW : HCCW;
                hold(q[(c & 1) * 2], 10);
                hold(q[(c & 1) * 2 + 1], MS(PAUSES[p]));
                s = take();
                total += s;
                bad += s != dir;
            }
            CHECK(bad == 0 && total == 20 * dir, "half cycle, after 1 s at its other rest: 20 clicks %s, paused "
                  "%d ms at each rest: %d steps, %d clicks not one step", dir > 0 ? "clockwise" :
                  "counter-clockwise", PAUSES[p], total, bad);
        }
    for (c = 0; c < 15; c++)                         /* a fast spin from 11: one scan a state, 30 clicks */
        for (k = 0; k < 4; k++)
            frame((const uint32_t[]){2, 0, 1, 3}[k]);
    hold(3, MS(110));
    s = take();
    CHECK(s == 30, "half cycle, a fast spin (one scan a state, 30 clicks): %d steps", s);

    printf(fails ? "encoder-rest: %d of %d FAILED\n" : "encoder-rest: ok (%d failed of %d)\n", fails, checks);
    return fails != 0;
}
