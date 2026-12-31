/* CGOS: text in Casio's own fonts, read straight from the OS in flash
   (OS 02.20 only; cg_init() refuses other versions for this add-in). */
#ifndef OSFONT_H
#define OSFONT_H

#include <stdint.h>

typedef enum {
    OSF_MENU,     /* menus, lists, tabs: proportional, 18 rows */
    OSF_BOLD,     /* bold, 18 rows */
    OSF_SMALL,    /* small, 11 rows */
    OSF_SERIF,    /* small serif bold, 11 rows */
    OSF_NARROW,   /* condensed, 16 rows */
    OSF_MATH,     /* Calculate's input and results: fixed 18 px advance, 24 rows */
    OSF_LARGE,    /* V110FILES: Large Text: the maths font's letters set close (each its own width + 2), 24 rows */
} osfont_t;

/* The fonts and strings above are read at their OS 02.20 addresses. OS 02.00
   (model 875, old display) has the same bytes lower in flash: os_rom() maps a
   02.20 address to this OS's (osfont.c). */
uint32_t os_rom(uint32_t a);

/* V210FONTS: System > Display Settings > Fonts has a choice for each place. Which place something is drawn in is said by whoever draws it, for as long
   as FONT_PLACE()'s block runs. Nothing said: an app (its words are Menus, its maths is Typing). osfont.c, words.c and math2d.c ask (readtext.c) */
enum { FP_APP, FP_MENU,         /* FP_MENU: a pop-up or a list: its maths too is Menus */
       FP_BAR, FP_FORM, FP_NOTES,
       FP_CASIO };              /* Casio's, whatever is chosen: Python's editor and shell */
extern uint8_t font_place;
static inline void font_place_back(uint8_t *was) { font_place = *was; }
#define FONT_PLACE(p) uint8_t font_place_was __attribute__((cleanup(font_place_back), unused)) = font_place; font_place = (p)

/* Draw str (ASCII) with its top-left corner at (x, y). Returns the x after it. */
int os_text(int x, int y, osfont_t font, uint16_t color, char const *str);
int os_text_width(osfont_t font, char const *str);
/* V200LANG: both take the English text and show it in the language chosen (lang.h). What the user typed or named
   is drawn as it is: */
int os_text_raw(int x, int y, osfont_t font, uint16_t color, char const *str);
int os_text_raw_width(osfont_t font, char const *str);
int os_text_height(osfont_t font);
int os_casio_raw(int x, int y, osfont_t font, uint16_t color, char const *str, int draw);   /* Casio's letters whatever Smooth Text says (rfont_draw.h: a sign it hasn't); the x after it */

/* V210FORMLOOK: Casio's letters set close, by their ink (osfont.c, CLOSE), for our own full pages, drawings and lines of Working: never on a
   screen Casio's OS has. MENU, BOLD, SMALL, SERIF, NARROW. Returns the x after the last letter's ink; ink: its box on the screen (NULL: not
   asked). s as os_text_raw's. words.h is what a page calls: it picks the letters */
typedef struct { int16_t x0, x1, y0, y1; } os_ink_t;
enum { CLOSE_DRAW = 1,          /* else only measured */
       CLOSE_DIGITS = 2 };      /* every digit one width: numbers under each other */
int os_close_raw(int x, int y, osfont_t font, uint16_t color, char const *s, int how, os_ink_t *ink);
/* Maths-font cell of the Casio character at s (one or two bytes, *len set). */
int math_cell(unsigned char const *s, int *len);

/* Casio character codes used in Calculate */
#define CH_MUL    "\xA9"
#define CH_DIV    "\xB9"
#define CH_SQRT   "\x86"
#define CH_NEG    "\x87"      /* the answer's negative sign */
#define CH_EXP    "\x0F"      /* x10^ exponent mark */
#define CH_PI     "\xE6\x4F"
#define CH_SQUARE "\xE5\xC2"
#define CH_INV    "\xE5\xCA"

#endif
