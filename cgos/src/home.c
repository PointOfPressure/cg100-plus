/* CGOS: the HOME screen, pixel for pixel.

   Layout (from captures of the real OS: the calculator's own screen and Casio's emulator, which match pixel for pixel): a 23-row black status bar, then a grid
   of 92 x 64 cells, 4 columns, 3 rows visible, starting at y = 24. Every cell
   (icon, badge, name) is an image cut from the real OS, in an unselected and a
   selected version: assets/home_cells.png, 21 columns x 2 rows. The scrollbar
   is 4 pixels wide at x = 374.

   Behaviour, each case checked on the emulator:
   - left / right step through the apps and wrap from the last to the first;
   - up / down move one row and wrap; a column with no app in the last row
     lands on the last app;
   - the view scrolls by the least needed to keep the selection visible;
   - page up selects the first visible app, or if already there the page
     before; page down the same with the last visible app;
   - an app's badge key (1-9, A-L) opens it directly (+ on: 0 opens Solve a Question, V101FIX).
   CG100+ adds Calculate's search on CATALOG and as the cell Search (+ on; calc_search, calc.c).
   CG100+ adds the other add-ins in storage as cells after E-CON5, the way
   Casio's HOME shows add-ins on models that have them: the add-in's own
   icon (its top 44 rows), its name below in the narrow font. Opening one
   hands it to the loader (exit code 0x40 + its place in the loader's list), which starts
   it and comes back to CG100+ when it ends. */
#include "cas.h"
#include "readtext.h"
#include "os.h"
#include "catalog.h"
#include "theme.h"
#include "greatsage.h"
#include "menuanim.h"
#include "osfont.h"
#include "slide.h"
#include "website.h"
#include "settings.h"     /* V102: SI_HOMEQ */
#include "casapp.h"       /* V210CAS */
#include "apps.h"
#include "vars.h"
#include "elog.h"
#include "memory.h"
#include "homesearch.h"   /* V110SEARCH */
#include "country.h"      /* V200COUNTRY */
#include "parts.h"        /* V200CORE */
#include "usblink.h"      /* V200KINFIX */
#include "onboard.h"
#include "help.h"         /* V200UX */
#include <stdlib.h>
#include <string.h>

extern bopti_image_t img_home_u0, img_home_u1, img_home_u2, img_home_sel, img_home_lit, img_statusbar_home, img_home_solve, img_home_link, img_home_cas, img_home_notes, img_home_search, img_home_subj;
#include "x_eqx.h"
#include "subject.h"
#include "notes.h"        /* V210NOTES */
#include "database.h"
#include "db_assets.h"


#define COLS 4
#define ROWS 3
#define CELL_W 92
#define CELL_H 64
#define MAX_ADDINS 8
#define ICON_PX (92 * 64)
static int nadd;                          /* add-in cells after the apps */
static int add_index[MAX_ADDINS];         /* place in the loader's add-in list */
static char add_name[MAX_ADDINS][17];
static uint16_t *add_icon[MAX_ADDINS][2]; /* unselected, selected */


/* V101FIX (Sayer, 18 Dec 16:35: "Solve a Question is too hidden"): + on, its own cell right after
   Calculate, where a student with a question starts (badge 0, the one key no app has; every app keeps
   its badge). With + off HOME is Casio's, cell for cell. A cell is an app, SOLVE_CELL, or an add-in. */
#define SOLVE_AT 1
#define SOLVE_CELL (-1)
static int solve_n(void) { return os_extras && set_v[SI_HOMEQ] == 1 ? 1 : 0; }   /* V102: only when chosen (Off by default) */
/* V200COUNTRY: the app at each place (apps.c's numbers, the United Kingdom's order), as OS 02.20 orders HOME in
   each country; Portugal's is International's. A place keeps its key and its badge, whatever app is there */
static uint8_t const orders[2][APP_COUNT] = {
    { 0, 3, 2, 10, 4, 9, 7, 8, 6, 1, 5, 12, 13, 14, 15, 11, 16, 20, 17, 18, 19 },     /* International, Portugal */
    { 0, 4, 3, 1, 6, 9, 2, 5, 13, 7, 10, 15, 14, 8, 16, 12, 11, 18, 17, 19, 20 },     /* United States */
};
/* V200KINFIX: OS 02.00's HOME has no E-CON5 (its own screens, in every country): the apps after it move up a place, and
   take that place's key and badge; the rest of the order is 02.20's */
#define APPS (APP_COUNT - country_os200())
static int place_app(int p)
{
    if(country_cur == CTRY_UK) return p;
    uint8_t const *o = orders[country_cur == CTRY_US];
    for(int i = 0; country_os200() && i <= p; i++) if(o[i] == ECON5) return o[p + 1];
    return o[p];
}
static int app_place(int a)
{
    int p = 0;
    while(p < APPS - 1 && place_app(p) != a) p++;
    return p;
}
/* V210SEARCHICON: + on, Search straight after Casio's apps, in front of the subjects: what CATALOG opens. No badge: the letters go on behind it as if
   it weren't there. Always there, unless System > CG100+ > Search on HOME is Off */
#define SEARCH_CELL (-5)
static int search_n(void) { return os_extras && !set_v[SI_SEARCHHOME] ? 1 : 0; }
#define SEARCH_AT (solve_n() + APPS)
/* V200SUBJ: + on, the subjects that are taken and have screens of their own (subject.h), after Casio's apps and Search, in the list's order */
#define SUBJ_CELL (-16)                 /* + the subject */
static uint8_t taken[NSJ];
static int ntaken;
/* V210NOTES: + on, Notes, the last cell of all, behind the add-ins too: no other icon is anywhere else because of it. Only with notes on the calculator
   (notes.h), and while System > CG100+ > Notes on HOME is On, as it is at first */
#define NOTES_CELL (-4)
static bool notes_n;
static bool taken_update(bool look)     /* false: they are what they were. look: also whether each one's part is there (storage is searched) */
{
    uint8_t now[NSJ];
    int n = 0;
    for(int s = 0; s < NSJ; s++) if(subjects[s].cell && (look ? subject_on(s) : subject_taken(s))) now[n++] = (uint8_t)s;
    bool const nt = os_extras && set_v[SI_NOTESHOME] == 1 && (look ? notes_home_can() : notes_n);
    if(n == ntaken && !memcmp(now, taken, (size_t)n) && nt == notes_n) return false;
    notes_n = nt;
    memcpy(taken, now, sizeof taken);
    ntaken = n;
    return true;
}
/* V200KINFIX: + on, Link (usblink.c) after them: no badge, as every key has its app */
#define LINK_CELL (-2)
/* V210CAS: the CAS app's, before it, only when chosen (System > CG100+ > CAS (Experimental), Off by default) */
#define CAS_CELL (-3)
static int cas_n(void) { return os_extras && set_v[SI_CASHOME] == 1 ? 1 : 0; }
static int cells_n(void);
static int cell_item(int c)
{
    if(notes_n && c == cells_n() - 1) return NOTES_CELL;
    if(solve_n() && c == SOLVE_AT) return SOLVE_CELL;
    if(solve_n() && c > SOLVE_AT) c--;
    if(c < APPS) return place_app(c);
    c -= APPS;
    if(search_n() && c-- == 0) return SEARCH_CELL;
    if(c < ntaken) return SUBJ_CELL + taken[c];
    if(cas_n() && c == ntaken) return CAS_CELL;
    c -= cas_n();
    if(os_extras && c == ntaken) return LINK_CELL;
    return c - ntaken - os_extras + APP_COUNT;      /* an add-in */
}
static int app_cell(int a)
{
    int p = app_place(a);
    return solve_n() && p >= SOLVE_AT ? p + 1 : p;
}
#define IS_SUBJ(it) ((it) <= SUBJ_CELL + NSJ - 1)
static int subj_cell(int s)             /* -1: it has none */
{
    for(int i = 0; i < ntaken; i++) if(taken[i] == s) return SEARCH_AT + search_n() + i;
    return -1;
}
#define CELLS (APPS + search_n() + ntaken + cas_n() + os_extras + nadd + solve_n() + notes_n)
static int cells_n(void) { return CELLS; }
#define TOTAL_ROWS ((CELLS + COLS - 1) / COLS)
#define MAX_SCROLL (TOTAL_ROWS - ROWS)

/* THEME1: the lit tile (rows 5-42 of the cell, x 6-85, its corners rounded
   over 3 rows: measured) takes the theme's selection colours; its name under
   it stays on the page */
static void lit_tile(int x, int y)
{
    theme_sel_rect(x + 6, y + 8, x + 85, y + 39);
    anim_home(x + 6, y + 5, x + 85, y + 42);
    for(int i = 0; i < 3; i++) {
        theme_sel_rect(x + 9 - i, y + 5 + i, x + 82 + i, y + 5 + i);
        theme_sel_rect(x + 9 - i, y + 42 - i, x + 82 + i, y + 42 - i);
    }
}

/* V210FONTS: a cell's badge in smooth letters over the picture's own: a round one where Casio's box of 12 x 13 is */
static bool smooth_letter(int x, int y, bool selected, char c)
{
    if(!rt_words(OSF_SMALL)) { rt_badge_log(false, x + 70, y + 6, c); return false; }
    drect(x + 71, y + 7, x + 84, y + 19, selected ? OS_BLACK : OS_WHITE);
    rt_badge(x + 70, y + 6, 15, c, selected ? OS_WHITE : OS_BLACK, selected ? OS_BLACK : OS_WHITE);
    return true;
}

/* V101FIX: the Solve a Question cell, a picture as Casio's cells are (assets/home_solve.png, unselected
   over selected: the icon and its badge 0 in the apps' colours, the lit tile, the name "Question" in the
   narrow font, black on the page; "Solve a Question" is 112 px in it, a cell has 90) */
static void draw_solve(int x, int y, bool selected)
{
    dsubimage(x, y, &img_home_solve, 0, selected ? CELL_H : 0, CELL_W, CELL_H, DIMAGE_NONE);
    if(lang_cur || rt_words(OSF_NARROW)) {      /* V200LANGTEXT: the picture's own name is English */
        char const *t = TR("Question");
        os_fill(x, y + 44, x + CELL_W - 1, y + CELL_H - 1, OS_WHITE);
        os_text_raw(x + (CELL_W - os_text_raw_width(OSF_NARROW, t)) / 2, y + 45, OSF_NARROW, OS_BLACK, t);
    }
    smooth_letter(x, y, selected, '0');
    if(selected) lit_tile(x, y);
}

static void cell_text(int x, int y, bool selected, char const *t)
{
    int w = os_text_raw_width(OSF_NARROW, t);
    os_text_raw(x + (CELL_W - w) / 2, y + 45, OSF_NARROW, selected ? OS_WHITE : OS_BLACK, t);
}

/* V210SEARCHICON: "Further Maths" is a little wider than a cell: the cells beside it leave the edges of the names' rows alone, or a move cut its F */
#define NAME_Y 44
static void name_blank(int x, int y) { os_fill(x + 3, y + NAME_Y, x + CELL_W - 4, y + CELL_H - 1, OS_WHITE); }

/* V200KINFIX: its icon (tools/mklink.py), drawn as Casio's: assets/home_link.png, unselected over selected */
static void draw_own(int x, int y, bool selected, bopti_image_t const *img, char const *name)
{
    assets_unpack_rest();
    name_blank(x, y);
    if(selected) dsubimage(x, y, img, 0, CELL_H, CELL_W, NAME_Y, DIMAGE_NONE);
    else {      /* (speed: the picture is only here, the rest is the page) */
        os_fill(x, y, x + CELL_W - 1, y + NAME_Y - 1, OS_WHITE);
        dsubimage(x + 14, y + 8, img, 14, 8, 64, 32, DIMAGE_NONE);
    }
    if(selected) lit_tile(x, y);
    cell_text(x, y, false, name);
}
static void draw_link(int x, int y, bool selected) { draw_own(x, y, selected, &img_home_link, "Link"); }
static void draw_cas(int x, int y, bool selected) { draw_own(x, y, selected, &img_home_cas, "CAS"); }     /* tools/mkcas.py */
static void draw_notes(int x, int y, bool selected) { draw_own(x, y, selected, &img_home_notes, "Notes"); }     /* tools/mknotes.py */
static void draw_search(int x, int y, bool selected) { draw_own(x, y, selected, &img_home_search, TR("Search")); }     /* tools/mksearch.py */

/* V200SUBJ: assets/home_subj.png (tools/mksubjects.py): a column for each subject with a cell, in the list's order */
static void draw_subject(int s, int x, int y, bool selected)
{
    int c = 0;
    for(int i = 0; i < s; i++) c += subjects[i].cell != NULL;
    assets_unpack_img(&img_home_subj);
    name_blank(x, y);
    if(selected) dsubimage(x, y, &img_home_subj, CELL_W * c, CELL_H, CELL_W, NAME_Y, DIMAGE_NONE);
    else {
        os_fill(x, y, x + CELL_W - 1, y + NAME_Y - 1, OS_WHITE);
        dsubimage(x + 14, y + 6, &img_home_subj, CELL_W * c + 14, 6, 64, 36, DIMAGE_NONE);
    }
    if(selected) lit_tile(x, y);
    char const *t = TR(subjects[s].cell);
    int w = os_text_raw_width(OSF_NARROW, t);
    os_text_raw(x + (CELL_W - w) / 2, y + 45, OSF_NARROW, OS_BLACK, t);
}

static void draw_addin(int k, int x, int y, bool selected)
{
    uint16_t const *src = add_icon[k][selected];
    for(int r = 0; r < 44; r++)
        memcpy(gint_vram + DWIDTH * (y + r) + x, src + 92 * r, 92 * 2);
    drect(x, y + 44, x + CELL_W - 1, y + CELL_H - 1, selected ? OS_BLACK : OS_WHITE);
    if(selected) lit_tile(x, y);
    if(os_text_raw_width(OSF_NARROW, add_name[k]) <= CELL_W - 2) cell_text(x, y, selected, add_name[k]);
    else row_fit_raw(x + 1, y + 45, OSF_NARROW, selected ? OS_WHITE : OS_BLACK, add_name[k], CELL_W - 2, selected);
}

/* Badge keys: 1-9 then A-L (the letters printed above these keys), by place. */
static int const badge_keys[APP_COUNT] = {
    K_1, K_2, K_3, K_4, K_5, K_6, K_7, K_8, K_9,
    K_XTT, K_FRAC, K_SQRT, K_POW, K_SQUARE, K_EXP,
    K_COMMA, K_SIN, K_COS, K_TAN, K_LPAR, K_RPAR,
};

int home_app_key(int a) { return badge_keys[app_place(a)]; }        /* V210SHOW: the key that opens it, in this country */

/* V201HOMEKEYS (Sayer, 26 Dec: "the letters only go up to L"): + on, the letters go on in CG100+'s own cells after Casio's (the
   subjects, CAS, Link) and the add-ins, by place: ALPHA and the letter opens one (M is on the 7, which opens place 7 without it).
   An add-in's own picture gets no badge, and Search takes no letter */
static uint8_t const letter_keys[26] = { K_XTT, K_FRAC, K_SQRT, K_POW, K_SQUARE, K_EXP, K_COMMA, K_SIN, K_COS, K_TAN, K_LPAR, K_RPAR,
    K_7, K_8, K_9, K_4, K_5, K_6, K_MUL, K_DIV, K_1, K_2, K_3, K_PLUS, K_MINUS, K_0 };
static int letter_cell(int k)           /* the cell after Casio's that ALPHA and this key open; -1: none */
{
    for(int l = 0; l < 26; l++)
        if(letter_keys[l] == k) {
            int const c = 9 + l + solve_n() + search_n();
            return 9 + l >= APPS && c < CELLS ? c : -1;
        }
    return -1;
}
/* cell c's badge, drawn as Casio's are (measured: a 12 x 13 box at 72, 7, its corners rounded, a letter of 7 x 9 in it) */
static void draw_letter(int c, int x, int y, bool selected)
{
    static uint8_t const marks[14][9] = {
        { 0x63, 0x77, 0x7f, 0x7f, 0x6b, 0x63, 0x63, 0x63, 0x63 },   /* M */
        { 0x63, 0x73, 0x73, 0x7b, 0x6b, 0x6f, 0x67, 0x67, 0x63 },   /* N */
        { 0x1c, 0x3e, 0x63, 0x63, 0x63, 0x63, 0x63, 0x3e, 0x1c },   /* O */
        { 0x3e, 0x3f, 0x33, 0x33, 0x3f, 0x3e, 0x30, 0x30, 0x30 },   /* P */
        { 0x1c, 0x3e, 0x63, 0x63, 0x63, 0x6b, 0x6f, 0x3e, 0x1b },   /* Q */
        { 0x3e, 0x3f, 0x33, 0x33, 0x3f, 0x3e, 0x36, 0x33, 0x33 },   /* R */
        { 0x1e, 0x3f, 0x30, 0x38, 0x1e, 0x07, 0x03, 0x3f, 0x3e },   /* S */
        { 0x3f, 0x3f, 0x0c, 0x0c, 0x0c, 0x0c, 0x0c, 0x0c, 0x0c },   /* T */
        { 0x63, 0x63, 0x63, 0x63, 0x63, 0x63, 0x63, 0x3e, 0x1c },   /* U */
        { 0x63, 0x63, 0x63, 0x36, 0x36, 0x36, 0x1c, 0x1c, 0x1c },   /* V */
        { 0x63, 0x63, 0x63, 0x6b, 0x6b, 0x7f, 0x7f, 0x77, 0x22 },   /* W */
        { 0x63, 0x63, 0x36, 0x1c, 0x1c, 0x1c, 0x36, 0x63, 0x63 },   /* X */
        { 0x33, 0x33, 0x33, 0x1e, 0x1e, 0x0c, 0x0c, 0x0c, 0x0c },   /* Y */
        { 0x3f, 0x3f, 0x03, 0x06, 0x0c, 0x18, 0x30, 0x3f, 0x3f },   /* Z */
    };
    int l = c - solve_n() - search_n() - 9;
    if(l < 11 || l > 25 || smooth_letter(x, y, selected, 'A' + l)) return;
    int bg = selected ? OS_WHITE : OS_BLACK, fg = selected ? OS_BLACK : OS_WHITE;
    /* a row's solid pixels, and the grey one at each end that is not a whole one (r 2 and 10: at the right end only) */
    static uint8_t const row[13][2] = { { 2, 8 }, { 1, 9 }, { 0, 10 }, { 0, 11 }, { 0, 11 }, { 0, 11 }, { 0, 11 }, { 0, 11 }, { 0, 11 }, { 0, 11 }, { 0, 10 },
        { 1, 9 }, { 2, 8 } };
    for(int r = 0; r < 13; r++) {
        int a = x + 72 + row[r][0], b = x + 72 + row[r][1], yy = y + 7 + r;
        int grey = r == 1 || r == 11 ? (selected ? C_RGB(15, 15, 15) : C_RGB(17, 17, 17)) : selected ? C_RGB(10, 10, 10) : C_RGB(21, 21, 21);
        drect(a, yy, b, yy, bg);
        if(row[r][0]) dpixel(a - 1, yy, grey);
        if(row[r][1] < 11) dpixel(b + 1, yy, grey);
    }
    for(int r = 0; r < 9; r++)
        for(int i = 0; i < 7; i++)
            if(l == 11 ? (r < 7 ? i == 1 || i == 2 : i > 0 && i < 6) : marks[l - 12][r] >> (6 - i) & 1) dpixel(x + 74 + i, y + 9 + r, fg);
}

static int sel = 0, scroll = 0;

/* V110DAILY: HOME pressed on HOME (+ on; nothing on the OS) shows "Recent", the apps opened last, the one just
   left first. OK or its number opens it where it was left; BACK or HOME closes the list. Nothing is added to
   HOME's own screen. main.c tells it each app opened (home_opened).
   V300HIST: kept in CG100P.VAR (VA_APP_RECENT) by name, as another build may number apps and subjects another
   way; written when CG100+ is left, paused or switched off, and only if it changed (vars.c) */
#define RECENT 4
static int8_t recent[RECENT] = { -1, -1, -1, -1 };
static void draw_screen(void);
static char const *recent_name(int a) { return a < APP_COUNT ? app_names[a] : subjects[a - APP_COUNT].name; }
static uint32_t name_key(int a)
{
    uint32_t h = 5381;
    for(char const *p = recent_name(a); *p; p++) h = h * 33 + (uint8_t)*p;
    return h;
}
/* the record is what counts (a reset clears it) */
static void recent_load(void)
{
    vread_t r;
    memset(recent, -1, sizeof recent);
    if(!vr_begin(&r, VA_APP_RECENT, 1)) return;
    int const n = vr_u8(&r);
    for(int i = 0, k = 0; i < n && i < RECENT; i++) {
        uint32_t const key = (uint32_t)vr_i32(&r);
        for(int a = 0; a < APP_COUNT + NSJ; a++)
            if(name_key(a) == key) { recent[k++] = (int8_t)a; break; }
    }
    if(!vr_done(&r) || n > RECENT) memset(recent, -1, sizeof recent);
}
void home_opened(int app)
{
    sage_opened();
    recent_load();
    int i = 0;
    while(i < RECENT - 1 && recent[i] != app) i++;
    memmove(recent + 1, recent, i);
    recent[0] = (int8_t)app;
    int n = 0;
    while(n < RECENT && recent[n] >= 0) n++;
    uint8_t d[2 + 4 * RECENT] = { 1, (uint8_t)n };      /* (no heap: this is on the way to an app's first picture) */
    for(int k = 0; k < n; k++) {
        uint32_t const h = name_key(recent[k]);
        for(int j = 0; j < 4; j++) d[2 + 4 * k + j] = (uint8_t)(h >> (8 * j));       /* (little-endian, as vr_i32 reads) */
    }
    vars_set_app(VA_APP_RECENT, d, (uint32_t)(2 + 4 * n));
}
static int recent_pick(void)
{
    char const *names[RECENT];
    int n = 0;
    recent_load();
    while(n < RECENT && recent[n] >= 0) { names[n] = recent_name(recent[n]); n++; }
    int r = n ? popup_plain("Recent", names, n, draw_screen) : -1;
    return r >= 0 ? recent[r] : -1;
}

static void keep_visible(void)
{
    int row = sel / COLS;
    if(row < scroll) scroll = row;
    if(row >= scroll + ROWS) scroll = row - ROWS + 1;
}

/* The app icons in 8-bit palette images (an image holds at most 256
   colours): unselected cells 0-7, 8-15 and 16-21, and the selected row. */
static void cell_part(int i, int x, int y, bool selected, int dx, int dy, int w, int h)
{
    if(selected) {
        if(i) assets_unpack_rest();         /* V110FMMECH: the start unpacks only Calculate's lit cell, the one HOME opens on */
        dsubimage(x + dx, y + dy, i ? &img_home_sel : &img_home_lit, CELL_W * i + dx, dy, w, h, DIMAGE_NONE);
        return;
    }
    bopti_image_t const *img = i < 8 ? &img_home_u0 : i < 16 ? &img_home_u1 : &img_home_u2;
    if(i >= 16) assets_unpack_rest();        /* V110CONIC: the last cells on HOME's first frame */
    int first = i < 8 ? 0 : i < 16 ? 8 : 16;
    dsubimage(x + dx, y + dy, img, CELL_W * (i - first) + dx, dy, w, h, DIMAGE_NONE);
}
static void draw_cell(int i, int x, int y, bool selected)
{
    cell_part(i, x, y, selected, 0, 0, CELL_W, CELL_H);
    /* V200COUNTRY: the pictures have the United Kingdom's badges: the character of the app's place here (measured:
       nothing else of a cell differs), from the cell that has it */
    int p = app_place(i);
    if(!smooth_letter(x, y, selected, p < 9 ? '1' + p : 'A' + p - 9) && p != i) cell_part(p, x, y, selected, 74, 9, 7, 9);
    if(selected) lit_tile(x, y);
    /* V200KINFIX: + on, the icon of an app that is not built yet is grey (Kin1009's idea): Casio's own dimmed grey for
       its lines, a light one for its colours. Its badge and name, and the lit cell, stay */
    else if(os_extras && !apps[i].run)
        for(int r = 5; r < 43; r++)
            for(uint16_t *v = gint_vram + DWIDTH * (y + r) + x, *e = v + 69; v < e; v++) {
                if(*v == OS_WHITE) continue;
                int g = (*v >> 5 & 63) * 2 + (*v >> 11) + (*v & 31);
                if(g < 180) *v = g < 60 ? 0x8410 : 0xc618;
            }
}

/* V200COUNTRY: the country's badge in the status bar: "UK" is in its picture; the others' letters in the same box,
   none for International */
static void draw_country_badge(void)
{
    FONT_PLACE(FP_BAR);
    if(country_cur != CTRY_INT && rt_words(OSF_NARROW)) {
        char const *const t = country_cur == CTRY_UK ? "UK" : country_cur == CTRY_US ? "US" : "PT";
        drect(FR_X + 41, FR_Y + 4, FR_X + 71, FR_Y + 17, OS_BLACK);
        os_text_raw(FR_X + 56 - os_text_raw_width(OSF_NARROW, t) / 2, FR_Y + 3, OSF_NARROW, OS_WHITE, t);
        return;
    }
    if(country_cur == CTRY_UK) return;
    if(country_cur == CTRY_INT) drect(FR_X + 39, FR_Y + 2, FR_X + 73, FR_Y + 19, OS_BLACK);
    else {
        /* (letters of its own, in none of the fonts) */
        static uint32_t const letters[2][12] = {
            { 0xfc1fe, 0xfe1fe, 0xc7030, 0xc3030, 0xc7030, 0xfe030, 0xfc030, 0xc0030, 0xc0030, 0xc0030, 0xc0030, 0xc0030 },   /* PT */
            { 0xc30fc, 0xc31fe, 0xc3186, 0xc3180, 0xc31c0, 0xc30f8, 0xc307c, 0xc300e, 0xc3006, 0xc3186, 0xff1fe, 0x3c0fc },   /* US */
        };
        drect(FR_X + 41, FR_Y + 4, FR_X + 71, FR_Y + 17, OS_BLACK);
        for(int r = 0; r < 12; r++)
            for(int i = 0; i < 20; i++)
                if(letters[country_cur == CTRY_US][r] >> (19 - i) & 1) dpixel(FR_X + 47 + i, FR_Y + 5 + r, OS_WHITE);
    }
}

/* V200COUNTRY: another country since HOME was last on the screen: Calculate is lit again, as on the OS */
static void country_check(void)
{
    static uint8_t shown = 0xff;
    if(shown != 0xff && shown != country_cur) {
        sel = scroll = 0;
        os_last_app = -1;       /* (and System opens at its first row again: measured) */
    }
    shown = country_cur;
}

static void draw_item(int i, int x, int y)
{
    int it = cell_item(i);
    if(it == SOLVE_CELL) draw_solve(x, y, i == sel);
    else if(it == LINK_CELL) draw_link(x, y, i == sel);
    else if(it == CAS_CELL) draw_cas(x, y, i == sel);
    else if(it == NOTES_CELL) draw_notes(x, y, i == sel);
    else if(it == SEARCH_CELL) draw_search(x, y, i == sel);
    else if(IS_SUBJ(it)) draw_subject(it - SUBJ_CELL, x, y, i == sel);
    else if(it >= APP_COUNT) draw_addin(it - APP_COUNT, x, y, i == sel);
    else draw_cell(it, x, y, i == sel);
    if(it < 0 && it != SOLVE_CELL && it != SEARCH_CELL) draw_letter(i, x, y, i == sel);
}

static void draw_screen(void)
{
    theme_blend_tidy();         /* V200SMOOTH */
    os_clear();
    sage_home(sel % COLS, sel / COLS - scroll);
    /* the title stays in the middle; the battery and "UK" stay left */
    os_status(&img_statusbar_home);
    draw_country_badge();
    if(os_full_screen)
        dsubimage(FR_X + at_mid_x(130), FR_Y, &img_statusbar_home, 130, 0, 124, 23, DIMAGE_NONE);

    /* (V220TOPBAR: nothing under the bar here: the page goes a whole row at a time, so what lay under it only jumped. Sayer, 29 Dec) */
    for(int i = scroll * COLS; i < CELLS && i < (scroll + ROWS) * COLS; i++) {
        /* Full Screen: the cells keep their size; the room between the
           columns and the rows grows, so the outer ones keep their indent */
        int col = i % COLS, row = i / COLS - scroll;
        int x = FR_X + CELL_W * col + FR_DR * col / (COLS - 1);
        int y = FR_Y + 24 + CELL_H * row + FR_DB * row / (ROWS - 1);
        draw_item(i, x, y);
    }

    /* Track 190 rows from y = 24; the thumb covers the visible share. */
    /* V101FIX: the lists' 3 px thumb, flush on the right edge (os.h list_end; it was
       Casio's 4 px one at x 374-377, its corners cut) */
    int track = at_bottom(190), bx = FR_X + LIST_SB_X;
    int thumb = track * ROWS / TOTAL_ROWS;
    int top = FR_Y + 24 + track * scroll / TOTAL_ROWS;
    drect(bx, top, bx, top + thumb - 1, OS_BLACK);
    drect(bx - 1, top + 1, bx + 1, top + thumb - 2, OS_BLACK);
}

void home_preview(void) { taken_update(false); draw_screen(); }      /* (mytheme.c) */

static void draw(void)
{
    draw_screen();
    dupdate();
}

/* the cell that was lit and the one lit now (the view has not scrolled) */
static void cells(int was)
{
    for(int n = 0; n < 2; n++) {
        int i = n ? sel : was, col = i % COLS, row = i / COLS - scroll;
        int x = FR_X + CELL_W * col + FR_DR * col / (COLS - 1);
        int y = FR_Y + 24 + CELL_H * row + FR_DB * row / (ROWS - 1);
        draw_item(i, x, y);
    }
    sage_home(sel % COLS, sel / COLS - scroll);
    dupdate();
}

/* V110SEARCH: HOME's search opens apps over HOME, as main.c's loop opens them; the app is lit when HOME
   comes back. BACK where the search opened it leaves it (os_from_search), back to the search's list */
int home_addins(void) { return nadd; }
char const *home_addin_name(int i) { return i >= 0 && i < nadd ? add_name[i] : ""; }
#define PYTHON_APP 12
bool python_leave(void (*behind)(void));   /* python.c */
static int search_lit = -1;                /* the app HOME left by HOME from the search (lit), or -1 */
int home_open_app(int a)
{
    if(a < 0 || a >= APP_COUNT || app_coming(a, draw_screen)) return HS_BACK;
    if(home_defer) { home_next = a; return HS_HOME; }          /* V210FINDIT: found from Calculate: opened once that is left */
    if(a != PYTHON_APP && !python_leave(draw_screen)) return HS_BACK;      /* V110PYTHON */
    bool was = os_from_search;
    void (*behind)(void) = catalog_behind;      /* (CATALOG in the app clears it: HOME behind the search again) */
    os_from_search = true;
    os_cur_app = a;
    home_opened(a);             /* V110MERGE: an app the search opened is in HOME's Recent too (V110DAILY) */
    ELOG(elog_app, app_names[a]);
    memory_app_opened(a);
    parts_look_again();
    os_key_last = -1;
    os_next_t next = apps[a].run();
    os_cur_app = -1;
    os_home_clear();            /* V110MERGE: as main.c's loop (V110DAILY); HOME is told by os_key_last */
    ELOG(elog_app, NULL);
    os_last_app = a;
    vars_app_leave();
    os_from_search = was;
    catalog_behind = behind;
    hs_files_forget();          /* (an app may have written to My files) */
    if(next == GO_QUIT) return HS_QUIT;
    if(os_key_last == K_HOME) search_lit = a;    /* HOME lights it, as after the app opened from HOME */
    return os_key_last == K_HOME ? HS_HOME : HS_BACK;
}

/* INP1: the app opened without HOME (a resume after SHIFT+AC): lit when HOME comes back */
/* V200SNAP: which tile is lit and how far the page has scrolled, kept over a long off (keepscr.c) */
int home_place(void) { return scroll << 8 | sel; }
void home_place_set(int p) { taken_update(false); if((p & 255) >= CELLS) taken_update(true); if((p & 255) < CELLS && p >> 8 < TOTAL_ROWS) { sel = p & 255; scroll = p >> 8; } }
/* V200UX: Question or Search put on HOME or taken off it (System > CG100+, the tour): the lit cell stays the one it was */
static int8_t had = -1, had_search = -1;
static void solve_moved(void)
{
    int const now = solve_n();
    if(had >= 0 && now != had) {
        if(now && sel >= SOLVE_AT) sel++;
        else if(!now && sel > SOLVE_AT) sel--;
    }
    had = (int8_t)now;
    int const s = search_n();
    if(had_search >= 0 && s != had_search) {
        if(s && sel >= SEARCH_AT) sel++;
        else if(!s && sel > SEARCH_AT) sel--;
    }
    had_search = (int8_t)s;
}
void home_select(int app) { solve_moved(); if(app >= 0 && app < APP_COUNT) sel = app_cell(app); }

/* V200SUBJ: a subject over HOME: its lists, opened where HOME left them the last time. For what asks which app is open it is Database
   (its files, its keys: its screens were there) */
static void subject_open(int s)
{
    static int8_t left = -1;                /* HOME was pressed in it */
    if(!python_leave(draw_screen)) return;
    if(s == SJ_MATHS || s == SJ_FURTHER) {  /* V210FINDIT: their tools are Question's and Calculate's, opened over HOME as from its search: no app's */
        home_opened(APP_COUNT + s);
        ELOG(elog_app, subjects[s].name);
        parts_look_again();
        os_key_last = -1;
        os_home_nest(true);
        db_resume = left == s;
        left = subject_run(s) ? (int8_t)s : -1;
        db_resume = false;
        os_home_nest(false);
        ELOG(elog_app, NULL);
        vars_app_leave();
        vars_save_if_dirty();               /* (HOME is no app: nothing else writes what was typed and which tool it was) */
        hs_files_forget();
        return;
    }
    os_cur_app = 11;
    os_cur_subject = s;
    home_opened(APP_COUNT + s);
    ELOG(elog_app, subjects[s].name);
    memory_app_opened(11);
    parts_look_again();
    os_key_last = -1;
    db_resume = left == s;
    left = subject_run(s) ? (int8_t)s : -1;
    db_resume = false;
    if(PART_IS_OPEN(data)) db_img_free();
    os_cur_app = os_cur_subject = -1;
    os_home_clear();
    ELOG(elog_app, NULL);
    os_last_app = 11;
    vars_app_leave();
    hs_files_forget();
}
/* V210NOTES: the same for Notes */
static void notes_app_open(void)
{
    if(!python_leave(draw_screen)) return;
    os_cur_app = 11;
    os_cur_subject = NOTES_PLACE;
    ELOG(elog_app, "Notes");
    memory_app_opened(11);
    parts_look_again();
    os_key_last = -1;
    notes_home();
    if(PART_IS_OPEN(data)) db_img_free();
    os_cur_app = os_cur_subject = -1;
    os_home_clear();
    ELOG(elog_app, NULL);
    os_last_app = 11;
    vars_app_leave();
    hs_files_forget();
}
/* V210CAS: the CAS app over HOME or its search. For what asks which app is open it is Database, as a subject is; HOME: true */
void cas_app_here(bool on)
{
    os_cur_app = on ? 11 : -1;
    os_cur_subject = on ? CAS_PLACE : -1;
}
bool cas_app_open(void)
{
    if(!PART_READY(casapp, draw_screen) || !python_leave(draw_screen)) return false;
    cas_app_here(true);
    ELOG(elog_app, "CAS");
    memory_app_opened(11);
    parts_look_again();
    os_key_last = -1;
    bool home = calc_cas();
    cas_app_here(false);
    os_home_clear();
    ELOG(elog_app, NULL);
    os_last_app = 11;
    vars_app_leave();
    hs_files_forget();
    return home;
}
/* ... after an off in it (main.c) */
void home_resume_subject(int s)
{
    if(s == CAS_PLACE) {                    /* V210CAS */
        for(int i = 0; i < CELLS; i++) if(cell_item(i) == CAS_CELL) sel = i;
        cas_app_open();
        return;
    }
    taken_update(true);
    if(s == NOTES_PLACE) {                  /* V210NOTES */
        if(!notes_n) return;
        sel = CELLS - 1;
        notes_app_open();
        return;
    }
    if(subj_cell(s) < 0) return;
    sel = subj_cell(s);
    subject_open(s);
}

static int home_pick(void)
{
    static bool looked;
    /* speed: while the view does not scroll, a move draws two cells (each is
       a whole 92 x 64 picture), not the screen */
    int was = -1, was_scroll = -1;
    key_wait_release();
    country_check();
    solve_moved();
    {   /* the lit cell stays the one it is when there are more or fewer before it */
        int it = sel < CELLS ? cell_item(sel) : 0;
        if(taken_update(looked)) {          /* (the first HOME is on the screen before storage is searched: below) */
            sel = 0;
            for(int i = 0; i < CELLS; i++) if(cell_item(i) == it) sel = i;
        }
        if(sel >= CELLS) sel = CELLS - 1;
        if(scroll > MAX_SCROLL) scroll = MAX_SCROLL;
    }
    keep_visible();
    if(home_next >= 0) {        /* V210FINDIT */
        int const a = home_next;
        home_next = -1;
        sel = app_cell(a);
        keep_visible();
        if(a == PYTHON_APP || python_leave(draw_screen)) return a;
    }
    hs_files_forget();          /* V110SEARCH: after an app, the search reads My files again */
    link_watch(true);
    bool alpha = false;         /* ALPHA was the last key */
    while(1) {
        if(os_leave_take()) return HOME_EXIT;       /* V210KEYS: pressed in what is closed now */
        cas_free();
        if(set_full_waits && !cg_screen_on()) { link_full_back(); was = -1; }      /* V200CASIOLINK */
        if(was >= 0 && was_scroll == scroll && !OS_SLOW) cells(was);
        else draw();
        was = sel; was_scroll = scroll;
        assets_unpack_rest();       /* V110CONIC: the apps' pictures, while HOME is on the screen (once) */
        if(!looked) {
            looked = true;
            busy_quiet = true;              /* (nobody asked for these reads: no busy icon, not even the OS's) */
            subject_take();                 /* the installer's answers, put there since the last start */
            bool other = taken_update(true);
            busy_quiet = false;
            if(other) { if(sel >= CELLS) sel = 0; if(scroll > MAX_SCROLL) scroll = MAX_SCROLL; keep_visible(); was = -1; continue; }
        }
    wait:;
        /* V200KINFIX: a cable put in while HOME is showing: "Select Connection Mode", as on Casio's HOME */
        static bool ahead = true;
        parts_ahead_on = ahead;
        int move = sage_wait(), look = link_watched() ? link_look() : -1;      /* GREATSAGE: the picture behind HOME moves now and then */
        int k = look >= 0 ? os_key_wait_watch(move >= 0 && move < look ? move : look) : move >= 0 ? key_wait_timeout(move) : key_wait();
        ahead = parts_ahead_on;
        parts_ahead_on = false;
        if(k < 0 && sage_step()) goto wait;
        if(k < 0) {
            if(set_full_waits && !cg_screen_on()) { link_watch(false); continue; }
            if(!link_watched() || !link_watch(false)) goto wait;
            if(python_leave(draw_screen)) link_box(draw_screen);
            was = -1;
            continue;
        }
        if(os_leave_take()) return HOME_EXIT;
        sage_key(k);
        if(k == K_ALPHA && os_extras) { alpha = !alpha; was = sel; continue; }
        if(alpha) {                 /* V201HOMEKEYS: as OK on that cell */
            int c = letter_cell(k);
            alpha = false;
            if(c >= 0) {
                sel = c;
                keep_visible();
                draw();
                k = K_OK;
            }
            /* (a letter no cell has: nothing opens; A to L are Casio's cells, with ALPHA or without) */
            else for(int l = 12; l < 26; l++) if(letter_keys[l] == k) k = K_ALPHA;
            if(k == K_ALPHA) { was = sel; continue; }
        }
        if((k == K_OK || k == K_EXE) && cell_item(sel) == SEARCH_CELL) k = K_CATALOG;       /* V210SEARCHICON: its key */
        if((k == K_OK || k == K_EXE) && cell_item(sel) == LINK_CELL) {
            if(python_leave(draw_screen)) link_run(-1);
            link_watch(true);
            was = -1;
            continue;
        }

        if((k == K_OK || k == K_EXE) && cell_item(sel) == CAS_CELL) {
            cas_app_open();
            link_watch(true);
            key_wait_release();
            was = -1;
            continue;
        }

        if((k == K_OK || k == K_EXE || (k == K_0 && solve_n())) && cell_item(k == K_0 ? SOLVE_AT : sel) == SOLVE_CELL) {
            /* V101FIX: Solve a Question opens over HOME, as from HOME's search; BACK comes back here */
            if(k == K_0) {
                int s0 = scroll;
                was = sel;
                sel = SOLVE_AT;
                keep_visible();
                if(scroll == s0 && !OS_SLOW) cells(was);
                else draw();
            }
            os_home_nest(true);         /* V110DAILY: HOME from any of its screens */
            catalog_solve_home = true;  /* V110MATHS1: its search lists what HOME's does, opened as from there */
            catalog_home_exit = search_lit = -1;
            xq_solve(draw_screen);
            catalog_solve_home = false;
            os_home_nest(false);
            goto searched;
        }
        if(k == K_OK || k == K_EXE) {
            int it = cell_item(sel);
            if(IS_SUBJ(it) || it == NOTES_CELL) {
                catalog_home_exit = search_lit = -1;
                if(it == NOTES_CELL) notes_app_open();
                else subject_open(it - SUBJ_CELL);
                if(catalog_home_exit >= 0 || search_lit >= 0) goto searched;     /* V200SUBJSEARCH: its search went on everywhere */
                link_watch(true);
                key_wait_release();
                was = -1;
                continue;
            }
            if(it < APP_COUNT && app_coming(it, draw_screen)) { was = -1; continue; }
            return it < APP_COUNT ? it : HOME_ADDIN + add_index[it - APP_COUNT];
        }
        if(k == K_TOOLS && os_extras) {
            /* V200UX: what HOME had only as a key or a search row, in a list. Exit is first: TOOLS OK leaves, as with the + off */
            static popitem_t const items[] = { { "Exit CG100+", 0, 0 }, { "Search", 0, 0 }, { "Welcome Tour", 0, 0 },
                { "CG100+ Help", 0, 0 }, { "Recent Apps", 0, POP_CHEVRON } };
            /* (V200ONB: Help only if it is wanted) */
            recent_load();
            popitem_t shown[5];
            int n = 0;
            for(int i = 0; i < 5; i++) if(i == 3 ? set_v[SI_HELP] : i != 4 || recent[0] >= 0) shown[n++] = items[i];
            int t = popup_list_own("Tools", shown, n, 0, draw_screen);
            int const it = cell_item(sel);
            if(t == 3 && !set_v[SI_HELP]) t = 4;
            was = -1;
            if(t == 0) return HOME_EXIT;
            if(t == 1) k = K_CATALOG;
            else if(t == 4) k = K_HOME;
            else {
                if(t == 2) onb_run();
                if(t == 3) help_run();
                /* (the tour's subjects and Question: other cells, the same one lit) */
                solve_moved();
                taken_update(true);
                sel = 0;
                for(int i = 0; i < CELLS; i++) if(cell_item(i) == it) sel = i;
                if(scroll > MAX_SCROLL) scroll = MAX_SCROLL;
                keep_visible();
                continue;
            }
        }
        if(k == K_HOME && os_extras) {
            /* V110DAILY: Recent (above) */
            int a = recent_pick();
            if(a >= APP_COUNT) {            /* V200SUBJ */
                if(subj_cell(a - APP_COUNT) >= 0) sel = subj_cell(a - APP_COUNT);
                keep_visible();
                draw();
                catalog_home_exit = search_lit = -1;
                subject_open(a - APP_COUNT);
                if(catalog_home_exit >= 0 || search_lit >= 0) goto searched;
                link_watch(true);
                key_wait_release();
                was = -1;
                continue;
            }
            if(a >= 0) { sel = app_cell(a); keep_visible(); return a; }
            was = -1;
            continue;
        }
        if(k == K_TOOLS) {
            /* a question sized like the OS's own (Delete All?), not a 5-row list for one item */
            static char const *const items[] = { "OK", "Cancel" };
            if(popup_ask("Exit CG100+?", items, 2, draw_screen) == 0)
                return HOME_EXIT;
            was = -1;
            continue;
        }
        if(k == K_SETTINGS) {
            /* V1APPS: the OS's Get Started page (Website, the calculator's ID, a QR code) */
            website_page();
            was = -1;
            continue;
        }
        if(k == K_CATALOG && os_extras) {
            /* G3 (CG100+): every question starts here, so the search does too. CATALOG and SHIFT
               (SHIFT CATALOG, as in Calculate) do nothing on the OS's HOME. A command picked is
               typed in Calculate's line and Calculate opens; anything else comes back here */
            /* V110SEARCH: what is picked opens over the search (Calculate too); HOME after Calculate lights it */
            search_lit = -1;
            os_home_nest(true);         /* V110DAILY: HOME from any of its screens (V110MERGE: and from what it opened) */
            calc_search(draw_screen);
            vars_save_if_dirty();
            os_home_nest(false);
        searched:
            /* System's exit picked there, or an add-in */
            if(catalog_home_exit == HOME_EXIT) return HOME_EXIT;
            if(catalog_home_exit >= HOME_ADDIN_PICK && catalog_home_exit - HOME_ADDIN_PICK < nadd)
                return HOME_ADDIN + add_index[catalog_home_exit - HOME_ADDIN_PICK];
            solve_moved();
            if(taken_update(true)) { if(sel >= CELLS) sel = 0; if(scroll > MAX_SCROLL) scroll = MAX_SCROLL; keep_visible(); }      /* (My Subjects, found there) */
            if(search_lit >= 0) { sel = app_cell(search_lit); keep_visible(); search_lit = -1; }     /* (as after the app) */
            country_check();
            was = -1;
            continue;
        }
        bool asked = false;
        for(int i = 0; i < APPS; i++)
            if(k == badge_keys[i]) {
                int a = place_app(i);
                /* V110PYTHON: (measured) the question comes over HOME as it was, Python still lit */
                if(a != PYTHON_APP && !python_leave(draw_screen)) { asked = true; break; }
                int s0 = scroll;
                was = sel;
                sel = app_cell(a);
                keep_visible();
                if(scroll == s0 && !OS_SLOW) cells(was);     /* PERF2: the two cells, as a move */
                else draw();
                if(app_coming(a, draw_screen)) { asked = true; break; }
                return a;
            }
        if(asked) { was = -1; continue; }

        int row = sel / COLS, col = sel % COLS;
        if(k == K_RIGHT || k == K_LEFT) sel = list_step(k, sel, CELLS);     /* V200HOLD */
        if(k == K_DOWN) {
            row = list_step(k, row, TOTAL_ROWS);
            sel = row * COLS + col;
            if(sel >= CELLS) sel = CELLS - 1;
        }
        if(k == K_UP) {
            row = list_step(k, row, TOTAL_ROWS);
            sel = row * COLS + col;
            if(sel >= CELLS) sel = CELLS - 1;
        }
        if(k == K_PGUP) {
            int first = scroll * COLS;
            if(sel == first) {
                scroll = (scroll > ROWS) ? scroll - ROWS : 0;
                first = scroll * COLS;
            }
            sel = first;
        }
        if(k == K_PGDOWN) {
            int last = (scroll + ROWS) * COLS - 1;
            if(last >= CELLS) last = CELLS - 1;
            if(sel == last) {
                scroll = (scroll + ROWS < MAX_SCROLL) ? scroll + ROWS : MAX_SCROLL;
                last = (scroll + ROWS) * COLS - 1;
                if(last >= CELLS) last = CELLS - 1;
            }
            sel = last;
        }
        page_on(k, sel, CELLS);
        keep_visible();
    }
}

/* V110PYTHON: what is opened next. Python stays as HOME left it until another app opens; its file's changes are asked
   about first, over HOME (measured: "Save this file?"); BACK there, and HOME stays */
int home_run(void)
{
    while(1) {
        int a = home_pick();
        if(a == PYTHON_APP || python_leave(draw_screen)) return a;
    }
}
