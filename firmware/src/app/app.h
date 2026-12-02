/* SPDX-License-Identifier: GPL-3.0-only */
/* DUB-1 app: the project (everything that is saved) and the app's entry points. Included by the unity
 * build after gfx.c (drawing helpers in scope) and by the host simulator. */
#pragma once
#include <stdint.h>
#include "plat.h"
#include "../dsp/amb.h"

#ifndef EN_BUILD
#define EN_BUILD "host"
#endif
#ifndef EN_VERSION                       /* a release build passes its own (tools/build.py --release) */
#define EN_VERSION "DEV"
#endif
#define PROJ_MAGIC 0x31425544u           /* "DUB1": AMB-1's projects ("ENO1") give the recipes */
#define PROJ_WAVE_MARK 0xB1u           /* (format 30, the LFO pages' layout B) proj.rsv[0] in a save whose LFOs
                                         * have a Wave (P_CLWAVE, P_NLWAVE: 0..100); a format 30 save without it is
                                         * the step 2 test builds' (zzo, zzp), those slots their Shape (0..4) */
#define PROJ_FORMAT 43u                  /* 43 (1.6.0, the user's, 2026-11-29: the reggae study, REGGAE-1.6.0.md):
                                         * no new parameter, new values of old ones (project.c's new43): the
                                         * chord's Skank figure (P_STABS 9), the Groove's Steppers and riffs
                                         * (P_GROOVE 6..9), Tempo over 140 (to 160), the kick's Drop (P_KDENS
                                         * EN_KDROP, -1: under its 0..100, no saved value moves); 42's count, read
                                         * as it is. Written as 42 (or older) while no piece in it uses one (wfmt):
                                         * 1.5.0, the betas and a 42 firmware read those, and refuse a 43 whole
                                         * ("made for a newer DUB-1");
                                         * 42 (1.6.0, the user's, 2026-11-26: "the typical dub kick is not snappy"):
                                         * no new parameter, new values of an old one: the kick's Punch under -50,
                                         * its Soft zone (-51 .. -90: the attack 1 to 40 ms, amb.h's EN_KSOFT_LO);
                                         * 41's count, read as it is. Written as 41 (or older) while no piece in it
                                         * has Punch under -50 (wfmt): 1.5.0, the betas and a 41 firmware read
                                         * those, and refuse a 42 whole ("made for a newer DUB-1");
                                         * 41 (1.6.0, the user's, 2026-11-25: Quadrant Dub I's dissolve): the glide
                                         * pages, the chord's and the noise's (P_CGTGT .. P_NGSPAN: Target, Amount,
                                         * Direction, Span each; the noise's Width, a Wander and its Period in
                                         * the same values), eight parameters after 40's (NPAR40); 40's and
                                         * older read with them 0 (no glide). Written as 40 (or older) while no
                                         * piece in it has a glide knob off its default (wfmt): 1.5.0, the betas and a 40
                                         * firmware read those, and refuse a 41 whole ("made for a newer DUB-1");
                                         * 40 (1.6.0, the user's, 2026-11-24: Quadrant Dub I's needs): no new
                                         * parameter, new values of old ones (project.c's new40): the Groove's
                                         * Quadrant (P_GROOVE 5), the chord's figures (P_STABS 7 Quadrant, 8
                                         * Loop), the Noise LFO's Pan (P_NLDEST 3) and fast rates (P_NLRATE -1
                                         * 1/2, -2 1/4); 39's count (P_NPARAMS), read as it is. Written as
                                         * 39 (or 38, 37) while no piece in it uses one (wfmt): 1.5.0 and the 1.5.1
                                         * betas read those, and refuse a 40 whole ("made for a newer DUB-1",
                                         * D1C_ENEWER), never a value they don't know half-read;
                                         * 39 (the user's, 2026-11-24: "on Q-Loop the filter at about 40 suits the
                                         * piece"): SELECT's DJ filter the piece's own (P_DJF), one parameter after
                                         * 38's (NPAR38); 37's and 38's read with it 0 (Off, as they played). Written
                                         * as 38 while no piece in it has the filter set, as 37 while none has the
                                         * drums' own either (project.c's wfmt): 1.5.0 and 1.5.1-beta1 read those; a
                                         * 39 they refuse whole ("made for a newer DUB-1", D1C_ENEWER). (38 not
                                         * reused: 1.5.1-beta1's files are 38 with 226 values, and every reader and
                                         * twin takes a format's count as fixed);
                                         * 38 (the user's, 2026-11-24: the Pattern page's steps their own): each drum
                                         * lane's sound, a kit's (P_DSND), and each step's pitch, chance and sound
                                         * (P_DSTEP0.., 55 words packed): parameters after 37's (NPAR37), their 0 a
                                         * step as before; 37's read with them 0 (the lanes the piece's kit, no pitch).
                                         * Written as 37 while no piece in it has any (project.c's wfmt): 1.5.0 reads
                                         * those; a 38 it refuses whole ("made for a newer DUB-1", D1C_ENEWER);
                                         * 37 (1.5.0, STORAGE-1.5.0.md): the project in the frame store, the WORK object
                                         * (storage.c's frames, container.c's chunks), no longer OBJ_PROJ: a new global
                                         * a new chunk, no 44 bytes to squeeze into; each piece's name and the set's
                                         * (up to 12 characters and NAME_PX wide, names.h; empty: the recipe's); each
                                         * piece's recipe (PIEC's, a set may move a piece: slot_t.recipe), the set's
                                         * length (GLOB's setlen); the values as 36's. OBJ_PROJ
                                         * (8 to 36: project36_t and older layouts) read and migrated at the first boot,
                                         * and again if a 1.4.x saved it since; never written: a return to 1.4.x finds
                                         * the pieces as they were at the upgrade;
                                         * 36: the stab's filter envelope (REPORT-stabenv): Env decay (P_CEDEC),
                                         * how quickly each stab's filter closes, around its tie to Decay, in the
                                         * bass's old LFO's slot (P_BFDEC, unread since 1.4.0): no byte more; 35's
                                         * (and older) read with it 0, as they sounded; the pieces' recipes their
                                         * own envelope (Env amount and Env decay), a piece never changed takes them;
                                         * 35: the variety plan's step 5b: Vary on a scale fitted to the records
                                         * (en_vary_amount: the classics' median at 50; 34's and older, their
                                         * Vary and trims as near as they sounded, en_vary34) and the filter's
                                         * slow sweep slower (P_SWEEP, a parameter more: 34's layout read, a piece
                                         * changed in it keeps the sweep's old pace, 0);
                                         * 34: the dub sirens' knobs, each siren's Pitch, Rate, Depth and Echo
                                         * (proj.sir, global; older saves: the defaults, en_sir_def: the sirens as
                                         * they were, Whoop's new), and a Set's Transition (proj.trans, the last
                                         * byte of the room before them; 0 in older saves: LP); 33 (the Transition's
                                         * test build): today's layout without proj.sir, its trans read; 32: today's
                                         * layout without proj.sir, read;
                                         * 32: the variety plan's step 4: no dead steps: Stabs the count (1..6);
                                         * Hits', the bass's Density's and the noise's Density's last step faded
                                         * in (the bass's from its first note alone to all); the hats', the pings'
                                         * and the noise's Tone, the noise's Decay, the echo's Tone and the Pad's
                                         * Attack to their ends; 31's (and older) as they sounded (en_zones31);
                                         * 31: the variety plan's step 3: Motion the arrangement only (P_MOTION:
                                         * Breathes 0-39, the parts ridden out and back and the kick out a bar or
                                         * two; Sections 40-69, Thin and Groove; Breaks 70-100), the Mixer's moves
                                         * folded in (P_MIXER retired, unread); 30's (and older) Motion and Mixer
                                         * as Motion, as they sounded (en_motion30); 8-30 read;
                                         * 30: the variety plan's step 2: Drift, Form's KNOB 4 (P_MOVE: the LFOs,
                                         * the slow arc, the echo's slow moves, the mixer's rides), each LFO's Trim
                                         * on it (P_CLTRIM, P_NLTRIM; their Depth and Drift unread); (layout B) each
                                         * LFO's Wave, the wave's share against the wander, in its Shape's slots
                                         * (P_CLWAVE, P_NLWAVE, 0..100; the wave a sine);
                                         * the throws on the chord's Vary (P_TVARY: the amount they're set at); the
                                         * Mixer its moves alone, on no knob; from the old knobs as they sounded
                                         * (en_move29); 8-29 read, and step 2's test builds' 30 (no PROJ_WAVE_MARK: their
                                         * Shape a Wave, Wander 0, the others 50);
                                         * 29: the variety plan's step 1: Evolve is Form's Vary (P_VARY, its
                                         * value kept), the layers' Varys trims on it (P_CVARY .. P_NVARY, -50..+50:
                                         * the old factor's amount as Vary + trim, 0 Hold), the piece's looseness
                                         * its own (P_LOOSE, from the recipes; Evolve's before); 8-28 read;
                                         * 28: KellyOffski's: each strip's Low cut a centred Filter (P_CLOW .. P_NLOW,
                                         * P_KLOW, -50..+50: left a low-pass, right a high-pass; 27's 0..100
                                         * converted to the high-pass's same cutoff), five Japanese scales (P_MODE's
                                         * range), the tempo from 40 BPM; 27 read;
                                         * 27: the virtual dub mixer (P_MIXER, each piece's; 8-26 read, it
                                         * from the recipes);
                                         * 26: song structure (P_SMODE, the player's, global as Tune: Endless;
                                         * each piece's Intro, Main, Outro and Kind, P_SINTRO .. P_SKIND; 8-25 read,
                                         * they from the recipes);
                                         * 25: the noise LFO's Destination (P_NLDEST: Filter, Tone, Air; 8-24 read,
                                         * it from the recipes: Filter, as it was);
                                         * 24: the kick and the hats apart (six parts): the Kick strip's level,
                                         * sends and Low cut (P_KLVL .. P_KLOW; 8-23 read, they from the recipes:
                                         * x1, none, off; a 23's drums Low cut the kick's too, as it was);
                                         * 23: the Arrangement page's channel strips: each part's Echo and Plate
                                         * sends, its Low cut (P_CECHO .. P_NLOW; 8-22 read, they from the recipes:
                                         * the sends as each piece sent, the Low cuts off);
                                         * 22: the layers' pages: their Vary (P_PVARY, P_BVARY, P_DVARY, P_NVARY),
                                         * the chord's Cutoff a knob around the piece's own (P_CCUT; 8-21 read, the
                                         * Varys from the recipes, a Cutoff you'd set its offset from the recipe's);
                                         * 21: the Chord's pages: its Vary, its LFO's Destination (P_CVARY,
                                         * P_CLDEST; 8-20 read, they from the recipes);
                                         * 20: the LFOs' waves (their Shape, now P_CLWAVE, P_NLWAVE; 8-19 read, they Sine);
                                         * 19: the chord's and the noise's LFO rates (P_CLRATE, P_NLRATE; 8-18 read,
                                         * they from the recipes, the noise's LFO depth converted: its scale shallower);
                                         * 18: the noise's Density and Air 0..100, 0 none (8-17 read, converted);
                                         * 17: the kick's rumble (P_RUMBLE; 8-16 read, it from the recipes);
                                         * 16: the noise's LFO (P_NLFO; 8-15 read, it from the recipes);
                                         * 15: the Noise page's second (Width, Plate, Echo) and the hats' length
                                         * (P_NWIDTH..P_HLEN; 8-14 read, the new ones from the recipes);
                                         * 14: the chord's Ghost, the kick's density, the echo's Blur, Tone and
                                         * Width, the shimmer's Tune (P_CGHOST..P_NTUNE; 8-13 read, the new ones from the
                                         * recipes);
                                         * 13: Throws, Ghost, Notes, Hats level (P_CTHROW..P_HATSLVL), the groove five
                                         * patterns again with Notes (12's ladder converted; 8-12 read, the new ones
                                         * from the recipes);
                                         * 12: the groove a ladder (0 Drone .. 8 Roller; 8-11 read, converted);
                                         * 11: the noise's five (P_NCOL..P_NCHAR; 8-10 read, the noise from the recipes);
                                         * 10: the chords' slots as yours, the walk's or gaps (9's and 8's read, an empty
                                         * slot a gap); 9: each piece's ping loops (8, DUB-1 1.0.0's, read and kept;
                                         * older projects give the recipes) */
#define NPIECES EN_NPIECES
#define PROJ_NAME 12                     /* (format 37) a name's characters at most (the user's: letters, digits, space
                                          * and a few marks, project.c's name_ok) */

typedef struct {
    int16_t par[P_NPARAMS];
    uint16_t pool;
    uint8_t pings[EN_PINGS_N];           /* its ping loops as they were left (en_pings_get) */
    uint8_t pings_ok;                    /* 0: none kept (a recipe, or a project from 1.0.0): grown afresh */
    uint8_t screen;                      /* its screen view: 0 ripples, 1 scope, 2 spectrum, 5 tape (3, 4: 1.4.0's echo trail and fifths, gone: ripples; before 1.2.0: 0) */
    char name[PROJ_NAME + 1];            /* (format 37) its name, as a set gave it; empty: its recipe's (piece_name) */
    uint8_t recipe;                      /* (format 37, the user's) the recipe it came from (0..7): a set may put any piece
                                          * in any slot; its reset, its name by default and "never changed" go by it.
                                          * (Older saves: slot i recipe i) */
} slot_t;

/* (1.5.0, step 7) a cue's op (container.c's CUES chunk; project.c's cue_ok checks each; ui.c's player plays them as
 * PERFORM's keys and knobs do). arg, val and len as each takes them:
 *   CUE_MUTE   part (0..5: EN_M_*'s order), 1 muted / 0 on; len 0           (white 1-6 tapped)
 *   CUE_SOLO   part, 1 soloed / 0 not; len 0                                 (black 1-5 tapped)
 *   CUE_MOVE   EN_PF_*'s bit (0..8: the throws, Open, Shut, Drop, Echo), held len semicorcheas (16ths), >= 1
 *   CUE_FX     EN_FX_* (0..15: the grid's, PERFORM's four among them), held len, >= 1
 *   CUE_SIREN  EN_SIR_* (0..3); len 0 a tap (the short one); else held len (the slow one after 2), then let go
 *   CUE_SIRK   siren x 4 + EN_SK_* (its Pitch, Rate, Depth, Echo), to val (its range) over len
 *   CUE_MACRO  EN_MAC_* (0 the DJ filter, SELECT; Energy; Wet; Duck), to val (-50..50) over len
 *   CUE_KNOB   a parameter of the piece (amb.h's P_*, not Tune, MIDI out or Song mode), to val (its range) over len
 *   CUE_OUTRO  the outro from the next phrase (HOME held + PLAY), if not in it already; CUE_NEXT the next chord (EDIT held)
 *   CUE_LOCK   Lock (SEL held) 1 on / 0 off; CUE_HOLD dub hold (REC) 1 on / 0 off
 * A cue's place: CUE_P_* (container.c's pos), its bar in that part and the semicorchea (16th) in the bar */
enum { CUE_MUTE, CUE_SOLO, CUE_MOVE, CUE_FX, CUE_SIREN, CUE_SIRK, CUE_MACRO, CUE_KNOB, CUE_OUTRO, CUE_NEXT, CUE_LOCK,
       CUE_HOLD, CUE_NOPS };
enum { CUE_P_INTRO, CUE_P_MAIN, CUE_P_OUTRO, CUE_P_BAR };
#define CUE_NMOVE 9                      /* EN_PF_*'s bits */
#define CUE_MAX 64                       /* a piece's cues at most (container.c's D1C_MAXCUE) */
typedef struct {                         /* (step 7) where a piece's cue list is (only the playing one's is in RAM, ui.c's
                                          * player): src 0 none, 1..17 a frame + 1 (the WORK or set it was read from;
                                          * a save copies it into the new WORK and points here again), 0x80 | n (the
                                          * host's) a container read from memory; n its cues; off where they start */
    uint8_t src, n;
    uint16_t off;
} cuesrc_t;

typedef struct {
    uint32_t magic, format;
    int16_t par[P_NPARAMS];              /* the piece playing, as it is now (amb.h P_*) */
    uint16_t pool;                       /* its scale, relative to the root (bit 0 = the root) */
    uint8_t leds;                        /* lights: 0 off, 1 keys and the buttons' glow, 2 keys only */
    uint8_t piece;                       /* which piece */
    uint8_t screen;                      /* the Dub page's middle: 0 ripples, 1 scope, 2 spectrum, 5 tape (ui_screen_ok) */
    uint8_t values;                      /* (1.4.0) the knobs' numbers: 0 shown a moment as a page opens, 1 always
                                          * (was rsv0, 0 in older saves: Peek) */
    slot_t slot[NPIECES];                /* every piece as it was left (Tune and MIDI out are global) */
    uint8_t rsv[15];                     /* room to grow (rsv[0]: PROJ_WAVE_MARK) */
    uint8_t trans;                       /* (format 33/34, the user's) a Set's Transition, the Set page's KNOB 2:
                                          * EN_TR_* (0 LP, 1 Segue, 2 Mix); global as Song mode (was rsv[15], 0 in
                                          * older saves: LP) */
    int8_t sir[EN_NSIR][EN_NSK];         /* (format 34, the user's) each dub siren's knobs (EN_SK_*: Pitch, Rate, Depth,
                                          * Echo), global: as they were left, its next tap or hold from them */
    char name[PROJ_NAME + 1];            /* (format 37) the set's name (META's); empty: none */
    uint8_t setlen;                      /* (format 37, step 4) the set's pieces, slots 0 to setlen - 1 (a set of fewer
                                          * than eight: Set mode ends at its last); 0: all eight */
    uint8_t cues_off;                    /* (step 7) the player's: a set's cues not played (the Set page's Cues;
                                          * WORK's header flag D1C_F_NOCUES) */
    cuesrc_t cues[NPIECES];              /* (step 7) each piece's cue list, where it is (not a copy: 32 bytes) */
} project_t;

/* (1.5.0) 1.4's last layout (formats 35 and 36), as OBJ_PROJ holds it: frozen here (project.c reads it once, to migrate),
 * project_t free to grow */
#define NPAR36 (P_SWEEP + 1)
#define NPAR37 P_DSND                    /* (format 38) 37's parameters: today's but the drums' own */
#define NPAR38 P_DJF                     /* (format 39) 38's: today's but the DJ filter */
#define NPAR39 P_CGTGT                   /* (format 40) 39's (40 only new values of them; format 41: today's but the
                                          * glides) */
#define NPAR40 NPAR39                    /* (format 41) 40's: 39's count */
typedef struct {
    int16_t par[NPAR36];
    uint16_t pool;
    uint8_t pings[EN_PINGS_N];
    uint8_t pings_ok, screen;
} slot36_t;
typedef struct {
    uint32_t magic, format;
    int16_t par[NPAR36];
    uint16_t pool;
    uint8_t leds, piece, screen, values;
    slot36_t slot[NPIECES];
    uint8_t rsv[15];
    uint8_t trans;
    int8_t sir[EN_NSIR][EN_NSK];
} project36_t;

extern project_t proj;
/* (1.4.0, the variety plan's step 3: RAM) one scratch the UI's thread lends out in turn, never two at once: the boot's
 * project_load (a saved project read and converted, once, before the UI runs) and the spectrum's FFT (draw_spec: a
 * frame's work, nothing kept from one frame to the next). Before, each its own (3,760 + 4,096 B) */
typedef union {
    project_t load;                      /* (1.5.0) a saved project decoded here, checked, then taken */
    project36_t old;                     /* (1.5.0) 1.4's save (OBJ_PROJ), read here to migrate */
    float fft[2][EN_SPEC_N];
} app_scratch_t;
extern app_scratch_t app_scratch;

void project_defaults(void);
int project_load(void);                  /* 0 = loaded; else defaults are in place */
int project_save(void);                  /* 0 = saved and verified; PLAT_FS_BUSY: playing and no frame erased ahead
                                          * (an erase only while stopped: saved then) */
void project_idle(void);
int project_set_check(int frame, uint32_t len, char *name, uint32_t *npieces);   /* (1.5.0, step 4: setwire.c's) */
int project_set_info(int frame, uint32_t len, char *name, uint32_t *npieces);
int project_set_take(int frame, uint32_t len);
int project_set_name(int frame, uint32_t len, char *name);   /* (the Set page's Store) META's name, no CRC */
int project_set_write(uint32_t ix, uint32_t n, const char *name, uint32_t *len);   /* (its question) the pieces as a
                                          * set, headerless: the frame */
int project_work_check(int frame, uint32_t len, char *name);   /* (Decisions 4: a restore's pieces) then */
int project_work_take(void);
uint32_t project_work_bytes(uint32_t off, uint8_t *dst, uint32_t n);                 /* (1.5.0) stopped and quiet: the frame store erases ahead (plat_fs_prepare) */
const char *project_note(void);          /* (1.5.0) once, after the boot: what to say of the save it loaded (0: nothing) */
void project_apply(void);                /* every value to the engine (boot, load) */
const char *piece_name(int i);
int piece_recipe(int i);                 /* (format 37) the recipe piece i came from */
void project_piece(int i);               /* the playing piece kept, piece i taken up as it was left */
void project_piece_reset(void);          /* the playing piece back to its recipe */

void ui_init(void);
void ui_frame(void);
void ui_input_only(void);
int ui_dirty(void);
void ui_say(const char *a, const char *b);
#define UI_NSCREEN 6                     /* (1.4.0) the screen views' stored range: 0 ripples, 1 scope, 2 spectrum, 5 tape (3, 4,
                                          * the echo trail and the fifths, gone: the user's; the values kept, so a save
                                          * needs no format step) */
static inline uint8_t ui_screen_ok(uint32_t v) { return v < 3u || v == 5u ? (uint8_t)v : 0u; }   /* (gone: ripples) */
#define UI_SPLASH_N 26                   /* the launch screen's frames (~1.4 s at 55 ms) */
void ui_splash(int f);                   /* frame f of the launch screen (the last: as it stays) */
