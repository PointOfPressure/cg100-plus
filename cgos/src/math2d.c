/* CG100+: 2D maths input, laid out like Calculate's Math I/O on OS 02.20.

   Geometry measured on the emulator and checked pixel for pixel with the
   reference model ~/dev/cg100/emu/layout2d.py (laptop):
   - big maths cells 24 x 24 (advance 18), small cells 16 x 18 for exponents;
   - fraction (top T = L - 14): numerator at T + 1, 2 px bar at T + 25 from
     x + 1, as wide as the wider part + 7, denominator at T + 30; parts centred;
   - square root: radical bitmap at x, rows L-5..L+21, bar from x + 12 to
     x + 15 + argument width + 3, argument at x + 15;
   - power: exponent in the small font at x + 1, L - 6;
   - empty slot: 16 x 20 outline at (x + 1, L + 1); small: 10 x 14 at (x, L + 1).
   Stacking of tall lines and some spacing inside nested templates are still
   approximations (see CG100-KNOWLEDGE.md section 22). */
#include "math2d.h"
#include "tex.h"
#include "printed.h"
#include "rfont.h"
#include "theme.h"
#include "os.h"
#include "osfont.h"
#include "lang.h"
#include "caret.h"
#include "catalog.h"
#include "fn_prep.h"
#include "fn_fnmem.h"

#include <stdlib.h>
#include <string.h>
#include <stdio.h>

#define BIG_ADV   18
#define SMALL_ADV 12
#define AXIS      15      /* fraction top to the main line of the text around it */

/* Radical sign of height H (rows from the top of its bar): a 2-row bar, a
   3 px stroke whose left column runs straight from 12.5 down to 7.5,
   col = floor(12.5 - 5 r / (H - 1)), and a fixed tick 10..3 rows above the
   bottom. Fitted to the OS's sign at heights 27, 31 and 35 (all rows exact). */
static uint16_t const radical_tick[8] = {
    0x0600, 0x0e00, 0x1f00, 0x3700, 0x2380, 0x0380, 0x0180, 0x0100 };

//--- Pixels -----------------------------------------------------------------

#define OS_BLUE 0x001f            /* Calculate's brackets in the input line */
#define BRACE_UP   0              /* LST1: a tall brace's first and last row against its contents' */
#define BRACE_DOWN 0

/* Tokens: Casio-coded text drawn character by character */
static char const *const tokens[TOK_COUNT_ - TOK_BASE] = {
    [TOK_SIN - TOK_BASE]  = "sin(",          [TOK_COS - TOK_BASE]  = "cos(",
    [TOK_TAN - TOK_BASE]  = "tan(",          [TOK_ASIN - TOK_BASE] = "sin\xE5\xCA(",
    [TOK_ACOS - TOK_BASE] = "cos\xE5\xCA(", [TOK_ATAN - TOK_BASE] = "tan\xE5\xCA(",
    [TOK_LOG - TOK_BASE]  = "log(",          [TOK_LN - TOK_BASE]   = "ln(",
    [TOK_ANS - TOK_BASE]  = "Ans",
    [TOK_LIST - TOK_BASE] = "List ",
    [TOK_FSQRT - TOK_BASE] = "\x86(",       [TOK_FEXP - TOK_BASE] = "e^(",
    [TOK_FLOGB - TOK_BASE] = "logab(",
};
static char const *const tok_ascii[TOK_COUNT_ - TOK_BASE] = {
    "sin(", "cos(", "tan(", "asin(", "acos(", "atan(", "log(", "ln(", "Ans",
    "List", "sqrt(", "e^(", "logb(",
};

/* Is it one item typed as several characters (a key's token or the
   Catalog's)? Its Casio text */
static bool is_token(uint16_t code)
{
    return code >= TOK_BASE || (code >= 0xD000 && code < 0xE000);
}

static char const *tok_text(uint16_t code)
{
    static char t[32];
    if(code >= TOK_BASE && code < TOK_COUNT_) return tokens[code - TOK_BASE];
    cat_token_text(code, t, sizeof t);
    return t;
}

/* EZ3: Settings > Lowercase Letters (CG100+ on): the letters typed with ALPHA are drawn as
   a, b, c, the way algebra is written. Only the drawing changes: the item stays the
   capital, so it is the same variable as before (stored values, solve(, the CAS, the
   files, the history all see A). Kept capital: X, E, I and R, whose small letters are
   other keys' characters on Casio (x, the constant e, the imaginary i, polar r), and
   the capitals of words (Mat A, Vct B, "Root found", "Not Found"). */
bool m2_lower;
static bool low_ascii(expr_t const *e, int i)
{
    return i >= 0 && i < e->n && e->it[i].kind == IT_CHAR && e->it[i].code >= 'a' && e->it[i].code <= 'z';
}
static uint16_t code_at(expr_t const *e, int i) { return i >= 0 && i < e->n && e->it[i].kind == IT_CHAR ? e->it[i].code : 0; }
int m2_shown_letter(int c)
{
    if(!m2_lower || !os_extras || c < 'A' || c > 'Z' || c == 'X' || c == 'E' || c == 'I' || c == 'R') return c;
    return c + 32;
}
/* V210CASUI: a letter or a digit of a name, as the name has it; 0: something else */
static char name_char(uint16_t k)
{
    return k == 0x90 ? 'x' : k == 0x7F50 ? 'i' : k >= 'A' && k <= 'Z' ? (char)(k + 32) : k == 'e' || k == 'r' || (k >= '0' && k <= '9') ? (char)k : 0;
}
static uint16_t spelled(expr_t const *e, int i)
{
    char t[31];
    int s = i, n = 0;
    if(!name_char(code_at(e, i))) return 0;
    while(s > 0 && name_char(code_at(e, s - 1))) s--;
    while(n < 30 && (t[n] = name_char(code_at(e, s + n))) != 0) n++;
    return n >= 4 && i - s < n && cas_spelled(t, n) >> (i - s) & 1 ? (uint8_t)t[i - s] : 0;
}
bool m2_prob;                           /* a form's answer: P(3<X<12) is a probability, not p times that; and H0: p=1/7 */
bool m2_spelled(expr_t const *e, int i) { return m2_sum_letter && spelled(e, i); }
static bool in_prob(expr_t const *e, int i)          /* A and B of P(A|B') */
{
    for(int deep = 0; i-- > 0; ) {
        int const c = code_at(e, i);
        if(c == ')') deep++;
        else if(c == '(' && !deep--) return i && code_at(e, i - 1) == 'P';
    }
    return false;
}
uint16_t m2_shown_code(expr_t const *e, int i)
{
    uint16_t k = e->it[i].code;
    if(m2_sum_letter && (k = spelled(e, i)) != 0) return k;
    k = e->it[i].code;
    if(k == 0x7F50 && low_ascii(e, i + 1) && (low_ascii(e, i - 1) || (low_ascii(e, i + 2) && low_ascii(e, i + 3)))) return 'i';     /* V210CAS: in a command's name it is a letter: eigenvalues( */
    if(m2_shown_letter(k) == k || (m2_prob && (in_prob(e, i) || (k == 'P' && code_at(e, i + 1) == '(')
       || (k == 'H' && (code_at(e, i + 1) == '0' || code_at(e, i + 1) == '1') && code_at(e, i + 2) == ':')))) return k;
    /* a word: a small letter before it, or one after it that is not the constant e or polar r on its own */
    uint16_t n1 = code_at(e, i + 1);
    if(low_ascii(e, i - 1)) return k;
    if(low_ascii(e, i + 1) && ((n1 != 'e' && n1 != 'r') || low_ascii(e, i + 2))) return k;
    /* V210CASUI: P= and a matrix, one of several in an answer (A=PDP\xE5\xCA under it) */
    if(n1 == '=' && i + 2 < e->n && e->it[i + 2].kind == IT_GRID && (i ? code_at(e, i - 1) == ' ' : i + 3 < e->n)) return k;
    /* the matrix or vector after Mat or Vct */
    if(code_at(e, i - 1) == ' ' && code_at(e, i - 2) == 't'
       && ((code_at(e, i - 3) == 'a' && code_at(e, i - 4) == 'M') || (code_at(e, i - 3) == 'c' && code_at(e, i - 4) == 'V')))
        return k;
    return k + 32;
}
/* (in the core: the symbolic maths and the Working ask for it too, and opened the graphs' part, 300 KB, for that) */
void shown_letters(expr_t *e)
{
    if(!e) return;
    uint16_t was = 0;                   /* (a letter is changed after the next one is read: AD is a and d, not a word's D) */
    for(int i = 0; i < e->n; i++) {
        item_t *t = &e->it[i];
        uint16_t k = t->kind == IT_CHAR ? m2_shown_code(e, i) : 0;
        if(was) t[-1].code = was;
        was = k;
        shown_letters(t->a); shown_letters(t->b); shown_letters(t->c); shown_letters(t->d);
    }
    if(was) e->it[e->n - 1].code = was;
}

static uint16_t ink = OS_BLACK;   /* colour of the text being drawn */
static bool blue_brackets;        /* drawing the input line */
static int bracket_depth;         /* HIST1 (measured): nested brackets are blue, red, green, magenta, black by depth, then round again */

#ifdef M2_HOST
extern uint8_t const *m2_os;      /* host test: the OS image, file offset = address - 0x80000000 */
static inline uint8_t const *rom_at(uint32_t a) { return m2_os + (os_rom(a) - 0x80000000u); }
#else
static inline uint8_t const *rom_at(uint32_t a) { return (uint8_t const *)os_rom(a); }
#endif

static int glyph(int x, int y, uint16_t code, int small);
static void grid_size(item_t const *it, int *w, int *up, int *down, bool *flat, int *l0);

static int clip0 = -1000, clip1 = 1000;   /* rows that may be drawn (and in the frame) */
static int clipx0 = -1000, clipx1 = 1000; /* columns */
int m2_cursor_x;                          /* x where the cursor was last drawn */
int m2_last_start = 9999;                 /* ARR1: see math2d.h */
bool m2_ins;                              /* ARR1: INS armed: the cursor is drawn as "|>" over the next item */
bool m2_whole_chars;                      /* a character cut by the x clip is not drawn */
bool m2_no_box;                           /* BASEN1: an empty line is drawn without the empty box */
expr_t const *m2_sel_e;                   /* KEYS1: the CLIP highlight (math2d.h) */
int m2_sel_a, m2_sel_b;
static uint32_t const over_cursor[22] = {0x78000000,0x78000000,0x78000000,0x78000000,0x78200000,
    0x78300000,0x78380000,0x783c0000,0x783e0000,0x7fff0000,0x7fff8000,0x7fff8000,0x7fff0000,
    0x783e0000,0x783c0000,0x78380000,0x78300000,0x78200000,0x78000000,0x78000000,0x78000000,0x78000000};

void m2_clip(int y0, int y1) { clip0 = bar_open_to && y0 <= 27 && y0 >= 0 ? 0 : y0; clip1 = y1; }    /* (V220TOPBAR) */
void m2_clip_x(int x0, int x1) { clipx0 = x0; clipx1 = x1; }
void m2_clip_get(int *y0, int *y1, int *x0, int *x1) { *y0 = clip0; *y1 = clip1; *x0 = clipx0; *x1 = clipx1; }

static void px(int x, int y)
{
    if(y < clip0 || y > clip1 || x < clipx0 || x > clipx1) return;
    if(x < 0 || x >= FR_W || y < 0 || y >= FR_H) return;   /* frame coordinates */
    x += FR_X; y += FR_Y;
    if((unsigned)x < DWIDTH && (unsigned)y < DHEIGHT)
        gint_vram[DWIDTH * y + x] = ink;
}

/* V210FONTS: smooth letters (rfont_cell.h) in CASIO's cells. Where a cell is, what is measured, the cursor: all as with CASIO's; only the pictures are
   others, each over the middle of the one it takes the place of. m2_smooth() (readtext.c) says so, for the place that is drawn (osfont.h) */
bool m2_smooth(void) __attribute__((weak));     /* (harnesses build without readtext.c) */
bool rfont_b(uint16_t code, int x, int y, uint16_t color, rf_clip_t const *clip, rf_glyph_t *g) __attribute__((weak));
bool rfont_m(uint16_t code, int x, int y, uint16_t color, rf_clip_t const *clip, rf_glyph_t *g) __attribute__((weak));
void rfont_sign(int sign, int x, int y, uint8_t const *row, int n, uint16_t color, rf_clip_t const *clip) __attribute__((weak));
#define SMOOTH_ON() (m2_smooth && m2_smooth())
static bool lit_pass;                   /* the lit run is drawn once more, in white: brackets too */
static rf_clip_t smooth_clip(void)
{
    rf_clip_t k = { (int16_t)(clipx0 > 0 ? clipx0 : 0), (int16_t)(clip0 > 0 ? clip0 : 0), (int16_t)(clipx1 < FR_W ? clipx1 : FR_W - 1), (int16_t)(clip1 < FR_H ? clip1 : FR_H - 1) };
    k.x0 += FR_X; k.x1 += FR_X; k.y0 += FR_Y; k.y1 += FR_Y;
    if(k.x0 < 0) k.x0 = 0;
    if(k.y0 < 0) k.y0 = 0;
    if(k.x1 >= DWIDTH) k.x1 = DWIDTH - 1;
    if(k.y1 >= DHEIGHT) k.y1 = DHEIGHT - 1;
    return k;
}
/* a sign from row y on, H rows high. above, below: its own rows before the first and after the last that are repeated (-1: it has 2 mid + 1 rows, and
   what is between its ends is its middle one); over: how many more there are after row above */
static void smooth_sign(int sign, int x, int y, int H, int rows, int above, int below, int over)
{
    uint8_t row[DHEIGHT];
    rf_clip_t const k = smooth_clip();
    int const y0 = y + FR_Y < k.y0 ? k.y0 - y - FR_Y : 0, n = (y + FR_Y + H - 1 > k.y1 ? k.y1 - y - FR_Y + 1 : H) - y0;
    for(int i = 0; i < n; i++) {
        int const r = i + y0, up = H - 1 - r;
        row[i] = (uint8_t)(above < 0 ? r <= up ? (r < rows / 2 ? r : rows / 2) : up < rows / 2 ? rows - 1 - up : rows / 2 :
                           r < above ? r : r < above + over ? above : r - over < below ? r - over : r < H - (rows - below) ? below : rows - (H - r));
    }
    if(n > 0) rfont_sign(sign, x + FR_X, y + FR_Y + y0, row, n, ink, &k);
}
/* a pixel k / 16 of the ink's */
static void px_part(int x, int y, int k)
{
    if(k <= 0 || y < clip0 || y > clip1 || x < clipx0 || x > clipx1 || x < 0 || x >= FR_W || y < 0 || y >= FR_H) return;
    x += FR_X; y += FR_Y;
    if((unsigned)x >= DWIDTH || (unsigned)y >= DHEIGHT) return;
    uint16_t *const p = gint_vram + DWIDTH * y + x;
    *p = k >= 16 ? ink : theme_blend(ink, *p, 2 * k);
}
static void smooth_radical(int x, int top, int H)
{
    for(int r = 0; r < H; r++) {            /* its stroke, 2 1/2 wide, in sixteenths */
        int const a = 16 * x + 205 - 80 * r / (H > 1 ? H - 1 : 1), b = a + 40;
        for(int c = a >> 4; c <= (b - 1) >> 4; c++) px_part(c, top + r, (b < 16 * c + 16 ? b : 16 * c + 16) - (a > 16 * c ? a : 16 * c));
    }
    smooth_sign(RS_TICK, x, top + H - 10, 8, 8, 8, 8, 0);
}

static void hline(int x0, int x1, int y) { for(int x = x0; x <= x1; x++) px(x, y); }
static void vline(int x, int y0, int y1) { for(int y = y0; y <= y1; y++) px(x, y); }

static void outline(int x, int y, int w, int h)
{
    hline(x, x + w - 1, y); hline(x, x + w - 1, y + h - 1);
    vline(x, y, y + h - 1); vline(x + w - 1, y, y + h - 1);
}

static void glyph1(int x, int y, uint16_t code, int small);

/* V210TYPESET: what maths is drawn with, in one table: a letter's picture, the big signs, the brackets round something tall, and how letters stand beside
   each other. Calculate and the apps have Casio's (its cells and nothing else); a note has notes_face (m2_face). Other letters for the notes are
   another table: nothing below asks which one it is. (V210TEX: TeX's letters came to be no table here: they are slanted, lean over what is next to them, and
   stand by TeX's rules, not in Casio's cells. tex.c sets them; this is what a note has in Casio's letters) */
typedef struct { uint8_t const *bits; uint8_t rows, bytes, dy; } pic_t;     /* bytes a row (2 or 3), its first row dy below the line's top */
typedef struct {
    uint32_t const *row;                    /* the leftmost column is bit wide - 1 */
    uint8_t rows, wide, x0, ink;            /* the columns that have ink: x0 and ink - 1 more */
    uint8_t up;                             /* rows above the line's top */
} sign_t;
typedef struct {
    bool (*pic)(uint16_t code, int small, pic_t *p);        /* false: it has none */
    void (*bracket)(int x, bool open, bool small);          /* rows stretch_top to stretch_bot */
    uint8_t in[2][2];                                       /* the column of its ink: ( and ), large and small */
    sign_t integral[2], sum[2], prod[2];                    /* beside large letters and beside small ones */
    uint8_t gap[2];                                         /* 0: every letter has Casio's cell. Else each is as wide as its ink, this far apart */
} face_t;
static face_t const *face;                  /* (casio_face) */
static void tall_brace(int x, int top, int bot, int L, bool open);

/* Stretched brackets (measured on OS 02.20, e.g. ln(e¹), cos(π/6)): a 3 px
   stroke from the line's top row to its bottom row; 7-row caps. Columns
   relative to the pen: "(" caps 10-11, 9-11, 8-10, 7-9, 7-9, 6-8, 6-8, then
   5-7; ")" mirrored: 4-5, 4-6, 5-7, 6-8, 6-8, 7-9, 7-9, then 8-10. */
static int stretch_top = -1000, stretch_bot;  /* rows; stretch_top -1000: normal glyph (a row scrolled up starts above 0) */

static void hline(int x0, int x1, int y);
static void stretched(int x, bool open)
{
    static int8_t const capl[7][2] = {{10,11},{9,11},{8,10},{7,9},{7,9},{6,8},{6,8}};
    static int8_t const capr[7][2] = {{4,5},{4,6},{5,7},{6,8},{6,8},{7,9},{7,9}};
    int8_t const (*cap)[2] = open ? capl : capr;
    int mid0 = open ? 5 : 8;
    for(int y = stretch_top; y <= stretch_bot; y++) {
        int k = y - stretch_top, kb = stretch_bot - y;
        int r = k < kb ? k : kb;
        if(r < 7) hline(x + cap[r][0], x + cap[r][1], y);
        else hline(x + mid0, x + mid0 + 2, y);
    }
}

/* ... in the small font (measured, 2^((1/2)²)): a 2 px stroke, 5-row caps */
static void stretched_small(int x, bool open)
{
    static int8_t const cap[6][2] = { {4,5}, {3,5}, {3,4}, {2,3}, {2,3}, {1,2} };
    for(int y = stretch_top; y <= stretch_bot; y++) {
        int k = y - stretch_top, kb = stretch_bot - y, r = k < kb ? k : kb;
        if(r > 5) r = 5;
        if(open) hline(x + cap[r][0], x + cap[r][1], y);
        else hline(x + 7 - cap[r][1], x + 7 - cap[r][0], y);
    }
}

static void casio_bracket(int x, bool open, bool small)
{
    if(SMOOTH_ON()) { smooth_sign((small ? RS_OPEN_S : RS_OPEN) + !open, x, stretch_top, stretch_bot - stretch_top + 1, small ? 15 : 21, -1, 0, 0); return; }
    if(small) stretched_small(x, open); else stretched(x, open);
}

/* V110AUDITGRAPH (measured, 5^(2c2) for every character c): in an exponent the OS spaces the characters by their
   widths; digits, brackets, the point and the (-) sign keep the 12 px cell. A line of CG100+'s that is small as a whole
   (Working's) keeps the cell for all of them. "small" is 2 for the first, 1 for the second. */
static int char_small(expr_t const *e)
{
    if(!e->small) return 0;
    while(e->parent) e = e->parent;
    return e->small ? 1 : 2;
}
static int small_cell(uint16_t code, int *dx)       /* its advance, and where it starts in the cell */
{
    static struct { uint16_t code; int8_t dx, adv; } const odd[] = {
        { 0xA9, -2, 9 }, { ',', -3, 6 }, { ':', -3, 7 }, { 'l', -3, 7 }, { 'i', -2, 8 }, { 't', -2, 9 }, { 'r', -2, 9 },
        { 'I', -2, 8 }, { 'J', -1, 9 }, { 'O', -1, 11 }, { 'Q', -1, 11 }, { 'M', 0, 12 }, { 'W', 0, 12 }, { 0x90, -1, 11 },
        { 0x8C, -1, 9 }, { '[', -1, 12 }, { 0xE64F, -1, 11 }, { 0xE647, -1, 10 }, { '+', -1, 10 }, { '-', -1, 10 },
        { 0xB9, -1, 10 }, { '=', -1, 10 }, { 0xE5CA, -1, 12 },
        { 0xE6F4, 0, 13 }, { 0xE6F5, 0, 8 }, { 0x7F54, 0, 11 } };
    *dx = 0;
    for(unsigned k = 0; k < sizeof odd / sizeof *odd; k++)
        if(odd[k].code == code) { *dx = odd[k].dx; return odd[k].adv; }
    if((code >= 'A' && code <= 'Z') || (code >= 'a' && code <= 'z')) { *dx = -1; return 10; }
    return SMALL_ADV;
}

/* V110KEYS (measured): a bracket scrolled out of view still counts for the colours of the others */
static void bracket_skip(uint16_t code)
{
    if(!blue_brackets) return;
    if(code == '(') bracket_depth++;
    if(code == ')' && bracket_depth > 0) bracket_depth--;
}

bool m2_value_line;                     /* V110KEYS: math2d.h */
bool set_x10_sci(void) __attribute__((weak));   /* (harnesses build without settings.c) */
/* A character or token; brackets turn blue in the input line */
static int ink_of(uint16_t code, int small, int *x0);
static int code_width(uint16_t code, int small);
static int close_adv(uint16_t code, int small);
static int glyph(int x, int y, uint16_t code, int small)
{
    if(face->gap[0]) {                  /* V210TYPESET */
        unsigned char one[3] = { (unsigned char)(code < 0x100 ? code : code >> 8), (unsigned char)(code < 0x100 ? 0 : code), 0 };
        int const x1 = x;
        int len, x0;
        for(unsigned char const *t = is_token(code) ? (unsigned char const *)tok_text(code) : one; *t; t += len) {
            math_cell(t, &len);
            uint16_t const ch = len == 2 ? (uint16_t)(t[0] << 8 | t[1]) : t[0];
            int const w = ink_of(ch, small, &x0);
            if(stretch_top > -1000 && (ch == '(' || ch == ')')) x0 = face->in[small != 0][ch == ')'];
            glyph1(x - x0, y, ch, small);
            x += w + face->gap[small != 0];
        }
        return x - x1;
    }
    int adv = small ? SMALL_ADV : BIG_ADV, dx = 0;
    if(code == 0x0F) {                  /* EZ1: the ᴇ mark is drawn as the small ×10 (×10 Key: Sci Notation) */
        bool typed = !small && blue_brackets && !m2_value_line && !(set_x10_sci && set_x10_sci());
        /* V110KEYS (measured): in a typed line it is the ×10 of 2×10□; with ×10 Key on (2) Sci Notation the thin one */
        glyph1(x, y, typed ? 0xE6F4 : 0xE6FB, small);
        glyph1(x + adv, y, typed ? 0xE6F5 : 0xB5, small);
        return 2 * adv;
    }
    if(code == 0xB8 && !small) {        /* V110AUDITMATHS: the x-th root sign of a one-line field: a raised x, then the root (measured) */
        glyph1(x, y, 0xE5DD, false);
        glyph1(x + BIG_ADV, y, 0x86, false);
        return 2 * BIG_ADV;
    }
    if(is_token(code)) {
        unsigned char const *t = (unsigned char const *)tok_text(code);
        int x0 = x, len, n = 0, ink0 = 0, sum = 0, right = 0, a;
        /* V210FONTS: a name's letters, whose widths differ more than CASIO's do: the first and the last in their cells, even gaps between them */
        bool const even = small != 2 && (!m2_whole_chars || (x >= clipx0 && x + code_width(code, small) - 1 <= clipx1)) && t[0] >= 'A' && t[0] <= 'z' && t[1] >= 'A' && t[1] <= 'z' && SMOOTH_ON();
        if(even) for(; t[n] >= 'A' && t[n] <= 'z'; n++) { int const w = ink_of(t[n], small, &a); if(!n) ink0 = a; right = n * adv + a + w; sum += w; }
        for(int k = 0, at = x + ink0, w, gaps = right - ink0 - sum; k < n; k++, t++, x += adv) {
            w = ink_of(*t, small, &a);
            glyph1(at - a, y, *t, small);
            int const g = gaps / (n - 1 - k > 0 ? n - 1 - k : 1);
            at += w + g;
            gaps -= g;
        }
        while(*t) {
            math_cell(t, &len);
            uint16_t ch = len == 2 ? (t[0] << 8 | t[1]) : t[0];
            if(small == 2) adv = small_cell(ch, &dx);
            /* V110KEYS (measured): of a name partly out of view the letters in view are drawn */
            if(!m2_whole_chars || (x >= clipx0 && x + adv - 1 <= clipx1 && x <= m2_last_start)) glyph1(x + dx, y, ch, small);
            else bracket_skip(ch);
            x += adv;
            t += len;
        }
        return x - x0;
    }
    if(small == 2) adv = small_cell(code, &dx);
    glyph1(x + dx, y, code, small);
    return adv;
}

static int code_width(uint16_t code, int small)
{
    int adv = small ? SMALL_ADV : BIG_ADV, dx;
    if(face->gap[0]) {
        if(!is_token(code)) return close_adv(code, small);
        int w = 0, len;
        for(unsigned char const *t = (unsigned char const *)tok_text(code); *t; t += len) { math_cell(t, &len); w += close_adv(len == 2 ? (uint16_t)(t[0] << 8 | t[1]) : t[0], small); }
        return w;
    }
    if(code == 0x0F) return 2 * adv;    /* EZ1: drawn as ×10 */
    if(code == 0xB8 && !small) return 2 * adv;
    if(!is_token(code))
        return small == 2 ? small_cell(code, &dx) : adv;
    int w = 0, len;
    for(unsigned char const *t = (unsigned char const *)tok_text(code); *t; t += len) {
        math_cell(t, &len);
        w += small == 2 ? small_cell(len == 2 ? t[0] << 8 | t[1] : t[0], &dx) : adv;
    }
    return w;
}

/* Casio's letters: its two maths fonts, in the OS's flash (they lie in one block, os_rom), and what the small one has no picture of */
static bool casio_pic(uint16_t code, int small, pic_t *p)
{
    if(!small) {
        unsigned char const s[3] = { (unsigned char)(code < 0x100 ? code : code >> 8), (unsigned char)(code < 0x100 ? 0 : code), 0 };
        int len, cell = math_cell(s, &len);
        if(cell < 0) return false;
        *p = (pic_t){ rom_at(0x8049b184u + 72 * cell), 24, 3, 0 };
        return true;
    }
    if(code == 0xE6F4 || code == 0xE6F5 || code == 0x7F54 || (code == 0x7F50 && small == 2)) {
        /* V110AUDITGRAPH (measured): the small font has no ×10 (5^(2×10³) showed 5^2 3), no italic i and no polar mark;
           cut from the OS: 13 rows from the line's second */
        static uint8_t const cut[4][26] = {
            { 0x0,0x0,0x0,0x0,0x0,0x0,0x0,0x18,0x0,0x38,0x0,0x38,0x0,0x18,0x36,0x18,0x3e,0x18,0x1c,0x18,0x3e,0x18,0x36,0x18,0x0,0x18 },
            { 0x0,0x0,0x0,0x0,0x0,0x0,0x38,0x0,0x7c,0x0,0x6c,0x0,0x6c,0x0,0x6c,0x0,0x6c,0x0,0x6c,0x0,0x6c,0x0,0x7c,0x0,0x38,0x0 },
            { 0x7,0x0,0x7,0x0,0x7,0x0,0x0,0x0,0x3e,0x0,0x3e,0x0,0xe,0x0,0x1c,0x0,0x1c,0x0,0x3b,0x0,0x3f,0x0,0x3e,0x0,0x1c,0x0 },
            { 0x0,0x0,0x3,0x0,0x7,0x0,0x6,0x0,0xe,0x0,0x1c,0x0,0x18,0x0,0x38,0x0,0x30,0x0,0x70,0x0,0x60,0x0,0xff,0x80,0xff,0x80 } };
        *p = (pic_t){ cut[code == 0xE6F4 ? 0 : code == 0xE6F5 ? 1 : code == 0x7F50 ? 2 : 3], 13, 2, 1 };
        return true;
    }
    if(code == 0x7F53) {                    /* V210CASUI: nor an infinity (an integral's limit) */
        static uint8_t const inf[12] = { 0x71,0xc0,0xdb,0x60,0xce,0x60,0xce,0x60,0xdb,0x60,0x71,0xc0 };
        *p = (pic_t){ inf, 6, 2, 6 };
        return true;
    }
    /* one-byte codes, then the E5 and E6 pages (cells 217.., 471..: theta, pi in an exponent). It has no 7F page: i (7F 50) of a small line is drawn
       as the plain i */
    if(code == 0x7F50) code = 'i';
    if(code >> 8 == 0xE5) code = 217 + (code & 0xFF);
    else if(code >> 8 == 0xE6) code = 471 + (code & 0xFF);
    else if(code > 0xD8) return false;
    *p = (pic_t){ rom_at(0x804ae804u + 36 * code), 18, 2, 0 };
    return true;
}

static uint32_t const integral_sign[47] = {0x00030,0x000fc,0x000cc,0x001ce,0x001ce,0x001ce,
    0x001c0,0x003c0,0x003c0,0x003c0,0x003c0,0x003c0,0x003c0,0x003c0,0x003c0,0x003c0,0x003c0,
    0x003c0,0x003c0,0x003c0,0x003c0,0x003c0,0x003c0,0x007c0,0x00780,0x00780,0x00780,0x00780,
    0x00780,0x00780,0x00780,0x00780,0x00780,0x00780,0x00780,0x00780,0x00780,0x00780,0x00780,
    0x00780,0x00700,0x0e700,0x0e700,0x0e700,0x06600,0x07e00,0x01800};
/* Σ (measured): from x + 1, rows L-4..L+23; the rest: sum_geom(). Π (V210CASUI) in the same place: a bar over two feet, each with its serif */
static uint32_t const sigma_sign[28] = {0x0ffffff8,0x0ffffff8,0x07c00038,0x03e00018,0x01f00018,
    0x00f80018,0x007c0000,0x003e0000,0x001f0000,0x000f8000,0x0007c000,0x0003e000,0x0001f000,
    0x0000f800,0x0000f800,0x0001f000,0x0003e000,0x0007c000,0x000f8000,0x001f0000,0x003e0000,
    0x007c0000,0x00f80018,0x01f00018,0x03e00018,0x07c00038,0x0ffffff8,0x0ffffff8};
static uint32_t const pi_sign[28] = {0x0ffffff8,0x0ffffff8,0x03e003e0,0x03e003e0,0x01c001c0,
    0x01c001c0,0x01c001c0,0x01c001c0,0x01c001c0,0x01c001c0,
    0x01c001c0,0x01c001c0,0x01c001c0,0x01c001c0,0x01c001c0,
    0x01c001c0,0x01c001c0,0x01c001c0,0x01c001c0,0x01c001c0,
    0x01c001c0,0x01c001c0,0x01c001c0,0x01c001c0,0x01c001c0,
    0x01c001c0,0x0fe003f8,0x0fe003f8};
/* ... beside small letters */
static uint32_t const integral_small[28] = {0x1c,0x36,0x36,0x30,0x30,0x30,0x30,0x30,0x30,0x30,0x30,0x30,0x30,0x30,0x60,0x60,0x60,0x60,0x60,0x60,0x60,0x60,0x60,0x60,0x60,0x360,0x360,0x1c0};
static uint32_t const sigma_small[19] = {0xfffe,0xfffe,0x7006,0x3806,0x1c00,0xe00,0x700,0x380,0x1c0,0xe0,0x1c0,0x380,0x700,0xe00,0x1c00,0x3806,0x7006,0xfffe,0xfffe};
static uint32_t const pi_small[19] = {0xfffe,0xfffe,0x3018,0x3018,0x3018,0x3018,0x3018,0x3018,0x3018,0x3018,0x3018,0x3018,0x3018,0x3018,0x3018,0x3018,0x3018,0x3c1e,0x3c1e};
#define CASIO_LOOK .pic = casio_pic, .bracket = casio_bracket, .in = { { 5, 4 }, { 1, 2 } }, \
    .integral = { { integral_sign, 47, 18, 2, 15, 15 }, { integral_small, 28, 10, 0, 9, 6 } }, \
    .sum = { { sigma_sign, 28, 32, 4, 25, 4 }, { sigma_small, 19, 16, 0, 15, 2 } }, .prod = { { pi_sign, 28, 32, 4, 25, 4 }, { pi_small, 19, 16, 0, 15, 2 } }
static face_t const casio_face = { CASIO_LOOK };
static face_t const notes_face = { CASIO_LOOK, .gap = { 3, 2 } };       /* (the same letters, set closer: "ln(x)", not "l n ( x )") */
static face_t const *face = &casio_face;

/* a letter in a face without cells: where its ink begins, and how wide it is. Kept: a page measures and draws the same few again and again */
static int ink_look(uint16_t code, int small, int *x0, int look)       /* look: 1 smooth, 0 CASIO's, -1 as this place's */
{
    static struct { uint16_t code; uint8_t small; int8_t x0; uint8_t w; } kept[128];
    small = small != 0;
    unsigned h = (code ^ code >> 6 ^ (unsigned)small << 5) % 64;
    if(look >= 0 ? look : SMOOTH_ON()) {    /* V210FONTS: its own picture's, about the middle of CASIO's */
        h += 64;
        if(kept[h].code != code || kept[h].small != small + 2) {
            rf_glyph_t g;
            if(!(small ? rfont_m : rfont_b)(code, 0, 0, 0, NULL, &g)) goto casio;
            pic_t p;
            uint32_t all = 0;
            if(casio_pic(code, small, &p)) for(int i = 0; i < p.rows * p.bytes; i++) all |= (uint32_t)p.bits[i] << (24 - 8 * (i % p.bytes));
            int a = 0, b = (small ? SMALL_ADV - 2 : BIG_ADV);
            if(all) { b = 31; while(!(all >> (31 - a) & 1)) a++; while(!(all >> (31 - b) & 1)) b--; }
            kept[h].code = code; kept[h].small = (uint8_t)(small + 2); kept[h].w = g.w;
            kept[h].x0 = (int8_t)((a + b + 1 - g.w) >> 1);
        }
        *x0 = kept[h].x0;
        return kept[h].w ? kept[h].w : small ? 3 : 4;
    }
casio:
    h %= 64;
    if(kept[h].code != code || kept[h].small != small) {
        pic_t p;
        uint32_t all = 0;
        if(face->pic(code, small, &p)) for(int i = 0; i < p.rows * p.bytes; i++) all |= (uint32_t)p.bits[i] << (24 - 8 * (i % p.bytes));
        kept[h].code = code; kept[h].small = (uint8_t)small;
        kept[h].x0 = kept[h].w = 0;
        if(all) { int a = 0, b = 31; while(!(all >> (31 - a) & 1)) a++; while(!(all >> (31 - b) & 1)) b--; kept[h].x0 = (int8_t)a; kept[h].w = (uint8_t)(b - a + 1); }
    }
    *x0 = kept[h].x0;
    if(!kept[h].w) return small ? 3 : 4;    /* (a space) */
    return kept[h].w;
}
static int ink_of(uint16_t code, int small, int *x0) { return ink_look(code, small, x0, -1); }
int m2_smooth_x(uint16_t code) { int x0; ink_look(code, 0, &x0, 1); return x0; }
static int close_adv(uint16_t code, int small) { int x0; return ink_of(code, small, &x0) + face->gap[small != 0]; }
bool m2_notes_face(bool on) { bool const was = face == &notes_face; face = on ? &notes_face : &casio_face; return was; }

#ifdef M2_HOST
extern __attribute__((weak)) int sim_casio; extern __attribute__((weak)) void sim_casio_log(char const *what, int x, int y, char const *s);      /* sim.c: SIM_CASIOLOG */
bool m2_look;
uint16_t m2_blank;                      /* V210NSEARCH: the last sign that its font has no picture for (tools/notes.py) */
static void is_blank(uint8_t const *g, int n, uint16_t code) { while(n--) if(*g++) return; if(code != ' ') m2_blank = code; }
#endif
static void glyph1(int x, int y, uint16_t code, int small)
{
    COST(COST_GLYPH);
    uint16_t saved = ink;
    if(blue_brackets && !lit_pass && (code == '(' || code == ')')) {
        static uint16_t const by_depth[5] = { OS_BLUE, 0xf800, 0x07e0, 0xf81f, 0x0000 };
        if(code == '(') bracket_depth++;
        ink = by_depth[bracket_depth > 0 ? (bracket_depth - 1) % 5 : 0];
        if(code == ')' && bracket_depth > 0) bracket_depth--;
    }
    if(stretch_top > -1000 && (code == '(' || code == ')')) {
        face->bracket(x, code == '(', small);
        ink = saved;
        return;
    }
    if(SMOOTH_ON()) {
        int x0;
        rf_glyph_t g;
        if((small ? rfont_m : rfont_b)(code, 0, 0, 0, NULL, &g)) {
            rf_clip_t const k = smooth_clip();
            ink_of(code, small, &x0);
            (small ? rfont_m : rfont_b)(code, x + x0 - g.x + FR_X, y + (small ? RF_BASE_M : RF_BASE_B) + FR_Y, ink, &k, NULL);
#ifdef M2_HOST
            if(&sim_casio && sim_casio && code != ' ') sim_casio_log("+maths", x + FR_X, y + FR_Y, (char[3]){ (char)(code > 0xff ? code >> 8 : code), (char)(code > 0xff ? code : 0), 0 });
#endif
            ink = saved;
            return;
        }
    }
    pic_t p;
    if(!face->pic(code, small, &p)) {
#ifdef M2_HOST
        m2_blank = code;
#endif
        ink = saved;
        return;
    }
#ifdef M2_HOST
    if(m2_look) is_blank(p.bits, p.rows * p.bytes, code);
#endif
#ifdef M2_HOST
    if(&sim_casio && sim_casio && code != ' ') sim_casio_log("maths", x + FR_X, y + FR_Y, (char[3]){ (char)(code > 0xff ? code >> 8 : code), (char)(code > 0xff ? code : 0), 0 });
#endif
    /* OPT1: the picture's bytes found once, and each row's bits walked only up to its last set one */
    y += p.dy;
    for(int r = 0; r < p.rows; r++, p.bits += p.bytes) {
        uint32_t b = (uint32_t)p.bits[0] << 24 | (uint32_t)p.bits[1] << 16;
        if(p.bytes > 2) b |= (uint32_t)p.bits[2] << 8;
        for(int i = 0; b; i++, b <<= 1)
            if(b & 0x80000000) px(x + i, y + r);
    }
    ink = saved;
}

//--- Tree -------------------------------------------------------------------

expr_t *m2_new(expr_t *parent, int parent_item, bool small)
{
    expr_t *e = calloc(1, sizeof *e);
    if(!e) return NULL;
    e->parent = parent;
    e->parent_item = parent_item;
    e->small = small;
    return e;
}

static void free_item(item_t *it)
{
    if(it->a) m2_free(it->a);
    if(it->b) m2_free(it->b);
    if(it->c) m2_free(it->c);
    if(it->d) m2_free(it->d);
    it->a = it->b = it->c = it->d = NULL;
}

/* V110DAILY: the input line the undo steps belong to (calc.c): told before AC empties it, forgotten when freed */
expr_t *m2_watch;
void (*m2_watch_clear)(expr_t *e);

void m2_clear(expr_t *e)
{
    if(e == m2_watch && e->n && m2_watch_clear) m2_watch_clear(e);
    for(int i = 0; i < e->n; i++)
        free_item(&e->it[i]);
    e->n = 0;
}

void m2_free(expr_t *e)
{
    if(!e) return;
    if(e == m2_watch) m2_watch = NULL;
    m2_clear(e);
    free(e->it);
    free(e);
}

bool m2_empty(expr_t const *e)
{
    return e->n == 0;
}

expr_t *m2_copy(expr_t const *e, expr_t *parent, int parent_item)
{
    expr_t *d = m2_new(parent, parent_item, e->small);
    if(!d) return NULL;
    d->why = e->why;
    d->step = e->step; d->lab = e->lab; d->rule = e->rule;
    if(e->n) {
        d->it = malloc(e->n * sizeof *d->it);
        if(!d->it) { free(d); return NULL; }
        d->cap = d->n = e->n;
        for(int i = 0; i < e->n; i++) {
            d->it[i] = e->it[i];
            if(e->it[i].a) d->it[i].a = m2_copy(e->it[i].a, d, i);
            if(e->it[i].b) d->it[i].b = m2_copy(e->it[i].b, d, i);
            if(e->it[i].c) d->it[i].c = m2_copy(e->it[i].c, d, i);
            if(e->it[i].d) d->it[i].d = m2_copy(e->it[i].d, d, i);
        }
    }
    return d;
}

expr_t *m2_copy_range(expr_t const *e, int a, int b)
{
    if(a > b) { int t = a; a = b; b = t; }
    if(a < 0) a = 0;
    if(b > e->n) b = e->n;
    expr_t part = *e;               /* a view of the run, copied as a whole line */
    part.it = e->it + a;
    part.n = part.cap = b > a ? b - a : 0;
    part.parent = NULL;
    expr_t *d = m2_copy(&part, NULL, 0);
    if(d) d->small = false;
    return d;
}

/* The slots of a template, in typing order */
static int slots(item_t const *it, expr_t **s)   /* s: room for 4 */
{
    int n = 0;
    if(it->a) s[n++] = it->a;
    if(it->b) s[n++] = it->b;
    if(it->c) s[n++] = it->c;
    if(it->d) s[n++] = it->d;
    return n;
}

/* Children remember their index in the parent: fix after a shift */
static void renumber(expr_t *e, int from)
{
    for(int i = from; i < e->n; i++) {
        if(e->it[i].a) e->it[i].a->parent_item = i;
        if(e->it[i].b) e->it[i].b->parent_item = i;
        if(e->it[i].c) e->it[i].c->parent_item = i;
        if(e->it[i].d) e->it[i].d->parent_item = i;
    }
}

/* V210CASUI: the one letter an integral, a derivative or a limit is for: a letter typed there takes its place, and one LEFT or RIGHT passes it */
bool m2_sum_letter;
static bool letter_box(expr_t const *e)
{
    if(!e->parent) return false;
    item_t const *it = &e->parent->it[e->parent_item];
    return ((it->kind == IT_INTEG || it->kind == IT_DERIV) && it->d == e) || ((it->kind == IT_LIM || (it->kind == IT_SUM && m2_sum_letter)) && it->b == e);
}

expr_t *m2_own_letter(item_t const *it)
{
    return it->kind == IT_SUM || it->kind == IT_LIM ? it->b : it->kind == IT_INTEG || it->kind == IT_DERIV ? it->d : NULL;
}

static item_t *insert_item(cursor_t *c)
{
    expr_t *e = c->e;
    if(e->n == e->cap) {
        int cap = e->cap ? 2 * e->cap : 8;
        item_t *p = realloc(e->it, cap * sizeof *p);
        if(!p) return NULL;
        e->it = p;
        e->cap = cap;
    }
    memmove(&e->it[c->pos + 1], &e->it[c->pos], (e->n - c->pos) * sizeof *e->it);
    e->n++;
    memset(&e->it[c->pos], 0, sizeof *e->it);
    renumber(e, c->pos + 1);
    return &e->it[c->pos];
}

void m2_insert_char(cursor_t *c, uint16_t code)
{
    if(c->e->n == 1 && letter_box(c->e)) { m2_delete_range(c->e, 0, 1); c->pos = 0; }
    item_t *it = insert_item(c);
    if(!it) return;
    it->kind = IT_CHAR;
    it->code = code;
    c->pos++;
}

void m2_insert_string(cursor_t *c, char const *s)
{
    if(lang_cur) s = lang_words(s);     /* (V200LANGTEXT: "No Solution", a Working line) */
    while(*s) {
        int len;
        math_cell((unsigned char const *)s, &len);
        uint16_t code = (len == 2) ? (((uint8_t)s[0] << 8) | (uint8_t)s[1]) : (uint8_t)s[0];
        m2_insert_char(c, code);
        s += len;
    }
}

void m2_insert_template(cursor_t *c, int kind)
{
    int at = c->pos;
    item_t *it = insert_item(c);
    if(!it) return;
    it->kind = kind == M2_INT || kind == M2_INTLIM ? IT_INTEG : kind == M2_DIFF || kind == M2_DIFFAT ? IT_DERIV : kind == M2_PROD ? IT_SUM : kind;
    bool sm = c->e->small;
    switch(kind) {
    case M2_INTLIM:
        it->b = m2_new(c->e, at, true); it->c = m2_new(c->e, at, true); /* fall through */
    case M2_INT:
        it->a = m2_new(c->e, at, sm); it->d = m2_new(c->e, at, sm); break;
    case M2_DIFFAT:
        it->b = m2_new(c->e, at, true); /* fall through */
    case M2_DIFF:
        it->a = m2_new(c->e, at, sm); it->d = m2_new(c->e, at, sm); break;
    case IT_LIM:
        it->a = m2_new(c->e, at, sm); it->b = m2_new(c->e, at, true); it->c = m2_new(c->e, at, true); break;
    case IT_FRAC:
        it->a = m2_new(c->e, at, sm); it->b = m2_new(c->e, at, sm); break;
    case IT_SQRT:
        it->a = m2_new(c->e, at, sm); break;
    case IT_POW:
        it->a = m2_new(c->e, at, true); break;
    case IT_MIXED:
        it->a = m2_new(c->e, at, sm); it->b = m2_new(c->e, at, sm); it->c = m2_new(c->e, at, sm); break;
    case IT_NROOT:
    case IT_LOGB:
        it->a = m2_new(c->e, at, true); it->b = m2_new(c->e, at, sm); break;
    case IT_POWB:
        it->a = m2_new(c->e, at, sm); it->b = m2_new(c->e, at, true); break;
    case IT_ABS:
        it->a = m2_new(c->e, at, sm); break;
    case IT_INTEG:
        it->a = m2_new(c->e, at, sm); it->b = m2_new(c->e, at, true); it->c = m2_new(c->e, at, true); break;
    case IT_DERIV:
        it->a = m2_new(c->e, at, sm); it->b = m2_new(c->e, at, true); break;
    case M2_PROD:
        it->code = 1; /* fall through */
    case IT_SUM:
        it->a = m2_new(c->e, at, sm); it->b = m2_new(c->e, at, true);
        it->c = m2_new(c->e, at, true); it->d = m2_new(c->e, at, true); break;
    }
    c->e = it->a;
    c->pos = 0;
}

void m2_insert_frac(cursor_t *c) { m2_insert_template(c, IT_FRAC); }

//--- Matrices ----------------------------------------------------------------

expr_t *m2_grid_cell(item_t const *grid, int i) { return grid->a && i < grid->a->n ? grid->a->it[i].a : NULL; }

void m2_insert_grid(cursor_t *c, int rows, int cols)
{
    int at = c->pos;
    item_t *it = insert_item(c);
    if(!it) return;
    it->kind = IT_GRID;
    it->code = (uint16_t)(rows << 8 | cols);
    bool sm = c->e->small;
    expr_t *box = m2_new(c->e, at, sm);
    it->a = box;
    c->pos = at + 1;
    if(!box) return;
    cursor_t b = { box, 0 };
    for(int i = 0; i < rows * cols; i++) {
        item_t *cell = insert_item(&b);
        if(!cell) break;
        cell->kind = IT_CELL;
        cell->a = m2_new(box, i, sm);
        b.pos++;
    }
    if(box->n) { c->e = box->it[0].a; c->pos = 0; }
}

/* V210NOTES */
static expr_t *filled(expr_t *parent, int at, bool small, expr_t const *from)
{
    cursor_t in = { m2_new(parent, at, small), 0 };
    if(in.e && from) m2_insert_expr(&in, from);
    return in.e;
}
void m2_insert_ends(cursor_t *c, int nd, expr_t const *a, expr_t const *lo, expr_t const *hi)
{
    int at = c->pos;
    item_t *it = insert_item(c);
    if(!it) return;
    it->kind = IT_NOTE;
    it->code = (uint16_t)nd;
    if(a || nd < ND_INT) it->a = filled(c->e, at, c->e->small || nd == ND_SUB || nd == ND_LIM, a);
    if(lo) it->b = filled(c->e, at, true, lo);
    if(hi) it->c = filled(c->e, at, true, hi);
    c->pos = at + 1;
}
void m2_insert_note(cursor_t *c, int nd, expr_t const *a) { m2_insert_ends(c, nd, a, NULL, NULL); }
/* how far a subscript's line, or what stands under lim, is below the line; how wide lim is */
static int note_low(item_t const *it, expr_t const *ce) { return it->code == ND_SUB ? (ce->small ? 5 : 9) : (ce->small ? 14 : 20); }
static int lim_wide(expr_t const *ce) { return code_width('l', char_small(ce)) + code_width('i', char_small(ce)) + code_width('m', char_small(ce)); }
/* V210TYPESET: what stands round a matrix: ND_DET, ND_COL, ND_CASES, else -1: its square brackets */
static int edge_of(item_t const *it)
{
    expr_t const *in = it->a ? it->a->parent : NULL;
    if(!in || !in->parent || in->parent->it[in->parent_item].kind != IT_NOTE) return -1;
    return in->parent->it[in->parent_item].code;
}
/* the room in a matrix: Casio's (measured), or a note's small one */
typedef struct { uint8_t side, col, row, line; bool small; } gridroom_t;
static gridroom_t grid_room(item_t const *it)
{
    return face->gap[0] && it->a && it->a->small ? (gridroom_t){ edge_of(it) == ND_CASES ? 14 : 9, 13, 2, 17, true } : (gridroom_t){ 18, 21, 6, 21, false };
}

/* V110AUDITGRAPH: an item moved out of (or into) an exponent: its slots' size, as m2_insert_template gives them */
static void resize(item_t *it, bool sm)
{
    static uint8_t const always[] = { [IT_POW] = 1, [IT_NROOT] = 1, [IT_LOGB] = 1, [IT_POWB] = 2, [IT_INTEG] = 6, [IT_DERIV] = 2, [IT_SUM] = 14, [IT_LIM] = 6 };
    expr_t *s[4] = { it->a, it->b, it->c, it->d };
    if(it->kind == IT_CHAR) return;
    for(int k = 0; k < 4; k++) {
        if(!s[k]) continue;
        s[k]->small = sm || (it->kind < (int)sizeof always && always[it->kind] >> k & 1);
        for(int j = 0; j < s[k]->n; j++) resize(&s[k]->it[j], s[k]->small);
    }
}

/* The container a slot belongs to, if it is a matrix entry */
static expr_t *cell_box(expr_t const *e)
{
    return e->parent && e->parent->it[e->parent_item].kind == IT_CELL ? e->parent : NULL;
}

/* Geometry, measured on OS 02.20 (the emulator, and the manual's screen
   pictures, which match the real screen pixel for pixel): entries centred in
   columns 21 apart, the first 18 from the left, 18 after the last; rows 6
   apart. Two rows or more: the brackets run from a row above the first entry
   to the foot of the last. One flat row: the line is the entries' line and
   the brackets are the characters [ ]. */
static int grid_colw(item_t const *it, int j)
{
    int rows = it->code >> 8, cols = it->code & 255, best = 0;
    for(int i = 0; i < rows; i++) {
        int w, u, d;
        expr_t const *e = m2_grid_cell(it, i * cols + j);
        if(!e) continue;
        m2_measure(e, &w, &u, &d);
        if(w > best) best = w;
    }
    return best;
}

static void grid_row(item_t const *it, int i, int *up, int *down)
{
    int cols = it->code & 255;
    *up = 0; *down = grid_room(it).line;
    for(int j = 0; j < cols; j++) {
        expr_t const *e = m2_grid_cell(it, i * cols + j);
        if(!e) continue;
        int w, u, d;
        m2_measure(e, &w, &u, &d);
        u = m2_ink_up(e);
        if(u > *up) *up = u;
        if(d > *down) *down = d;
    }
}

/* flat: one row of plain entries. l0: the first entry's line from the item's */
static void grid_size(item_t const *it, int *w, int *up, int *down, bool *flat, int *l0)
{
    gridroom_t const m = grid_room(it);
    int const edge = edge_of(it);
    int rows = it->code >> 8, cols = it->code & 255, W = 2 * m.side + m.col * (cols - 1);
    for(int j = 0; j < cols; j++) W += grid_colw(it, j);
    if(edge == ND_CASES) W -= m.side - 3;           /* (nothing at its right) */
    int L = 0, u0 = 0, d = m.line, mid = 0, below = 0;
    for(int i = 0; i < rows; i++) {
        int u;
        if(i) L += d + m.row;
        grid_row(it, i, &u, &d);
        if(i) L += u; else u0 = u;
        if(i == (rows - 1) / 2) mid = L;
        if(i == rows / 2) below = L;
    }
    /* the line's entries: the middle row of an odd number; for an even number
       between the two middle ones, a row and a half high */
    if(!(rows & 1)) mid = (mid + below - 3) / 2;
    *w = W;
    *flat = rows == 1 && u0 == 0 && d == m.line && edge < 0;
    /* (the [ ] reach a row below the line; stacking counts it as a character) */
    if(*flat) { *up = 0; *down = m.line; *l0 = 0; return; }
    if(rows == 1) { *up = u0 + 1; *down = d; *l0 = 0; return; }
    *up = mid + u0 + 1;
    *down = L + d - mid;
    *l0 = -mid;
}

static void grid_draw(item_t const *it, int x, int L, cursor_t const *c)
{
    gridroom_t const m = grid_room(it);
    int const edge = edge_of(it);
    int rows = it->code >> 8, cols = it->code & 255, W, up, down, l0;
    bool flat;
    grid_size(it, &W, &up, &down, &flat, &l0);
    if(flat) {
        glyph(x, L, '[', m.small);
        glyph(x + W - m.side, L, ']', m.small);
    }
    else if(edge == ND_COL) {
        stretch_top = L - up; stretch_bot = L + down;
        face->bracket(x + (m.small ? 0 : 3), true, m.small);
        face->bracket(x + W - (m.small ? 8 : 17), false, m.small);
        stretch_top = -1000;
    }
    else if(edge == ND_CASES) tall_brace(x - m.small, L - up, L + down, L + (down - up) / 2 - 10, true);
    else {
        int const in = m.small ? 1 : 5, wide = m.small ? 2 : 3, hook = m.small ? 3 : 4;
        for(int k = 0; k < wide; k++) {
            vline(x + in + k, L - up, L + down);
            vline(x + W - in - 5 + (m.small ? 3 : 0) + k, L - up, L + down);
        }
        for(int k = 0; k < 2 && edge != ND_DET; k++) {
            int const a = x + in + wide, b = x + W - in - 5 + (m.small ? 3 : 0) - hook;
            hline(a, a + hook - 1, L - up + k);
            hline(a, a + hook - 1, L + down - k);
            hline(b, b + hook - 1, L - up + k);
            hline(b, b + hook - 1, L + down - k);
        }
    }
    int y = L + l0, d = m.line;
    for(int i = 0; i < rows; i++) {
        int u, nd;
        grid_row(it, i, &u, &nd);
        if(i) y += d + m.row + u;
        d = nd;
        int cx = x + m.side;
        for(int j = 0; j < cols; j++) {
            int cw = grid_colw(it, j), w, eu, ed;
            expr_t const *e = m2_grid_cell(it, i * cols + j);
            if(!e) continue;
            m2_measure(e, &w, &eu, &ed);
            m2_draw(e, cx + (edge == ND_CASES ? 0 : (cw - w) / 2), y, c);
            cx += cw + m.col;
        }
    }
}
void m2_insert_sqrt(cursor_t *c) { m2_insert_template(c, IT_SQRT); }

void m2_insert_pow(cursor_t *c, char const *exp)
{
    m2_insert_template(c, IT_POW);
    if(exp) {
        m2_insert_string(c, exp);
        m2_right(c);                       /* leave the exponent */
    }
}

/* V110AUDITGRAPH (measured): e^ and x10^ are one thing to the cursor and DEL: how many characters before the power
   at i are its own (the cursor never stops between them) */
static int pow_head(expr_t const *p, int i)
{
    if(i >= p->n || p->it[i].kind != IT_POW || i < 1 || p->it[i - 1].kind != IT_CHAR) return 0;
    if(p->it[i - 1].code == 0x65) return 1;
    return i >= 2 && p->it[i - 1].code == 0xE6F5 && p->it[i - 2].kind == IT_CHAR && p->it[i - 2].code == 0xE6F4 ? 2 : 0;
}

void m2_right(cursor_t *c)
{
    expr_t *e = c->e;
    if(e->n == 1 && letter_box(e)) c->pos = 1;
    for(int i = 1; i <= 2; i++) if(pow_head(e, c->pos + i) == i) { c->e = e->it[c->pos + i].a; c->pos = 0; return; }
    if(c->pos < e->n) {
        item_t *it = &e->it[c->pos];
        if(it->kind == IT_CHAR) c->pos++;
        else { c->e = it->kind == IT_GRID ? m2_grid_cell(it, 0) : it->a; c->pos = 0; }
        return;
    }
    if(!e->parent) return;
    expr_t *box = cell_box(e);
    if(box) {                              /* the next entry, or out of the matrix */
        if(e->parent_item + 1 < box->n) { c->e = box->it[e->parent_item + 1].a; c->pos = 0; }
        else { c->pos = box->parent_item + 1; c->e = box->parent; }
        return;
    }
    expr_t *s[4];
    int n = slots(&e->parent->it[e->parent_item], s);
    for(int i = 0; i < n - 1; i++)
        if(s[i] == e) { c->e = s[i + 1]; c->pos = 0; return; }
    c->pos = e->parent_item + 1;
    c->e = e->parent;
}

void m2_left(cursor_t *c)
{
    expr_t *e = c->e;
    if(e->n == 1 && letter_box(e)) c->pos = 0;
    if(c->pos > 0) {
        item_t *it = &e->it[c->pos - 1];
        if(it->kind == IT_CHAR) c->pos--;
        else {
            expr_t *s[4];
            int n = slots(it, s);
            c->e = it->kind == IT_GRID ? m2_grid_cell(it, it->a->n - 1) : s[n - 1];
            c->pos = c->e->n;
        }
        return;
    }
    if(!e->parent) return;
    expr_t *box = cell_box(e);
    if(box) {
        if(e->parent_item > 0) { c->e = box->it[e->parent_item - 1].a; c->pos = c->e->n; }
        else { c->pos = box->parent_item; c->e = box->parent; }
        return;
    }
    expr_t *s[4];
    int n = slots(&e->parent->it[e->parent_item], s);
    for(int i = 1; i < n; i++)
        if(s[i] == e) { c->e = s[i - 1]; c->pos = c->e->n; return; }
    c->pos = e->parent_item - pow_head(e->parent, e->parent_item);
    c->e = e->parent;
}

/* UP/DOWN move between a fraction's numerator and denominator */
static bool vertical(cursor_t *c, bool down)
{
    for(expr_t *e = c->e; e && e->parent; e = e->parent) {
        item_t *t = &e->parent->it[e->parent_item];
        expr_t *num, *den;
        if(t->kind == IT_CELL) {           /* the entry above or below */
            expr_t *box = e->parent;
            int cols = box->parent->it[box->parent_item].code & 255;
            int k = e->parent_item + (down ? cols : -cols);
            if(k < 0 || k >= box->n) continue;
            c->e = box->it[k].a;
            c->pos = (c->pos < c->e->n) ? c->pos : c->e->n;
            return true;
        }
        if(t->kind == IT_FRAC)       { num = t->a; den = t->b; }
        else if(t->kind == IT_INTEG) { num = t->c; den = t->b; }
        else if(t->kind == IT_SUM)   { num = t->d; den = (e == t->c) ? t->c : t->b; }
        else if(t->kind == IT_MIXED) { num = t->b; den = t->c; }
        else continue;
        if(e != num && e != den) continue;
        expr_t *to = down ? den : num;
        if(to == e || !to) continue;
        c->e = to;
        c->pos = (c->pos < to->n) ? c->pos : to->n;
        return true;
    }
    return false;
}

bool m2_up(cursor_t *c) { return vertical(c, false); }
bool m2_down(cursor_t *c) { return vertical(c, true); }

void m2_delete_range(expr_t *e, int a, int b)
{
    if(a > b) { int t = a; a = b; b = t; }
    if(a < 0) a = 0;
    if(b > e->n) b = e->n;
    if(b <= a) return;
    for(int k = a; k < b; k++) free_item(&e->it[k]);
    memmove(&e->it[a], &e->it[b], (e->n - b) * sizeof *e->it);
    e->n -= b - a;
    renumber(e, a);
}

void m2_delete(cursor_t *c)
{
    expr_t *e = c->e;
    if(c->pos > 0 && e->it[c->pos - 1].kind != IT_CHAR) {
        /* A template before the cursor: DEL goes into its last slot and
           deletes from the end there (measured: √25 DEL DEL gives √□) */
        m2_left(c);
        while(letter_box(c->e)) { c->pos = 0; m2_left(c); }     /* (the letter it is for is no part of what was typed last) */
        m2_delete(c);
        return;
    }
    if(c->pos > 0) {
        free_item(&e->it[c->pos - 1]);
        memmove(&e->it[c->pos - 1], &e->it[c->pos], (e->n - c->pos) * sizeof *e->it);
        e->n--;
        c->pos--;
        renumber(e, c->pos);
        return;
    }
    if(!e->parent) {
        /* the start of a line: DEL takes the character at the cursor (measured: 1+2, cursor first, DEL: +2; e^3: 3) */
        for(int i = 1; i <= 2 && i < e->n; i++)
            if(pow_head(e, i) == i) { c->e = e->it[i].a; c->pos = 0; m2_delete(c); return; }
        if(e->n > 0 && e->it[0].kind == IT_CHAR) {
            memmove(&e->it[0], &e->it[1], (e->n - 1) * sizeof *e->it);
            e->n--;
            renumber(e, 0);
        }
        return;
    }
    expr_t *box = cell_box(e);
    if(box) {
        /* a matrix: back an entry; at the first, an empty matrix goes */
        if(e->parent_item > 0) { m2_left(c); m2_delete(c); return; }
        for(int k = 0; k < box->n; k++) if(box->it[k].a->n) { m2_left(c); return; }
        cursor_t after = { box->parent, box->parent_item + 1 };
        item_t *g = &box->parent->it[box->parent_item];
        free_item(g);
        memmove(g, g + 1, (after.e->n - after.pos) * sizeof *g);
        after.e->n--;
        after.pos--;
        renumber(after.e, after.pos);
        *c = after;
        return;
    }
    /* At the start of a slot: remove the template if it is all empty */
    expr_t *p = e->parent;
    int i = e->parent_item;
    item_t *t = &p->it[i];
    expr_t *s[4];
    int n = slots(t, s);
    bool empty = true;
    for(int k = 0; k < n; k++) if(s[k]->n && !letter_box(s[k])) empty = false;
    if(!empty && t->kind == IT_FRAC && s[0] == e) { m2_left(c); return; }       /* V110AUDITGRAPH (measured): out of it, and it stays */
    int head = pow_head(p, i);
    if(!empty && (t->kind == IT_FRAC || t->kind == IT_SQRT || t->kind == IT_NROOT || t->kind == IT_POW)) {
        /* measured (OS 02.20): these dissolve, their slots' contents stay in line */
        p->n--;
        memmove(&p->it[i], &p->it[i + 1], (p->n - i) * sizeof *p->it);
        cursor_t ins = { p, i };
        int cpos = i;
        for(int k = 0; k < n; k++) {
            if(s[k] == e) cpos = ins.pos;
            for(int j = 0; j < s[k]->n; j++) {
                item_t *it = insert_item(&ins);
                if(!it) break;
                *it = s[k]->it[j];
                ins.pos++;
                expr_t *ch[4];
                for(int q = slots(it, ch) - 1; q >= 0; q--) ch[q]->parent = p;
                if(s[k]->small != p->small) resize(it, p->small);
            }
            s[k]->n = 0;
            m2_free(s[k]);
        }
        renumber(p, i);
        c->e = p;
        c->pos = cpos;
        while(head--) m2_delete(c);            /* (e^ and x10^ go whole) */
        return;
    }
    if(!empty) {
        /* the others delete from the end of the slot before (measured: log, integral, mixed) */
        if(s[0] != e) { m2_left(c); m2_delete(c); }
        else m2_left(c);
        return;
    }
    free_item(t);
    memmove(&p->it[i], &p->it[i + 1], (p->n - i - 1) * sizeof *p->it);
    p->n--;
    renumber(p, i);
    c->e = p;
    c->pos = i;
    /* an emptied ×10 exponent takes its ×10 with it (measured: 4×10□ DEL gives 4), and e^ its e */
    while(head--) m2_delete(c);
}

//--- Layout -------------------------------------------------------------------

/* Rows a slot reaches above its main line, as fraction spacing counts them:
   the top row of a template's border sits in the gap (measured with √). */
static int inner_up(int up) { return up > 0 ? up - 1 : up; }
static int inner_rows(expr_t const *e, int up) { return char_small(e) == 2 ? up : inner_up(up); }     /* (V110AUDITGRAPH, measured: not in an exponent) */

typedef struct { int barw, t_num, t_bar, t_den, down, aw, bw, up, bx; } fracgeom_t;
bool m2_small_mid;
bool m2_small_line;             /* V110MATHS1: a Working line (calc.c): a fraction inside another is level with its own row's text */
static bool inside_power(expr_t const *e)
{
    for(expr_t const *p = e; p && p->parent; p = p->parent)
        for(int i = 0; i < p->parent->n; i++) {
            item_t const *it = &p->parent->it[i];
            if(it->kind == IT_POW && (it->a == p || it->b == p)) return true;
        }
    return false;
}

/* A fraction in the small font (an exponent), measured with 8^(2/3): the
   numerator line at the top T, a 2-row bar at T+17, the denominator line
   at T+22, 22 rows above the fraction's line, the bar from x itself,
   the parts centred a pixel to the right */
#define AXIS_SMALL 22

/* A fraction: positions relative to its top T = L - AXIS */
static fracgeom_t frac_geom(expr_t const *num, expr_t const *den)
{
    fracgeom_t g;
    int au, ad, bu, bd;
    m2_measure(num, &g.aw, &au, &ad);
    m2_measure(den, &g.bw, &bu, &bd);
    g.barw = (g.aw > g.bw ? g.aw : g.bw) + 7;
    if(num->small) {
        g.t_num = inner_rows(num, au);
        g.t_bar = g.t_num + ad;
        g.t_den = g.t_bar + 5 + inner_rows(den, bu);
        /* V110AUDITGRAPH (measured: 2^(1/2+1), the bar beside the +'s middle): pow_rise() lifts the whole exponent for it.
           NOV0FIX1: a CG+ setup field drawn wholly small: the bar at the middle of the line's text
           (3-3/2 ln(x) no longer reads as 3/(3-2 ln(x))); an exponent's fraction as measured */
        g.up = char_small(num) == 2 || (m2_small_mid && num->parent && !num->parent->parent && num->parent->small) ? g.t_bar - 8 + (char_small(num) == 2)
             : !m2_small_line || !num->parent || inside_power(num->parent) ? AXIS_SMALL - 17 + g.t_bar
             : num->parent->parent ? g.t_bar - 8 : g.t_bar + 5;         /* (calc.c draws a line's own fractions 13 rows lower) */
        g.bx = 0;
    }
    else {
        g.t_num = 1 + inner_up(au);
        g.t_bar = g.t_num + ad + 3;
        g.t_den = g.t_bar + 5 + inner_up(bu);
        g.up = AXIS - 25 + g.t_bar;            /* CX1: a taller numerator (sqrt 2) leaves the bar where it is (OS: sqrt(2)/2+sqrt(2)/2 i);
                                                  V110AUDITGRAPH: a deeper one too (a fraction in it: 2+(1/2)/3, measured) */
        g.bx = 1;
    }
    g.down = g.t_den + bd - g.up;
    return g;
}

/* nth root: index slot (small) at x + 4, its line 8 rows above the
   radical's bar; the radical starts at x + index width - 6 (measured with
   an empty index and with 3, OS 02.20) */
#define NROOT_IX      4
#define NROOT_DX(iw)  ((iw) - 6)
/* log_a(b): the template reaches one row above its line; the base (small
   font) at x + 55 on a line 11 rows lower, then "(" at x + 54 + base width */
#define LOG_W     (3 * BIG_ADV)
#define LOGB_SUB  11
#define LOGB_SUB_S 7          /* V101WORK: in a small row */
/* |a| (measured, |-5|): 3 px bars at x+2 and 3 px after the contents,
   contents at x+7, reaching 4 rows above them; width = contents + 15 */
#define ABS_IN    7
/* ∫ (measured, ∫₀¹x²dx): the sign at x, rows L-15..L+31 (copied); limits
   in the small font at x+19 on lines L-15 (upper) and L+20 (lower); the
   integrand 2 px after the wider limit; then "dx" */
#define INT_LIM_X 19
/* Σ (measured): the sign (32-bit rows, from x+1), rows L-4..L+23; the rest: sum_geom() */
/* d/dx(f)|x=a (measured, d/dx(x²)|x=): "d" over "dx" as a fraction (bar 43
   wide), "(" at x+44, f at x+62, ")" after f; a bar 3 px wide 17 px after
   ")" from L to L+33; "x=" in the small font 8 px after the bar on a line
   17 rows down, then the point's slot */
/* a b/c: the whole part starts 3 px in */
#define MIXED_X   3

/* V210TYPESET: the room beside a sign in a note, as in print: = has more of it than +, a minus that belongs to its number none, and nothing in an exponent.
   A function's name and the dx of an integral stand a little off what is before them */
int m2_sign_kind(uint16_t c)
{
    if(c == '=' || c == '<' || c == '>' || (c >= 0x10 && c <= 0x13) || (c >= 0xe690 && c <= 0xe699) || c == 0xe6aa || (c >= 0xe6b0 && c <= 0xe6b6) || (c >= 0xe6bd && c <= 0xe6ca)
       || (c >= 0xe6d1 && c <= 0xe6dc)) return 2;
    return c == '+' || c == '-' || c == 0xa9 || c == 0xb9 || c == 0xe5be || c == 0xe5bf || c == 0xe6ce || c == 0xe6cf;
}
static bool in_power(expr_t const *e);
static void sides(expr_t const *e, int i, int *before, int *after)
{
    uint16_t const c = e->it[i].code, was = code_at(e, i - 1);
    int const small = e->small, kind = m2_sign_kind(c);
    *before = *after = 0;
    if((small && char_small(e) == 2) || in_power(e)) return;
    item_t const *of = e->parent ? &e->parent->it[e->parent_item] : NULL;
    if(of && of->kind == IT_NOTE && (of->b == e || of->c == e)) return;       /* (r=1 under a sum) */
    bool const first = !i || (was && (m2_sign_kind(was) || m2_opens(was) || was == '[' || was == '{' || was == ',' || was == ' ')) || (!was && e->it[i - 1].kind == IT_NOTE && e->it[i - 1].code >= ND_INT && e->it[i - 1].code < ND_ENDS);
    if(kind == 2) { *before = i ? small ? 3 : 5 : 0; *after = small ? 3 : 5; }
    else if(kind == 1) { if(!first) *before = *after = small ? 2 : 3; }
    else if(first || was == '(') return;
    else if(is_token(c)) *before = small ? 2 : 4;
    else if(c == 'd' && i + 1 < e->n && e->it[i + 1].kind == IT_CHAR && e->it[i + 1].code != ' ')
        for(int k = i - 1; k >= 0; k--) if((e->it[k].kind == IT_NOTE && e->it[k].code == ND_INT) || (!k && i > 2 && code_at(e, 0) == 'd' && code_at(e, 2) == '=')) { *before = small ? 2 : 4; break; }      /* (dx=2u du too) */
}

/* EZ1: an expression that is a power's exponent (a power inside it is set closer: measured) */
static bool in_power(expr_t const *e)
{
    return e && e->small && e->parent && e->parent->it[e->parent_item].kind == IT_POW
        && e->parent->it[e->parent_item].a == e;
}

/* V110AUDITGRAPH (measured): the rows an exponent's (an index's) contents reach below a character's: they lift it */
static int below(expr_t const *e, int down) { return char_small(e) == 2 && down > 17 ? down - 17 : 0; }
/* ... and √ in an exponent is a row lower, its sign a column further left and a row shorter: 2^√3 */
static int root_up(expr_t const *e) { return char_small(e) == 2 ? 4 : 5; }
/* V110AUDITGRAPH (measured: (1/2)², √2², (x²)², (1/2)² in an exponent): a power of something taller than a character
   starts 5 rows above the top of it. The rows from the power's line up to its base's line */
static void bracket_span(expr_t const *e, int i, int *up, int *down);
static void measure_item(item_t const *it, expr_t const *ce, int *w, int *up, int *down);
static int pow_rise(item_t const *it, expr_t const *ce)
{
    int i = it - ce->it, w, up = 0, down, more = 0;
    m2_measure(it->a, &w, &up, &down);
    more = below(it->a, down);
    up = 0;
    if(i > 0 && it[-1].kind != IT_CHAR) measure_item(it - 1, ce, &w, &up, &down);
    else if(i > 0 && it[-1].code == ')') bracket_span(ce, i - 1, &up, &down);
    return more + (up > 0 ? up + 5 : in_power(ce) || char_small(ce) == 2 ? 5 : 6);
}

/* Σ (V110AUDITGRAPH, measured with x=1, A=1, x=10, 1/2 and empty limits): the sign (25 px) and the upper limit are centred over
   "var=start", which starts at x + 1; f's bracket follows the widest of them */
typedef struct { int low, eq, start, sign, top, f, ly, uy, up, down; } sumgeom_t;
/* V210CASUI: lim: the word, under it "x→0" (small), then f in brackets. low, eq, start: the letter, the arrow, the value; sign: the word; top: the
   small row's width */
static sumgeom_t lim_geom(item_t const *it)
{
    int bw, bu, bd, cw, cu, cd;
    m2_measure(it->b, &bw, &bu, &bd);
    m2_measure(it->c, &cw, &cu, &cd);
    int lw = bw + SMALL_ADV + cw, t = lw > LOG_W ? lw : LOG_W;
    sumgeom_t g = { 0 };
    g.low = (t - lw) / 2;
    g.eq = g.low + bw;
    g.start = g.eq + SMALL_ADV;
    g.sign = (t - LOG_W) / 2;
    g.f = t;
    if(bu < cu) bu = cu;
    if(bd < cd) bd = cd;
    g.ly = 21 + bu;
    g.down = g.ly + bd;
    return g;
}
static sumgeom_t sum_geom(item_t const *it)
{
    int bw, bu, bd, cw, cu, cd, dw, du, dd;
    m2_measure(it->b, &bw, &bu, &bd);
    m2_measure(it->c, &cw, &cu, &cd);
    m2_measure(it->d, &dw, &du, &dd);
    int eq = code_width('=', char_small(it->b)), lw = bw + eq + cw, t = lw > dw ? lw : dw;
    if(t < 26) t = 26;
    sumgeom_t g;
    g.low = 1 + (t - lw) / 2;
    g.eq = g.low + bw;
    g.start = g.eq + eq;
    g.sign = (t - 24) / 2;
    g.top = g.sign + (26 - dw) / 2;
    if(g.top < 0) g.top = 0;
    g.f = t - 1;
    if(bu < cu) bu = cu;
    if(bd < cd) bd = cd;
    g.ly = 27 + bu;
    g.uy = 22 + below(it->d, dd);
    g.up = g.uy + du + 1;
    g.down = g.ly + bd - 2;     /* the small box's last 2 rows do not count (measured) */
    return g;
}

/* V210TYPESET: a sign with its ends, as in print. An integral's stand at its right, the lower one tucked in; a sum's and a product's over and under it, in the
   middle; those of [ ] at the right of the bracket. x: the sign, lo and hi: where they start; ly, uy: their lines, from the item's */
typedef struct { int x, lo, hi, ly, uy, w, up, down, in, gap; sign_t const *sign; } endsgeom_t;
static endsgeom_t ends_geom(item_t const *it, expr_t const *ce)
{
    endsgeom_t g = { 0 };
    int const s = ce->small, nd = it->code;
    int lw = 0, lu = 0, ld = 17, hw = 0, hu = 0, hd = 17, aw = 0, au = 0, ad = s ? 17 : 21;
    if(it->a) m2_measure(it->a, &aw, &au, &ad);
    if(it->b) m2_measure(it->b, &lw, &lu, &ld);
    if(it->c) m2_measure(it->c, &hw, &hu, &hd);
    int const hl = hd > 17 ? hd - 17 : 0;           /* (what the upper one reaches below a letter lifts it) */
    if(nd == ND_ENDS) {
        g.in = s ? 6 : 10; g.gap = s ? 2 : 3;
        g.lo = g.hi = 2 * g.in + aw;
        g.uy = -au - (s ? 8 : 7) - hl;
        g.ly = ad - 9 + lu;
        g.up = au + 3; g.down = ad + 2;
        g.w = g.lo + (lw > hw ? lw : hw) + 1;
    }
    else {
        sign_t const *const f = g.sign = nd == ND_INT ? &face->integral[s] : nd == ND_SUM ? &face->sum[s] : &face->prod[s];
        g.up = f->up; g.down = f->rows - f->up;
        if(nd == ND_INT) {
            g.hi = f->ink + 2; g.lo = f->ink - (s ? 2 : 4);
            g.uy = -f->up - (s ? 3 : 0) - hl;
            g.ly = f->rows - f->up - (s ? 11 : 12) + lu;
            g.w = f->ink + (s ? 3 : 4);
            if(it->b && g.lo + lw + 2 > g.w) g.w = g.lo + lw + 2;
            if(it->c && g.hi + hw + 2 > g.w) g.w = g.hi + hw + 2;
        }
        else {
            g.w = f->ink;
            if(lw > g.w) g.w = lw;
            if(hw > g.w) g.w = hw;
            g.x = (g.w - f->ink) / 2; g.lo = (g.w - lw + 1) / 2; g.hi = (g.w - hw + 1) / 2;
            g.uy = -f->up - 16 - hl;
            g.ly = f->rows - f->up + 1 + lu;
            g.w += s ? 3 : 5;
        }
    }
    if(it->c && hu - g.uy > g.up) g.up = hu - g.uy;
    if(it->b && g.ly + ld - 1 > g.down) g.down = g.ly + ld - 1;
    return g;
}
static void ends_draw(item_t const *it, expr_t const *ce, int x, int L, cursor_t const *c)
{
    endsgeom_t const g = ends_geom(it, ce);
    if(g.sign) {
        int const sm = g.sign->rows < (it->code == ND_INT ? 47 : 28), id = (it->code == ND_INT ? RS_INT : it->code == ND_SUM ? RS_SUM : RS_PROD) + (sm ? RS_INT_S - RS_INT : 0);
        if(SMOOTH_ON()) smooth_sign(id, x + g.x - g.sign->x0, L - g.sign->up, g.sign->rows, g.sign->rows, 99, 99, 0);
        else for(int r = 0; r < g.sign->rows; r++)
            for(int b = g.sign->x0; b < g.sign->x0 + g.sign->ink; b++)
                if(g.sign->row[r] >> (g.sign->wide - 1 - b) & 1) px(x + g.x + b - g.sign->x0, L - g.sign->up + r);
    }
    else {
        int aw, au, ad;
        m2_measure(it->a, &aw, &au, &ad);
        int const top = L - au - 1, bot = L + ad, r = x + 2 * g.in + aw - 2, wide = g.gap, hook = ce->small ? 2 : 4;
        for(int k = 0; k < wide; k++) { vline(x + 1 + k, top, bot); vline(r - k, top, bot); }
        for(int k = 0; k < 2; k++) {
            hline(x + 1 + wide, x + wide + hook, top + k); hline(x + 1 + wide, x + wide + hook, bot - k);
            hline(r - wide - hook + 1, r - wide, top + k); hline(r - wide - hook + 1, r - wide, bot - k);
        }
        m2_draw(it->a, x + g.in, L, c);
    }
    if(it->b) m2_draw(it->b, x + g.lo, L + g.ly, c);
    if(it->c) m2_draw(it->c, x + g.hi, L + g.uy, c);
}

/* the base's line below log's: 11 rows, in an exponent 5 (V110AUDITGRAPH, log₂(3)); a taller base hangs from there (log base 1/2) */
static int logb_sub(expr_t const *e, expr_t const *base, int up)
{
    return (char_small(e) == 2 ? 5 : e->small ? LOGB_SUB_S : LOGB_SUB) + (char_small(base) == 2 ? up : 0);
}

/* V200CRASH: what is inside is measured again at every level (pow_rise, bracket_span, the drawing), so each e^ or bracket
   with a power round the one before doubled the work or worse: ten levels froze the calculator. Within one outermost
   call nothing changes, so each item's size is kept for as long as that call runs. */
#define MEAS_N 128
static struct { item_t const *it; unsigned run; int w, up, down; } meas[MEAS_N];
static unsigned meas_run;
static int meas_depth;              /* > 0 inside an outermost measure or draw */
static void measure_item_(item_t const *it, expr_t const *ce, int *w, int *up, int *down);
static void measure_kept(item_t const *it, expr_t const *ce, int *w, int *up, int *down)
{
    if(!meas_depth) meas_run++;
    unsigned h = ((uintptr_t)it / sizeof *it) % MEAS_N;
    if(meas[h].it == it && meas[h].run == meas_run) { *w = meas[h].w; *up = meas[h].up; *down = meas[h].down; return; }
    meas_depth++;
    measure_item_(it, ce, w, up, down);
    meas_depth--;
    meas[h].it = it; meas[h].run = meas_run;
    meas[h].w = *w; meas[h].up = *up; meas[h].down = *down;
}
/* (a character, nearly every item, costs no more than it did) */
static inline __attribute__((always_inline)) void measure_item(item_t const *it, expr_t const *ce, int *w, int *up, int *down)
{
    if(it->kind == IT_CHAR) measure_item_(it, ce, w, up, down);
    else measure_kept(it, ce, w, up, down);
}
static void measure_item_(item_t const *it, expr_t const *ce, int *w, int *up, int *down)
{
    bool small = ce->small;
    int aw, au, ad, bw, bu, bd;
    switch(it->kind) {
    case IT_GRID: {
        bool flat;
        grid_size(it, w, up, down, &flat, &au);
        break; }
    case IT_CHAR:
        *w = code_width(it->code, char_small(ce)); *up = 0; *down = small ? 17 : 21;
        if(face->gap[0]) { sides(ce, (int)(it - ce->it), &au, &ad); *w += au + ad; }
        break;
    case IT_FRAC: {
        fracgeom_t g = frac_geom(it->a, it->b);
        *w = g.barw + (g.bx || char_small(it->a) == 2) + (face->gap[0] && char_small(ce) != 2 ? small ? 1 : 2 : 0); *up = g.up;    /* (V110AUDITGRAPH: 1 column after an exponent's one too, measured: 2^((1/2)/3)) */ *down = g.down;
        break; }
    case IT_MIXED: {
        m2_measure(it->a, &aw, &au, &ad);
        fracgeom_t g = frac_geom(it->b, it->c);
        *w = MIXED_X + aw + g.barw + 1;
        *up = char_small(ce) == 2 ? g.up : AXIS;
        if(au > *up) *up = au;
        *down = ad > g.down ? ad : g.down;
        break; }
    case IT_SQRT:
        m2_measure(it->a, &aw, &au, &ad);
        *w = aw + 21; *up = inner_rows(ce, au) + root_up(ce); *down = ad;
        break;
    case IT_NROOT: {
        m2_measure(it->a, &aw, &au, &ad);
        m2_measure(it->b, &bw, &bu, &bd);
        int rup = inner_rows(ce, bu) + root_up(ce);  /* the radical's top above L */
        int iup = rup + 8 + au + below(it->a, ad);     /* the index's line is 8 rows above the bar */
        *w = NROOT_DX(aw) + bw + 24;
        *up = iup > rup ? iup : rup; *down = bd;
        break; }
    case IT_POW:
        m2_measure(it->a, &aw, &au, &ad);
        /* EZ1: a power in an exponent rises 5 rows and starts a column nearer (measured: x^2^3 in Graph&Table) */
        *w = aw + (in_power(ce) && char_small(ce) != 2 ? 2 : 3); *up = au + pow_rise(it, ce); *down = small ? 17 : 21;
        break;
    case IT_LOGB:
        m2_measure(it->a, &aw, &au, &ad);
        m2_measure(it->b, &bw, &bu, &bd);
        /* V101WORK: in a small row (Working) "log" and its brackets small too (they were drawn big, the rest small and raised) */
        *w = small || face->gap[0] ? code_width('l', char_small(ce)) + code_width('o', char_small(ce)) + code_width('g', char_small(ce)) + aw + bw + code_width('(', small) + code_width(')', small)
                   : LOG_W + aw + bw + 2 * BIG_ADV;
        *up = bu || char_small(ce) == 2 ? bu : 1; *down = bd;              /* one row above the line (measured) */
        bd = logb_sub(ce, it->a, au) + ad - (char_small(ce) == 2 ? 0 : 2);
        if(bd > *down) *down = bd;   /* the small box's last 2 rows do not count (measured) */
        break;
    case IT_POWB:
        m2_measure(it->a, &aw, &au, &ad);
        m2_measure(it->b, &bw, &bu, &bd);
        *w = aw + bw + 3; *up = (bu + 6 > au) ? bu + 6 : au; *down = ad;
        break;
    case IT_ABS:
        m2_measure(it->a, &aw, &au, &ad);
        *w = aw + 15; *up = au + 4; *down = ad;
        break;
    case IT_NOTE: {
        if(it->code >= ND_INT) { endsgeom_t const g = ends_geom(it, ce); *w = g.w; *up = g.up; *down = g.down; break; }
        m2_measure(it->a, &aw, &au, &ad);
        int const nd = it->code, low = nd == ND_SUB || nd == ND_LIM ? note_low(it, ce) : 0;
        *w = nd == ND_LIM && lim_wide(ce) > aw ? lim_wide(ce) + 4 : aw + (nd == ND_LIM ? 4 : 0);
        *up = nd == ND_SUB ? 0 : nd == ND_LIM || nd == ND_LINE || nd == ND_DET ? (nd == ND_LIM ? 0 : au) : au + 3;
        *down = low ? low + ad - 1 : nd == ND_LINE ? ad + 2 : ad;
        break; }
    case IT_SUM: {
        sumgeom_t g = sum_geom(it);
        m2_measure(it->a, &aw, &au, &ad);
        *w = g.f + BIG_ADV + aw + BIG_ADV + 1;
        *up = g.up; if(au > *up) *up = au;
        *down = g.down; if(ad > *down) *down = ad;
        break; }
    case IT_LIM: {
        sumgeom_t g = lim_geom(it);
        m2_measure(it->a, &aw, &au, &ad);
        *w = g.f + BIG_ADV + aw + BIG_ADV + 1;
        *up = au;
        *down = g.down; if(ad > *down) *down = ad;
        break; }
    case IT_DERIV:                          /* code 2: the second derivative */
        m2_measure(it->a, &aw, &au, &ad);
        bw = bd = 0;
        if(it->b) m2_measure(it->b, &bw, &bu, &bd);
        *w = 62 + aw + 17 + (it->b ? 3 + 6 + 23 + bw + 2 : 3) + (it->code >= 2 ? BIG_ADV : 0);
        *up = 15; if(au > *up) *up = au;
        *down = 35; if(19 + bd > *down) *down = 19 + bd; if(ad > *down) *down = ad;   /* the result under it: measured */
        if(it->d && !(it->d->small && it->d->n == 1)) { m2_measure(it->d, &bw, &bu, &bd); *w += bw - BIG_ADV; }           /* V210CASUI */
        break;
    case IT_INTEG: {
        int cw, cu, cd, dw = BIG_ADV;
        m2_measure(it->a, &aw, &au, &ad);
        if(it->d) { m2_measure(it->d, &dw, &bu, &bd); if(bd > ad) ad = bd; if(it->d->small) dw -= BIG_ADV - SMALL_ADV; }     /* V210CASUI: its own letter (and its d as small as it); no limits */
        if(!it->b) { *w = INT_LIM_X + 2 + aw + BIG_ADV + dw; *up = au > 15 ? au : 15; *down = ad > 33 ? ad : 33; break; }
        m2_measure(it->b, &bw, &bu, &bd);
        m2_measure(it->c, &cw, &cu, &cd);
        int lw = bw > cw ? bw : cw;
        *w = INT_LIM_X + lw + 2 + aw + BIG_ADV + dw;
        *up = 15 + cu + below(it->c, cd); if(au > *up) *up = au;
        *down = 18 + bu + bd; if(ad > *down) *down = ad;    /* measured: the line ends 2 rows above the lower box */
        break; }
    }
}

/* V210TEX: math2d.h. (the test programs that are built from this file alone have no tex.c) */
int m2_tex_size = -1;
bool m2_tex_bold, m2_tex_dot;
#ifdef M2_HOST
bool tex_measure(expr_t const *e, int size, int *w, int *up, int *down) __attribute__((weak));
bool tex_x_of(expr_t const *e, int size, int i, int *x) __attribute__((weak));
bool tex_places(expr_t const *e, int size, int *x) __attribute__((weak));
bool tex_draw(expr_t const *e, int size, int x, int L, uint16_t color, tclip_t const *clip, bool bold, cursor_t const *c, tex_here_t *at) __attribute__((weak));
bool texin_measure(expr_t const *e, int size, int *w, int *up, int *down) __attribute__((weak));
bool texin_x_of(expr_t const *e, int size, int i, int *x) __attribute__((weak));
bool texin_places(expr_t const *e, int size, int *x) __attribute__((weak));
bool texin_draw(expr_t const *e, int size, int x, int L, uint16_t color, tclip_t const *clip, bool bold, cursor_t const *c, tex_here_t *at) __attribute__((weak));
#endif
#define TEX(what) (m2_tex_size == TEX_TYPED ? texin_##what : tex_##what)      /* V210TEXIN: a typed line has its own (tex.h) */

void m2_measure(expr_t const *e, int *w, int *up, int *down)
{
    if(m2_tex_size >= 0) {
        if(TEX(measure)(e, m2_tex_size, w, up, down)) return;
        M2_TEX(-1);                     /* (one it can't set is Casio's as a whole: no fraction of it in other letters) */
        m2_measure(e, w, up, down);
        return;
    }
    COST(COST_MEASURE);
    int W = 0, U = 0, D = e->small ? 17 : 21;
    if(e->n == 0)
        W = e->small ? SMALL_ADV : BIG_ADV;
    for(int i = 0; i < e->n; i++) {
        int iw, iu, id;
        measure_item(&e->it[i], e, &iw, &iu, &id);
        W += iw;
        if(iu > U) U = iu;
        if(id > D) D = id;
    }
    *w = W; *up = U; *down = D;
}

/* Rows the drawing really reaches above L: like m2_measure's up, except
   that a fraction whose numerator is flat starts one row lower (its
   numerator line begins at T + 1). Results are stacked by this. */
int m2_ink_up(expr_t const *e)
{
    if(m2_tex_size == TEX_TYPED) {
        int w, up, down;
        if(texin_measure(e, m2_tex_size, &w, &up, &down)) return up;
        M2_TEX(-1);
        return m2_ink_up(e);
    }
    int U = 0;
    bool braces = false;                /* LST1: a list's tall braces are drawn from the first row */
    for(int i = 0; i < e->n; i++) if(e->it[i].kind == IT_CHAR && e->it[i].code == '{') braces = true;
    for(int i = 0; i < e->n; i++) {
        item_t const *it = &e->it[i];
        int w, u, d;
        measure_item(it, e, &w, &u, &d);
        if(it->kind == IT_FRAC || it->kind == IT_MIXED) {
            int nw, nu, nd;
            m2_measure(it->kind == IT_FRAC ? it->a : it->b, &nw, &nu, &nd);
            if(nu == 0 && !braces) u--;
        }
        if(u > U) U = u;
    }
    return U;
}

/* The cursor is as tall as the item to its left (or, at the start, the item
   to its right): a plain character gives L..L+21, a fraction its whole
   height, a root or power its raised top. Measured on the emulator. */
m2_blink_t m2_blink;
bool m2_cursor_off;
static unsigned key_gen;
static int blink_todo;              /* V200CARET: the shape m2_draw still has to draw */
static bool blink_fresh;            /* a cursor was drawn in this top-level m2_draw */
static bool sel_lit;                /* KEYS1: CLIP lit in this top-level m2_draw, over this screen rectangle */
static int sel_rx0, sel_rx1, sel_ry0, sel_ry1;
static bool blink_ins;              /* ... INS's |>, which takes the place of the next item */                /* keys handed to the apps so far */

void m2_blink_drop(void) { m2_blink.w = 0; }
void m2_char(int x, int y, uint16_t code, int small, uint16_t color)
{
    uint16_t const saved = ink;
    ink = color;
    glyph1(x, y, code, small);
    ink = saved;
}

/* the box x0..x1, y0..y1 (frame coordinates) as px() would draw it, on the screen */
static void blink_box(int x0, int y0, int x1, int y1)
{
    if(x0 < clipx0) x0 = clipx0;
    if(x1 > clipx1) x1 = clipx1;
    if(y0 < clip0) y0 = clip0;
    if(y1 > clip1) y1 = clip1;
    if(x0 < 0) x0 = 0;
    if(y0 < 0) y0 = 0;
    if(x1 >= FR_W) x1 = FR_W - 1;
    if(y1 >= FR_H) y1 = FR_H - 1;
    x0 += FR_X; x1 += FR_X; y0 += FR_Y; y1 += FR_Y;
    if(x1 >= DWIDTH) x1 = DWIDTH - 1;
    if(y1 >= DHEIGHT) y1 = DHEIGHT - 1;
    int w = x1 - x0 + 1, h = y1 - y0 + 1;
    m2_blink.w = 0;
    if(w <= 0 || h <= 0 || w * h > M2_BLINK_PX) return;
    m2_blink.x0 = x0; m2_blink.y0 = y0; m2_blink.w = w; m2_blink.h = h;
    m2_blink.gen = key_gen; m2_blink.off = false;
    m2_blink.text = m2_blink.ins = m2_blink.lit = false;
    m2_blink.kind = 0;
    blink_todo = 0;
    blink_fresh = true;
    for(int y = 0; y < h; y++)
        memcpy(m2_blink.under + y * w, gint_vram + (y0 + y) * DWIDTH + x0, w * sizeof(uint16_t));
}
/* V200CARET: the shape s of Display Settings > Cursor in the box marked, over what is there: nothing is drawn after it */
static void blink_shape(int s)
{
    m2_blink_t *b = &m2_blink;
    for(int y = 0; y < b->h; y++)
        for(int x = 0; x < b->w; x++) {
            uint16_t *p = gint_vram + (b->y0 + y) * DWIDTH + b->x0 + x, u = b->under[y * b->w + x] = *p;
            if(s == SHAPE_BLOCK) *p = u == OS_WHITE ? OS_BLACK : OS_WHITE;
            else if(s != SHAPE_OUTLINE || !y || y == b->h - 1 || !x || x == b->w - 1) *p = OS_BLACK;
            b->bar[y * b->w + x] = *p;
        }
}
/* its box for a character w wide, text rows y0 to y1, from x on */
static void shape_box(int s, int x, int w, int y0, int y1)
{
    if(s == SHAPE_THIN) blink_box(x + 1, y0, x + 1, y1);
    else blink_box(x, s == SHAPE_UNDERLINE ? y1 - 1 : y0, x + w - 1, y1);
}
static void blink_drawn(void)
{
    m2_blink_t *b = &m2_blink;
    for(int y = 0; y < b->h && b->w; y++)
        memcpy(b->bar + y * b->w, gint_vram + (b->y0 + y) * DWIDTH + b->x0, b->w * sizeof(uint16_t));
}

/* V1APPS: a cursor drawn outside m2_draw (popup_filename): mark its box, frame
   coordinates, before drawing it, then m2_blink_drawn() once drawn */
void m2_blink_mark(int x0, int y0, int x1, int y1)
{
    int c[4] = { clipx0, clipx1, clip0, clip1 };
    clipx0 = clip0 = -10000;
    clipx1 = clip1 = 10000;
    blink_box(x0, y0, x1, y1);
    clipx0 = c[0]; clipx1 = c[1]; clip0 = c[2]; clip1 = c[3];
}
void m2_blink_drawn(void) { blink_drawn(); }
void m2_blink_char(int w)
{
    m2_blink_t *b = &m2_blink;
    if(!b->w) return;
    int s = CARET_GET(caret_shape, SHAPE_CASIO), x = b->x0 - FR_X, y0 = b->y0 - FR_Y, y1 = y0 + b->h - 1;
    if(s) {
        for(int y = 0; y < b->h; y++)
            memcpy(gint_vram + (b->y0 + y) * DWIDTH + b->x0, b->under + y * b->w, b->w * sizeof(uint16_t));
        int c[4] = { clipx0, clipx1, clip0, clip1 };
        clipx0 = clip0 = -10000;
        clipx1 = clip1 = 10000;
        shape_box(s, x, w, y0, y1);
        clipx0 = c[0]; clipx1 = c[1]; clip0 = c[2]; clip1 = c[3];
        if(b->w) blink_shape(s);
    }
    b->text = true;
    b->kind = 1;
    b->lx = 0;
    b->L = b->top = (int16_t)y0;
    b->bot = (int16_t)y1;
}

/* is it on the screen? (only asked: V200ANIMALL asks in the middle of a glide, when it is drawn somewhere else for a moment) */
bool m2_blink_shown(void)
{
    m2_blink_t const *b = &m2_blink;
    if(!b->w || b->gen != key_gen) return false;
    uint16_t const *want = b->off ? b->under : b->bar;
    for(int y = 0; y < b->h; y++) if(memcmp(gint_vram + (b->y0 + y) * DWIDTH + b->x0, want + y * b->w, b->w * sizeof(uint16_t))) return false;
    return true;
}
bool m2_blink_live(void)
{
    if(m2_blink_shown()) return true;
    if(m2_blink.gen == key_gen) m2_blink.w = 0;         /* drawn over (a popup, another frame): not ours to blink */
    return false;
}

bool m2_blinking;               /* V200CASIOLINK: only the cursor goes to the panel: no new picture for a computer (theme.c) */
void m2_blink_set(bool off)
{
    m2_blink_t *b = &m2_blink;
    if(!b->w) return;
    b->off = off;
    uint16_t const *src = off ? b->under : b->bar;
    for(int y = 0; y < b->h; y++)
        memcpy(gint_vram + (b->y0 + y) * DWIDTH + b->x0, src + y * b->w, b->w * sizeof(uint16_t));
    m2_blinking = true;
    cg_update_rect(b->x0, b->y0, b->x0 + b->w - 1, b->y0 + b->h - 1);
    m2_blinking = false;
}

void theme_key(void) __attribute__((weak));     /* (harnesses build without theme.c) */
bool m2_line_live;              /* V110KEYS: the key found a cursor on the screen: a line is being typed */
void m2_blink_keep(void)
{
    if(m2_line_live && m2_blink.gen + 1 == key_gen) m2_blink.gen = key_gen;
}

void m2_blink_key(void)
{
    CARET(caret_key)();
    m2_line_live = m2_blink_live();
    if(m2_blink_live() && m2_blink.off) m2_blink_set(false);
    key_gen++;
    if(theme_key) theme_key();          /* FEMBOY: a key: the splash line goes (theme.c) */
}

static void draw_cursor(expr_t const *e, int pos, int x, int L)
{
    int up = 0, down = e->small ? 17 : 21, w;
    int at = (pos > 0) ? pos - 1 : pos;
    if(at < e->n)
        measure_item(&e->it[at], e, &w, &up, &down);
    int cw = e->small ? 2 : 3;
    if(e == m2_sel_e) {                 /* KEYS1 (measured): in CLIP the cursor is as tall as the lit run */
        m2_measure(e, &w, &up, &down);
        down += 2;
    }
    m2_cursor_x = x;
    if(m2_cursor_off) { m2_blink.w = 0; return; }
    if(m2_ins && !e->small && (pos < e->n || e->n == 0)) {
        blink_box(x, L, x + 16, L + 21);
        blink_ins = true;
        uint16_t sv = ink;
        ink = OS_BLACK;
        for(int r = 0; r < 22; r++)
            for(int b = 0; b < 17; b++)
                if((over_cursor[r] >> (31 - b)) & 1) px(x + b, L + r);
        ink = sv;
        blink_drawn();
        m2_blink.ins = true;
        return;
    }
    /* V200CARET: another shape: before a character, or at the end of a line (a digit's width). Before a fraction, a root or
       a power, and while CLIP lights a run, it is Casio's bar. Drawn last (m2_draw) */
    int s = e == m2_sel_e ? SHAPE_CASIO : CARET_GET(caret_shape, SHAPE_CASIO);
    if(s && (s == SHAPE_THIN || pos >= e->n || e->it[pos].kind == IT_CHAR)) {
        item_t const zero = { .kind = IT_CHAR, .code = '0' };
        int nw, nu, nd;
        measure_item(pos < e->n ? &e->it[pos] : &zero, e, &nw, &nu, &nd);
        if(s == SHAPE_THIN) { nu = up; nd = down; }
        shape_box(s, x, nw, L - nu, L + nd);
        blink_ins = false;
        blink_todo = m2_blink.w ? s : 0;
        if(m2_blink.w) return;
    }
    /* EZ1: by a character of the small font (an exponent) the OS's cursor is a column further
       left and two rows shorter (measured: 8^(2/3) typed, Calculate and Graph&Table) */
    if(e->small && at < e->n && e->it[at].kind == IT_CHAR) { x--; down -= 2; }
    blink_box(x, L - up, x + cw - 1, L + down);
    blink_ins = false;
    uint16_t saved = ink;
    ink = OS_BLACK;
    for(int i = 0; i < cw; i++)
        vline(x + i, L - up, L + down);
    ink = saved;
    blink_drawn();
}

static void radical(int x, int top, int H, int barw)
{
    hline(x + 12, x + 15 + barw + 3, top);
    hline(x + 12, x + 15 + barw + 3, top + 1);
    if(SMOOTH_ON()) { smooth_radical(x, top, H); return; }
    for(int r = 0; r < H; r++) {
        int col = (25 * (H - 1) - 10 * r) / (2 * (H - 1));
        hline(x + col, x + col + 2, top + r);
    }
    for(int r = 0; r < 8; r++)
        for(int b = 0; b < 15; b++)
            if((radical_tick[r] >> (14 - b)) & 1) px(x + b, top + H - 10 + r);
    if(H < 22) px(x + 7, top + H - 3);          /* (measured, 2^√3) */
}

static void draw_frac(expr_t const *num, expr_t const *den, int x, int L, cursor_t const *c)
{
    fracgeom_t g = frac_geom(num, den);
    int T = L - g.up;
    m2_draw(num, x + (g.bx ? 1 + (g.barw - g.aw - 1) / 2 : (g.barw - g.aw + 1) / 2), T + g.t_num, c);
    hline(x + g.bx, x + g.bx + g.barw - 1, T + g.t_bar);
    hline(x + g.bx, x + g.bx + g.barw - 1, T + g.t_bar + 1);
    m2_draw(den, x + (g.bx ? 1 + (g.barw - g.bw - 1) / 2 : (g.barw - g.bw + 1) / 2), T + g.t_den, c);
}

/* Does item i open (+1) or close (-1) a bracket? Tokens like "sin(" open. */
static int bracket_of(item_t const *it)
{
    if(it->kind != IT_CHAR) return 0;
    if(it->code == '(') return 1;
    if(it->code == ')') return -1;
    if(is_token(it->code)) {
        char const *t = tok_text(it->code);
        return *t && t[strlen(t) - 1] == '(' ? 1 : 0;
    }
    return 0;
}

bool m2_opens(int code) { return bracket_of(&(item_t){ .kind = IT_CHAR, .code = code }) > 0; }

/* Where the operand that ends just before item i begins: a bracket back to
   its match (with the function name that opened it), a number, a number
   with its x10 exponent, a power with its base, or one item. */
int m2_operand_start(expr_t const *e, int i)
{
    int j = i - 1;
    if(j < 0) return i;
    item_t const *it = &e->it[j];
    if(it->kind == IT_POW) {
        bool exp10 = j > 0 && e->it[j - 1].kind == IT_CHAR && e->it[j - 1].code == 0xE6F5;
        if(!exp10) return m2_operand_start(e, j);
        j -= 2;                                   /* the "x1" "0" pair */
        if(j < 0) return 0;
        while(j > 0 && e->it[j - 1].kind == IT_CHAR
              && ((e->it[j - 1].code >= '0' && e->it[j - 1].code <= '9') || e->it[j - 1].code == '.')) j--;
        return j;
    }
    if(it->kind != IT_CHAR) return j;
    if(it->code == ')') {
        int depth = 0;
        for(int k = j; k >= 0; k--) {
            int b = bracket_of(&e->it[k]);
            if(b < 0) depth++;
            if(b > 0 && --depth == 0) return k;
        }
        return 0;
    }
    if((it->code >= '0' && it->code <= '9') || it->code == '.')
        while(j > 0 && e->it[j - 1].kind == IT_CHAR
              && ((e->it[j - 1].code >= '0' && e->it[j - 1].code <= '9') || e->it[j - 1].code == '.')) j--;
    return j;
}

/* Rows above/below L of the items inside the bracket at i (to its match,
   or to the end of the line if it has none) */
static void bracket_span(expr_t const *e, int i, int *up, int *down)
{
    int dir = bracket_of(&e->it[i]), depth = 0;
    *up = 0; *down = e->small ? 17 : 21;
    for(int k = i + dir; k >= 0 && k < e->n; k += dir) {
        int b = bracket_of(&e->it[k]);
        if(b == -dir && depth == 0) break;
        if(b == dir) depth++;
        if(b == -dir) depth--;
        int w, u, d;
        measure_item(&e->it[k], e, &w, &u, &d);
        if(u > *up) *up = u;
        if(d > *down) *down = d;
    }
}

/* LST1: the braces of a list stand as tall as its tallest element (measured on OS 02.20, {1/2, root 2, pi}:
   a 3 px stroke, 3-row hooks at both ends and a 4-row point at the middle; "}" mirrored in its 18 px cell) */
static int brace_of(item_t const *it)
{
    return it->kind != IT_CHAR ? 0 : it->code == '{' ? 1 : it->code == '}' ? -1 : 0;
}
static void brace_span(expr_t const *e, int i, int *up, int *down)
{
    int dir = brace_of(&e->it[i]), depth = 0;
    *up = 0; *down = 21;
    for(int k = i + dir; k >= 0 && k < e->n; k += dir) {
        int b = brace_of(&e->it[k]);
        if(b == -dir && depth == 0) break;
        if(b == dir) depth++;
        if(b == -dir) depth--;
        int w, u, d;
        measure_item(&e->it[k], e, &w, &u, &d);
        if(u > *up) *up = u;
        if(d > *down) *down = d;
    }
}
static void tall_brace(int x, int top, int bot, int L, bool open)
{
    if(SMOOTH_ON()) {                   /* (its point on the same rows: the upper half, then the lower) */
        int const up = L + 9 - top, down = bot - (L + 9) + 1;
        smooth_sign(open ? RS_BRACE : RS_UNBRACE, x, top, up + down, 25, 7, 18, up - 12);
        return;
    }
    int mid = L + 10;                   /* the point is on the main line's axis (rows L + 8, L + 9) */
    for(int y = top; y <= bot; y++) {
        int k = y - top < bot - y ? y - top : bot - y, a = 5, b = 7;
        if(k == 0) a = 8, b = 11;
        else if(k == 1) a = 6, b = 11;
        else if(k == 2) a = 5, b = 8;
        else if(y == mid - 3 || y == mid) a = 4, b = 6;
        else if(y == mid - 2 || y == mid - 1) a = 3, b = 5;
        if(open) hline(x + a, x + b, y);
        else hline(x + 15 - b, x + 15 - a, y);
    }
}

/* INP2: the top-level draw settles the blink's "off" picture: when something
   of the expression was drawn over the cursor after it (INS's |> over the next
   character, an empty slot's box), the box is drawn again without the cursor */
static void draw_expr(expr_t const *e, int x, int L, cursor_t const *c);
/* V210TEXIN: the cursor in a line of TeX's letters, drawn last, over them. at: on the panel */
static void tex_cursor(expr_t const *e, int x, int L, cursor_t const *c, tex_here_t const *at)
{
    int const X = at->x - FR_X + (c->pos && c->pos >= c->e->n), y0 = at->y0 - FR_Y, y1 = at->y1 - FR_Y;
    m2_cursor_x = X;
    if(m2_cursor_off) { m2_blink.w = 0; return; }
    m2_blink_t *const b = &m2_blink;
    uint16_t const saved = ink;
    bool const lit = m2_sel_e && c->e == m2_sel_e;
    int const s = lit ? SHAPE_CASIO : CARET_GET(caret_shape, SHAPE_CASIO), n = c->e->n;
    blink_ins = false;
    if(m2_ins && !c->e->small && (c->pos < n || !n)) {
        blink_box(X, y0, X + 16, y1);
        blink_ins = true;
        ink = OS_WHITE;
        for(int k = 0; k < (at->wide > 17 && n && c->e->it[c->pos].kind == IT_CHAR ? at->wide : 17); k++) vline(X + k, y0, y1);
        ink = OS_BLACK;
        for(int r = 0; r < 22; r++) for(int k = 0; k < 17; k++) if(over_cursor[r] >> (31 - k) & 1) px(X + k, y1 - 21 + r);
        ink = saved;
        blink_drawn();
        b->ins = true;
    }
    else if(s && (s == SHAPE_THIN || c->pos >= n || c->e->it[c->pos].kind == IT_CHAR)) {
        shape_box(s, X - (s == SHAPE_THIN), at->wide > 4 ? at->wide : at->small ? 8 : 13, y0, y1);
        if(b->w) blink_shape(s);
        blink_todo = 0;
    }
    else {
        blink_box(X - 1, y0, X, y1);
        /* (in the lit run it is white, as Casio's) */
        ink = at->lit && at->x > at->lx0 && at->x <= at->lx1 ? OS_WHITE : OS_BLACK;
        vline(X - 1, y0, y1); vline(X, y0, y1);
        ink = saved;
        blink_drawn();
    }
    blink_fresh = false;
    if(!b->w) return;
    int w, up, down;
    m2_measure(e, &w, &up, &down);
    b->text = true;
    b->lx = (int16_t)x; b->L = (int16_t)L; b->top = (int16_t)(L - up); b->bot = (int16_t)(L + down);
    b->lit = at->lit;
    b->lx0 = (int16_t)at->lx0; b->lx1 = (int16_t)at->lx1; b->ly0 = (int16_t)at->ly0; b->ly1 = (int16_t)at->ly1;
}
static int draw_depth;
static void draw_lit(expr_t const *e, int X, int L, int x0, int y0, int x1, int y1);
void m2_draw(expr_t const *e, int x, int L, cursor_t const *c)
{
    if(m2_tex_size >= 0) {
        tclip_t k = { (int16_t)(clipx0 > 0 ? clipx0 + FR_X : FR_X), (int16_t)(clip0 > 0 ? clip0 + FR_Y : FR_Y), (int16_t)(FR_X + (clipx1 < FR_W ? clipx1 : FR_W - 1)), (int16_t)(FR_Y + (clip1 < FR_H ? clip1 : FR_H - 1)) };
        if(k.x1 >= DWIDTH) k.x1 = DWIDTH - 1;
        if(k.y1 >= DHEIGHT) k.y1 = DHEIGHT - 1;
        if(k.x0 < 0) k.x0 = 0;
        if(k.y0 < 0) k.y0 = 0;
        tex_here_t at;
        if(TEX(draw)(e, m2_tex_size, x + FR_X, L + FR_Y, ink, &k, m2_tex_bold, c, &at)) {
            if(c && at.found) tex_cursor(e, x, L, c, &at);
            return;
        }
        M2_TEX(-1);
        m2_draw(e, x, L, c);
        return;
    }
    if(!draw_depth) blink_fresh = sel_lit = false;
    draw_depth++;
    if(!meas_depth) meas_run++;     /* V200CRASH: sizes are kept through the drawing */
    meas_depth++;
    draw_expr(e, x, L, c);
    meas_depth--;
    draw_depth--;
    if(draw_depth || !blink_fresh) return;
    blink_fresh = false;
    m2_blink_t *b = &m2_blink;
    if(!b->w) return;
    /* V200CARET: the line it is in, for the glide */
    int w, up, down;
    m2_measure(e, &w, &up, &down);
    b->text = true;
    b->lx = (int16_t)x; b->L = (int16_t)L; b->top = (int16_t)(L - up); b->bot = (int16_t)(L + down);
    b->lit = sel_lit;
    b->lx0 = (int16_t)sel_rx0; b->lx1 = (int16_t)sel_rx1; b->ly0 = (int16_t)sel_ry0; b->ly1 = (int16_t)sel_ry1;
    if(blink_todo == SHAPE_BLOCK && SMOOTH_ON()) {
        blink_shape(SHAPE_BLOCK);           /* (what is under it) */
        draw_lit(e, x, L, b->x0 - FR_X, b->y0 - FR_Y, b->x0 - FR_X + b->w - 1, b->y0 - FR_Y + b->h - 1);
        blink_drawn();
        blink_todo = 0;
        return;
    }
    if(blink_todo) { blink_shape(blink_todo); blink_todo = 0; return; }
    /* the rows the expression covers are kept, it is drawn again without the
       cursor over the box as it was before the cursor, and the box is taken
       (drawing order and black on black can't be told from the pixels) */
    int r0 = L - up + FR_Y, r1 = L + down + FR_Y;
    if(r0 > b->y0) r0 = b->y0;
    if(r1 < b->y0 + b->h - 1) r1 = b->y0 + b->h - 1;
    if(r0 < 0) r0 = 0;
    if(r1 >= DHEIGHT) r1 = DHEIGHT - 1;
    size_t n = (size_t)DWIDTH * (r1 - r0 + 1);
    uint16_t *was = malloc(n * sizeof *was);
    if(!was) { b->w = 0; return; }
    memcpy(was, gint_vram + r0 * DWIDTH, n * sizeof *was);
    for(int y = 0; y < b->h; y++)
        memcpy(gint_vram + (b->y0 + y) * DWIDTH + b->x0, b->under + y * b->w, b->w * sizeof(uint16_t));
    cursor_t none = { NULL, 0 };                    /* no cursor, but drawn as the input line (blue brackets) */
    expr_t const *sel = m2_sel_e;
    bool const smooth = SMOOTH_ON();                /* (V210FONTS: lit here, there is no turning it over below) */
    if(!smooth) m2_sel_e = NULL;                    /* KEYS1: the CLIP run is lit below, once */
    draw_depth++;
    bool const lit = sel_lit;
    draw_expr(e, x, L, &none);
    sel_lit = lit;
    draw_depth--;
    m2_sel_e = sel;
    for(int y = 0; y < b->h; y++)
        memcpy(b->under + y * b->w, gint_vram + (b->y0 + y) * DWIDTH + b->x0, b->w * sizeof(uint16_t));
    if(sel_lit && !smooth)  /* KEYS1: the cursor is lit with the run, and so is what is under it */
        for(int y = 0; y < b->h; y++)
            for(int xx = 0; xx < b->w; xx++) {
                int sx = b->x0 + xx, sy = b->y0 + y;
                if(sx < sel_rx0 || sx > sel_rx1 || sy < sel_ry0 || sy > sel_ry1) continue;
                uint16_t *u = &b->under[y * b->w + xx];
                *u = *u == OS_WHITE ? OS_BLACK : OS_WHITE;
            }
    memcpy(gint_vram + r0 * DWIDTH, was, n * sizeof *was);
    free(was);
    if(sel_lit) blink_drawn();
}

/* KEYS1: the CLIP highlight (measured, OS 02.20): white ink becomes black and every other
   colour white, from the line's top to two rows below its bottom */
static void draw_lit(expr_t const *e, int X, int L, int x0, int y0, int x1, int y1)     /* V210FONTS: an edge's shade has no opposite: the box in black, the line in it once more in white */
{
    int const k[4] = { clipx0, clipx1, clip0, clip1 };
    uint16_t const saved = ink;
    bool const blue = blue_brackets;
    expr_t const *const sel = m2_sel_e;
    if(x0 > clipx0) clipx0 = x0;
    if(x1 < clipx1) clipx1 = x1;
    if(y0 > clip0) clip0 = y0;
    if(y1 < clip1) clip1 = y1;
    ink = OS_BLACK;
    for(int y = clip0 > 0 ? clip0 : 0; y <= clip1 && y < FR_H; y++) hline(clipx0 > 0 ? clipx0 : 0, clipx1 < FR_W ? clipx1 : FR_W - 1, y);
    ink = OS_WHITE;
    lit_pass = true; blue_brackets = false; m2_sel_e = NULL;
    draw_expr(e, X, L, NULL);
    lit_pass = false; blue_brackets = blue; m2_sel_e = sel;
    ink = saved;
    clipx0 = k[0]; clipx1 = k[1]; clip0 = k[2]; clip1 = k[3];
}
static void sel_invert(expr_t const *e, int X, int x0, int x1, int L)
{
    int w, up, down;
    m2_measure(e, &w, &up, &down);
    if(SMOOTH_ON()) {
        int const a = x0 > clipx0 ? x0 : clipx0, b = x1 < clipx1 ? x1 : clipx1, t = L - up > clip0 ? L - up : clip0, d = L + down + 2 < clip1 ? L + down + 2 : clip1;
        sel_rx0 = (a > 0 ? a : 0) + FR_X; sel_rx1 = (b < FR_W ? b : FR_W - 1) + FR_X;
        sel_ry0 = (t > 0 ? t : 0) + FR_Y; sel_ry1 = (d < FR_H ? d : FR_H - 1) + FR_Y;
        if(sel_rx0 > sel_rx1 || sel_ry0 > sel_ry1) return;
        sel_lit = true;
        draw_lit(e, X, L, x0, L - up, x1, L + down + 2);
        m2_blink_t const *const c = &m2_blink;
        if(blink_fresh && !m2_cursor_off) for(int y = 0; y < c->h; y++) for(int i = 0; i < c->w; i++) {     /* (the cursor in it is white) */
            int const sx = c->x0 + i, sy = c->y0 + y;
            if(sx >= sel_rx0 && sx <= sel_rx1 && sy >= sel_ry0 && sy <= sel_ry1) gint_vram[DWIDTH * sy + sx] = OS_WHITE;
        }
        return;
    }
    for(int y = L - up; y <= L + down + 2; y++)
        for(int x = x0; x <= x1; x++) {
            if(y < clip0 || y > clip1 || x < clipx0 || x > clipx1) continue;
            if(x < 0 || x >= FR_W || y < 0 || y >= FR_H) continue;
            int sx = x + FR_X, sy = y + FR_Y;
            if((unsigned)sx >= DWIDTH || (unsigned)sy >= DHEIGHT) continue;
            uint16_t *p = &gint_vram[DWIDTH * sy + sx];
            *p = *p == OS_WHITE ? OS_BLACK : OS_WHITE;
            if(!sel_lit || sx < sel_rx0) sel_rx0 = sx;
            if(!sel_lit || sx > sel_rx1) sel_rx1 = sx;
            if(!sel_lit || sy < sel_ry0) sel_ry0 = sy;
            if(!sel_lit || sy > sel_ry1) sel_ry1 = sy;
            sel_lit = true;
        }
}

static void draw_expr(expr_t const *e, int x, int L, cursor_t const *c)
{
    bool top_call = !e->parent && c;
    if(top_call) { blue_brackets = true; bracket_depth = 0; }
    if(e->n == 0) {
        bool over = m2_ins && c && c->e == e && !e->small;
        if(e->small) outline(x, L + 1, 10, 14);
        else if(!over && !(m2_no_box && !e->parent)) outline(x + 1, L + 1, 16, 20);
        if(c && c->e == e) draw_cursor(e, 0, x, L);
        if(top_call) blue_brackets = false;
        return;
    }
    int const X = x;
    int sel_x0 = -1, sel_x1 = -1;
    for(int i = 0; i <= e->n; i++) {
        if(e == m2_sel_e) {
            /* (measured: the cursor is drawn and blinks as usual at the moving end, and
               is lit with the run: white at its left end) */
            if(i == (m2_sel_a < m2_sel_b ? m2_sel_a : m2_sel_b)) sel_x0 = x;
            if(i == (m2_sel_a < m2_sel_b ? m2_sel_b : m2_sel_a)) sel_x1 = x;
        }
        /* ARR1: the INS cursor takes the place of the item after it (OS 02.20: "|>3" for |33,
           "2|>3" for 2|+3): that item is drawn after it, a single character not at all */
        bool ins_here = m2_ins && c && c->e == e && c->pos == i && i < e->n && !e->small;
        if(c && c->e == e && c->pos == i && !ins_here)
            draw_cursor(e, i, x, L);
        if(i == e->n)
            break;
        item_t const *it = &e->it[i];
        int w, up, down;
        measure_item(it, e, &w, &up, &down);
        switch(it->kind) {
        case IT_GRID:
            grid_draw(it, x, L, c);
            break;
        case IT_CHAR: {
            int bu = 0, bd = 21;
            int flat = e->small ? 17 : 21;
            bd = flat;
            if(bracket_of(it)) bracket_span(e, i, &bu, &bd);
            int room = 0, after;
            if(face->gap[0]) sides(e, i, &room, &after);
            if(bu > 0 || bd > flat) { stretch_top = L - bu; stretch_bot = L + bd - e->small; }     /* V110AUDITGRAPH: small ones too */
            if(!e->small && brace_of(it)) {                 /* LST1 */
                int su, sd;
                brace_span(e, i, &su, &sd);
                if(su > 0 || sd > 21) {
                    if(!m2_whole_chars || (x >= clipx0 && x + w - 1 <= clipx1)) tall_brace(x, L - su + BRACE_UP, L + sd + BRACE_DOWN, L, it->code == '{');
                    break;
                }
            }
            if((!m2_whole_chars || is_token(it->code) || (x >= clipx0 && x + w - 1 <= clipx1 && x <= m2_last_start)) && !(ins_here && !is_token(it->code)))
                glyph(x + room, L, m2_shown_code(e, i), char_small(e));     /* EZ3 */
            else bracket_skip(it->code);
            stretch_top = -1000;
            break; }
        case IT_FRAC:
            draw_frac(it->a, it->b, x, L, c);
            break;
        case IT_MIXED: {
            int aw, au, ad;
            m2_measure(it->a, &aw, &au, &ad);
            m2_draw(it->a, x + MIXED_X, L, c);
            draw_frac(it->b, it->c, x + MIXED_X + aw, L, c);
            break; }
        case IT_SQRT: {
            int aw, au, ad;
            m2_measure(it->a, &aw, &au, &ad);
            int top = L - root_up(e) - inner_rows(e, au), sm = char_small(e) == 2;
            radical(x - sm, top, (L + ad - sm) - top + 1, aw);
            m2_draw(it->a, x + 15, L, c);
            break; }
        case IT_NROOT: {
            int aw, au, ad, bw, bu, bd;
            m2_measure(it->a, &aw, &au, &ad);
            m2_measure(it->b, &bw, &bu, &bd);
            int dx = NROOT_DX(aw), top = L - root_up(e) - inner_rows(e, bu), sm = char_small(e) == 2;
            m2_draw(it->a, x + NROOT_IX - sm, top - 8 - below(it->a, ad), c);
            radical(x + dx - sm, top, (L + bd - sm) - top + 1, bw);
            m2_draw(it->b, x + dx + 15, L, c);
            break; }
        case IT_POW:
            m2_draw(it->a, x + !(in_power(e) || char_small(e) == 2), L - pow_rise(it, e), c);
            break;
        case IT_LOGB: {
            int aw, au, ad, bw, bu, bd;
            m2_measure(it->a, &aw, &au, &ad);
            m2_measure(it->b, &bw, &bu, &bd);
            int xx = x, Lg = L;
            int sm = char_small(e);            /* V101WORK: small in a small row */
            xx += glyph(xx, Lg, 'l', sm);
            xx += glyph(xx, Lg, 'o', sm);
            xx += glyph(xx, Lg, 'g', sm);
            m2_draw(it->a, xx + (sm != 2), Lg + logb_sub(e, it->a, au), c);
            xx += aw;
            /* V110AUDITGRAPH (measured, log₂(1/2)): the brackets as tall as what is in them */
            if(bu > 0 || bd > (sm ? 17 : 21)) { stretch_top = L - bu; stretch_bot = L + bd - (sm != 0); }
            glyph(xx, Lg, '(', sm);
            xx += sm == 2 ? SMALL_ADV : code_width('(', sm);
            glyph(xx + bw, Lg, ')', sm);
            stretch_top = -1000;
            m2_draw(it->b, xx, Lg, c);
            break; }
        case IT_ABS: {
            int aw, au, ad;
            m2_measure(it->a, &aw, &au, &ad);
            for(int k = 0; k < (face->gap[0] && e->small ? 2 : 3); k++) {
                vline(x + 2 + k, L - au - 4, L + ad);
                vline(x + ABS_IN + aw + 3 + k, L - au - 4, L + ad);
            }
            m2_draw(it->a, x + ABS_IN, L, c);
            break; }
        case IT_NOTE: {
            int aw, au, ad, nd = it->code;
            if(nd >= ND_INT) { ends_draw(it, e, x, L, c); break; }
            m2_measure(it->a, &aw, &au, &ad);
            if(nd == ND_BAR) { hline(x + 1, x + aw - 2, L - au - 2); hline(x + 1, x + aw - 2, L - au - 1); }
            if(nd == ND_LINE) { hline(x + 1, x + aw - 2, L + ad + 1); hline(x + 1, x + aw - 2, L + ad); }
            if(nd == ND_DOT || nd == ND_DOTS) for(int k = 0; k < (nd == ND_DOTS ? 2 : 1); k++) {
                int const X = x + aw / 2 - 1 + (nd == ND_DOTS ? k * 7 - 4 : 0), one = it->a->n == 1 && it->a->it[0].kind == IT_CHAR ? it->a->it[0].code : 0;
                int const Y = L - au + ((one >= 'a' && one <= 'z') || one == 0x90 ? e->small ? 0 : 1 : -3);      /* (over a small letter: nearer) */
                for(int r = 0; r < 3; r++) hline(X, X + 2, Y + r);
            }
            if(nd == ND_LIM) {
                int xx = x + (w - 4 - lim_wide(e)) / 2;
                for(char const *q = "lim"; *q; q++) xx += glyph(xx, L, *q, char_small(e));
            }
            m2_draw(it->a, nd == ND_LIM ? x + (w - 4 - aw) / 2 : x, nd == ND_SUB || nd == ND_LIM ? L + note_low(it, e) : L, c);
            break; }
        case IT_SUM: {
            int aw, au, ad;
            sumgeom_t g = sum_geom(it);
            m2_measure(it->a, &aw, &au, &ad);
            if(SMOOTH_ON()) smooth_sign(it->code == 1 ? RS_PROD : RS_SUM, x + g.sign - 4, L - 4, 28, 28, 99, 99, 0);
            else for(int r = 0; r < 28; r++)
                for(int b = 0; b < 32; b++)
                    if(((it->code == 1 ? face->prod : face->sum)[0].row[r] >> (31 - b)) & 1) px(x + g.sign - 4 + b, L - 4 + r);
            m2_draw(it->d, x + g.top, L - g.uy, c);
            m2_draw(it->b, x + g.low, L + g.ly, c);
            glyph(x + g.eq, L + g.ly, '=', char_small(it->b));
            m2_draw(it->c, x + g.start, L + g.ly, c);
            int fu = au, fd = ad;
            if(fu > 0 || fd > 21) { stretch_top = L - fu; stretch_bot = L + fd; }
            glyph(x + g.f, L, '(', false);
            glyph(x + g.f + BIG_ADV + aw, L, ')', false);
            stretch_top = -1000;
            m2_draw(it->a, x + g.f + BIG_ADV, L, c);
            break; }
        case IT_LIM: {
            int aw, au, ad;
            sumgeom_t g = lim_geom(it);
            m2_measure(it->a, &aw, &au, &ad);
            int xx = x + g.sign;
            xx += glyph(xx, L, 'l', false);
            xx += glyph(xx, L, 'i', false);
            glyph(xx, L, 'm', false);
            m2_draw(it->b, x + g.low, L + g.ly, c);
            glyph(x + g.eq, L + g.ly, 0xE691, true);
            m2_draw(it->c, x + g.start, L + g.ly, c);
            if(au > 0 || ad > 21) { stretch_top = L - au; stretch_bot = L + ad; }
            glyph(x + g.f, L, '(', false);
            glyph(x + g.f + BIG_ADV + aw, L, ')', false);
            stretch_top = -1000;
            m2_draw(it->a, x + g.f + BIG_ADV, L, c);
            break; }
        case IT_DERIV: {
            int aw, au, ad, vw = BIG_ADV, bu, bd;
            m2_measure(it->a, &aw, &au, &ad);
            if(it->d && !(it->d->small && it->d->n == 1)) m2_measure(it->d, &vw, &bu, &bd);        /* V210CASUI: the letter it is by */
            /* d/dx as a fraction: bar x+1..x+43, "d" centred above, "dx" below.
               The second derivative (measured): the bar one cell longer, a
               "²" after "d" and after "dx", the rest one cell further right */
            int T = L - AXIS, two = it->code >= 2 ? BIG_ADV : 0, wide = vw - BIG_ADV;
            glyph(x + 1 + (43 - 18 - 1) / 2, T + 1, 'd', false);
            hline(x + 1, x + 43 + two + wide, T + 25);
            hline(x + 1, x + 43 + two + wide, T + 26);
            glyph(x + 1 + (43 - 36 - 1) / 2, T + 30, 'd', false);
            if(it->d && it->d->small && it->d->n == 1 && it->d->it[0].kind == IT_CHAR) glyph(x + 1 + (43 - 36 - 1) / 2 + 18, T + 30, m2_shown_code(it->d, 0), false);      /* (in small letters the fraction stays big: its letter too) */
            else if(it->d) m2_draw(it->d, x + 1 + (43 - 36 - 1) / 2 + 18, T + 30, c);
            else glyph(x + 1 + (43 - 36 - 1) / 2 + 18, T + 30, 0x90, false);
            if(two) {
                glyph(x + 31, T + 1, 0xE5C0 + it->code, false);
                glyph(x + 40 + wide, T + 30, 0xE5C0 + it->code, false);
            }
            x += two + wide;
            w -= two + wide;
            /* (f), the brackets stretched over f */
            int fu = au, fd = ad;
            if(fu > 0 || fd > 21) { stretch_top = L - fu; stretch_bot = L + fd; }
            glyph(x + 44, L, '(', false);
            glyph(x + 62 + aw, L, ')', false);
            stretch_top = -1000;
            m2_draw(it->a, x + 62, L, c);
            if(!it->b) { x -= two + wide; w += two + wide; break; }
            int bx = x + 62 + aw + 17;
            for(int k = 0; k < 3; k++) vline(bx + k, L, L + 33);
            int sx = bx + 3 + 6;
            glyph(sx + 1, L + 17, it->d && it->d->n && it->d->it[0].kind == IT_CHAR ? m2_shown_code(it->d, 0) : 0x90, true);
            glyph(sx + SMALL_ADV, L + 17, '=', true);
            m2_draw(it->b, sx + 23, L + 17, c);
            break; }
        case IT_INTEG: {
            int aw, au, ad, bw = 0, bu = 0, bd = 17, cw = 0, cu = 0, cd = 17;
            m2_measure(it->a, &aw, &au, &ad);
            if(it->b) { m2_measure(it->b, &bw, &bu, &bd); m2_measure(it->c, &cw, &cu, &cd); }
            int lw = bw > cw ? bw : cw;
            /* V110AUDITGRAPH (measured, ∫ from 0 to π/2 and from 1/2 to 1): a taller limit lengthens the sign on its side */
            int over = it->b ? cu + below(it->c, cd) : 0, under = bu + bd - 17;
            if(SMOOTH_ON()) smooth_sign(RS_INT, x, L - 15 - over, 47 + over + under, 47, 15, 30, over);
            else for(int r = -over; r < 47 + under; r++) {
                int s = r < 15 - over ? r + over : r < 15 ? 15 : r < 30 ? r : r < 30 + under ? 30 : r - under;
                for(int b = 0; b < 18; b++)
                    if((face->integral[0].row[s] >> (17 - b)) & 1) px(x + b, L - 15 + r);
            }
            if(it->b) {
                m2_draw(it->c, x + INT_LIM_X, L - 15 - below(it->c, cd), c);
                m2_draw(it->b, x + INT_LIM_X, L + 20 + bu, c);
            }
            int xx = x + INT_LIM_X + lw + 2;
            m2_draw(it->a, xx, L, c);
            xx += aw;
            xx += glyph(xx, L, 'd', it->d ? char_small(it->d) : 0);
            if(it->d) m2_draw(it->d, xx, L, c);
            else glyph(xx, L, 0x90, false);
            break; }
        case IT_POWB: {
            int aw, au, ad;
            m2_measure(it->a, &aw, &au, &ad);
            m2_draw(it->a, x, L, c);
            m2_draw(it->b, x + aw + 1, L - 6, c);
            break; }
        }
        if(ins_here) {
            if(it->kind != IT_CHAR || is_token(it->code)) {     /* more than one character: cleared under the arrow */
                uint16_t sv = ink;
                ink = OS_WHITE;
                for(int r = 0; r < 22; r++)
                    for(int b = 0; b < 17; b++) px(x + b, L + r);
                ink = sv;
            }
            draw_cursor(e, i, x, L);
        }
        x += w;
    }
    if(e == m2_sel_e && sel_x0 >= 0 && sel_x1 > sel_x0) sel_invert(e, X, sel_x0, sel_x1 - 1, L);
    if(top_call) blue_brackets = false;
}

void m2_places(expr_t const *e, int *x)
{
    if(m2_tex_size >= 0 && TEX(places)(e, m2_tex_size, x)) return;
    int W = 0, deep = 0;
    for(int k = 0; k <= e->n; k++) {
        int w = 0, up, down;
        x[k] = deep ? -1 : W;
        if(k == e->n) { x[k] = W; break; }
        measure_item(&e->it[k], e, &w, &up, &down);
        W += w;
        deep += bracket_of(&e->it[k]);
        if(deep < 0) deep = 0;
    }
}
int m2_x_of(expr_t const *e, int i)
{
    int tx;
    if(m2_tex_size >= 0 && TEX(x_of)(e, m2_tex_size, i, &tx)) return tx;
    int x = 0, w, up, down, before = 0, after;
    for(int k = 0; k < i; k++) { measure_item(&e->it[k], e, &w, &up, &down); x += w; }
    if(face->gap[0] && i < e->n && e->it[i].kind == IT_CHAR) sides(e, i, &before, &after);
    return x + before;
}

void m2_draw_color(expr_t const *e, int x, int L, uint16_t color)
{
    uint16_t saved = ink;
    ink = color;
    m2_draw(e, x, L, NULL);
    ink = saved;
}

int m2_draw_label(char const *s, int up, int x, bool ends, int L, uint16_t color)
{
    expr_t *const e = m2_new(NULL, 0, false);
    if(!e) return x;
    cursor_t c = { e, 0 };
    m2_insert_string(&c, s);
    for(int i = 0; i < up && i < e->n; i++) e->it[i].up = 1;
    int w, u, d;
    m2_measure(e, &w, &u, &d);
    if(ends) x -= w;
    m2_draw_color(e, x, L, color);
    m2_free(e);
    return x + w;
}

//--- Text form --------------------------------------------------------------

static int put(char *out, int n, int size, char const *s)
{
    while(*s && n + 1 < size) out[n++] = *s++;
    out[n] = 0;
    return n;
}

/* Fractions -> ((a)/(b)), mixed -> (a+(b)/(c)), roots -> sqrt(a) and
   root(a,b), powers -> ^(a), log_a(b) -> logb(a,b), tokens -> sin( ..., Ans;
   Casio codes -> ASCII names (pi, e, deg, x, theta, i, ->). */
static bool e10_digit(item_t const *it)
{
    return it->kind == IT_CHAR && ((it->code >= '0' && it->code <= '9') || it->code == '.');
}

/* Where the ×10 number whose mark is at item i ends (the item after its exponent), or -1:
   ᴇ with an optional sign and digits after it, or ×10 and its exponent box */
static bool e10_box(expr_t const *e, int i);
static int e10_end(expr_t const *e, int i)
{
    if(e10_box(e, i)) return i + 3;
    if(i >= e->n || e->it[i].kind != IT_CHAR || e->it[i].code != 0x0F) return -1;
    int k = i + 1;
    if(k < e->n && e->it[k].kind == IT_CHAR && (e->it[k].code == 0x87 || e->it[k].code == '-' || e->it[k].code == '+')) k++;
    while(k < e->n && e10_digit(&e->it[k])) k++;
    return k;
}

/* item i starts a ×10□ (Sci Notation): the ×10 pair and its exponent box */
static bool e10_box(expr_t const *e, int i)
{
    return i + 2 < e->n && e->it[i].kind == IT_CHAR && e->it[i].code == 0xE6F4 && e->it[i + 1].kind == IT_CHAR
        && e->it[i + 1].code == 0xE6F5 && e->it[i + 2].kind == IT_POW;
}

bool m2_frac_mark;               /* V110AUDITMATHS: the linear fraction mark comes out as "`/" (sheet_calc.c sh_ascii) */

static int ascii_expr(expr_t const *e, char *out, int n, int size)
{
    static struct { uint16_t code; char const *ascii; } const map[] = {
        { 0xA9, "*" }, { 0xB9, "/" }, { 0x86, "sqrt" }, { 0x87, "~" }, { 0x0F, "*10^" },
        { 0xE64F, "pi" }, { 0xE5C2, "^2" }, { 0xE5CA, "^(-1)" }, { 0x8C, "deg" },
        { 0x90, "x" }, { 0xE647, "theta" }, { 0x7F50, "i" }, { 0x7F54, "`ang" }, { 0xE691, "`>" },     /* CX1: the polar mark was "<", which is "less than"; WA1: the store is "`>", ">" the relation */
        { 0xE6F4, "*" }, { 0xE6F5, "10" }, { 0x65, "e" },
        { 0xE6F1, "`y" },                   /* GT4: the italic y of y1 (fn_fnmem.c) */
        { 0x10, "<=" }, { 0x11, "<>" }, { 0x12, ">=" },      /* WA1: not-equal "<>": "3! = 4" is "3!=4" */
        { 0x9C, "`dg" }, { 0xAC, "`rd" }, { 0xBC, "`gr" },          /* CX1: the angle marks (fn_cplx.c) */
        { 0xBB, "/" },                       /* the linear fraction mark (matrix_ui.c) */
        { 0xE5BE, "`pm" },                   /* V210CHECK: x=±3 (chk.c); a Syntax ERROR to everything else, as "?" was */
        /* typed from the Catalog */
        { 0xB5, "10" }, { 0xE5B1, "nPr" }, { 0x1C, "nCr" },
    };
    int close_at = -1, grouped = -1;    /* EZ1: where an ᴇ number's exponent ends; a ×10 number bracketed */
    bool close2 = false;
    for(int i = 0; i < e->n; i++) {
        item_t const *it = &e->it[i];
        if(i == close_at) { n = put(out, n, size, close2 ? "))" : ")"); close_at = -1; }
        /* EZ1: an ᴇ number (×10 Key: Sci Notation) is one value: 1÷2ᴇ3 is 1÷(2×10^3), ᴇ2 alone 1×10^2;
           2×10□3 the same, in every app (Calculate's history brackets it on EXE: no second bracket then) */
        if(e10_digit(it) && (i == 0 || !e10_digit(&e->it[i - 1]))) {
            int j = i;
            while(j < e->n && e10_digit(&e->it[j])) j++;
            int end = e10_end(e, j);
            if(end >= 0) {
                bool wrapped = i > 0 && e->it[i - 1].kind == IT_CHAR && e->it[i - 1].code == '('
                    && end < e->n && e->it[end].kind == IT_CHAR && e->it[end].code == ')';
                if(!wrapped) { n = put(out, n, size, "("); grouped = end; }
            }
        }
        if(e10_box(e, i)) {
            n = put(out, n, size, "*10^(");
            n = ascii_expr(e->it[i + 2].a, out, n, size);
            n = put(out, n, size, grouped == i + 3 ? "))" : ")");
            if(grouped == i + 3) grouped = -1;
            i += 2;
            continue;
        }
        if(it->kind == IT_CHAR && it->code == 0x0F && close_at < 0) {
            bool mant = i > 0 && e10_digit(&e->it[i - 1]);
            int k = e10_end(e, i);
            if(mant && grouped == k) { n = put(out, n, size, "*10^("); grouped = -1; close2 = true; }
            else if(mant) { n = put(out, n, size, "*10^("); close2 = false; }
            else { n = put(out, n, size, "(1*10^("); close2 = true; }
            close_at = k;
            continue;
        }
        switch(it->kind) {
        case IT_GRID: {                    /* the linear form: [[a,b][c,d]] */
            int cols = it->code & 255, count = (it->code >> 8) * cols;
            n = put(out, n, size, "[");
            for(int k = 0; k < count; k++) {
                n = put(out, n, size, k % cols ? "," : "[");
                if(m2_grid_cell(it, k)) n = ascii_expr(m2_grid_cell(it, k), out, n, size);
                if(k % cols == cols - 1) n = put(out, n, size, "]");
            }
            n = put(out, n, size, "]");
            break; }
        case IT_CHAR: {
            char const *s = NULL;
            char cat[32];
            if(it->code >= TOK_BASE && it->code < TOK_COUNT_) s = tok_ascii[it->code - TOK_BASE];
            else if(is_token(it->code)) { cat_token_ascii(it->code, cat, sizeof cat); s = cat; }
            for(unsigned k = 0; !s && k < sizeof map / sizeof *map; k++)
                if(map[k].code == it->code) s = map[k].ascii;
            if(it->code == 0xBB && m2_frac_mark) s = "`/";
            if(it->code == 0xB8 && m2_frac_mark) s = "`v";     /* V110AUDITMATHS: the x-th root sign of a one-line field */
            /* V110AUDITMATHS: 3² with 5 after it is no 3^25 (a Syntax ERROR, as on the OS) */
            if(it->code == 0xE5C2 && i + 1 < e->n && e->it[i + 1].kind == IT_CHAR && ((e->it[i + 1].code >= '0' && e->it[i + 1].code <= '9') || e->it[i + 1].code == '.')) s = "^(2)";
            if(m2_frac_mark && it->code == 0xE5C2) s = "^(+2)";     /* V110KEYS: a one-line field: before the ^ to its left (sheet_calc.c) */
            if(m2_frac_mark && it->code == 0xE5CA) s = "^(+-1)";
            if(m2_frac_mark && it->code == TOK_FEXP) s = "`e(";
            if(!s && it->code == 0xE69E) s = "`to";            /* V210UNITS: here, as each row of map costs every character */
            if(s) n = put(out, n, size, s);
            else if(it->code < 0x80) { char t[2] = { (char)it->code, 0 }; n = put(out, n, size, t); }
            else n = put(out, n, size, "?");
            break; }
        case IT_FRAC:
            n = put(out, n, size, "((");
            n = ascii_expr(it->a, out, n, size);
            n = put(out, n, size, ")/(");
            n = ascii_expr(it->b, out, n, size);
            n = put(out, n, size, "))");
            break;
        case IT_MIXED:
            n = put(out, n, size, "mixed(");
            n = ascii_expr(it->a, out, n, size);
            n = put(out, n, size, ",");
            n = ascii_expr(it->b, out, n, size);
            n = put(out, n, size, ",");
            n = ascii_expr(it->c, out, n, size);
            n = put(out, n, size, ")");
            break;
        case IT_SQRT:
            n = put(out, n, size, "sqrt(");
            n = ascii_expr(it->a, out, n, size);
            n = put(out, n, size, ")");
            break;
        case IT_NROOT:
            n = put(out, n, size, "root(");
            n = ascii_expr(it->a, out, n, size);
            n = put(out, n, size, ",");
            n = ascii_expr(it->b, out, n, size);
            n = put(out, n, size, ")");
            break;
        case IT_POW:
            n = put(out, n, size, "^(");
            n = ascii_expr(it->a, out, n, size);
            n = put(out, n, size, ")");
            break;
        case IT_LIM:
            n = put(out, n, size, "limit(");
            n = ascii_expr(it->a, out, n, size);
            n = put(out, n, size, ",");
            n = ascii_expr(it->b, out, n, size);
            n = put(out, n, size, ",");
            n = ascii_expr(it->c, out, n, size);
            n = put(out, n, size, ")");
            break;
        case IT_SUM:
            n = put(out, n, size, it->code == 1 ? "product(" : "sigma(");
            n = ascii_expr(it->a, out, n, size);
            n = put(out, n, size, ",");
            n = ascii_expr(it->b, out, n, size);
            n = put(out, n, size, ",");
            n = ascii_expr(it->c, out, n, size);
            n = put(out, n, size, ",");
            n = ascii_expr(it->d, out, n, size);
            n = put(out, n, size, ")");
            break;
        case IT_DERIV:
            if(it->d) {                     /* V210CASUI: diff(f,t,3), as it is written on one line */
                n = put(out, n, size, "diff(");
                n = ascii_expr(it->a, out, n, size);
                n = put(out, n, size, ",");
                n = ascii_expr(it->d, out, n, size);
                if(it->code >= 2) { char o[4] = { ',', (char)('0' + it->code), 0 }; n = put(out, n, size, o); }
                n = put(out, n, size, ")");
                break;
            }
            n = put(out, n, size, it->code == 2 ? "deriv2(" : "deriv(");
            n = ascii_expr(it->a, out, n, size);
            n = put(out, n, size, ",");
            n = ascii_expr(it->b, out, n, size);
            n = put(out, n, size, ")");
            break;
        case IT_INTEG:
            n = put(out, n, size, it->d ? "integrate(" : "integ(");
            n = ascii_expr(it->a, out, n, size);
            if(it->d) { n = put(out, n, size, ","); n = ascii_expr(it->d, out, n, size); }
            if(it->b) {
                n = put(out, n, size, ",");
                n = ascii_expr(it->b, out, n, size);
                n = put(out, n, size, ",");
                n = ascii_expr(it->c, out, n, size);
            }
            n = put(out, n, size, ")");
            break;
        case IT_ABS:
            n = put(out, n, size, "abs(");
            n = ascii_expr(it->a, out, n, size);
            n = put(out, n, size, ")");
            break;
        case IT_NOTE: if(it->a) n = ascii_expr(it->a, out, n, size); break;
        case IT_POWB:
            n = put(out, n, size, "(");
            n = ascii_expr(it->a, out, n, size);
            n = put(out, n, size, ")^(");
            n = ascii_expr(it->b, out, n, size);
            n = put(out, n, size, ")");
            break;
        case IT_LOGB:
            n = put(out, n, size, "logb(");
            n = ascii_expr(it->a, out, n, size);
            n = put(out, n, size, ",");
            n = ascii_expr(it->b, out, n, size);
            n = put(out, n, size, ")");
            break;
        }
    }
    if(close_at >= 0) n = put(out, n, size, close2 ? "))" : ")");
    return n;
}

bool m2_ascii_cut;
void m2_to_ascii(expr_t const *e, char *out, int size)
{
    out[0] = 0;
    m2_ascii_cut = ascii_expr(e, out, 0, size) + 1 >= size;
    pn_ascii_powers(out, size);     /* NOV0FIX1: sin²(x) typed in a CG+ field: (sin(x))^(2) */
    fnmem_prep(out, size);   /* GT4: y1(2) (fn_fnmem.c) */
    fn_prep(out, size);      /* nPr, Rmdr, Ran#, d²/dx², SolveN...: fn_solve.c */
}


/* One-line Casio text of an expression (graph labels): characters as they
   are, a one-digit power as a superscript digit (x² = E5C2), other templates
   in linear form */
static bool lin_shown;          /* EZ3: m2_to_shown: the letters as they are drawn */
static bool lin_label;          /* V1GRAPH: m2_to_label: and a fraction as the graph label writes it */
static bool lin_os;             /* V110DYNA: m2_to_os: as Dyna Graph writes a formula: x^(3), and a fraction among others in brackets */
static int lin(expr_t const *e, char *out, int n, int size)
{
    for(int i = 0; i < e->n && n < size - 8; i++) {
        item_t const *it = &e->it[i];
        if(it->kind == IT_CHAR) {
            if(is_token(it->code)) n = put(out, n, size, tok_text(it->code));
            else if(it->code > 0xff) { out[n++] = it->code >> 8; out[n++] = it->code & 0xff; out[n] = 0; }
            else { out[n++] = lin_shown ? m2_shown_code(e, i) : it->code; out[n] = 0; }
            continue;
        }
        if(it->kind == IT_POW && it->a->n == 1 && it->a->it[0].kind == IT_CHAR
           && (lin_os ? it->a->it[0].code == '2' : it->a->it[0].code >= '0' && it->a->it[0].code <= '9')) {
            out[n++] = (char)0xE5; out[n++] = (char)(0xC0 + it->a->it[0].code - '0'); out[n] = 0;
            continue;
        }
        if(it->kind == IT_GRID) {
            int cols = it->code & 255, count = (it->code >> 8) * cols;
            n = put(out, n, size, "[");
            for(int k = 0; k < count; k++) {
                n = put(out, n, size, k % cols ? "," : "[");
                if(m2_grid_cell(it, k)) n = lin(m2_grid_cell(it, k), out, n, size);
                if(k % cols == cols - 1) n = put(out, n, size, "]");
            }
            n = put(out, n, size, "]");
            continue;
        }
        if(it->kind == IT_NOTE && it->code >= ND_INT && it->code < ND_ENDS) {        /* V210WORKING: the sign, [from,to] */
            n = put(out, n, size, it->code == ND_INT ? "\xe6\xbb" : it->code == ND_SUM ? "Sum" : "Product");
            if(!it->b && !it->c) continue;
            n = put(out, n, size, "[");
            if(it->b) n = lin(it->b, out, n, size);
            n = put(out, n, size, ",");
            if(it->c) n = lin(it->c, out, n, size);
            n = put(out, n, size, "]");
            continue;
        }
        expr_t *s[4];
        int k = slots(it, s);
        if(lin_label && it->kind == IT_FRAC && k == 2) {
            /* V1GRAPH: a fraction as the OS's graph label writes it: the parts either side of its own sign,
               a part in brackets unless it is one number or one letter (measured: 1/x "1⌟x", 60/(x-x^2)
               "60⌟(x-x²)", (x+1)/(x-1) "(x+1)⌟(x-1)", x/2 "x⌟2", 2/(3x) "2⌟(3x)") */
            bool wrap = lin_os && e->n > 1;
            if(wrap) n = put(out, n, size, "(");
            for(int j = 0; j < 2; j++) {
                bool num = s[j]->n > 0, bare;
                for(int q = 0; q < s[j]->n; q++) {
                    item_t const *c = &s[j]->it[q];
                    if(c->kind != IT_CHAR || !((c->code >= '0' && c->code <= '9') || c->code == '.')) num = false;
                }
                bare = num || (s[j]->n == 1 && s[j]->it[0].kind == IT_CHAR);
                if(j) n = put(out, n, size, "\xbb");
                if(!bare) n = put(out, n, size, "(");
                n = lin(s[j], out, n, size);
                if(!bare) n = put(out, n, size, ")");
            }
            if(wrap) n = put(out, n, size, ")");
            continue;
        }
        if(it->kind == IT_SQRT) n = put(out, n, size, "\x86(");
        else if(it->kind == IT_POW) n = put(out, n, size, "^(");
        else n = put(out, n, size, "(");
        for(int j = 0; j < k; j++) {
            if(j) n = put(out, n, size, it->kind == IT_FRAC ? ")\xb9(" : ",");
            n = lin(s[j], out, n, size);
        }
        n = put(out, n, size, ")");
    }
    return n;
}

void m2_to_linear(expr_t const *e, char *out, int size)
{
    out[0] = 0;
    lin(e, out, 0, size);
}

void m2_to_shown(expr_t const *e, char *out, int size)
{
    lin_shown = true;
    m2_to_linear(e, out, size);
    lin_shown = false;
}

void m2_to_os(expr_t const *e, char *out, int size)
{
    lin_label = lin_os = true;
    m2_to_linear(e, out, size);
    lin_label = lin_os = false;
}

void m2_to_label(expr_t const *e, char *out, int size)
{
    lin_label = true;
    m2_to_shown(e, out, size);
    lin_label = false;
}


//--- UX2: Casio's rules for the keys that take the value typed before them --------

/* Does this item end a run of values written side by side (2x, 2sin(30), (1+2))? */
static bool chain_stop(item_t const *it)
{
    if(it->kind != IT_CHAR) return false;
    uint16_t k = it->code;
    return k == '+' || k == '-' || k == 0xA9 || k == 0xB9 || k == 0x89 || k == 0x99 || k == 0x87
        || k == '=' || k == ',' || k == ':' || k == 0xE691 || k == '<' || k == '>' || k == 0x10
        || k == 0x11 || k == 0x12 || k == '{' || k == '}' || k == '[' || k == ']'
        || k == 0x7F54;                     /* CX1: the polar mark (OS: 2∠π then FRAC 3 is 2∠(π/3)) */
}

bool m2_in_exp10(cursor_t const *c)
{
    expr_t *p = c->e->parent;
    int i = c->e->parent_item;
    return p && p->it[i].kind == IT_POW && i > 0 && p->it[i - 1].kind == IT_CHAR && p->it[i - 1].code == 0xE6F5;
}

/* V1APPS3 (measured, OS 02.20): an entered row has its open brackets closed at its end:
   sin(x+cos(x becomes sin(x+cos(x)), cos(T becomes cos(T) */
void gt_close_brackets(expr_t *e)
{
    if(!e) return;
    int depth = 0;
    for(int k = 0; k < e->n; k++) {
        item_t const *it = &e->it[k];
        if(it->a) gt_close_brackets(it->a);
        if(it->b) gt_close_brackets(it->b);
        if(it->c) gt_close_brackets(it->c);
        if(it->d) gt_close_brackets(it->d);
        if(it->kind != IT_CHAR) continue;
        if(it->code == '(') depth++;
        else if(it->code == ')') { if(depth) depth--; }
        else if(it->code >= TOK_BASE || (it->code >= 0xD000 && it->code < 0xE000)) {
            char const *t = m2_token_text(it->code);
            if(t && *t && t[strlen(t) - 1] == '(') depth++;
        }
    }
    cursor_t c = { e, e->n };
    while(depth-- > 0) m2_insert_char(&c, ')');
}
/* V110AUDITGRAPH (measured, Graph&Table and Dyna Graph, OS 02.20): an entered row is kept with its ÷ as fractions and
   its ×10 numbers in brackets: 1÷x+1 is 1/x + 1, x÷2x is x/(2x), 1÷2×x is 1/2 × x, 1÷2÷x is (1/2)/x, 2×x÷3 is
   (2×x)/3, (x+1)÷(x-1) loses its brackets, x-÷2 is x-□/2, 2×10□3 is (2×10□3). The top is all of the term
   before the ÷ (a sign in front of it too), the bottom goes on to the next + - × ÷ , or bracket: what the value was. */
static bool div_sign(item_t const *it) { return it->kind == IT_CHAR && (it->code == '-' || it->code == '+' || it->code == 0x87 || it->code == 0x89 || it->code == 0x99); }
static bool div_bare(expr_t const *e)           /* one bracket round all of it */
{
    int depth = 0;
    if(e->n < 2 || e->it[0].kind != IT_CHAR || e->it[0].code != '(') return false;
    for(int k = 0; k < e->n; k++) {
        depth += bracket_of(&e->it[k]);
        if(!depth) return k == e->n - 1;
    }
    return false;
}
void m2_as_stored(expr_t *e)
{
    enum { DEEP = 24 };
    int from[DEEP], depth = 0;                  /* where the term being read began, by bracket */
    from[0] = 0;
    for(int i = 0; i < e->n; i++) {
        item_t *it = &e->it[i];
        if(it->kind != IT_CHAR) {
            expr_t *s[4];
            int k = slots(it, s);
            for(int q = 0; q < k; q++) m2_as_stored(s[q]);
            continue;
        }
        if(e10_digit(it) && (i == 0 || !e10_digit(&e->it[i - 1]))) {
            int j = i;
            while(j < e->n && e10_digit(&e->it[j])) j++;
            bool in = i > 0 && e->it[i - 1].kind == IT_CHAR && e->it[i - 1].code == '(' && j + 3 < e->n
                && e->it[j + 3].kind == IT_CHAR && e->it[j + 3].code == ')';
            if(e10_box(e, j)) {
                if(!in) {
                    cursor_t c = { e, j + 3 };
                    m2_insert_char(&c, ')');
                    c.pos = i;
                    m2_insert_char(&c, '(');
                    j++;
                }
                i = j + 2 + !in;                /* (on its last item) */
                continue;
            }
        }
        if(it->code == 0xE6F4 && e10_box(e, i) && !(i > 0 && e->it[i - 1].kind == IT_CHAR && e->it[i - 1].code == '(')) {      /* V110KEYS (measured): with no number before it too */
            cursor_t c = { e, i + 3 };
            m2_insert_char(&c, ')');
            c.pos = i;
            m2_insert_char(&c, '(');
            i += 4;
            continue;
        }
        int b = bracket_of(it);
        if(b > 0) { if(++depth >= DEEP) return; from[depth] = i + 1; continue; }
        if(b < 0) { if(depth) depth--; continue; }
        if(it->code == 0xB9) {
            int a = from[depth], z = i + 1, d = 0;
            while(z < e->n && div_sign(&e->it[z])) z++;
            for(; z < e->n; z++) {
                int w = bracket_of(&e->it[z]);
                if(!d && (w < 0 || (!w && chain_stop(&e->it[z])))) break;
                d += w;
            }
            expr_t *part[2] = { m2_copy_range(e, a, i), m2_copy_range(e, i + 1, z) };
            if(part[0] && part[1]) {
                m2_delete_range(e, a, z);
                cursor_t c = { e, a };
                m2_insert_template(&c, IT_FRAC);
                for(int q = 0; q < 2; q++) {
                    while(div_bare(part[q])) { m2_delete_range(part[q], part[q]->n - 1, part[q]->n); m2_delete_range(part[q], 0, 1); }
                    cursor_t s = { q ? e->it[a].b : e->it[a].a, 0 };
                    if(s.e) { m2_insert_expr(&s, part[q]); m2_as_stored(s.e); }
                }
            }
            m2_free(part[0]);
            m2_free(part[1]);
            i = a;
            continue;
        }
        /* a sign after nothing or an operator is its value's; any other + or -, a relation or a comma starts a term */
        bool first = i == from[depth] || (e->it[i - 1].kind == IT_CHAR && (e->it[i - 1].code == 0xA9 || div_sign(&e->it[i - 1])));
        if(it->code != 0xA9 && chain_stop(it) && !(div_sign(it) && first)) from[depth] = i + 1;
    }
}

/* The run of values that ends at item i (back to an operator, or to the bracket it is inside) */
static int chain_start(expr_t const *e, int i)
{
    int j = i;
    while(j > 0) {
        item_t const *it = &e->it[j - 1];
        if(chain_stop(it)) break;
        int b = bracket_of(it);
        if(b > 0) break;                       /* the bracket the cursor is inside */
        if(b < 0) {                            /* a closed bracket: back to its match */
            int depth = 0, k;
            for(k = j - 1; k >= 0; k--) {
                int bb = bracket_of(&e->it[k]);
                if(bb < 0) depth++;
                if(bb > 0 && --depth == 0) break;
            }
            j = k < 0 ? 0 : k;
            continue;
        }
        j--;
    }
    return j;
}

/* ... and the run that starts at item i */
static int chain_end(expr_t const *e, int i)
{
    int j = i;
    while(j < e->n) {
        item_t const *it = &e->it[j];
        if(chain_stop(it)) break;
        int b = bracket_of(it);
        if(b < 0) break;
        if(b > 0) {
            int depth = 0, k;
            for(k = j; k < e->n; k++) {
                int bb = bracket_of(&e->it[k]);
                if(bb > 0) depth++;
                if(bb < 0 && --depth == 0) break;
            }
            j = k < e->n ? k + 1 : e->n;
            continue;
        }
        j++;
    }
    return j;
}

static void set_small(expr_t *e)
{
    e->small = true;
    for(int i = 0; i < e->n; i++) {
        expr_t *s[4];
        for(int q = slots(&e->it[i], s) - 1; q >= 0; q--) set_small(s[q]);
    }
}

/* UX4: the whole expression in the small size (the Working viewer) */
void m2_set_small(expr_t *e) { set_small(e); }
void m2_typed_size(expr_t *e, bool small)
{
    if(!e || e->small == small) return;
    e->small = small;
    for(int i = 0; i < e->n; i++) resize(&e->it[i], small);
}
char const *m2_token_text(uint16_t code) { return tok_text(code); }

/* BASEN1: one character of the small maths font, its cell's top left at x, y (frame), in colour c */
/* V101SHEET: the columns a small-font glyph inks: its first in *x0, the count returned (0: none) */
int m2_small_ink(uint16_t code, int *x0)
{
    if(SMOOTH_ON() && code != ' ' && rfont_m(code, 0, 0, 0, NULL, &(rf_glyph_t){ 0 })) return ink_look(code, 1, x0, 1);
    if(code == 0x7F50) code = 'i';
    if(code >> 8 == 0xE5) code = 217 + (code & 0xFF);
    else if(code >> 8 == 0xE6) code = 471 + (code & 0xFF);
    else if(code > 0xD8) return 0;
    uint8_t const *g = rom_at(0x804ae804u + 36 * code);
    unsigned all = 0;
    for(int r = 0; r < 18; r++, g += 2) all |= (g[0] << 8) | g[1];
    if(!all) return 0;
    int a = 0, b = 15;
    while(!(all & (0x8000 >> a))) a++;
    while(!(all & (0x8000 >> b))) b--;
    *x0 = a;
    return b - a + 1;
}

void m2_small_char(int x, int y, uint16_t code, uint16_t c)
{
    uint16_t saved = ink;
    ink = c;
    glyph1(x, y, code, true);
    ink = saved;
}

/* Items a..b-1 of src move to the end of dst */
static void take_items(expr_t *dst, expr_t *src, int a, int b)
{
    for(int k = a; k < b; k++) {
        cursor_t c = { dst, dst->n };
        item_t *it = insert_item(&c);
        if(!it) break;
        *it = src->it[k];
        memset(&src->it[k], 0, sizeof *it);
        expr_t *s[4];
        for(int q = slots(it, s) - 1; q >= 0; q--) {
            s[q]->parent = dst;
            s[q]->parent_item = dst->n - 1;
            if(dst->small) set_small(s[q]);
        }
    }
    memmove(&src->it[a], &src->it[b], (src->n - b) * sizeof *src->it);
    src->n -= b - a;
    renumber(src, a);
}

/* The fraction, mixed-fraction and nth-root keys (measured on OS 02.20):
   fraction: what is written before the cursor, back to an operator, becomes the
     numerator and what follows it the denominator; the cursor goes to the
     denominator (6 FRAC: 6 over an empty box). Nothing before: an empty fraction.
   nth root: the same, as the index and what the root is of.
   mixed fraction: whole digits before the cursor become the whole part and the
     cursor goes to the numerator; anything else before it: the key is ignored. */
void m2_insert_capture(cursor_t *c, int kind)
{
    expr_t *e = c->e;
    int pos = c->pos, s = chain_start(e, pos), t = chain_end(e, pos);
    if(kind != IT_FRAC && kind != IT_NROOT && kind != IT_MIXED) { m2_insert_template(c, kind); return; }
    if(kind == IT_MIXED) {
        for(int k = s; k < pos; k++)
            if(e->it[k].kind != IT_CHAR || e->it[k].code < '0' || e->it[k].code > '9') return;
        t = pos;
    }
    if(s == pos) { m2_insert_template(c, kind); return; }
    cursor_t at = { e, pos };
    m2_insert_template(&at, kind);
    if(e->n <= pos || e->it[pos].kind != kind) return;
    if(t > pos) take_items(e->it[pos].b, e, pos + 1, t + 1);
    take_items(e->it[pos].a, e, s, pos);
    c->e = e->it[s].b;
    c->pos = 0;
}

/* ARR1: INS (SHIFT DEL) then √ (measured on OS 02.20): the run that starts at the cursor, up
   to an operator, with the sign it starts with, goes inside: |33 -> √(33), 1+|7/6 -> 1+√(7/6),
   |2+3 -> √(2)+3, 2|+3 -> 2√(+3). Nothing there (the end of the line): an empty template, as
   without INS. The cursor goes to the start of the slot. */
void m2_insert_wrap(cursor_t *c, int kind)
{
    expr_t *e = c->e;
    int pos = c->pos, t = pos;
    if(t < e->n && e->it[t].kind == IT_CHAR) {
        uint16_t k = e->it[t].code;
        if(k == '+' || k == '-' || k == 0x89 || k == 0x99 || k == 0x87) t++;
    }
    t = chain_end(e, t);
    if(t == pos) { m2_insert_template(c, kind); return; }
    cursor_t at = { e, pos };
    m2_insert_template(&at, kind);
    if(e->n <= pos || e->it[pos].kind != kind) return;
    take_items(e->it[pos].a, e, pos + 1, t + 1);
    c->e = e->it[pos].a;
    c->pos = 0;
}

/* A copy of src's items goes in at the cursor (a result into a formula) */
void m2_move_expr(expr_t *e, expr_t *src)
{
    int const n = src->n, from = e->n;
    if(!n) return;
    if(!from) {                                 /* (the most: they change their rows) */
        item_t *const it = e->it;
        int const cap = e->cap;
        e->it = src->it; e->cap = src->cap;
        src->it = it; src->cap = cap;
    }
    else {
        if(from + n > e->cap) {
            int const cap = from + n > 2 * e->cap ? from + n : 2 * e->cap;
            item_t *const p = realloc(e->it, (size_t)cap * sizeof *p);
            if(!p) return;
            e->it = p; e->cap = cap;
        }
        memcpy(e->it + from, src->it, (size_t)n * sizeof *e->it);
    }
    e->n = from + n;
    src->n = 0;
    for(int k = from; k < e->n; k++) {
        expr_t *s[4];
        for(int q = slots(&e->it[k], s) - 1; q >= 0; q--) {
            s[q]->parent = e;
            s[q]->parent_item = k;
            if(e->small) set_small(s[q]);
        }
    }
}
void m2_insert_expr(cursor_t *c, expr_t const *src)
{
    expr_t *d = m2_copy(src, NULL, 0);
    if(!d) return;
    expr_t *e = c->e;
    int n = d->n;
    for(int k = 0; k < n; k++) {
        cursor_t at = { e, c->pos + k };
        item_t *it = insert_item(&at);
        if(!it) break;
        *it = d->it[k];
        memset(&d->it[k], 0, sizeof *it);
        expr_t *s[4];
        for(int q = slots(it, s) - 1; q >= 0; q--) {
            s[q]->parent = e;
            s[q]->parent_item = c->pos + k;
            if(e->small) set_small(s[q]);
        }
    }
    d->n = 0;
    m2_free(d);
    renumber(e, c->pos);
    c->pos += n;
}

//--- HIST1: the cursor at an error -------------------------------------------------

/* Where a template's first slot starts in its text (ascii_expr), and what is between two slots */
static int ascii_slots(item_t const *it, int *sep)
{
    *sep = 1;
    switch(it->kind) {
    case IT_FRAC:  *sep = 3; return 2;
    case IT_MIXED: return 6;
    case IT_SQRT:  return 5;
    case IT_NROOT: return 5;
    case IT_POW:   return 2;
    case IT_SUM:   return 6;
    case IT_DERIV: return it->code == 2 ? 7 : 6;
    case IT_INTEG: return 6;
    case IT_ABS:   return 4;
    case IT_POWB:  *sep = 3; return 1;
    case IT_LOGB:  return 5;
    }
    return -1;
}

static void ascii_locate(expr_t *e, int base, int off, bool inner, char *tmp, int size, cursor_t *c)
{
    int n = base;
    for(int i = 0; i < e->n; i++) {
        item_t *it = &e->it[i];
        expr_t one = *e;
        one.it = it;
        one.n = 1;
        tmp[0] = 0;
        int len = ascii_expr(&one, tmp, 0, size);
        bool closes = it->kind != IT_CHAR || it->code == ')';
        if(off < n + len || (off == n + len && inner && closes)) {
            c->e = e;
            c->pos = i;
            expr_t *s[4];
            int sep, pre = ascii_slots(it, &sep), k = it->kind == IT_CHAR ? 0 : slots(it, s);
            if(off == n || pre < 0 || !k) return;
            int at = n + pre;
            for(int j = 0; j < k; j++) {
                tmp[0] = 0;
                int sl = ascii_expr(s[j], tmp, 0, size);
                if(off < at) break;
                if(off <= at + sl) { ascii_locate(s[j], at, off, inner, tmp, size, c); return; }
                at += sl + sep;
            }
            c->e = s[k - 1];                /* on the template's closing bracket: the end of its last box */
            c->pos = s[k - 1]->n;
            return;
        }
        n += len;
    }
    c->e = e;
    c->pos = e->n;
}

bool m2_ascii_cursor(expr_t *e, char const *ascii, int off, bool inner, cursor_t *c)
{
    enum { SIZE = 512 };
    char *tmp = malloc(SIZE);
    if(!tmp) return false;
    tmp[0] = 0;
    ascii_expr(e, tmp, 0, SIZE);
    bool ok = !strcmp(tmp, ascii) && off >= 0 && off <= (int)strlen(ascii);
    if(ok) {
        ascii_locate(e, 0, off, inner, tmp, SIZE, c);
        /* at the end of the line or of a box: before the last thing in it (measured: 1/0 EXE = 1/|0) */
        if(c->pos == c->e->n && c->pos > 0) c->pos--;
    }
    free(tmp);
    return ok;
}
