/* GREATSAGE: the theme Great Sage by Wukong (his name in its two characters: tools/mkchars.py; theme.c, palettes[]; extras = EX_SAGE): Sun Wukong in the armour he gets back at the
   end of his journey: gold mail over dark blue, red cords and cloak, two long tail feathers on the crown.
   Everything of its own is here and only goes to the display, as every theme's: VRAM, keys and answers are as in any other theme.
   - HOME has a picture behind it: the Great Sage before the moon (by day the sun), drawn from points (greatsage_art.h), a row at a time;
   - the bars are his mail, the cursor is his staff, a cloud follows a lit row, his mark is in the status bar's corner.
   The rest is for whoever finds it: docs/reports/REPORT-greatsage.md has the list. */
#pragma once
#include <stdbool.h>
#include <stdint.h>

#define EX_SAGE 16
extern bool sage_wall;              /* the picture is behind this screen: HOME's, until the next os_clear or a popup */
/* theme.c */
void sage_set(void);                /* a theme was chosen: his forms and the picture from the start */
uint16_t const *sage_row(int y);    /* the picture's row y of the frame, FR_W pixels */
extern bool sage_afresh;            /* (the simulator's SIM_PANELCHECK) */
int sage_held(void);                /* the finished picture's bytes, */
void sage_give(void);               /* given back (menuanim.c: with the kept frame) */
uint32_t sage_look(int y);          /* changes when the picture does in row y of the panel */
typedef struct { int16_t a, b; int8_t m; } seg_t;   /* (theme.c's stretches of a row [a, b): on the page (m 0), on a bar (1), others) */
/* over the mapped row y of the panel, x0 its first pixel: the mail, the gold edges, the picture */
void sage_over(uint16_t *dst, uint16_t const *src, int x0, int y, seg_t const *s, int n);
bool sage_trim(int y);              /* (theme.c) a row with a gold edge */
typedef struct { uint16_t c[2], a[14], b[14]; } sage_form_t;
sage_form_t const *sage_form(void); /* the corner's mark, 16 x 14, in two colours */
extern uint16_t const sage_cloudlet[], sage_ruyi[], sage_hair[];     /* 16 x 6, 7 x 7, 5 x 5 */
void sage_press(void);              /* a key, on any screen */
char const *sage_line(void);        /* the start's line in the status bar */
#define SAGE_GOLD 0xFE8C
#define SAGE_RED  0xFACA
#define SAGE_MAIL 0x41E6        /* the bars' links, dim: a dimmed icon beside one keeps 4.5 */
#define SAGE_TRIM 0xD567        /* the gold edge of a bar and of what is lit */
/* home.c: HOME is drawn, the lit cell at this column and row; an app was opened; a key there */
void sage_home(int col, int row);
void sage_opened(void);
void sage_key(int k);
/* HOME left alone: a short scene now and then, a step at a time, and then nothing more until a key (no steps with the animations off).
   sage_wait: ms until the next step, -1: none; sage_step: a step, if it is time for one */
int sage_wait(void);
bool sage_step(void);
/* offstyle.c: Start-up > Great Sage, only in this theme: the staff grows, parts the dark, his eyes open. sage_start_pic: the picture into a black
   frame, and how long it takes; sage_start: the moment ms of it into out, rows[0] to rows[1]; 0: nothing new */
bool sage_on(void);
int sage_start_pic(uint16_t *pic);
int sage_start(int ms, uint16_t *out, uint16_t const *pic, int rows[2]);
