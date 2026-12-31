/* V200FONT: what the three sizes of the reading letters (rfont_s.c, rfont_n.c, rfont_l.c) and readtext.c share */
#pragma once
#include <stdint.h>
#include <stdbool.h>
#include "osfont.h"
typedef struct { uint16_t at; int8_t x, y; uint8_t w, h, adv; } rf_glyph_t;     /* at: its first byte / 2; x, y: from the pen and the base line (down) */
/* draw: 0 only its width, 1 drawn, 2 not drawn, the box of its ink added to rf_ink */
extern os_ink_t rf_ink;
#define RF_CASIO_BASE 14        /* the base line of Casio's menu font, from its top row */
int rfont_s(int x, int y, uint16_t color, char const *s, int bold, int draw);
int rfont_n(int x, int y, uint16_t color, char const *s, int bold, int draw);
int rfont_l(int x, int y, uint16_t color, char const *s, int bold, int draw);
/* V210FONTS: letters in the cells of CASIO's maths fonts (rfont_cell.h), and the big signs (tools/mkreadfont.py, SIGNS) */
typedef struct { int16_t x0, y0, x1, y1; } rf_clip_t;           /* the panel's columns and rows, all of them on it */
bool rfont_b(uint16_t code, int x, int y, uint16_t color, rf_clip_t const *clip, rf_glyph_t *g);
bool rfont_m(uint16_t code, int x, int y, uint16_t color, rf_clip_t const *clip, rf_glyph_t *g);
enum { RF_BASE_B = 20, RF_BASE_M = 14 };                         /* the row of the base line from the line's top (the letters end above it) */
enum { RS_OPEN, RS_CLOSE, RS_BRACE, RS_UNBRACE, RS_INT, RS_SUM, RS_PROD, RS_OPEN_S, RS_CLOSE_S, RS_INT_S, RS_SUM_S, RS_PROD_S, RS_TICK };
void rfont_sign(int sign, int x, int y, uint8_t const *row, int n, uint16_t color, rf_clip_t const *clip);
int rfont_c(int x, int y, uint16_t color, char const *s, int bold, int draw);     /* V210SIGNS: code */
