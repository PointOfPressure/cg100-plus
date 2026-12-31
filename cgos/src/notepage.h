/* CG100+ (V210TYPESET): what cudb.c (My files, in the core) and notepage.c (a subject's note, in CGNOTES.CGP) share: the page that is open, as it is
   laid out, and what lays it out and draws it. For those two files only */
#pragma once
#include "os.h"
#include "math2d.h"
#include "cudb.h"
#include "nfig.h"

/* (short names inside the two files, longer ones for the linker) */
#define fnd np_fnd
#define nb np_nb
#define nn np_nn
#define atoms np_atoms
#define natoms np_natoms
#define vrows np_vrows
#define nvrows np_nvrows
#define maths np_maths
#define blocks np_blocks
#define nblocks np_nblocks
#define nt np_nt
#define groups np_groups
#define vtitle np_vtitle
#define note_scroll np_note_scroll
#define note_cut np_note_cut
#define go_home np_go_home
#define say np_say
#define ask_word np_ask_word
#define view_key np_view_key
#define find_forget np_find_forget
#define find_step np_find_step
#define indent_of np_indent_of
#define maths_row np_maths_row
#define draw_note np_draw_note
#define draw_note_again np_draw_note_again
#define note_layout np_note_layout
#define note_free np_note_free
#define note_max np_note_max
#define note_y np_note_y
#define note_byte np_note_byte
#define note_again np_note_again
#define note_to_hit np_note_to_hit
#define note_find np_note_find
#define maths_rows np_maths_rows
#define line_up np_line_up
#define stop_at np_stop_at
#define page_end np_page_end

#define BLUE    0x001f
#define GREY    0x8410
#define LIGHT   0xce79
#define TOP     23                          /* the first row under the status bar (frame) */
#define VIEW_H  (FR_H - TOP)                /* rows a viewer has */
#define VIEW_W  FR_W
#define TABLE_W (VIEW_W - 12)      /* a note's table: from the words' left edge to their right one (nfig.c begins it 8 further left than a drawing) */

static inline int pxx(int x) { return FR_X + x; }
static inline int pxy(int y) { return FR_Y + y; }
static inline void fill(int x0, int y0, int x1, int y1, uint16_t c) { drect(pxx(x0), pxy(y0), pxx(x1), pxy(y1), c); }

enum { F_TEXT, F_BOLD, F_MATH };
typedef struct { int32_t at; int16_t len; uint8_t kind; uint8_t font; int16_t w; int16_t math; } atom_t;
typedef struct { int32_t a0; int16_t na; uint8_t kind; uint8_t first; int16_t h, base; int32_t y, at; int16_t blk, x; } vrow_t;      /* base: the letters' base line from its top; at: its line's first byte */
enum { BK_GIVEN = -3, BK_LEARN = -2 };
#define MATHS_W (VIEW_W - 12)
#define NUMBER_IN 16                        /* a note's numbered line goes on under its words */
#define GO_ON 24                            /* how far a line that goes on is set in */
#define GIVEN_W 60                          /* what the mark "Given" takes at the right */
#define EOL(i) while(i < nn && nb[i] != '\n') i++

/* sheet, casio: cudb_place_t. want: lay out rows as far down as that (0: all of the text), laid: the byte the layout is at (0: none yet) */
struct note_own { bool on, cover, sheet; int lit, group, shown, casio, want, laid; };
struct note_found { char what[CUDB_WHAT]; cudb_hit_t *hits; int n, now; };
extern char *nb;                            /* the text, and its length */
extern int nn;
extern atom_t *atoms;
extern vrow_t *vrows;
extern expr_t **maths;
extern nfig_t **blocks;
extern int natoms, nvrows, nblocks, groups;
extern struct note_own nt;
extern struct note_found fnd;
extern char const *vtitle;
extern int note_scroll;                     /* what the popups are drawn over */
extern bool note_cut;
extern bool go_home;                        /* HOME was pressed in a viewer: back to it through all of them */

//--- cudb.c
void say(char const *l1, char const *l2);
int view_key(void);
bool ask_word(char w[24]);                 /* what to find in the note (its label is the core's: popup.c keeps where it was) */
void find_forget(void);
void find_step(int d);
int indent_of(int kind);
bool maths_row(expr_t *x, int at, int len, bool first, int mark);
void draw_note(int scroll, bool cut);
void draw_note_again(void);
bool note_layout(bool sheet, bool cut);
void note_free(void);
int note_max(void);
int note_y(int at);
int note_byte(int scroll);
bool note_again(bool sheet, bool cut, int *scroll);
void note_to_hit(int maxs);
bool note_find(char const *w, int type, bool all, int from, void (*behind)(void));

//--- notepage.c: only for a subject's note (nt.on), so its part is open
bool maths_rows(expr_t *x, int at, int len, int mark);      /* takes x */
void line_up(void);
int stop_at(int y, int d);
int page_end(int scroll);
