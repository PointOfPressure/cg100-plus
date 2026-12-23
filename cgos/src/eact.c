/* EACT1: eActivity: pages of text, calculations, pictures, stop lines and strips (an app's own work kept
   in the page), as .g4e files (g4e.c, docs/g4e.md).

   - The list: "eActivity" in blue, "New eActivity", the pages by title, then "My Files" (cudb.c: notes,
     sheets, tables, pictures and PDFs from a PC). A letter or TOOLS > Search looks through the titles.
   - The page: a line has a kind (g4e.h). NEXTTAB / PREVTAB: Text or Calculation. EXE: a new line, or
     works out this calculation and those after it down to the next Stop, or opens a strip or picture.
     A text line's letters are locked on; ALPHA goes to numbers and maths and back, VARIABLE to capitals,
     CATALOG is the character list. The page is saved on a pause, on leaving and at power-off (g4_save).
   - A strip: the app itself, run on the strip's own data (vars.h vars_strip_begin); HOME comes back. */
#include "os.h"
#include "osfont.h"
#include "math2d.h"
#include "theme.h"
#include "vars.h"
#include "apps.h"
#include "catalog.h"
#include "calcpage.h"
#include "cudb.h"
#include "undo.h"
#include "g4e.h"
#include "gt.h"
#include "logos.h"
#include "eval.h"
#include "settings.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

extern bopti_image_t img_home_u0, img_home_sel;
void db_status(char const *text);           /* database.c: the status bar with text */
void settings_menu(void (*behind)(void));   /* calc.c / settings.c: Calculate's Settings */

#define BLUE    0x001f
#define GREY    0x8410
#define LIGHT   0xce79
#define TOP     23                          /* the first row under the status bar (frame) */
#define BOT     at_bottom(193)              /* the tab bar's first row */
#define TEXT_W  (FR_W - 14)                 /* a text line's room (the scrollbar and the memo mark after it) */

static int pxx(int x) { return FR_X + x; }
static int pxy(int y) { return FR_Y + y; }
/* a box, only its rows y0..y1 between the bars */
static void fill(int x0, int y0, int x1, int y1, uint16_t c)
{
    if(y0 < TOP) y0 = TOP;
    if(y1 > FR_H - 1) y1 = FR_H - 1;
    if(y0 <= y1) drect(pxx(x0), pxy(y0), pxx(x1), pxy(y1), c);
}
static void lit(int x0, int y0, int x1, int y1)
{
    fill(x0, y0, x1, y1, OS_BLACK);
    if(y0 < TOP) y0 = TOP;
    if(y1 > FR_H - 1) y1 = FR_H - 1;
    if(y0 <= y1) theme_sel_rect(pxx(x0), pxy(y0), pxx(x1), pxy(y1));
}
static void put(int x, int y, uint16_t c, char const *s) { if(y > 0 && y < FR_H) os_text(pxx(x), pxy(y), OSF_MENU, c, s); }
/* V200LANG: what the user typed or named: never translated */
static void put_raw(int x, int y, uint16_t c, char const *s) { if(y > 0 && y < FR_H) os_text_raw(pxx(x), pxy(y), OSF_MENU, c, s); }
static void scrollbar(int n, int first, int vis, int y0, int h)
{
    if(n <= vis) return;
    int t = y0 + (int)((long)h * first / n), b = y0 + (int)((long)h * (first + vis) / n) - 1, x = LIST_SB_X;
    if(b - t < 7) { t = y0 + (int)((long)(h - 8) * first / (n - vis)); b = t + 7; }
    fill(x, t, x, b, OS_BLACK);
    fill(x - 1, t + 1, x - 1, b - 1, OS_BLACK);
    fill(x + 1, t + 1, x + 1, b - 1, OS_BLACK);
}

//--- Text with maths in it ----------------------------------------------------------------
/* A line of text is an expression: its characters are drawn in the menu font, a template (a fraction,
   a power...) in the maths font on the same line, wrapped at spaces. */

typedef struct { int16_t a, b, x, y, h, up; } trow_t;       /* items a..b-1 from x; y: from the line's top; up: of its maths */
#define TROWS 48
static trow_t tr[TROWS];
static int ntr;

static int code_text(int code, char *s)
{
    int n = 0;
    if(code > 0xFF) s[n++] = (char)(code >> 8);
    s[n++] = (char)code;
    s[n] = 0;
    return n;
}
static expr_t one_item(expr_t const *e, int i) { expr_t p = *e; p.it += i; p.n = 1; return p; }
static int item_w(expr_t const *e, int i, int style, int *up, int *down)
{
    if(e->it[i].kind == IT_CHAR) {
        char s[3];
        code_text(e->it[i].code, s);
        *up = *down = 0;
        return os_text_raw_width(OSF_MENU, s) + (style == G4S_HEADING && s[0] != ' ');
    }
    expr_t p = one_item(e, i);
    int w;
    m2_measure(&p, &w, up, down);
    return w + 2;
}

/* the rows of e, width px wide, in tr[]; the height of them all */
static int text_rows(expr_t const *e, int style, int width)
{
    int i = 0, y = 0, left = style == G4S_BULLET ? 18 : 4;
    ntr = 0;
    do {
        trow_t *r = &tr[ntr];
        int x = left, sp = -1, up = 0, down = 0, su = 0, sd = 0;
        r->a = (int16_t)i;
        for(; i < e->n; i++) {
            int u, d, w = item_w(e, i, style, &u, &d);
            if(x + w > width && i > r->a) {
                if(e->it[i].kind == IT_CHAR && e->it[i].code == ' ') { i++; }       /* (the space hangs over the end) */
                else if(sp > r->a && ntr < TROWS - 1) { i = sp; up = su; down = sd; }
                break;
            }
            if(u > up) up = u;
            if(d > down) down = d;
            x += w;
            if(e->it[i].kind == IT_CHAR && e->it[i].code == ' ') { sp = i + 1; su = up; sd = down; }
        }
        if(ntr == TROWS - 1) i = e->n;
        r->b = (int16_t)i;
        r->x = (int16_t)left;
        r->up = (int16_t)up;
        r->y = (int16_t)y;
        /* (text: 18 rows, 3 below the maths line's top) */
        r->h = (int16_t)(down ? up + (down > 21 ? down : 21) + 3 : style == G4S_HEADING ? 24 : 20);
        y += r->h;
        ntr++;
    } while(i < e->n && ntr < TROWS);
    return y;
}

static int row_of(int pos)
{
    for(int r = 0; r < ntr - 1; r++) if(pos < tr[r].b) return r;
    return ntr - 1;
}
static int x_in(expr_t const *e, int style, trow_t const *r, int pos)
{
    int x = r->x, u, d;
    for(int i = r->a; i < pos && i < r->b; i++) x += item_w(e, i, style, &u, &d);
    return x;
}
/* the place in row r nearest to x */
static int pos_at(expr_t const *e, int style, trow_t const *r, int x)
{
    int at = r->x, u, d, last = r == &tr[ntr - 1] ? r->b : r->b - 1;
    for(int i = r->a; i < last; i++) {
        int w = item_w(e, i, style, &u, &d);
        if(x < at + w / 2 + 1) return i;
        at += w;
    }
    return last > r->a ? last : r->a;
}

static void bar_cursor(int x, int y, int h)
{
    m2_blink_mark(x, y, x + 1, y + h - 1);
    drect(pxx(x), pxy(y), pxx(x + 1), pxy(y + h - 1), OS_BLACK);
    m2_blink_drawn();
}

/* the rows laid out by text_rows, at x0, y, rows y0..y1 of the frame only. c: the cursor, in e or in one
   of its templates (NULL: none) */
static void text_draw(expr_t const *e, int style, uint16_t col, int x0, int y, int y0, int y1, cursor_t const *c)
{
    int sa = 0, sb = 0;
    if(m2_sel_e == e) { sa = m2_sel_a < m2_sel_b ? m2_sel_a : m2_sel_b; sb = m2_sel_a + m2_sel_b - sa; }
    m2_clip(y0, y1);
    if(style == G4S_BULLET && y + 7 >= y0 && y + 12 <= y1) fill(x0 + 7, y + 8, x0 + 11, y + 12, col);
    for(int k = 0; k < ntr; k++) {
        trow_t const *r = &tr[k];
        int ry = y + r->y, x = x0 + r->x, u, d;
        bool maths = r->h != (style == G4S_HEADING ? 24 : 20);
        if(ry > y1 || ry + r->h <= y0) continue;
        int L = ry + r->up + 1, ty = maths ? L + 3 : ry + (style == G4S_HEADING ? 3 : 1);
        for(int i = r->a; i < r->b; i++) {
            int w = item_w(e, i, style, &u, &d);
            if(e->it[i].kind == IT_CHAR) {
                char s[3];
                uint16_t fg = col;
                code_text(e->it[i].code, s);
                if(i >= sa && i < sb && ty >= y0) { drect(pxx(x), pxy(ty - 1), pxx(x + w - 1), pxy(ty + 17), OS_BLACK); fg = OS_WHITE; }
                /* (a row cut by the status bar is drawn whole: the bar goes over it) */
                if(ty > 0 && ty <= y1) {
                    os_text_raw(pxx(x), pxy(ty), OSF_MENU, fg, s);
                    if(style == G4S_HEADING) os_text_raw(pxx(x + 1), pxy(ty), OSF_MENU, fg, s);
                }
            }
            else {
                expr_t p = one_item(e, i);
                if(c || col == OS_BLACK) m2_draw(&p, x + 1, L, c);
                else m2_draw_color(&p, x + 1, L, col);
            }
            if(c && c->e == e && c->pos == i && !m2_sel_e) bar_cursor(x - 2, ty, 18);
            x += w;
        }
        if(c && c->e == e && c->pos == r->b && row_of(c->pos) == k && !m2_sel_e) bar_cursor(x - 2 > FR_W - 6 ? FR_W - 6 : x - 2, ty, 18);
    }
    m2_clip(0, DHEIGHT - 1);
}

//--- Typing text --------------------------------------------------------------------------

enum { MOD_NONE, MOD_SHIFT, MOD_ALPHA, MOD_ALOCK, MOD_ALOCK_SHIFT };    /* calc.c's */
enum { CASE_AUTO, CASE_UPPER, CASE_LOWER };
static int letter_case;                     /* VARIABLE: a capital at a sentence's start / capitals / small */
static char const *const case_text[3] = { "Abc", "ABC", "abc" };

static char key_letter(int k)
{
    static uint8_t const keys[26] = { K_XTT, K_FRAC, K_SQRT, K_POW, K_SQUARE, K_EXP, K_COMMA, K_SIN, K_COS,
        K_TAN, K_LPAR, K_RPAR, K_7, K_8, K_9, K_4, K_5, K_6, K_MUL, K_DIV, K_1, K_2, K_3, K_PLUS, K_MINUS, K_0 };
    for(int i = 0; i < 26; i++) if(keys[i] == k) return (char)('A' + i);
    return 0;
}

static bool sentence_start(expr_t const *e, int pos)
{
    int i = pos - 1, spaces = 0;
    while(i >= 0 && e->it[i].kind == IT_CHAR && e->it[i].code == ' ') i--, spaces++;
    if(i < 0) return true;
    int c = e->it[i].kind == IT_CHAR ? e->it[i].code : 0;
    return spaces && (c == '.' || c == '!' || c == '?');
}

/* what the maths keys typed into text, in the text's own characters: sin( as letters, the x key's x ... */
static void plain_letters(cursor_t *c)
{
    expr_t *e = c->e;
    if(e->parent) return;
    for(int i = 0; i < e->n; i++) {
        if(e->it[i].kind != IT_CHAR) continue;
        int k = e->it[i].code;
        if(k == 0x90) { e->it[i].code = 'x'; continue; }
        if(k == 0x87) { e->it[i].code = '-'; continue; }
        if(k == 0xE6F4) { e->it[i].code = 0xA9; continue; }
        char const *t = k == 0xE6F5 ? "10" : k >= 0xD000 && k != 0xE6F5 && (k < 0xE000 || k >= 0xF000) ? m2_token_text((uint16_t)k) : NULL;
        if(!t) continue;
        char s[40];
        snprintf(s, sizeof s, "%s", t);
        int was = e->n;
        cursor_t at = { e, i + 1 };
        m2_delete(&at);
        m2_insert_string(&at, s);
        if(c->pos > i) c->pos += e->n - was;
        i = at.pos - 1;
    }
}

static uint16_t const more_chars[] = {
    '.', ',', '?', '!', '\'', '"', ':', ';', '-', '_', '(', ')', '[', ']',
    '{', '}', '<', '>', '=', '+', '*', '/', '\\', '|', '&', '@', '#', '%',
    '$', '~', '^', 0x10, 0x12, 0x11, 0xE5BE, 0xA9, 0xB9, 0x86, 0x8C, 0x7F53, 0x7F54, 0xE5C2,
    0xE5C3, 0xE5CA, 0xE5D0, 0xE5D1, 0xE5D2, 0xE5D3, 0xE690, 0xE691, 0xE692, 0xE693, 0xE694, 0x13, 0xE6D6, 0xE6DB,
    0xE640, 0xE641, 0xE642, 0xE643, 0xE644, 0xE645, 0xE646, 0xE647, 0xE64A, 0xE64B, 0xE64D, 0xE64F, 0xE650, 0xE651,
    0xE653, 0xE655, 0xE657, 0xE658, 0xE542, 0xE543, 0xE547, 0xE54A, 0xE54F, 0xE551, 0xE555, 0xE557, 0xE558, 0xE6C3,
    0xE6A3, 0xE6A4, 0xE6A5, 0xE6A6, 0xE6A9, 0xE6AC, 0xE5AD, 0xE5E2, 0xE501, 0xE507, 0xE508, 0xE50A, 0xE512, 0xE517,
    0xE601, 0xE602, 0xE605, 0xE607, 0xE608, 0xE609, 0xE60A, 0xE60B, 0xE612, 0xE614, 0xE617, 0xE61A, 0xE61D, 0xE6C4,
};
#define MORE_N ((int)(sizeof more_chars / sizeof *more_chars))
#define MORE_W 14

/* the character list (CATALOG): the code picked, or 0 */
static int more_char(void (*behind)(void))
{
    static int sel;
    int const x0 = 42, y0 = 41, cw = 21, ch = 19;
    bool first = true;
    key_wait_release();
    while(1) {
        popup_under(behind, &first);
        popup_frame(30, 172);
        for(int i = 0; i < MORE_N; i++) {
            char s[3];
            code_text(more_chars[i], s);
            int x = OS_X + x0 + i % MORE_W * cw, y = OS_Y + y0 + i / MORE_W * ch, w = os_text_raw_width(OSF_MENU, s);
            if(i == sel) {
                drect(x, y - 1, x + cw - 1, y + ch - 2, OS_BLACK);
                theme_sel_rect(x, y - 1, x + cw - 1, y + ch - 2);
            }
            os_text_raw(x + (cw - w) / 2, y, OSF_MENU, i == sel ? OS_WHITE : OS_BLACK, s);
        }
        dupdate();
        int k = key_wait();
        if(k == K_UP) sel = (sel + MORE_N - MORE_W) % MORE_N;
        if(k == K_DOWN) sel = (sel + MORE_W) % MORE_N;
        if(k == K_LEFT) sel = (sel + MORE_N - 1) % MORE_N;
        if(k == K_RIGHT) sel = (sel + 1) % MORE_N;
        if(k == K_OK || k == K_EXE) { key_wait_release(); return more_chars[sel]; }
        if(k == K_BACK || k == K_AC || k == K_CATALOG || k == K_HOME) { key_wait_release(); return 0; }
    }
}

/* A key in a text line. false: not typed (UP at its first row ...). only: no templates (a title) */
static bool text_key(cursor_t *c, int k, bool only, void (*behind)(void))
{
    int mod = keypad_mod();
    if(c->e->parent && !(k & K_CLIPKEY)) return field_type(c, k, behind);
    if(k & K_CLIPKEY) return field_type(c, k, behind);
    if(k == K_ALPHA && mod != MOD_SHIFT) { keypad_mod_lock(mod != MOD_ALOCK && mod != MOD_ALOCK_SHIFT); return true; }
    if(k == K_VARIABLE && mod != MOD_SHIFT) { letter_case = (letter_case + 1) % 3; return true; }
    if(k == K_CATALOG) {
        int code = more_char(behind);
        if(code) { calc_undo_note(c, 3); m2_insert_char(c, (uint16_t)code); }
        return true;
    }
    char l = mod == MOD_ALOCK || mod == MOD_ALPHA ? key_letter(k) : 0;
    if(l) {
        if(letter_case == CASE_LOWER || (letter_case == CASE_AUTO && !sentence_start(c->e, c->pos))) l += 32;
        calc_undo_note(c, 1);
        m2_insert_char(c, (uint16_t)l);
        return true;
    }
    if(k == K_FORMAT || (only && (k == K_UP || k == K_DOWN))) return false;
    if(only && mod != MOD_ALOCK && mod != MOD_SHIFT && mod != MOD_ALOCK_SHIFT) {
        /* (these keys' templates have no place in a title) */
        if(k == K_FRAC || k == K_SQRT || k == K_POW || k == K_EXP || k == K_EXP10) return true;
        if(k == K_SQUARE) { m2_insert_char(c, 0xE5C2); return true; }
    }
    /* a fraction or a root takes in the number (or the one letter) before it, not the words */
    expr_t *e = c->e;
    int s = c->pos;
    bool stop = k == K_FRAC || ((k == K_SQRT || k == K_POW) && (mod == MOD_SHIFT || mod == MOD_ALOCK_SHIFT));
    if(stop) {
        calc_undo_note(c, 3);
        calc_undo_off(true);                /* (the bracket is not a step) */
        while(s > 0 && e->it[s - 1].kind == IT_CHAR && (e->it[s - 1].code == '.' || (e->it[s - 1].code >= '0' && e->it[s - 1].code <= '9'))) s--;
        if(s == c->pos && s > 0 && e->it[s - 1].kind == IT_CHAR && (e->it[s - 1].code | 32) >= 'a' && (e->it[s - 1].code | 32) <= 'z'
           && (s == 1 || e->it[s - 2].kind != IT_CHAR || e->it[s - 2].code == ' ')) s--;
        cursor_t at = { e, s };
        m2_insert_char(&at, '(');
        c->pos++;
    }
    bool r = keypad_type(c, k);
    calc_undo_off(false);
    if(stop && s < e->n && e->it[s].kind == IT_CHAR && e->it[s].code == '(') {
        m2_delete_range(e, s, s + 1);
        if(c->e == e && c->pos > s) c->pos--;
    }
    plain_letters(c);
    if(only) for(int i = c->e->n - 1; i >= 0; i--) if(c->e->it[i].kind != IT_CHAR) {
        m2_delete_range(c->e, i, i + 1);
        if(c->pos > i) c->pos--;
    }
    if(only && c->e->parent) return true;
    return r;
}

static void letters_icon(void)
{
    keypad_mod_icon(FR_X + 16, FR_Y);
}
/* at the status bar's right: what the letters will be */
static void case_icon(void)
{
    int m = keypad_mod();
    char const *t = m == MOD_NONE ? "123" : case_text[letter_case];
    os_text(pxx(at_right(376) - os_text_width(OSF_MENU, t)), pxy(3), OSF_MENU, OS_WHITE, t);
}

static void to_text(expr_t const *e, char *out)
{
    int n = 0;
    for(int i = 0; i < e->n; i++) if(e->it[i].kind == IT_CHAR) n += code_text(e->it[i].code, out + n);
    out[n] = 0;
}

/* "Title:" and a text of up to max characters over what behind draws; false: BACK, or nothing typed (unless none) */
static bool ask_text(char const *label, char *s, int max, bool none, void (*behind)(void))
{
    expr_t *e = m2_new(NULL, 0, false);
    if(!e) return false;
    m2_insert_string(&(cursor_t){ e, 0 }, s);
    cursor_t c = { e, e->n };
    bool ok = false, first = true;
    int const tall = max > 40 ? 96 : 34;
    int const mod = keypad_mod();
    key_wait_release();
    keypad_mod_lock(true);
    os_mod_own = true;
    while(1) {
        popup_under(behind, &first);
        letters_icon();
        popup_frame(50, tall + 56);
        os_text(OS_X + 44, OS_Y + 62, OSF_MENU, BLUE, label);
        char t[16];
        int m = keypad_mod();
        snprintf(t, sizeof t, "%s %d/%d", m == MOD_NONE ? "123" : case_text[letter_case], e->n, max);
        os_text(OS_X + 340 - os_text_width(OSF_MENU, t), OS_Y + 62, OSF_MENU, GREY, t);
        text_rows(e, G4S_NORMAL, 300);
        text_draw(e, G4S_NORMAL, OS_BLACK, OS_X - FR_X + 40, OS_Y - FR_Y + 84, 0, FR_H - 1, &c);
        int uy = OS_Y + 84 + (max > 40 ? tall - 4 : 22);
        drect(OS_X + 44, uy, OS_X + 340, uy, OS_BLACK);
        dupdate();
        int k = key_wait();
        if(k == K_BACK || k == K_HOME) break;
        if((k == K_EXE || k == K_OK) && (e->n || none)) { ok = true; break; }
        if(k == K_AC) { m2_clear(e); c = (cursor_t){ e, 0 }; continue; }
        if(k == K_TOOLS || k == K_SETTINGS) continue;
        if(k == K_UP || k == K_DOWN) {
            int r = row_of(c.pos), q = r + (k == K_UP ? -1 : 1);
            if(q >= 0 && q < ntr) c.pos = pos_at(e, 0, &tr[q], x_in(e, 0, &tr[r], c.pos));
            continue;
        }
        text_key(&c, k, true, behind);
        if(e->n > max) { m2_delete_range(e, max, e->n); if(c.pos > max) c.pos = max; }
    }
    if(ok) to_text(e, s);
    m2_free(e);
    keypad_mod_lock(mod == MOD_ALOCK);
    os_mod_own = false;
    key_wait_release();
    return ok;
}

//--- The page -----------------------------------------------------------------------------

static g4page_t *pg;
static cursor_t cu;                         /* in a text or calculation line */
static int scroll, calc_x;                  /* px down the page; px a long calculation is moved left */
static g4line_t *clip_line;                 /* Copy Line / Cut Line */
static bool leave_home;
static int nest;                            /* 1: a page inside a strip (Notes) */
static bool save_failed;                    /* said once for a page */

#define CUR (pg->ln[pg->cur])
static bool typed_kind(int k) { return k == G4_TEXT || k == G4_CALC; }

typedef struct { char const *name; int8_t app; uint32_t what; os_next_t (*run)(void); } strip_t;
#define A(x) (1u << VA_APP_##x)
static strip_t const strips[] = {           /* (the number is in the files: new ones at the end) */
    { "Calculate", 0, VS_HIST | VS_MATS, calc_run },
    { "Graph&Table", 4, VS_FUNCS | A(EACT), gt_run },
    { "Equation", 1, A(EQ) | A(SOLVER), eq_run },
    { "Statistics", 3, VS_LISTS | A(STAT) | A(STATT) | A(STATV), stat_run },
    { "Distribution", 2, VS_LISTS | A(DIST), dist_run },
    { "Recursion", 6, A(RECUR), recur_run },
    { "Num Ineq", 5, A(NUMINEQ), numineq_run },
    { "Notes", -1, 0, NULL },
};
#define STRIPS ((int)(sizeof strips / sizeof *strips))
#define STRIP_NOTES 7
#define STRIP_H 42

static uint16_t line_colour(g4line_t const *l)
{
    return l->colour ? popup_colours[l->colour - 1] : l->style == G4S_HEADING ? BLUE : OS_BLACK;
}

static int calc_in_h(expr_t const *e, int *up)
{
    int w, u, d;
    m2_measure(e, &w, &u, &d);
    *up = u;
    return u + (d < 24 ? 24 : d) + 4;
}

static int line_h(g4line_t *l)
{
    if(l->h) return l->h;
    int h = 24, up;
    switch(l->kind) {
    case G4_TEXT: h = text_rows(l->e, l->style, TEXT_W); break;
    case G4_CALC:
        h = calc_in_h(l->e, &up);
        if(l->res) h += calc_page_height(l->res) + 2;
        if(l->note[0]) h += 19;
        break;
    case G4_STOP: h = 20; break;
    case G4_STRIP: h = STRIP_H; break;
    case G4_PICTURE: h = (int)(l->data[2] << 8 | l->data[3]) * l->size / 16 + 6; break;
    }
    return l->h = (int16_t)h;
}

static void picture_draw(g4line_t const *l, int s16, int x, int y, int y0, int y1)
{
    cudb_page_t p;
    char err[4];
    if(!cudb_page_head(l->data, l->len, &p, err, sizeof err)) return;
    p.data = l->data + 8;
    uint16_t *row = malloc(4 * p.w + 4);
    if(!row) return;
    uint16_t *next = row + p.w + 1;
    int w = p.w * s16 / 16, h = p.h * s16 / 16, last = -1;
    if(w > FR_W) w = FR_W;
    for(int r = 0; r < h; r++) {
        if(y + r < y0 || y + r > y1) continue;
        int py = r * 16 / s16;
        if(py != last) {
            cudb_row(&p, py, 0, p.w, row);
            row[p.w] = row[p.w - 1];
            if(s16 < 16) { cudb_row(&p, py + 1 < p.h ? py + 1 : py, 0, p.w, next); next[p.w] = next[p.w - 1]; }
        }
        last = py;
        uint16_t *d = gint_vram + DWIDTH * pxy(y + r) + pxx(x);
        if(s16 >= 16) for(int i = 0; i < w; i++) d[i] = row[i * 16 / s16];
        else for(int i = 0; i < w; i++) {
            /* made smaller: four pixels' mean, so thin lines and letters stay */
            int px = i * 16 / s16;
            uint32_t s = 0;
            uint16_t const q[4] = { row[px], row[px + 1], next[px], next[px + 1] };
            for(int k = 0; k < 4; k++) s += (q[k] & 0x07E0u) << 16 | (q[k] & 0xF81Fu);
            s = s >> 2 & 0x07E0F81Fu;
            d[i] = (uint16_t)(s >> 16 | s);
        }
    }
    if(y < y0) h -= y0 - y, y = y0;
    if(y + h - 1 > y1) h = y1 - y + 1;
    if(h > 0) theme_raw_rect(pxx(x), pxy(y), pxx(x + w - 1), pxy(y + h - 1));   /* (its own colours in every theme) */
    free(row);
}

static void strip_draw(g4line_t const *l, int y, bool on)
{
    strip_t const *s = l->app < STRIPS ? &strips[l->app] : NULL;
    int app = s ? s->app : -1, x1 = at_right(378);
    if(on) lit(0, y, x1, y + STRIP_H - 3);
    /* the app's picture from HOME, its rows on the screen */
    if(s && app >= 0) {
        int r0 = y + 1 < TOP ? TOP - y - 1 : 0, r1 = y + 37 > BOT ? BOT - y - 1 : 36;
        if(r1 > r0) dsubimage(pxx(6), pxy(y + 1 + r0), on ? &img_home_sel : &img_home_u0, 92 * app + 18, 5 + r0, 52, r1 - r0, DIMAGE_NONE);
    }
    else if(pxy(y + 4) >= 0 && pxy(y + 36) < DHEIGHT) logo_draw(LOGO_EACT, pxx(20), pxy(y + 4), on);
    uint16_t c = on ? OS_WHITE : OS_BLACK;
    char const *under = s ? s->name : "Needs a newer CG100+";
    bool one = !strcmp(under, l->title);    /* (not renamed: the name once) */
    int ty = one ? y + 11 : y + 3;
    for(int b = 0; b < (on ? 1 : 2); b++) if(one) put(66 + b, ty, c, under); else put_raw(66 + b, ty, c, l->title);
    if(!one) put(66, y + 20, on ? OS_WHITE : GREY, under);
    if(!on) { fill(4, y + STRIP_H - 3, x1 - 4, y + STRIP_H - 3, LIGHT); }
    put(x1 - 14, y + 11, c, "\xE6\x9E");
}

static void memo_mark(int x, int y)
{
    fill(x, y + 3, x + 7, y + 13, BLUE);
    for(int i = 0; i < 3; i++) fill(x + 2, y + 5 + 3 * i, x + 5, y + 5 + 3 * i, OS_WHITE);
}

static void line_draw(int i, int y)
{
    g4line_t *l = pg->ln[i];
    bool on = i == pg->cur;
    int up, h = line_h(l);
    switch(l->kind) {
    case G4_TEXT:
        text_rows(l->e, l->style, TEXT_W);
        text_draw(l->e, l->style, line_colour(l), 0, y, TOP, BOT - 1, on ? &cu : NULL);
        break;
    case G4_CALC: {
        int in = calc_in_h(l->e, &up), w, u, d;
        m2_measure(l->e, &w, &u, &d);
        if(on && w > at_right(376)) {
            /* a long one follows the cursor */
            m2_clip(0, -1);
            m2_cursor_off = true;
            m2_draw(l->e, 0, y + 2 + up, &cu);
            m2_cursor_off = false;
            int cx = m2_cursor_x;
            if(cx - calc_x > at_right(352)) calc_x = cx - at_right(352);
            if(cx - calc_x < 20) calc_x = cx > 20 ? cx - 20 : 0;
        }
        else if(on) calc_x = 0;
        m2_clip(TOP, BOT - 1);
        m2_clip_x(0, at_right(376));
        m2_draw(l->e, on ? 2 - calc_x : 2, y + 2 + up, on ? &cu : NULL);
        m2_clip_x(0, FR_W - 1);
        m2_clip(0, DHEIGHT - 1);
        y += in;
        if(l->res) {
            calc_page_draw(l->res, y, TOP, BOT - 1);
            y += calc_page_height(l->res) + 2;
        }
        if(l->note[0]) put(at_right(376) - os_text_width(OSF_MENU, l->note), y, l->res ? GREY : 0xf800, l->note);
        y -= in;
        break;
    }
    case G4_STOP: {
        int w = os_text_width(OSF_MENU, "Stop"), x = (at_right(378) - w) / 2;
        if(on) lit(0, y, at_right(378), y + 19);
        uint16_t c = on ? OS_WHITE : 0xf800;
        fill(6, y + 9, x - 8, y + 10, c);
        fill(x + w + 8, y + 9, at_right(372), y + 10, c);
        put(x, y + 1, c, "Stop");
        break;
    }
    case G4_PICTURE: {
        int w = (l->data[0] << 8 | l->data[1]) * l->size / 16;
        picture_draw(l, l->size, w < at_right(376) ? (at_right(378) - w) / 2 : 0, y + 3, TOP, BOT - 1);
        if(on) {
            int x0 = w < at_right(376) ? (at_right(378) - w) / 2 : 0, x1 = x0 + w - 1;
            if(x1 > at_right(378)) x1 = at_right(378);
            fill(x0 - 3 < 0 ? 0 : x0 - 3, y, x1 + 3, y + 1, BLUE);
            fill(x0 - 3 < 0 ? 0 : x0 - 3, y + h - 2, x1 + 3, y + h - 1, BLUE);
            fill(x0 - 3 < 0 ? 0 : x0 - 3, y, x0 - 2 < 0 ? 1 : x0 - 2, y + h - 1, BLUE);
            fill(x1 + 2, y, x1 + 3, y + h - 1, BLUE);
        }
        break;
    }
    case G4_STRIP: strip_draw(l, y, on); break;
    default:
        if(on) lit(0, y, at_right(378), y + 23);
        put(6, y + 3, on ? OS_WHITE : GREY, "Needs a newer CG100+");
    }
    if(l->memo) memo_mark(at_right(l->kind == G4_STRIP ? 350 : 370), l->kind == G4_STRIP ? y + 11 : y);
}

/* the rows the cursor's place takes, from the page's top */
static void cursor_span(int *y0, int *y1)
{
    int y = 0;
    for(int i = 0; i < pg->cur; i++) y += line_h(pg->ln[i]);
    g4line_t *l = CUR;
    int h = line_h(l);
    *y0 = y;
    *y1 = y + h;
    if(l->kind == G4_TEXT) {
        expr_t *e = cu.e;
        int pos = cu.pos;
        while(e->parent) { pos = e->parent_item; e = e->parent; }
        text_rows(l->e, l->style, TEXT_W);
        trow_t const *r = &tr[row_of(pos)];
        *y0 = y + r->y;
        *y1 = *y0 + r->h;
    }
    if(l->kind == G4_CALC && h > BOT - TOP) { int up; *y1 = y + calc_in_h(l->e, &up); }
}

/* (not drect: a black box there would be taken for a lit row, theme.c) */
static void bar_box(int x0, int y0, int x1, int y1, uint16_t c)
{
    for(int y = y0; y <= y1; y++) for(int x = x0; x <= x1; x++) gint_vram[DWIDTH * pxy(y) + pxx(x)] = c;
}
static void tab_name(int x0, int x1, bool on, char const *s)
{
    /* (theme.c finds the open tab by its white run in the bar's third row: the name starts below that) */
    int y = at_bottom(194);
    bar_box(x0, y, x1, y + 19, on ? OS_WHITE : OS_BLACK);
    os_text(pxx((x0 + x1 - os_text_width(OSF_MENU, s)) / 2), pxy(y + 1), OSF_MENU, on ? OS_BLACK : OS_WHITE, s);
}

static void draw_page(void)
{
    os_clear();
    g4line_t *l = CUR;
    int y0, y1, total = 0, view = BOT - TOP;
    cursor_span(&y0, &y1);
    for(int i = 0; i < pg->n; i++) total += line_h(pg->ln[i]);
    if(y1 - y0 > view) y1 = y0 + view;
    if(scroll > y0) scroll = y0;
    if(scroll < y1 - view) scroll = y1 - view;
    if(scroll > total - view) scroll = total - view;
    if(scroll < 0) scroll = 0;
    int y = TOP - scroll;
    for(int i = 0; i < pg->n && y < BOT; i++) {
        int h = line_h(pg->ln[i]);
        if(y + h > TOP) line_draw(i, y);
        y += h;
    }
    scrollbar(total, scroll, view, TOP + 1, view - 2);
    bool k = typed_kind(l->kind);
    if(k) {
        /* Keep eActivity's two tabs simple and theme-safe. The stock Graph&Table
           tab bitmap contains checkerboard pixels which become coloured blocks
           under palettes; eActivity only needs these two clear, labelled tabs. */
        bar_box(0, BOT, FR_W - 1, FR_H - 1, OS_BLACK);
        tab_name(40, 180, l->kind == G4_TEXT, "Text");
        tab_name(at_right(204), at_right(346), l->kind == G4_CALC, "Calculation");
    }
    else {
        bar_box(0, BOT, FR_W - 1, FR_H - 1, OS_BLACK);
        put(8, at_bottom(195), OS_WHITE, l->kind == G4_STRIP ? "EXE: Open   HOME: Back to this page"
            : l->kind == G4_PICTURE ? "EXE: Full screen   \xE6\x90\xE6\x91: Size"
            : l->kind == G4_STOP ? "Calculations above stop here" : "Kept as it is");
    }
    char bar[sizeof pg->title + 4];
    snprintf(bar, sizeof bar, LANG_RAW("%s"), pg->title);      /* V200LANG */
    db_status(bar);
    bar_box(at_right(330), 0, FR_W - 1, 22, OS_BLACK);      /* (a long title stops before it) */
    if(l->kind == G4_TEXT) case_icon();
    letters_icon();
    if(pg->n == 1 && l->kind == G4_TEXT && m2_empty(l->e) && !l->style) {
        put(10, 56, GREY, "Type a note, or press TOOLS to add");
        put(10, 76, GREY, "a strip (an app inside this page) or");
        put(10, 96, GREY, "a picture. NEXTTAB starts a calculation.");
    }
}

/* the cursor goes to line i, at its start or its end */
static void go(int i, bool end)
{
    int was = pg->n && pg->cur < pg->n ? CUR->kind : -1;
    pg->cur = i;
    calc_x = 0;
    g4line_t *l = CUR;
    cu.e = l->e;
    cu.pos = l->e && end ? l->e->n : 0;
    if(!typed_kind(l->kind)) keypad_mod_lock(false);
    else if(was != l->kind) keypad_mod_lock(l->kind == G4_TEXT);
}

static void changed(g4line_t *l) { l->h = 0; pg->dirty = true; }

/* an answer goes with its calculation: an edited one has none until EXE */
static void drop_answer(g4line_t *l)
{
    if(l->res) m2_free(l->res);
    if(l->ans) calc_page_free(l->ans);
    l->res = NULL;
    l->ans = NULL;
    l->note[0] = 0;
    changed(l);
}

static void full(void) { popup_message("Page full", NULL, draw_page); }

/* line l (taken) goes in: in place of an empty line under the cursor, or after it */
static bool put_line(g4line_t *l)
{
    if(!l) { popup_message("Memory ERROR", NULL, draw_page); return false; }
    int at = pg->cur;
    if(typed_kind(CUR->kind) && m2_empty(CUR->e) && !CUR->memo) g4_line_free(g4_take(pg, at));
    else at++;
    if(!g4_insert(pg, at, l)) { full(); go(pg->cur < pg->n ? pg->cur : pg->n - 1, true); return false; }
    pg->cur = at;
    go(at, true);
    keypad_mod_lock(l->kind == G4_TEXT);
    return true;
}
static bool new_line(int at, int kind)
{
    if(!g4_insert(pg, at, g4_line(kind))) { full(); return false; }
    go(at, false);
    keypad_mod_lock(kind == G4_TEXT);
    return true;
}

static void delete_line(int at)
{
    g4_line_free(g4_take(pg, at));
    if(!pg->n) g4_insert(pg, 0, g4_line(G4_TEXT));
    go(at < pg->n ? at : pg->n - 1, at >= pg->n || at < pg->cur);
    keypad_mod_lock(CUR->kind == G4_TEXT);
}

/* CUR worked out, its answer kept in the line; false: an error (its text under the line) */
static bool work_out(g4line_t *l)
{
    int err = 0;
    drop_answer(l);
    if(m2_empty(l->e)) return true;
    l->ans = calc_page_eval(l->e, &err);
    if(!l->ans) { snprintf(l->note, sizeof l->note, "%s", ev_message(err)); return false; }
    l->res = m2_copy(calc_page_res(l->ans), NULL, 0);
    snprintf(l->note, sizeof l->note, "%s", calc_page_note(l->ans));
    return true;
}

/* EXE on a calculation: it and those after it, down to the next Stop */
static bool run_from(int i)
{
    for(; i < pg->n && pg->ln[i]->kind != G4_STOP; i++)
        if(pg->ln[i]->kind == G4_CALC && !work_out(pg->ln[i])) { go(i, true); return false; }
    return true;
}

/* the answer of a line loaded from a file is only what it looks like: worked out again for FORMAT, Working */
static calc_ans_t *answer(g4line_t *l)
{
    if(l->kind != G4_CALC || !l->res) return NULL;
    if(!l->ans) work_out(l);
    return l->ans;
}

//--- Saving -------------------------------------------------------------------------------

static void save(void)
{
    if(!pg || !pg->dirty) return;
    if(nest) return;                        /* (a Notes strip: the page it is in is saved, strip_idle) */
    int r = g4_save(pg);
    if(r != G4E_OK && !save_failed) {
        save_failed = true;
        uint16_t *keep = malloc((size_t)DWIDTH * DHEIGHT * 2);
        if(keep) memcpy(keep, gint_vram, (size_t)DWIDTH * DHEIGHT * 2);
        popup_message3("Not saved", r == G4E_FULL ? "Storage full. The last save" : "Page too big. The last save", "is kept.", NULL);
        if(keep) { memcpy(gint_vram, keep, (size_t)DWIDTH * DHEIGHT * 2); dupdate(); }
        free(keep);
    }
    if(r == G4E_OK) save_failed = false;
}

//--- Strips -------------------------------------------------------------------------------

static bool edit_page(void);
static g4line_t *open_strip;                /* the strip whose app is on the screen */
static g4page_t *open_page;                 /* ... and its page */
static bool nested_dirty;

static void window_pack(void)
{
    double const v[9] = { gt_xmin, gt_xmax, gt_xscl, gt_ymin, gt_ymax, gt_yscl, gt_tstart, gt_tend, gt_tstep };
    vpack_t w;
    vp_begin(&w, 1);
    for(int i = 0; i < 9; i++) vp_d(&w, v[i]);
    vp_u8(&w, gt_tab);
    vp_end(&w, VA_APP_EACT);
}
static void window_set(double const *v, int tab)
{
    gt_xmin = v[0]; gt_xmax = v[1]; gt_xscl = v[2]; gt_ymin = v[3]; gt_ymax = v[4]; gt_yscl = v[5];
    gt_tstart = v[6]; gt_tend = v[7]; gt_tstep = v[8];
    gt_tab = tab;
    gt_tdirty = true;
    gt_graph_full = false;
}

/* the app's work as it is now, into the strip */
static void strip_keep(void)
{
    if(!open_strip) return;
    uint32_t n;
    uint8_t *d;
    if(open_strip->app == 1) window_pack();
    d = vars_strip_take(&n);
    if(!d) return;
    if(n != open_strip->len || memcmp(d, open_strip->data, n)) open_page->dirty = true;
    free(open_strip->data);
    open_strip->data = d;
    open_strip->len = n;
}
static void strip_idle(void)
{
    strip_keep();
    if(open_page->dirty) save();
}

static void notes_strip(g4line_t *l)
{
    if(nest) { popup_message("Already in a Notes strip", NULL, draw_page); return; }
    g4page_t in = { 0 }, *outer = pg;
    int s0 = scroll;
    if(l->len && g4_parse(l->data, l->len, &in) != G4E_OK && !in.n) { g4_page_free(&in); popup_message("Strip damaged", NULL, draw_page); return; }
    snprintf(in.title, sizeof in.title, "%s", l->title);
    if(!in.n) g4_insert(&in, 0, g4_line(G4_TEXT));
    in.dirty = false;
    open_strip = l;
    open_page = outer;
    pg = &in;
    nest = 1;
    nested_dirty = false;
    edit_page();
    leave_home = false;                     /* (HOME in a strip comes back to the page) */
    os_home_clear();
    nest = 0;
    if(nested_dirty || in.dirty) {
        uint32_t n;
        uint8_t *d = g4_build(&in, &n);
        if(d) { free(l->data); l->data = d; l->len = n; outer->dirty = true; }
    }
    g4_page_free(&in);
    open_strip = NULL;
    pg = outer;
    scroll = s0;
}

/* the pause save inside a Notes strip: the strip's page goes into the strip, the page it is in is saved */
static void page_idle(void)
{
    if(!pg) return;
    if(nest && pg->dirty) {
        uint32_t n;
        uint8_t *d = g4_build(pg, &n);
        if(!d) return;
        free(open_strip->data);
        open_strip->data = d;
        open_strip->len = n;
        nested_dirty = true;
        pg->dirty = false;
        open_page->dirty = true;
        g4page_t *in = pg;
        pg = open_page;
        nest = 0;
        save();
        nest = 1;
        pg = in;
    }
    else save();
}

static void strip_open(g4line_t *l)
{
    if(l->app >= STRIPS) { popup_message("Needs a newer CG100+", NULL, draw_page); return; }
    if(l->app == STRIP_NOTES) { notes_strip(l); return; }
    strip_t const *s = &strips[l->app];
    save();
    bool calc = l->app == 0, graph = l->app == 1;
    double const own[9] = { gt_xmin, gt_xmax, gt_xscl, gt_ymin, gt_ymax, gt_yscl, gt_tstart, gt_tend, gt_tstep };
    int own_tab = gt_tab;
    if(calc && !calc_strip_begin()) { popup_message("Memory ERROR", NULL, draw_page); return; }
    vars_app_leave();
    if(!vars_strip_begin(s->what, l->data, l->len, strip_idle)) {
        if(calc) calc_strip_end();
        popup_message("Memory ERROR", NULL, draw_page);
        vars_app_hook(page_idle);
        return;
    }
    open_strip = l;
    open_page = pg;
    if(calc) calc_strip_load();
    if(graph) {
        static double const start[9] = { -6.3, 6.3, 1, -3.1, 3.1, 1, 1, 5, 1 };
        double v[9];
        vread_t r;
        bool ok = vr_begin(&r, VA_APP_EACT, 1);
        for(int i = 0; i < 9 && ok; i++) v[i] = vr_d(&r);
        int tab = ok ? vr_u8(&r) : 0;
        ok = ok && vr_done(&r) && tab < 3 && v[0] < v[1] && v[3] < v[4];
        window_set(ok ? v : start, ok ? tab : 0);
    }
    undo_grid_reset();                      /* (Undo inside a strip is the strip's own) */
    s->run();
    undo_grid_reset();
    os_home_clear();                        /* HOME in a strip comes back to the page, no further (keywait.c) */
    if(calc) vars_idle_now();                   /* (its history, as on a pause) */
    vars_app_leave();
    strip_keep();
    open_strip = NULL;
    vars_strip_end();
    if(calc) calc_strip_end();
    if(graph) window_set(own, own_tab);
    popup_whole_frame = false;
    os_mod_own = false;
    keypad_mod_lock(false);
    vars_app_hook(page_idle);
    save();
}

//--- Pictures -----------------------------------------------------------------------------

static void add_picture(void)
{
    /* the captures, then My Files' pictures */
    enum { MAX = 60 };
    char (*name)[2 * CUDB_TITLE + 1] = malloc(MAX * sizeof *name), (*path)[CUDB_PATH] = malloc(MAX * sizeof *path);
    popitem_t *it = calloc(MAX, sizeof *it);
    file_find_t *f = malloc(24 * sizeof *f);
    int n = 0;
    if(name && path && it && f) {
        int k = file_find("Capt\\*.bmp", f, 24);
        for(int i = 0; i < k; i++) if(!f[i].folder && strlen(f[i].name) <= 12) {
            snprintf(name[n], sizeof *name, "%s", f[i].name);
            char *dot = strchr(name[n], '.');
            if(dot) *dot = 0;
            snprintf(path[n++], sizeof *path, "Capt\\%s", f[i].name);
        }
        n += cudb_pictures(name + n, path + n, MAX - n);
        for(int i = 0; i < n; i++) it[i] = (popitem_t){ name[i], NULL, POP_RAW };
    }
    g4line_t *l = NULL;
    if(!n) popup_message3("No pictures yet.", "SHIFT \xA9" "10 saves one of", "any screen.", draw_page);
    else {
        int r = popup_list("Picture", it, n, 0, draw_page);
        l = r >= 0 ? g4_line(G4_PICTURE) : NULL;
        if(l) {
            char why[48];
            l->data = cudb_picture(path[r], &l->len, why, sizeof why);
            key_wait_release();             /* (AC stops a big one: nothing is added) */
            if(!l->data) { g4_line_free(l); l = NULL; if(why[0]) popup_message("Can't use this picture", why, draw_page); }
        }
    }
    free(name); free(path); free(it); free(f);
    if(!l) return;
    /* half size, or what fits */
    int w = l->data[0] << 8 | l->data[1], h = l->data[2] << 8 | l->data[3];
    l->size = 8;
    while(l->size > 1 && (w * l->size / 16 > 370 || h * l->size / 16 > 150)) l->size--;
    put_line(l);
}

static void show_picture(g4line_t const *l)
{
    int w = l->data[0] << 8 | l->data[1], h = l->data[2] << 8 | l->data[3];
    int s = w && h ? (FR_W * 16 / w < FR_H * 16 / h ? FR_W * 16 / w : FR_H * 16 / h) : 16;
    if(s < 1) s = 1;
    if(s > 64) s = 64;
    os_clear();
    picture_draw(l, s, (FR_W - w * s / 16) / 2, (FR_H - h * s / 16) / 2, 0, FR_H - 1);
    dupdate();
    int k = key_wait();
    if(k == K_HOME) leave_home = true;
    key_wait_release();
}

//--- TOOLS --------------------------------------------------------------------------------

static bool sure(char const *q)
{
    static char const *const ok[2] = { "OK", "Cancel" };
    return popup_ask(q, ok, 2, draw_page) == 0;
}

static void ask_memo(void)
{
    char m[2 * G4E_MEMO + 1] = "";
    if(CUR->memo) snprintf(m, sizeof m, "%s", CUR->memo);
    if(ask_text("Memo", m, G4E_MEMO, true, draw_page)) {
        free(CUR->memo);
        CUR->memo = m[0] ? strdup(m) : NULL;
        pg->dirty = true;
    }
}

static void memo_menu(void)
{
    popitem_t it[4] = { { CUR->memo ? "Read / Edit" : "Add", NULL, 0 }, { "Memo List", NULL, POP_CHEVRON }, { "Delete", NULL, 0 }, { "Delete All", NULL, 0 } };
    int any = 0;
    for(int i = 0; i < pg->n; i++) if(pg->ln[i]->memo) any++;
    int r = popup_list("Memo", it, !any ? 1 : 4, 0, draw_page);
    if(r == 0) ask_memo();
    if(r == 1) {
        popitem_t *m = calloc(any, sizeof *m);
        int *at = malloc(any * sizeof *at), n = 0, sel = 0;
        if(m && at) {
            for(int i = 0; i < pg->n; i++) if(pg->ln[i]->memo) { if(i <= pg->cur) sel = n; at[n] = i; m[n++] = (popitem_t){ pg->ln[i]->memo, NULL, POP_RAW }; }
            r = popup_list("Memo List", m, n, sel, draw_page);
            if(r >= 0) go(at[r], false);
        }
        free(m);
        free(at);
    }
    if(r == 2 && CUR->memo && any) { free(CUR->memo); CUR->memo = NULL; pg->dirty = true; }
    if(r == 3 && sure("Delete all memos?")) for(int i = 0; i < pg->n; i++) { free(pg->ln[i]->memo); pg->ln[i]->memo = NULL; pg->dirty = true; }
}

static void add_strip(void)
{
    popitem_t it[STRIPS] = { 0 };
    for(int i = 0; i < STRIPS; i++) it[i].label = strips[i].name;
    int r = popup_list("Strip", it, nest ? STRIPS - 1 : STRIPS, 0, draw_page);
    if(r < 0) return;
    g4line_t *l = g4_line(G4_STRIP);
    if(l) { l->app = (uint8_t)r; snprintf(l->title, sizeof l->title, "%s", strips[r].name); }
    put_line(l);
}

static void insert_menu(void)
{
    static popitem_t const it[] = { { "Strip", NULL, POP_CHEVRON }, { "Picture", NULL, POP_CHEVRON }, { "Text", NULL, 0 },
        { "Calculation", NULL, 0 }, { "Stop", NULL, 0 }, { "Line Above", NULL, 0 } };
    int r = popup_list("Insert", it, 6, 0, draw_page);
    if(r == 0) add_strip();
    if(r == 1) add_picture();
    if(r == 2) put_line(g4_line(G4_TEXT));
    if(r == 3) put_line(g4_line(G4_CALC));
    if(r == 4) put_line(g4_line(G4_STOP));
    if(r == 5) new_line(pg->cur, CUR->kind == G4_CALC ? G4_CALC : G4_TEXT);
}

static void line_menu(void)
{
    static popitem_t const it[] = { { "Copy", NULL, 0 }, { "Cut", NULL, 0 }, { "Paste", NULL, 0 }, { "Delete", NULL, 0 },
        { "Move Up", NULL, 0 }, { "Move Down", NULL, 0 } };
    int r = popup_list("Line", it, 6, 0, draw_page), at = pg->cur;
    if(r == 0 || r == 1) {
        g4line_t *c = g4_line_copy(CUR);
        if(!c) { popup_message("Memory ERROR", NULL, draw_page); return; }
        g4_line_free(clip_line);
        clip_line = c;
    }
    if(r == 1 || (r == 3 && (typed_kind(CUR->kind) || sure("Delete?")))) delete_line(at);
    if(r == 2 && clip_line) put_line(g4_line_copy(clip_line));
    if((r == 4 && at > 0) || (r == 5 && at < pg->n - 1)) {
        g4line_t *l = pg->ln[at];
        int to = r == 4 ? at - 1 : at + 1;
        pg->ln[at] = pg->ln[to];
        pg->ln[to] = l;
        pg->cur = to;
        pg->dirty = true;
    }
}

static void look_menu(void)
{
    static char const *const styles[] = { "Normal", "Heading", "Bullet" };
    static char const *const cols[] = { "Automatic", "\x03" "0Black", "\x03" "1Blue", "\x03" "2Red", "\x03" "3Magenta", "\x03" "4Green", "\x03" "5Cyan", "\x03" "6Yellow" };
    popitem_t it[8] = { { styles[0], NULL, 0 }, { styles[1], NULL, 0 }, { styles[2], NULL, 0 }, { "Color", NULL, POP_CHEVRON } };
    it[CUR->style].flags = POP_CHECK;
    int r = popup_list("Text Style", it, 4, CUR->style, draw_page);
    if(r >= 0 && r < 3) CUR->style = (uint8_t)r;
    if(r == 3) {
        for(int i = 0; i < 8; i++) it[i] = (popitem_t){ cols[i], NULL, i == CUR->colour ? POP_CHECK : 0 };
        r = popup_list("Color", it, 8, CUR->colour, draw_page);
        if(r < 0) return;
        CUR->colour = (uint8_t)r;
    }
    if(r >= 0) changed(CUR);
}

static void tools(void)
{
    enum { T_LOOK = 1, T_WORKING, T_FORMAT, T_RUN, T_OPEN, T_NAME, T_SHOW, T_INSERT, T_LINE, T_MEMO, T_TITLE };
    popitem_t it[8] = { 0 };
    uint8_t id[8];
    int n = 0;
    keypad_mod_clear();
    #define ADD(what, text, fl) (it[n].label = text, it[n].flags = fl, id[n++] = what)
    if(CUR->kind == G4_TEXT) ADD(T_LOOK, "Text Style", POP_CHEVRON);
    if(CUR->kind == G4_CALC && CUR->res) {
        if(calc_page_nwork(answer(CUR)) > 0) ADD(T_WORKING, "Show Working", POP_CHEVRON);
        ADD(T_FORMAT, "Exact / Decimal", 0);
    }
    if(CUR->kind == G4_CALC) ADD(T_RUN, "Calculate All", 0);
    if(CUR->kind == G4_STRIP) { ADD(T_OPEN, "Open", 0); ADD(T_NAME, "Rename", 0); }
    if(CUR->kind == G4_PICTURE) ADD(T_SHOW, "Full Screen", 0);
    ADD(T_INSERT, "Insert", POP_CHEVRON);
    ADD(T_LINE, "Line", POP_CHEVRON);
    ADD(T_MEMO, "Memo", POP_CHEVRON);
    if(!nest) ADD(T_TITLE, "Page Title", 0);
    #undef ADD
    int r = popup_list("Tools", it, n, 0, draw_page);
    switch(r < 0 ? 0 : id[r]) {
    case T_LOOK: look_menu(); break;
    case T_WORKING: calc_page_working(CUR->ans); break;
    case T_FORMAT: if(answer(CUR)) { calc_page_format(CUR->ans); m2_free(CUR->res); CUR->res = m2_copy(calc_page_res(CUR->ans), NULL, 0); changed(CUR); } break;
    case T_RUN:
        for(int i = 0; i < pg->n; i++) if(pg->ln[i]->kind == G4_CALC && !work_out(pg->ln[i])) { go(i, true); break; }
        break;
    case T_OPEN: strip_open(CUR); break;
    case T_NAME: if(ask_text("Strip Title", CUR->title, G4E_STITLE, false, draw_page)) pg->dirty = true; break;
    case T_SHOW: show_picture(CUR); break;
    case T_INSERT: insert_menu(); break;
    case T_LINE: line_menu(); break;
    case T_MEMO: memo_menu(); break;
    case T_TITLE: if(ask_text("Page Title", pg->title, G4E_TITLE, false, draw_page)) pg->dirty = true; break;
    }
}

//--- Keys of a page -----------------------------------------------------------------------

/* changes when a line's items do */
static uint32_t sum_of(expr_t const *e)
{
    uint32_t h = (uint32_t)e->n + 7;
    for(int i = 0; i < e->n; i++) {
        item_t const *it = &e->it[i];
        h = h * 31 + it->code * 16u + it->kind;
        expr_t const *const s[4] = { it->a, it->b, it->c, it->d };
        for(int k = 0; k < 4; k++) if(s[k]) h = h * 33 + sum_of(s[k]);
    }
    return h;
}

/* NEXTTAB, PREVTAB: text <-> calculation, what is typed stays */
static void swap_kind(int kind)
{
    g4line_t *l = CUR;
    if(!typed_kind(l->kind)) { put_line(g4_line(kind)); return; }
    if(l->kind == kind) return;
    while(cu.e->parent) { cu.pos = cu.e->parent_item + 1; cu.e = cu.e->parent; }
    drop_answer(l);
    l->kind = (uint8_t)kind;
    l->style = G4S_NORMAL;
    if(kind == G4_TEXT) plain_letters(&cu);
    keypad_mod_lock(kind == G4_TEXT);
}

static void text_exe(void)
{
    g4line_t *l = CUR;
    if(cu.e->parent) {                      /* out of the template first */
        while(cu.e->parent) { cu.pos = cu.e->parent_item + 1; cu.e = cu.e->parent; }
        return;
    }
    if(l->style == G4S_BULLET && m2_empty(l->e)) { l->style = G4S_NORMAL; changed(l); return; }     /* the list ends */
    g4line_t *nl = g4_line(G4_TEXT);
    if(!nl) return;
    if(l->style == G4S_BULLET || cu.pos < l->e->n) { nl->style = l->style; nl->colour = l->colour; }
    if(cu.pos < l->e->n) {
        expr_t *rest = m2_copy_range(l->e, cu.pos, l->e->n);
        if(!rest) { g4_line_free(nl); return; }
        m2_free(nl->e);
        nl->e = rest;
    }
    int cut = cu.pos;
    if(!g4_insert(pg, pg->cur + 1, nl)) { full(); return; }
    m2_delete_range(l->e, cut, l->e->n);
    changed(l);
    go(pg->cur + 1, false);
}

/* DEL at a line's start: joined to the text before it, or an empty line goes */
static void del_start(void)
{
    g4line_t *l = CUR;
    int at = pg->cur;
    if(l->kind == G4_TEXT && l->style) { l->style = G4S_NORMAL; changed(l); return; }
    if(!at) {
        if(m2_empty(l->e) && pg->n > 1) { delete_line(0); return; }
        return;
    }
    g4line_t *p = pg->ln[at - 1];
    if(m2_empty(l->e)) { g4_line_free(g4_take(pg, at)); go(at - 1, true); keypad_mod_lock(CUR->kind == G4_TEXT); return; }
    if(l->kind == G4_TEXT && p->kind == G4_TEXT && p->e->n + l->e->n <= G4E_ITEMS) {
        int n = p->e->n;
        m2_insert_expr(&(cursor_t){ p->e, n }, l->e);
        if(!p->memo) { p->memo = l->memo; l->memo = NULL; }
        g4_line_free(g4_take(pg, at));
        go(at - 1, false);
        cu.pos = n;
        changed(CUR);
    }
}

static bool shifted(void) { int m = keypad_mod(); return m == MOD_SHIFT || m == MOD_ALOCK_SHIFT; }

/* UP, DOWN past the line's own rows */
static void step(int k)
{
    int to = pg->cur + (k == K_UP ? -1 : 1);
    if(to < 0 || to >= pg->n) {
        /* past a strip or a picture at the page's end: a text line to go on with */
        if(!typed_kind(CUR->kind)) new_line(to < 0 ? 0 : pg->n, G4_TEXT);
        return;
    }
    int x = -1;
    if(CUR->kind == G4_TEXT && !cu.e->parent) { text_rows(CUR->e, CUR->style, TEXT_W); x = x_in(CUR->e, CUR->style, &tr[row_of(cu.pos)], cu.pos); }
    go(to, k == K_UP);
    if(CUR->kind == G4_TEXT) {
        text_rows(CUR->e, CUR->style, TEXT_W);
        cu.pos = pos_at(CUR->e, CUR->style, &tr[k == K_UP ? ntr - 1 : 0], x < 0 ? 0 : x);
    }
}

/* false: leave the page */
static bool page_key(int k)
{
    g4line_t *l = CUR;
    int kind = l->kind, plain = k & ~K_CLIPKEY;
    bool ed = typed_kind(kind), sh = shifted();
    if(k & K_CLIPKEY) goto typing;
    switch(k) {
    case K_HOME: leave_home = true; return false;
    case K_BACK: return false;
    case K_TOOLS: tools(); return true;
    case K_NEXTTAB: swap_kind(G4_CALC); return true;
    case K_PREVTAB: swap_kind(G4_TEXT); return true;
    case K_SETTINGS: if(!sh) { settings_menu(draw_page); return true; } break;
    case K_PGUP: case K_PGDOWN: {
        int h = 0, i = pg->cur, d = k == K_PGUP ? -1 : 1;
        while(i + d >= 0 && i + d < pg->n && h < BOT - TOP - 40) { i += d; h += line_h(pg->ln[i]); }
        go(i, false);
        return true;
    }
    case K_UP: case K_DOWN:
        if(sh) { keypad_mod_clear(); go(k == K_UP ? 0 : pg->n - 1, k == K_DOWN); return true; }
        if(ed && cu.e->parent && (k == K_UP ? m2_up(&cu) : m2_down(&cu))) return true;
        if(kind == G4_TEXT && !cu.e->parent) {
            text_rows(l->e, l->style, TEXT_W);
            int r = row_of(cu.pos), q = r + (k == K_UP ? -1 : 1);
            if(q >= 0 && q < ntr) { cu.pos = pos_at(l->e, l->style, &tr[q], x_in(l->e, l->style, &tr[r], cu.pos)); return true; }
        }
        step(k);
        return true;
    }
    if(!ed) {
        if(k == K_SHIFT) { keypad_type(&cu, k); return true; }
        keypad_mod_clear();
        if(k == K_EXE || k == K_OK) {
            if(kind == G4_STRIP) strip_open(l);
            else if(kind == G4_PICTURE) show_picture(l);
            else step(K_DOWN);
            return !leave_home;
        }
        if(k == K_DEL && sure("Delete?")) delete_line(pg->cur);
        if(kind == G4_PICTURE && (k == K_LEFT || k == K_RIGHT)) {
            int s = l->size + (k == K_LEFT ? -2 : 2), w = l->data[0] << 8 | l->data[1];
            if(s >= 2 && s <= 32 && (s < l->size || w * s / 16 <= FR_W)) { l->size = (uint8_t)s; changed(l); }
        }
        return true;
    }
    if(k == K_EXE || k == K_OK) {
        if(kind == G4_TEXT) { text_exe(); return true; }
        if(!run_from(pg->cur)) return true;
        if(m2_empty(l->e) && pg->cur < pg->n - 1) { step(K_DOWN); return true; }
        if(pg->cur == pg->n - 1) { if(!m2_empty(l->e)) new_line(pg->n, G4_CALC); }
        else go(pg->cur + 1, true);
        return true;
    }
    if(k == K_FORMAT && (keypad_mod() == MOD_NONE || kind == G4_TEXT)) {
        if(kind == G4_TEXT) look_menu();
        else if(answer(l)) {
            calc_page_format(l->ans);
            m2_free(l->res);
            l->res = m2_copy(calc_page_res(l->ans), NULL, 0);
            changed(l);
        }
        return true;
    }
    if(k == K_AC) {
        keypad_mod_clear();
        if(kind == G4_CALC && !m2_empty(l->e)) { m2_clear(l->e); cu = (cursor_t){ l->e, 0 }; drop_answer(l); }
        return true;
    }
    if(k == K_DEL && !sh && !cu.e->parent && !cu.pos) { del_start(); return true; }
    if(k == K_LEFT && !sh && !cu.e->parent && !cu.pos) { if(pg->cur) go(pg->cur - 1, true); return true; }
    if(k == K_RIGHT && !sh && cu.e == l->e && cu.pos == l->e->n) { if(pg->cur < pg->n - 1) go(pg->cur + 1, false); return true; }
typing:
    if(!ed) return true;
    if(l->e->n >= G4E_ITEMS && plain != K_DEL && plain != K_LEFT && plain != K_RIGHT) return true;
    uint32_t was = sum_of(l->e);
    if(kind == G4_TEXT) text_key(&cu, k, false, draw_page);
    else field_type(&cu, k, draw_page);
    if(sum_of(l->e) != was) {
        if(kind == G4_CALC) drop_answer(l);
        else changed(l);
    }
    return true;
}

/* pg on the screen until it is left; true: HOME */
static bool edit_page(void)
{
    if(!pg->n) g4_insert(pg, 0, g4_line(G4_TEXT));
    if(pg->cur >= pg->n) pg->cur = 0;
    int at = pg->cur;
    keypad_mod_lock(CUR->kind == G4_TEXT);
    leave_home = save_failed = false;
    letter_case = CASE_AUTO;
    scroll = 0;
    go(at, true);
    vars_app_hook(page_idle);
    os_mod_own = true;
    key_wait_release();
    while(1) {
        draw_page();
        dupdate();
        int k = key_wait();
        if(!page_key(k)) break;
        if(leave_home) break;
        os_mod_own = true;
    }
    os_mod_own = false;
    keypad_mod_lock(false);
    if(!nest) {
        page_idle();
        if(pg->dirty) {
            /* never left with a page that is not in storage, unless told so */
            static char const *const c[2] = { "Stay", "Leave without saving" };
            if(popup_ask("Not saved. Leave?", c, 2, draw_page) != 1) { save_failed = false; leave_home = false; return edit_page(); }
        }
        vars_app_hook(NULL);
    }
    key_wait_release();
    return leave_home;
}

//--- The list -----------------------------------------------------------------------------

#define PAGES 200
#define ROWS 7
typedef struct { char name[G4E_NAME + 1]; char title[2 * G4E_TITLE + 1]; bool bad; } pent_t;
static pent_t *pe;
static int npe, *vis, nvis, lsel, ltop;
static char find[24];

static int lower(int c) { return c >= 'A' && c <= 'Z' ? c + 32 : c; }
static int by_title(void const *a, void const *b)
{
    uint8_t const *s = (uint8_t const *)((pent_t const *)a)->title, *t = (uint8_t const *)((pent_t const *)b)->title;
    for(; *s && lower(*s) == lower(*t); s++, t++) ;
    int d = lower(*s) - lower(*t);
    return d ? d : strcmp(((pent_t const *)a)->name, ((pent_t const *)b)->name);
}

static void read_pages(void)
{
    file_find_t *f = malloc(PAGES * sizeof *f);
    int n = f ? file_find(G4E_DIR "\\*.G4E", f, PAGES) : 0;
    npe = 0;
    for(int i = 0; i < n; i++) {
        char *dot = strrchr(f[i].name, '.');
        if(f[i].folder || !dot || dot - f[i].name > G4E_NAME) continue;
        *dot = 0;
        pent_t *p = &pe[npe++];
        snprintf(p->name, sizeof p->name, "%s", f[i].name);
        p->bad = !g4_peek(p->name, p->title, sizeof p->title);
    }
    free(f);
    qsort(pe, npe, sizeof *pe, by_title);
}

/* the rows: -1 New eActivity, a page, -2 My Files */
static void filter(void)
{
    nvis = 0;
    if(!find[0]) vis[nvis++] = -1;
    for(int i = 0; i < npe; i++) if(cudb_match(pe[i].title, find)) vis[nvis++] = i;
    if(!find[0]) vis[nvis++] = -2;
    if(lsel >= nvis) lsel = nvis ? nvis - 1 : 0;
}

static void draw_list(void)
{
    os_clear();
    db_status(NULL);
    char t[48];
    if(find[0]) snprintf(t, sizeof t, "Search: %s", find);
    else snprintf(t, sizeof t, "eActivity");
    os_text(pxx(0), pxy(24), OSF_MATH, BLUE, t);
    if(!nvis) { put(12, 72, OS_BLACK, "No title has this."); return; }
    if(lsel < ltop) ltop = lsel;
    if(lsel >= ltop + ROWS) ltop = lsel - ROWS + 1;
    for(int r = 0; r < ROWS && ltop + r < nvis; r++) {
        int i = vis[ltop + r], y = 48 + 24 * r;
        bool on = ltop + r == lsel;
        uint16_t c = on ? OS_WHITE : OS_BLACK;
        if(on) lit(0, y, list_end(nvis > ROWS), y + 23);
        if(i == -1) {
            uint16_t b = on ? OS_WHITE : BLUE;
            fill(7, y + 11, 17, y + 12, b);
            fill(11, y + 7, 12, y + 17, b);
            put(28, y + 3, c, "New eActivity");
        }
        else {
            cudb_icon(i == -2 ? 5 : 0, 4, y + 4, on);
            char title[sizeof pe[i].title];
            snprintf(title, sizeof title, "%s", i == -2 ? "My Files" : pe[i].title);
            int right = i >= 0 && pe[i].bad ? at_right(360) - os_text_width(OSF_MENU, "Damaged") - 8 : at_right(378);
            if(os_text_raw_width(OSF_MENU, title) > right - 28) {
                int room = right - 28 - os_text_width(OSF_MENU, "...");
                int at = (int)strlen(title);
                while(at > 0 && os_text_raw_width(OSF_MENU, title) > room) {
                    int k = 0, last = 0;
                    while(k < at) {
                        last = k;
                        k += cudb_char_len(title + k);
                    }
                    title[at = last] = 0;
                }
                strcat(title, "...");
            }
            put_raw(28, y + 3, c, title);
            if(i >= 0 && pe[i].bad) put(at_right(360) - os_text_width(OSF_MENU, "Damaged"), y + 3, c, "Damaged");
        }
    }
    scrollbar(nvis, ltop, ROWS, 48, 168 + FR_DB);
}

static void select_name(char const *name) { for(int i = 0; i < nvis; i++) if(vis[i] >= 0 && !strcmp(pe[vis[i]].name, name)) lsel = i; }

/* true: HOME */
static bool open_page_file(char const *name)
{
    g4page_t p;
    int r = g4_load(name, &p);
    static char const *const why[] = { "", "File missing", "Not an eActivity page", "Needs a newer CG100+", "", "Memory ERROR" };
    if(r == G4E_DAMAGED) {
        static char const *const c[2] = { "Open what is left", "Cancel" };
        if(!p.n || popup_ask("Page damaged", c, 2, draw_list) != 0) {
            if(!p.n) popup_message("Page damaged", "nothing can be read", draw_list);
            g4_page_free(&p);
            return false;
        }
        /* into a new file: the damaged one stays as it is */
        if(!p.title[0]) snprintf(p.title, sizeof p.title, "%s", name);
        if(!g4_name_new(p.title, p.name)) { g4_page_free(&p); return false; }
        p.dirty = true;
    }
    else if(r) { popup_message(why[r], NULL, draw_list); g4_page_free(&p); return false; }
    if(!p.title[0]) snprintf(p.title, sizeof p.title, "%s", name);
    pg = &p;
    bool home = edit_page();
    pg = NULL;
    char last[G4E_NAME + 1];
    snprintf(last, sizeof last, "%s", p.name);
    g4_page_free(&p);
    read_pages();
    filter();
    select_name(last);
    return home;
}

static bool new_page(void)
{
    g4page_t p = { 0 };
    if(!ask_text("Page Title", p.title, G4E_TITLE, false, draw_list)) return false;
    if(!g4_name_new(p.title, p.name) || !g4_insert(&p, 0, g4_line(G4_TEXT))) { popup_message("Memory ERROR", NULL, draw_list); return false; }
    char name[G4E_NAME + 1];
    snprintf(name, sizeof name, "%s", p.name);
    int r = g4_save(&p);
    g4_page_free(&p);
    if(r) { popup_message3("Not saved", "Storage full.", NULL, draw_list); return false; }
    return open_page_file(name);
}

static void list_tools(void)
{
    enum { L_RENAME = 2 };
    static popitem_t const it[] = { { "New", NULL, 0 }, { "Search", NULL, 0 }, { "Rename", NULL, 0 }, { "Duplicate", NULL, 0 }, { "Delete", NULL, 0 } };
    int i = nvis ? vis[lsel] : -1;
    int r = popup_list("Tools", it, i >= 0 ? 5 : 2, 0, draw_list);
    if(r == 0) { if(new_page()) leave_home = true; return; }
    if(r == 1) {
        if(ask_text("Search", find, 10, true, draw_list)) { lsel = ltop = 0; filter(); }
        return;
    }
    if(r < L_RENAME) return;
    char path[24], name[G4E_NAME + 1];
    snprintf(name, sizeof name, "%s", pe[i].name);
    if(r == 4) {
        static char const *const ok[2] = { "OK", "Cancel" };
        if(popup_ask("Delete this page?", ok, 2, draw_list) != 0) return;
        snprintf(path, sizeof path, G4E_DIR "\\%s.G4E", name);
        file_delete(path);
    }
    else {
        g4page_t p;
        if(g4_load(name, &p) != G4E_OK) popup_message("Page damaged", NULL, draw_list);
        else {
            if(r == 3) {                    /* "Title 2" */
                size_t n = strlen(p.title);
                if(n + 2 < sizeof p.title) memcpy(p.title + n, " 2", 3);
            }
            if(ask_text("Page Title", p.title, G4E_TITLE, false, draw_list) && (r == 2 || g4_name_new(p.title, p.name))) {
                if(g4_save(&p)) popup_message3("Not saved", "Storage full.", NULL, draw_list);
                else snprintf(name, sizeof name, "%s", p.name);
            }
        }
        g4_page_free(&p);
    }
    read_pages();
    filter();
    select_name(name);
}

/* true: HOME was pressed (go to HOME) */
bool ea_run(void)
{
    key_wait_release();
    pe = malloc(PAGES * sizeof *pe);
    vis = malloc((PAGES + 2) * sizeof *vis);
    leave_home = false;
    find[0] = 0;
    lsel = ltop = 0;
    if(pe && vis) {
        g4_recover();
        read_pages();
        filter();
        if(npe) lsel = 1;
        while(1) {
            draw_list();
            dupdate();
            int k = key_wait();
            if(k == K_HOME) break;
            if(k == K_BACK) { if(find[0]) { find[0] = 0; filter(); continue; } break; }
            if(k == K_UP && nvis) lsel = (lsel + nvis - 1) % nvis;
            if(k == K_DOWN && nvis) lsel = (lsel + 1) % nvis;
            if((k == K_OK || k == K_EXE || k == K_RIGHT) && nvis) {
                int i = vis[lsel];
                if(i == -1 ? new_page() : i == -2 ? cudb_run() : open_page_file(pe[i].name)) break;
            }
            leave_home = false;
            if(k == K_TOOLS) { list_tools(); if(leave_home) break; }
            if(k == K_DEL && nvis && vis[lsel] >= 0) {
                static char const *const ok[2] = { "OK", "Cancel" };
                if(popup_ask("Delete this page?", ok, 2, draw_list) == 0) {
                    char path[24];
                    snprintf(path, sizeof path, G4E_DIR "\\%s.G4E", pe[vis[lsel]].name);
                    file_delete(path);
                    read_pages();
                    filter();
                }
            }
            char c = key_letter(k);
            if(c && npe) { find[0] = c; find[1] = 0; if(ask_text("Search", find, 10, true, draw_list)) lsel = ltop = 0; else find[0] = 0; filter(); }
        }
    }
    g4_line_free(clip_line);
    clip_line = NULL;
    free(pe);
    free(vis);
    pe = NULL;
    vis = NULL;
    return true;
}

//--- Fuzz test (simulator only: sim --g4e-fuzz SEED N FILE.G4E; tests/eacttest.py builds it with ASan) ---
#ifdef M2_HOST
static uint32_t rs;
static uint32_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return rs; }

/* FILE (a page with every kind of line) broken n times, read, drawn from top to bottom, written and read
   again: crashes and reads outside a buffer are what ASan and UBSan catch */
int g4e_fuzz(uint32_t seed, int count, char const *file)
{
    FILE *f = file ? fopen(file, "rb") : NULL;
    static uint8_t orig[1 << 20], b[(1 << 20) + 64];
    int size = f ? (int)fread(orig, 1, sizeof orig, f) : 0, ran[7] = { 0 }, lines = 0, bad = 0;
    if(f) fclose(f);
    if(size < G4E_HEAD) { printf("g4e-fuzz: no file\n"); return 1; }
    rs = seed ? seed : 1;
    for(int it = 0; it < count; it++) {
        int n = size;
        memcpy(b, orig, n);
        for(int k = it ? 1 + rnd() % 6 : 0; k > 0; k--) {
            int i = rnd() % n, op = rnd() % 6;
            /* (often near the start or in a small part: the big records are mostly numbers) */
            if(rnd() & 1) i = rnd() % (n < 600 ? n : 600);
            if(op == 0) b[i] ^= (uint8_t)(1 << rnd() % 8);
            if(op == 1) b[i] = (uint8_t)rnd();
            if(op == 2) b[i] = rnd() & 1 ? 0xFF : 0;
            if(op == 3) n = G4E_HEAD + rnd() % (n - G4E_HEAD + 1);
            if(op == 4 && n < (int)sizeof b - 1) { memmove(b + i + 1, b + i, n - i); b[i] = (uint8_t)rnd(); n++; }
            if(op == 5 && n > G4E_HEAD) { memmove(b + i, b + i + 1, n - i - 1); n--; }
        }
        g4page_t p = { 0 }, q = { 0 };
        uint8_t *exact = malloc(n);         /* (so that ASan sees its end) */
        memcpy(exact, b, n);
        int r = g4_parse(exact, n, &p);
        free(exact);
        ran[r]++;
        if(p.n) {
            pg = &p;
            lines += p.n;
            for(int i = 0; i < p.n; i++) { go(i, true); draw_page(); }
            if(it % 8 == 0) for(int i = 0; i < p.n; i++) if(p.ln[i]->kind == G4_CALC) work_out(p.ln[i]);
            uint32_t m, m2;
            uint8_t *w = g4_build(&p, &m), *w2 = NULL;
            int r2 = w ? g4_parse(w, m, &q) : -1;
            if(r2 == G4E_OK) { q.saves = p.saves; w2 = g4_build(&q, &m2); }
            if(!w2 || m != m2 || memcmp(w, w2, m)) bad++;
            free(w);
            free(w2);
            pg = NULL;
        }
        g4_page_free(&p);
        g4_page_free(&q);
    }
    printf("g4e-fuzz %u %d: ok %d, not a page %d, newer %d, damaged %d; %d lines drawn; %d did not come back the same\n",
           seed, count, ran[G4E_OK], ran[G4E_NOT], ran[G4E_NEWER], ran[G4E_DAMAGED], lines, bad);
    return bad != 0;
}
#endif
