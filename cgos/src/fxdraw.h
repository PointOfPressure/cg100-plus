/* V200ANIM: the power-off effects (System > Display Settings > Power-off > Effect): a finished picture goes to black, or, run
   backwards, comes out of it (Start-up Animation). V210OFF: CRT is boot.c's tube, for every picture; here is Fade, a row at a
   time, so that the same code runs in CG100+ (offstyle.c) and in the OS hook's payload (hook/offhook.c). */
#pragma once
#include <stdint.h>

/* (the saved numbers, SI_OFFFX: only append. 2 to 5 were Shutter, Dissolve, Glitch and Rings: settings.c makes them CRT) */
enum { FX_CRT, FX_FADE, FX_COUNT };
#define FADE_MS 256
/* row y of the picture s, 396 pixels, 4-byte aligned, at the moment ms: 0 whole, FADE_MS black */
void fade_row(int ms, int y, uint16_t *o, uint16_t const *s);
