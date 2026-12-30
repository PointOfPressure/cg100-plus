/* Drawing for the menu: colours, text, top bar, rows, boxes, icons. Written for this
   menu: the look follows the external mpm (another project), none of its code is used. */
#pragma once
#include "cu.h"

#define SCREEN_W    384
#define SCREEN_H    216
#define BAR_H       24      /* the black top bar */
#define WHITE       0xffff
#define GREY        0xbdf7

struct theme {
    uint16_t page, ink, soft;   /* background, text, secondary text */
    uint16_t lit;               /* selected row, footer line */
    uint16_t bad;               /* errors */
};
extern bool ui_dark;
struct theme const *th(void);

/* append n to dst (capacity cap), with at least digits digits */
void str_num(char *dst, int cap, int n, int digits);

uint16_t *vram(void);
/* the OS's small font; returns the x after the text */
int text_mini(int x, int y, char const *s, int colour);
int text_mini_width(char const *s);
void text_mini_right(int x, int y, char const *s, int colour);
void fill_rect(int x, int y, int w, int h, int colour);
/* the band behind a selected row whose text starts at y */
void select_bar(int text_y, int x, int w);
void header(char const *title, char const *right);
void footer(char const *left);
/* the OS's message box, lines high */
void box(int lines);
void show(void);
int getkey(void);
void icon(struct addin const *a, int x, int y, bool selected);
/* after an add-in: the OS's frame back, in the theme's colour */
void frame(void);
void keys_drain(void);
