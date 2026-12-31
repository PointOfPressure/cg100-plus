/* CG100+ (V1DB): the Database app (HOME's G), as OS 02.20 draws it, and its
   "My files" (CG100+'s own, with + on: people's files, cudb.c).

   Measured on the fx-CG100 emulator with Casio's own OS 02.20 (tests/v1db_ref):
   - The menu: the empty status bar; "Database" in blue (y 23-47); rows of 48 px
     from y 48: Periodic Table, Fundamental Physical Constants (two lines), each
     with its icon and a chevron; the lit row black. OK or RIGHT opens a row,
     BACK and HOME go to HOME. The pictures are the OS's own (assets/db).
   - Periodic Table and Physical Constants: dbtable.c / dbconst.c.
   The element and constant data are read from the OS itself, as its fonts are
   (db_os.c): nothing of Casio's is in CG100+. */
#include "os.h"
#include "readtext.h"
#include "osfont.h"
#include "slide.h"
#include <stdio.h>
#include "theme.h"
#include "menuanim.h"
#include "db_assets.h"
#include "database.h"
#include "cudb.h"
#include "homesearch.h"   /* V110SEARCH */
#include <string.h>

extern bopti_image_t img_sys_status;
bool cudb_run(void);

/* n pixels but the magenta ones. V103PERF: two at a time where both begin on four bytes, the magenta ones are few */
__attribute__((optimize("O2"), noinline))
static void key_row(uint16_t *d, uint16_t const *s, int n)
{
    typedef uint32_t __attribute__((may_alias)) two_t;
    int c = 0;
    if(!(((uintptr_t)d ^ (uintptr_t)s) & 2)) {
        if((uintptr_t)d & 2 && n > 0) { if(s[0] != 0xF81F) d[0] = s[0]; c = 1; }
        two_t const *q = (two_t const *)(s + c);
        two_t *o = (two_t *)(d + c);
        uint32_t last = 0;
        for(int left = (n - c) >> 1; left > 0; left--, q++, o++) {
            uint32_t w = *q;
            while(left > 4 && w == last && q[1] == w && q[2] == w && q[3] == w) {
                o[0] = w; o[1] = w; o[2] = w; o[3] = w;
                q += 4; o += 4; left -= 4;
                w = *q;
            }
            if(w == last || (w >> 16 != 0xF81F && (w & 0xffff) != 0xF81F)) *o = last = w;
            else {
                uint16_t const *a = (uint16_t const *)q;
                uint16_t *b = (uint16_t *)o;
                if(a[0] != 0xF81F) b[0] = a[0];
                if(a[1] != 0xF81F) b[1] = a[1];
            }
        }
        c = (int)((uint16_t const *)q - s);
    }
    for(; c < n; c++) if(s[c] != 0xF81F) d[c] = s[c];
}

/* a picture (or rows sy .. sy + h - 1 of it) at frame (x, y) */
void db_blit(int id, int x, int y, int sy, int h)
{
    int w, ih;
    uint16_t const *p = db_img(id, &w, &ih);
    if(!p) return;
    if(h < 0 || sy + h > ih) h = ih - sy;
    for(int r = 0; r < h; r++) {
        int yy = FR_Y + y + r;
        if(yy < 0 || yy >= DHEIGHT) continue;
        uint16_t const *s = p + (sy + r) * w;
        uint16_t *d = gint_vram + DWIDTH * yy + FR_X + x;
        int n = w;
        if(FR_X + x + n > DWIDTH) n = DWIDTH - FR_X - x;
        /* (magenta: the panel's round corners, where the screen behind shows) */
        key_row(d, s, n);
    }
}

#define DB_PANEL_W 331          /* (as every popup of Casio's: POP_W) */
/* V103THEME: a dialog's picture (Store, Search, Not Found...): db_blit, and in a theme its box is a
   popup's panel (theme.h theme_popup_rect: on the page even over the bottom bar).
   V200DIM: round the panel the pictures have a pixel or two of the screen they were taken over, with Casio's dots. Where the
   screen behind is darkened another way, only the panel is drawn: from the first to the last row with its long black edge */
static int16_t pan[4];                  /* the last one drawn so: x, y (screen), width, height (0: Casio's dots) */
void db_panel(int id, int x, int y)
{
    enum { X0 = 1 };                    /* (all of them have one column of the screen on the left) */
    int w, ih, y0 = -1, y1 = 0;
    uint16_t const *p = db_img(id, &w, &ih);
    if(!p) return;
    for(int r = 0; r < ih; r++)
        for(int c = 0, run = 0; c < w; c++) {
            run = p[r * w + c] ? 0 : run + 1;
            if(run < 300) continue;
            if(y0 < 0) y0 = r;
            y1 = r;
            break;
        }
    int X = FR_X + x + X0, Y = FR_Y + y;
    if(!theme_cur && theme_behind_style() == BM_CASIO) {
        pan[3] = 0;
        anim_panel(X, Y + y0, X + DB_PANEL_W - 1, Y + y1);
        /* V200LANG: the pictures have the English screen behind them round their edges */
        if(lang_cur && (id == DBI_CSTORE || id == DBI_CDLG)) db_blit_rect(id, x, y + 1, 0, 1, w, id == DBI_CDLG ? 145 : 143);
        else db_blit(id, x, y, 0, -1);
        return;
    }
    if(y1 == ih - 1) y1++;              /* (Search and Not Found end one row early: the shadow's last) */
    int ph = y1 - y0 + 1;
    theme_popup_rect(X, Y + y0, X + DB_PANEL_W - 1, Y + y1);
    for(int r = y0; r <= y1 && r < ih && Y + r < DHEIGHT; r++) {
        uint16_t *d = gint_vram + DWIDTH * (Y + r) + X;
        uint16_t const *q = p + r * w + X0;
        for(int c = 0; c < DB_PANEL_W && X + c < DWIDTH; c++)
            if(q[c] != 0xF81F && theme_panel_at(c, r - y0, DB_PANEL_W, ph)) d[c] = q[c];
    }
    if(y1 == ih && os_extras && Y + y1 < DHEIGHT) os_fill(X + 7, Y + y1, X + DB_PANEL_W - 9, Y + y1, 0x0000);
    pan[0] = (int16_t)X; pan[1] = (int16_t)(Y + y0); pan[2] = DB_PANEL_W; pan[3] = (int16_t)ph;
}

/* V200DIM: a picture over that panel (a constant's words): what it has of the screen behind, at the panel's corners, stays out */
void db_over(int id, int x, int y)
{
    int w, ih;
    uint16_t const *p = db_img(id, &w, &ih);
    if(!p) return;
    if(!pan[3]) { db_blit(id, x, y, 0, -1); return; }
    for(int r = 0; r < ih && FR_Y + y + r < DHEIGHT; r++, p += w)
        for(int c = 0; c < w && FR_X + x + c < DWIDTH; c++)
            if(p[c] != 0xF81F && theme_panel_at(FR_X + x + c - pan[0], FR_Y + y + r - pan[1], pan[2], pan[3]))
                gint_vram[DWIDTH * (FR_Y + y + r) + FR_X + x + c] = p[c];
}

/* the part (sx, sy) w x h of a picture at frame (x, y) */
void db_blit_rect(int id, int x, int y, int sx, int sy, int w, int h)
{
    int iw, ih;
    uint16_t const *p = db_img(id, &iw, &ih);
    if(!p || sx < 0 || sy < 0 || sx + w > iw || sy + h > ih) return;
    for(int r = 0; r < h; r++) {
        int yy = FR_Y + y + r;
        if(yy < 0 || yy >= DHEIGHT) continue;
        uint16_t const *s = p + (sy + r) * iw + sx;
        uint16_t *d = gint_vram + DWIDTH * yy + FR_X + x;
        key_row(d, s, FR_X + x + w > DWIDTH ? DWIDTH - FR_X - x : w);
    }
}

//--- The menu ------------------------------------------------------------------------

static int menu_sel;
/* + on: My files, Formulae (V200SUBJ: the subjects are on HOME) */
static int menu_rows(void) { return os_extras ? 4 : 2; }
/* Menu Numbers: they stand left of the icons, which make room: these begin at x 8, where the numbers' words do then */
static int num_w(void) { return menu_nums() ? MENU_X - 8 : 0; }

/* My files' row: as the OS's rows (icon at x 4, the label at x 36, the chevron). V110LEARN: Formulae's
   too (formulae), its icon a pi; sb: the menu has its scrollbar */
static void my_files_row(int y, bool lit, bool formulae, bool sb)
{
    uint16_t fg = lit ? OS_WHITE : OS_BLACK;
    if(lit) {
        drect(FR_X, FR_Y + y, FR_X + list_end(sb), FR_Y + y + 47, OS_BLACK);          /* V101FIX */
        theme_sel_rect(FR_X, FR_Y + y, FR_X + list_end(sb), FR_Y + y + 47);
    }
    /* V110POLISH: 22 x 16 at x 8, as Casio's two above them (2 px lines in black, the icons' blue; were 1 px and
       the titles' blue): a folder, and the formula everyone knows, pi r squared */
    static uint32_t const ink[2][16] = {
        { 0x1f8000, 0x3fc000, 0x30fffe, 0x30ffff, 0x300003, 0x300003, 0x300003, 0x300003, 
          0x300003, 0x300003, 0x300003, 0x300003, 0x300003, 0x300003, 0x3fffff, 0x1ffffe },
        { 0x0, 0x0, 0x0, 0x0, 0x0, 0x3ff000, 0x3ff000, 0xcc000, 
          0xcc000, 0xcc000, 0xcc000, 0xcc000, 0xcc000, 0x18c000, 0x18e000, 0x0 } };
    static uint32_t const blue[2][16] = {
        { 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0xffffc, 0xffffc, 
          0xffffc, 0xffffc, 0xffffc, 0xffffc, 0xffffc, 0xffffc, 0x0, 0x0 },
        { 0x1e, 0x3, 0xe, 0x18, 0x1f, 0x6c0, 0x7c0, 0x700, 
          0x600, 0x600, 0x600, 0x600, 0x600, 0x600, 0x600, 0x0 } };
    for(int r = 0; r < 16; r++) for(int c = 0; c < 22; c++) {
        uint32_t b = 1u << (21 - c);
        uint32_t in = ink[formulae][r], bl = blue[formulae][r];
        if((in | bl) & b) dpixel(FR_X + num_w() + 8 + c, FR_Y + y + 16 + r, in & b ? fg : ICON_BLUE(lit));
    }
    os_text(FR_X + num_w() + 36, FR_Y + y + 14, OSF_MENU, fg, formulae ? "Formulae" : "My files");
    /* the chevron: the OS's, from row 1 of the picture (the same place in every row) */
    int w, h;
    uint16_t const *p = db_img(DBI_ROWS, &w, &h);
    if(p) {
        int src = lit ? 48 : 96;          /* row 0 lit / row 1 unlit */
        for(int r = 0; r < 48 && FR_Y + y + r < DHEIGHT; r++) for(int c = 352; c < 378; c++)     /* (V101FIX: not its x 378-383: the bar runs on there) */
            gint_vram[DWIDTH * (FR_Y + y + r) + FR_X + at_right(c)] = p[(src + r) * w + c];
    }
}

/* V110LEARN: + on, four rows (Formulae the fourth), more than the screen holds: the menu scrolls, with
   the lists' scrollbar */
static int menu_top;

/* V200LANG: the pictures' words in the language on show: its lines from the OS's (the Constants' two, or one) */
static void row_words(int i, int y, bool lit)
{
    int x = FR_X + num_w() + 36;
    drect(x, FR_Y + y, FR_X + 351, FR_Y + y + 47, lit ? OS_BLACK : OS_WHITE);
    char const *a = TR(i ? "Fundamental" : "Periodic Table"), *b = i ? TR(LANG_ID(3058, "Physical Constants")) : "";
    uint16_t fg = lit ? OS_WHITE : OS_BLACK;
    os_text_raw(x, FR_Y + y + (*b ? 7 : 16), OSF_MENU, fg, a);
    os_text_raw(x, FR_Y + y + 26, OSF_MENU, fg, b);
}

static void draw_menu(void)
{
    int n = menu_rows(), vis = (FR_H - 48) / 48;
    bool sb = n > vis;
    if(menu_sel < menu_top) menu_top = menu_sel;
    if(menu_sel >= menu_top + vis) menu_top = menu_sel - vis + 1;
    os_clear();
    os_status(&img_sys_status);
    if(lang_cur || rt_words(OSF_MATH)) os_text(FR_X, FR_Y + 24, OSF_MATH, 0x001f, "Database");
    else db_blit(DBI_TITLE, 0, 23, 0, -1);
    for(int i = menu_top, y = 48; i < n && page_row(y, 48, 48, TO_PAGE); i++, y += 48, page_row_end()) {
        if(i >= 2) { my_files_row(y, menu_sel == i, i == 3, sb); menu_number(y, 48, i, menu_sel == i); continue; }
        /* V103THEME: in Full Screen the row's picture parts at its chevron, which keeps to the right
           edge, and the gap is the row's own colour (a white strip ran through the lit row) */
        int sy = 96 * i + 48 * (menu_sel == i);
        if(FR_DR) {
            db_blit_rect(DBI_ROWS, 0, y, 0, sy, 352, 48);
            drect(FR_X + 352, FR_Y + y, FR_X + at_right(352) - 1, FR_Y + y + 47, menu_sel == i ? OS_BLACK : OS_WHITE);
            db_blit_rect(DBI_ROWS, at_right(352), y, 352, sy, OS_W - 352, 48);
        }
        else db_blit(DBI_ROWS, 0, y, sy, 48);
        if(num_w()) {                   /* (the picture's icon and words, moved right) */
            db_blit_rect(DBI_ROWS, num_w(), y, 0, sy, 352 - num_w(), 48);
            drect(FR_X, FR_Y + y, FR_X + num_w() - 1, FR_Y + y + 47, menu_sel == i ? OS_BLACK : OS_WHITE);
        }
        if(lang_cur || rt_words(OSF_MENU)) row_words(i, y, menu_sel == i);
        if(menu_sel == i) {             /* V101FIX: the lit bar to the right edge (Casio's picture stops at x 377) */
            drect(FR_X + at_right(378), FR_Y + y, FR_X + list_end(sb), FR_Y + y + 47, OS_BLACK);
            theme_sel_rect(FR_X, FR_Y + y, FR_X + list_end(sb), FR_Y + y + 47);
        }
        menu_number(y, 48, i, menu_sel == i);
    }
    if(sb) {
        int track = FR_H - 48, t = 48 + track * menu_top / n, b = 48 + track * (menu_top + vis) / n - 1, x = FR_X + LIST_SB_X;
        drect(x, FR_Y + t, x, FR_Y + b, OS_BLACK);
        drect(x - 1, FR_Y + t + 1, x + 1, FR_Y + b - 1, OS_BLACK);
    }
}

/* V110SEARCH: what HOME's search opens here: the Periodic Table (an element's page), the Physical
   Constants (one lit), My files (a file in its viewer); BACK there leaves Database, back to the search */
static int preset_what = -1, preset_arg = -1;
char const *db_preset_title, *db_preset_words;  /* (V200NOTEFIND: My files searched for these) */
void db_preset(int what, int arg) { preset_what = what; preset_arg = arg; db_preset_title = db_preset_words = NULL; }

/* V110AUDITMATHS (measured): after HOME, Database opens where it was left: the constant to copy, the element */
bool db_resume;
static bool left_in, left_at;           /* HOME was pressed inside the lit row's part; on the menu */
static bool part_run(void)
{
    bool home = menu_sel == 0 ? db_table_run() : menu_sel == 1 ? db_const_run() : menu_sel == 2 ? cudb_run()
              : learn_run();                     /* V110LEARN */
    db_resume = false;
    left_in = home;
    key_wait_release();
    return home;
}

os_next_t db_run(void)
{
    key_wait_release();
    if(preset_what >= 0) {
        int what = preset_what, arg = preset_arg;
        char const *title = db_preset_title, *words = db_preset_words;
        preset_what = -1;
        db_preset_title = db_preset_words = NULL;
        bool home = what == 0 ? (arg >= 1 ? db_elem_open(arg) : db_table_run())
                  : what == 1 ? (arg >= 0 ? db_const_open(arg) : db_const_run())
                  : what == 3 ? (arg > 0 ? learn_open(arg - 1) : learn_run())     /* V110MERGE2: Formulae (arg: catalog.c's SC_LEARN row) */
                  : title ? cudb_open_title(title) : words ? cudb_search(words) : cudb_run();
        db_img_free();
        os_key_last = home ? K_HOME : K_BACK;
        return GO_HOME;
    }
    db_resume = left_in && !os_from_search && menu_sel < menu_rows();
    if(!os_extras && os_last_app != os_cur_app) db_resume = left_at = false;
    if(!db_resume && (!left_at || os_from_search || menu_sel >= (menu_rows()))) menu_sel = menu_top = 0;
    left_in = left_at = false;
    bool home = db_resume && part_run();
    while(!home) {
        int n = menu_rows();
        draw_menu();
        dupdate();
        int k = key_wait();
        left_at = k == K_HOME;
        if(k == K_HOME || (k == K_BACK && os_from_search)) break;       /* V110AUDITMATHS: BACK does nothing here, as on the OS (but from HOME's search it is the results again) */
        if(k == K_UP) menu_sel = list_step(k, menu_sel, n);
        if(k == K_DOWN) menu_sel = list_step(k, menu_sel, n);
        menu_sel = list_page(k, menu_sel, menu_top, (FR_H - 48) / 48, n);
        int at = menu_num_key(k, n);
        if(at >= 0) menu_sel = at;
        if(at >= 0 || k == K_OK || k == K_RIGHT || k == K_EXE) {
            home = part_run();
        }
    }
    db_img_free();
    return GO_HOME;
}
