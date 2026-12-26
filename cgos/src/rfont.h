/* V200FONT: what the three sizes of the reading letters (rfont_s.c, rfont_n.c, rfont_l.c) and readtext.c share */
#pragma once
#include <stdint.h>
typedef struct { uint16_t at; int8_t x, y; uint8_t w, h, adv; } rf_glyph_t;     /* at: its first byte / 2; x, y: from the pen and the base line (down) */
#define RF_CASIO_BASE 14        /* the base line of Casio's menu font, from its top row */
int rfont_s(int x, int y, uint16_t color, char const *s, int bold, int draw);
int rfont_n(int x, int y, uint16_t color, char const *s, int bold, int draw);
int rfont_l(int x, int y, uint16_t color, char const *s, int bold, int draw);
