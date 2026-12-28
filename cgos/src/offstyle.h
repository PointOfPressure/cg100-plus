/* V200ANIM: System > Display Settings > Power-off: what is shown as the calculator goes off (Style) and how it goes to
   black (Effect); and Start-up Animation. offstyle.c has the pictures, fxdraw.c the effects, offfx.c sends the frames. */
#pragma once
#include <stdint.h>
#include <stdbool.h>
#include "fxdraw.h"
#include "offfx.h"

/* the saved numbers (SI_OFFANIM; 0 to 2 as before): only append */
enum { ST_OFF, ST_CG, ST_CASIO, ST_SCREEN, ST_GONE1, ST_GONE2, ST_NAME, ST_OWN, ST_COUNT };     /* (V210OFF: 4 was Theme, 5 Minimal: CG100+ now) */
/* SI_STARTANIM */
enum { SU_NONE, SU_CG, SU_FADE, SU_CRT, SU_OWN, SU_SAGE, SU_COUNT };     /* (SU_SAGE: only in its theme, greatsage.h; in another none) */

/* People's own animations, in the My files folder (docs/ANIMATIONS.md, tools/mkanim.py) */
#define OWN_OFF   "My files\\POWEROFF.CGA"
#define OWN_START "My files\\STARTUP.CGA"
#define OWN_MAX   (400 * 1024)          /* bytes */
#define OWN_MS    2000
/* 0: a whole animation; else what to tell (own_error): 1 no such file, 2 not an animation, or cut short, 3 too big, 4 too long */
int own_check(uint8_t const *d, int n);
int own_find(char const *name);         /* the same for a file */
char const *own_error(int e);

/* The Style and Effect set now, as they can be done: Name without a name, or a file that is not right: CG100+'s */
int off_style(void);
int off_fx(void);
bool off_moves(void);                   /* a picture of ours: it has an Effect (not Casio's, not Off) */
void off_tint(uint8_t c[3]);            /* V210OFF: the beam's colour, the theme's */
bool off_tinted(void);                  /* it is in what is shown: another theme, another picture */
bool off_name_set(void);
off_effect_t const *off_chosen(void);   /* NULL: black at once (Off) */
uint32_t off_key(void);                 /* another number: the picture has to be made again */

/* For the OS hook's file (oshook.c): what the picture is made of, and the picture that goes to black, in the panel's
   colours: NULL while off_goes_wait() says it is still being made (call again), or for good. first: from its start */
uint32_t off_sum(void);
uint16_t const *off_goes(bool first);
bool off_goes_wait(void);
void off_goes_done(void);

/* Start-up Animation: due once after os_power_on_black; f is the first screen, finished, in the panel's colours. It plays
   out of black, and any key ends it (the key is the screen's next one) */
void start_changed(void);                /* another file, or another choice */
uint16_t const *off_picture(void);       /* the first picture, made now if it was not (offfx.c); NULL: none */
void off_styles_changed(void);          /* ... for the off: the name, the file */
bool off_first_whole(void);
bool start_anim_on(void);
extern bool start_due;
void start_play(uint16_t const *f);
off_effect_t const *start_effect(uint16_t const *f);
