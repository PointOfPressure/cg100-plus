/* CGOS: Casio's fonts, read from the OS image in flash (OS 02.20).

   Proportional fonts: a glyph block and an index of 256 entries
   (offset16, width16), big-endian; (0, 0) = no glyph. A glyph is `rows`
   rows of 1 byte (width <= 8) or 2 bytes (wider), leftmost pixel in the
   MSB. The width is also the advance.

   OSF_MATH: fixed cells of 24 rows x 3 bytes (72 bytes) at 0x8049b184 + 72 n,
   drawn with column 0 at the pen and row 0 at the top of the 24 px line;
   advance 18 px. The cell for a Casio code comes from the OS's own lookup
   (0x80076558): one-byte codes 0x00-0xD8 are cells 0-216; two-byte codes
   are first cell + second byte, with E7 -> 218, E6 -> 394, E5 -> 649,
   7F -> 903 (found and checked by the glyph survey, osdata/glyphs/REPORT.md).

   Offsets found in the OS image and checked pixel for pixel against the
   emulator: see ~/dev/cg100/CG100-KNOWLEDGE.md (laptop). */
#include "osfont.h"
#include "lang.h"
#include "cost.h"
#include "chars_own.h"
#include "slide.h"
#include "os.h"
#include "settings.h"
#include "readtext.h"
#include "memroom.h"
#include <gint/display.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>

/* V200LANG: here, with nothing in the other language, for the test programs that link the fonts and not lang.c */
uint8_t lang_cur = LANG_EN, lang_page = LANG_APP;
bool lang_last, lang_ours;
__attribute__((weak)) char const *lang_find(char const *s) { return s; }
__attribute__((weak)) char const *lang_words(char const *s) { return s; }
__attribute__((weak)) void lang_picture(int x, int y, bopti_image_t const *img, int left, int top, int w, int h)
{
    (void)x; (void)y; (void)img; (void)left; (void)top; (void)w; (void)h;
}

typedef struct { uint32_t data, index; uint8_t rows; } propfont_t;

static propfont_t const fonts[] = {
    [OSF_MENU]   = { 0x804b4e1c, 0x804b6040, 18 },
    [OSF_BOLD]   = { 0x804baac8, 0x804bb2f0, 18 },
    [OSF_SMALL]  = { 0x804bb718, 0x804bbbb2, 11 },
    [OSF_SERIF]  = { 0x804bccc6, 0x804bd2c0, 11 },
    [OSF_NARROW] = { 0x804bd75c, 0x804bde7c, 16 },
};

/* Two-byte codes in the menu font: lead byte -> the page's own font */
static propfont_t const pages[] = {
    { 0x804b6956, 0x804b8606, 18 },   /* E5 */
    { 0x804b8a06, 0x804ba6c8, 18 },   /* E6 */
    { 0x804baac8, 0x804bb2f0, 18 },   /* E7 */
    { 0x804b6440, 0x804b6506, 18 },   /* 7F */
};

/* V200LANG: the condensed font's accented letters: capitals, small letters (the OS's own choice, 0x801e69a2) */
static propfont_t const narrow_pages[] = {
    { 0x804be27c, 0x804be56c, 16 },   /* E5 */
    { 0x804be96c, 0x804bebec, 16 },   /* E6 */
};

static propfont_t const *page_of(unsigned char lead)
{
    switch(lead) {
    case 0xE5: return &pages[0];
    case 0xE6: return &pages[1];
    case 0xE7: return &pages[2];
    case 0x7F: return &pages[3];
    default:   return NULL;
    }
}

#define MATH_BASE  0x8049b184u
#define MATH_ADV   18

#ifdef M2_HOST
extern uint8_t const *m2_os;      /* simulator: the OS image, file offset = address - 0x80000000 */
#define OS_AT(a) (m2_os + ((a) - 0x80000000u))
#else
#define OS_AT(a) ((uint8_t const *)(a))
#endif

/* OS 02.00 (model 875; Critor's Graph Math+, 6 Dec: big text was garbage).
   Checked byte for byte against os-2.00-cu-875.bin: the font block
   0x8049b184-0x804be000 (math cells, math2d's small cells, the proportional
   fonts) is 472056 bytes lower, the string block 0x801a1e00-0x801aa880
   (catalog.c, dist.c) 366584 lower. Any other version: as 02.20.
   V200SELFTEST: and the other places the Catalog's names are in (catalog_data.h,
   cat_windows): 288 of its 482 were read from where 02.00 has something else. */
static int rom_ver = -1;          /* 0: 02.20 addresses, 1: 02.00 */
uint32_t os_rom(uint32_t a)
{
    if(rom_ver < 0) rom_ver = !memcmp(OS_AT(0x80020020u), "02.00.0000", 10);
    if(!rom_ver) return a;
    if(a >= 0x8049b184u && a < 0x804bf000u) return a - 472056u;
    if(a >= 0x801a1e00u && a < 0x801aa880u) return a - 366584u;
    if(a >= 0x801af6d0u && a < 0x801afa00u) return a - 365376u;
    if(a >= 0x804e4100u && a < 0x804e7400u) return a - 488904u;
    if(a >= 0x80405b00u && a < 0x80407600u) return a - 417000u;
    return a;
}

static void plot(int x, int y, uint16_t color)
{
    if((unsigned)x < DWIDTH && (unsigned)y < DHEIGHT)
        gint_vram[DWIDTH * y + x] = color;
}

/* CLOSE (below): a letter's pixels are wanted, not drawn: row r of it (from CAP_UP above its top) in cap[r], column 0 in bit 31 */
#define CAP_UP 4
#define CAP_ROWS 22
static uint32_t *cap;
static void dot(int x, int y, uint16_t color)
{
    if(!cap) { plot(x, y, color); return; }
    y += CAP_UP + 100;                  /* (drawn at row -100, where no letter is inside the screen) */
    if((unsigned)y < CAP_ROWS && (unsigned)x < 32) cap[y] |= 0x80000000u >> x;
}

static inline __attribute__((always_inline)) unsigned glyph_row(uint8_t const *g, int bpr) { return bpr == 2 ? (g[0] << 8) | g[1] : bpr == 3 ? (g[0] << 16) | (g[1] << 8) | g[2] : g[0]; }
/* a letter that isn't whole on the screen, or is wanted for its ink (apart: every other letter would pay for it) */
static __attribute__((noinline)) void glyph_dots(int x, int y, uint8_t const *g, int rows, int bpr, unsigned mask, uint16_t color)
{
    unsigned const top = 1u << (8 * bpr - 1), keep = (1u << (8 * bpr)) - 1;
    for(int r = 0; r < rows; r++, g += bpr) {
        unsigned bits = glyph_row(g, bpr) & mask;
        for(int i = 0; bits; i++, bits = (bits << 1) & keep) if(bits & top) dot(x + i, y + r, color);
    }
}

__attribute__((optimize("O2")))
static int prop_char(int x, int y, propfont_t const *f, unsigned c, uint16_t color, int draw)
{
    COST(draw ? COST_GLYPH : COST_MEASURE);
    uint8_t const *e = OS_AT(os_rom(f->index + 4 * (c & 0xff)));     /* (V200HOLD: found once, not for each byte) */
    int off = (e[0] << 8) | e[1];
    int w = (e[2] << 8) | e[3];
    if(!w)
        return 0;
    if(draw) {
        /* OPT1: the glyph's bytes found once (one block of the font: os_rom), each row walked only up
           to its last set bit (bits past the width are never drawn, as before) */
        int bpr = (w <= 8) ? 1 : w <= 16 ? 2 : 3;      /* V110G3D: the ring with a chevron is 17 wide */
        uint8_t const *g = OS_AT(os_rom(f->data + off));
        unsigned top = 1u << (8 * bpr - 1), keep = (1u << (8 * bpr)) - 1;
        unsigned mask = w >= 8 * bpr ? keep : keep & ~((1u << (8 * bpr - w)) - 1);
        bool inside = x >= 0 && y >= 0 && x <= DWIDTH - 8 * bpr && y <= DHEIGHT - f->rows;    /* (x may be near INT_MAX) */
        if(!inside) { glyph_dots(x, y, g, f->rows, bpr, mask, color); return w; }
        uint16_t *to = gint_vram + DWIDTH * y + x;      /* V200HOLD: the whole glyph is on the screen: no check per pixel */
        for(int r = f->rows; r > 0; r--, g += bpr, to += DWIDTH) {
            uint16_t *p = to;
            for(unsigned bits = glyph_row(g, bpr) & mask; bits; p++, bits = (bits << 1) & keep) if(bits & top) *p = color;
        }
    }
    return w;
}

/* V200CHARS: our own characters (E8 21 on; no Casio character starts with E8): tools/mkchars.py. r[0..17]: the rows of the
   menu font's character code, the leftmost column in bit 23; its width, 0: none */
static int menu_rows(unsigned code, uint32_t r[18])
{
    propfont_t const *f = code > 0xff ? page_of((unsigned char)(code >> 8)) : &fonts[OSF_MENU];
    uint8_t const *e = OS_AT(os_rom(f->index + 4 * (code & 0xff)));
    int w = e[2] << 8 | e[3], bpr = (w + 7) / 8;
    uint8_t const *g = OS_AT(os_rom(f->data + (e[0] << 8 | e[1])));
    if(w > 24) return 0;
    for(int i = 0; i < 18; i++) {
        r[i] = 0;
        for(int k = 0; k < bpr; k++) r[i] |= (uint32_t)*g++ << (16 - 8 * k);
    }
    return w;
}
static int own_rows(unsigned c, uint32_t r[18])
{
    memset(r, 0, 18 * sizeof *r);
    if(c < OWN_FIRST || c >= OWN_FIRST + OWN_ALL) return 0;
    c -= OWN_FIRST;
    if(c < OWN_PICS) {
        uint8_t const *b = own_bits + 3 * own_pic[c].at;
        for(int i = 0; i < own_pic[c].n; i++, b += 3) r[own_pic[c].y + i] = ((uint32_t)b[0] << 16 | b[1] << 8 | b[2]) >> 1;
        return own_pic[c].w + 2;                /* (a column free on each side, as Casio's have) */
    }
    c -= OWN_PICS;
    int w = menu_rows(own_letter[c].base, r), how = own_letter[c].how, x = own_letter[c].x;
    if(!w) return 0;
    if(how & OWN_DOTLESS) for(int i = 0; i < 5; i++) r[i] = 0;
    if(how & OWN_SQUEEZE) for(int t = 0; t < 2; t++) {      /* two rows out of its long strokes, the rest one lower */
        int at = t ? 11 : 4, d = t ? -1 : 1;
        while(at > 2 && at < 13 && (r[at] != r[at - 1] || r[at] != r[at + 1])) at += d;
        if(at <= 2 || at >= 13) at = t ? 10 : 5;
        for(; at > 0; at--) r[at] = r[at - 1];
    }
    if(how & OWN_MIRROR) for(int i = 0; i < 18; i++) {
        uint32_t m = 0;
        for(int k = 0; k < w; k++) if(r[i] >> (23 - k) & 1) m |= 1u << (24 - w + k);
        r[i] = m;
    }
    uint32_t all = 0;
    for(int i = 0; i < 18; i++) all |= r[i];
    int a = 0, b = 23, mk = own_letter[c].mark, mw = own_mark[mk].w;
    while(a < 23 && !(all >> (23 - a) & 1)) a++;
    while(b > 0 && !(all >> (23 - b) & 1)) b--;
    if(x == -1) x = (a + b + 1 - mw) / 2;
    if(x == -2) x = b + 1 - mw;
    if(x < 0) x = 0;
    for(int i = 0; i < own_mark[mk].n; i++) r[own_letter[c].y + i] |= (uint32_t)own_mark[mk].bits[i] << 8 >> x;
    return own_mark[mk].w > 1 && x + mw + 1 > w ? x + mw + 1 : w;
}
/* (not a part of run(), which draws every letter there is: with this in it each took longer) */
static __attribute__((noinline)) int own_char(int x, int y, unsigned c, uint16_t color, int draw)
{
    uint32_t r[18];
    int w = own_rows(c, r);
    if(draw) for(int i = 0; i < 18; i++) for(int k = 0; r[i]; k++, r[i] = (r[i] << 1) & 0xffffff)
        if(r[i] & 0x800000) dot(x + k, y + i, color);
    return w;
}

/* Cell of a Casio character at s; *len gets its byte length. -1 if none. */
int math_cell(unsigned char const *s, int *len)
{
    static struct { uint8_t lead; uint8_t last; int16_t first; } const pages[] = {
        { 0xE7, 0xAF, 218 }, { 0xE6, 0xFE, 394 }, { 0xE5, 0xFD, 649 }, { 0x7F, 0xC7, 903 },
    };
    for(unsigned i = 0; i < sizeof pages / sizeof *pages; i++)
        if(s[0] == pages[i].lead) {
            *len = 2;
            return (s[1] <= pages[i].last) ? pages[i].first + s[1] : -1;
        }
    if(s[0] == 0xE8 && s[1]) { *len = 2; return 0xD8; }     /* (ours: not in this font: the empty box) */
    *len = 1;
    return (s[0] <= 0xD8) ? s[0] : -1;
}

static void math_char(int x, int y, int cell, uint16_t color)
{
    COST(COST_GLYPH);
    if(cell < 0)
        return;
    uint8_t const *g = OS_AT(os_rom(MATH_BASE + 72 * cell));      /* OPT1: as prop_char */
    for(int r = 0; r < 24; r++, g += 3) {
        uint32_t bits = (g[0] << 16) | (g[1] << 8) | g[2];
        for(int i = 0; bits; i++, bits = (bits << 1) & 0xffffff)
            if(bits & 0x800000)
                plot(x + i, y + r, color);
    }
}

/* V110FILES: OSF_LARGE: a maths cell's inked columns (lo, the first; the width, 0 for an empty cell) */
static int cell_ink(int cell, int *lo)
{
    if(cell < 0) { *lo = 0; return 0; }
    uint8_t const *g = OS_AT(os_rom(MATH_BASE + 72 * cell));
    uint32_t all = 0;
    for(int r = 0; r < 24; r++, g += 3) all |= (g[0] << 16) | (g[1] << 8) | g[2];
    if(!all) { *lo = 0; return 0; }
    int a = 0, b = 23;
    while(!(all & (0x800000u >> a))) a++;
    while(!(all & (0x800000u >> b))) b--;
    *lo = a;
    return b - a + 1;
}

/* V200LANG: the small, bold and serif fonts have no accented letters (the OS writes its languages in none of them):
   the plain letter, with its accent over it where the letter leaves room, else in the row above */
static int accented(int x, int y, propfont_t const *f, bool capital, int code, uint16_t color, int draw)
{
    static char const base[] = " AAAAAAACEEEEIIIIINOOOOOOUUUU";       /* 01 to 1C; the accent by its place in the five */
    /*                          grave acute circumflex tilde dieresis ring cedilla */
    static uint8_t const mark[] = " 0123456" "6" "0124" "0124" "\0" "3" "012345" "0124";
    static uint8_t const bits[7][2] = { { 4, 2 }, { 1, 2 }, { 2, 5 }, { 5, 10 }, { 0, 5 }, { 2, 2 }, { 2, 4 } };
    int c = code == 0x1F ? 's' : code == 0x20 ? 'Y' : code == 0x25 ? 'O' : code <= 0x1C ? base[code] : ' ';
    if(!capital && c >= 'A' && c <= 'Z') c += 32;
    int w = prop_char(x, y, f, (unsigned)c, color, draw), m = code <= 0x1C ? mark[code] - '0' : -1;
    if(!draw || m < 0 || m > 6 || w < 3) return w;
    int top = f->rows == 11 ? (capital ? -2 : 1) : (capital ? 1 : 3), at = x + (w - 4) / 2;
    if(m == 6) top = f->rows - (f->rows == 11 ? 1 : 3);
    for(int r = 0; r < 2; r++) for(int i = 0; i < 4; i++)
        if(bits[m][r] >> (m == 3 ? 3 - i : 2 - i < 0 ? 31 : 2 - i) & 1) dot(at + i, y + top + r, color);
    return w;
}

#ifdef M2_HOST
extern __attribute__((weak)) int sim_casio;
__attribute__((weak)) void sim_casio_log(char const *what, int x, int y, char const *s);       /* sim.c: SIM_CASIOLOG */
#endif
static int run(int x, int y, osfont_t font, uint16_t color, char const *s, int draw)
{
#ifdef M2_HOST
    if(draw && !cap && &sim_casio && sim_casio) sim_casio_log((char[2]){ (char)('0' + font), 0 }, x, y, s);
#endif
    if(font == OSF_LARGE) {
        while(*s) {
            int len, lo, cell = math_cell((unsigned char const *)s, &len);
            int w = cell_ink(cell, &lo);
            if(draw && w) math_char(x - lo, y, cell, color);
            x += w ? w + 2 : 7;         /* (a space: as wide as the menu font's, scaled) */
            s += len;
        }
        return x - 2;
    }
    if(font == OSF_MATH) {
        while(*s) {
            int len, cell = math_cell((unsigned char const *)s, &len);
            if(draw)
                math_char(x, y, cell, color);
            x += MATH_ADV;
            s += len;
        }
        return x;
    }
    propfont_t const *f = &fonts[font];
    for(; *s; s++) {
        if((unsigned char)*s < 0x7F) { x += prop_char(x, y, f, (unsigned char)*s, color, draw); continue; }     /* (ASCII, nearly all there is) */
        if((unsigned char)*s == 0xE8 && s[1]) { s++; x += own_char(x, y, (unsigned char)*s, color, draw); continue; }
        propfont_t const *pg = (font == OSF_MENU) ? page_of((unsigned char)*s) : NULL;
        if(font != OSF_MENU && ((unsigned char)*s == 0xE5 || (unsigned char)*s == 0xE6) && s[1] >= 1 && s[1] <= 0x25) {
            if(font == OSF_NARROW) pg = &narrow_pages[(unsigned char)*s - 0xE5];
            else { bool upper = (unsigned char)*s++ == 0xE5; x += accented(x, y, f, upper, *s, color, draw); continue; }
        }
        if(pg == &pages[3] && (unsigned char)s[1] == 0x53) {
            /* PFIX2: infinity (7F 53): the menu font's 7F page stops before it; drawn here */
            static uint16_t const inf[6] = { 0x306, 0x489, 0x451, 0x451, 0x489, 0x306 };
            for(int r = 0; draw && r < 6; r++) for(int i = 0; i < 11; i++)
                if((inf[r] >> (10 - i)) & 1) dot(x + i, y + 7 + r, color);
            x += 13;
            s++;
            continue;
        }
        if(pg && s[1]) { s++; x += prop_char(x, y, pg, (unsigned char)*s, color, draw); }
        else x += prop_char(x, y, f, (unsigned char)*s, color, draw);
    }
    return x;
}

#ifdef M2_HOST
__attribute__((weak)) void sim_lang_log(int x, int y, int font, char const *en, char const *t);     /* sim.c: SIM_LANGLOG */
__attribute__((weak)) void sim_raw_log(int x, int y, int font, char const *str);        /* sim.c: SIM_TEXTLOG (font: + 16 set close, + 32 smooth) */
#endif
/* CLOSE (V210FORMLOOK): Casio's letters set by their ink. Their cells are wide and a dot's is as wide as a digit's, which is right for a list and
   wrong beside a drawing or in a line of maths: "0 . 2". Here each letter comes as near the one before as an even gap allows, row by row, so
   that "Vo" and "7." nest; the pixels are Casio's. Drawing and measuring are one function, and it gives the ink's box, which labels are placed by.
   A letter's edges are worked out once and kept (14 KB on the heap, from the first close text on) */
typedef struct { uint16_t key; int8_t a, b, top, bottom; uint8_t menu; int8_t dy; uint8_t lo[CAP_ROWS], near[CAP_ROWS]; } edges_t;     /* a, b: the ink's first and last column; lo 99: nothing in this row; near: the last column of ink in it or the row above or below, 99: none; menu: the menu font's letter; dy: drawn that much lower */
#define EDGES 256           /* (a power of two; the two sizes of our pages have a half each: they pushed each other out, and every letter was worked out again at every key) */
#define MENU_DOWN(f) ((f) == OSF_NARROW ? 1 : (f) == OSF_BOLD ? 0 : 5)      /* how much lower the menu font's line is in its rows */
static edges_t *edges_kept;
static __attribute__((noinline)) edges_t const *edges_of(osfont_t font, char const *ch, int len)
{
    static edges_t alone;               /* (no memory for them: worked out each time) */
    static bool tried;
    if(!edges_kept && !tried) { tried = true; if((edges_kept = mem_keep(EDGES * sizeof *edges_kept))) memset(edges_kept, 0, EDGES * sizeof *edges_kept); }
    uint16_t const key = (uint16_t)((font + 1) << 13 | (len == 2 ? ((uint8_t)ch[0] == 0x7f ? 0x100 : ((uint8_t)ch[0] - 0xe4) << 8 | 0x1000) | (uint8_t)ch[1] : (uint8_t)ch[0]));
    edges_t *e = edges_kept ? &edges_kept[((key ^ key >> 7) & (EDGES / 2 - 1)) | (font == OSF_MENU ? EDGES / 2 : 0)] : &alone;
    if(e->key == key && e->key) return e;
    uint32_t r[CAP_ROWS] = { 0 }, any = 0;
    uint8_t const c = (uint8_t)ch[0];
    /* a sign the font hasn't got (the condensed one: degrees, squared, mu, arrows, our own): the menu font's, on the same line */
    bool const own = font == OSF_MENU || len == 1 || (font == OSF_NARROW && (c == 0xe5 || c == 0xe6) && (uint8_t)ch[1] >= 1 && (uint8_t)ch[1] <= 0x25);
    cap = r;
    if(own) run(0, -100, font, 0, ch, 1);
    for(int i = 0; i < CAP_ROWS; i++) any |= r[i];
    e->menu = !any && font != OSF_MENU && (c >= 0x7f || (c && c < 0x20));      /* (<=, >=, not equal are below the space) */
    /* (Casio's small numbers for "below" stand on the line; a subscript hangs under it) */
    bool const below = font != OSF_SMALL && font != OSF_SERIF && c == 0xe5 && (uint8_t)ch[1] >= 0xd0 && (uint8_t)ch[1] <= 0xde && (uint8_t)ch[1] != 0xdd;
    e->dy = (int8_t)((e->menu ? -MENU_DOWN(font) : 0) + (below ? 3 : 0));
    if(e->menu || below) { memset(r, 0, sizeof r); run(0, -100 + e->dy, e->menu ? OSF_MENU : font, 0, ch, 1); }
    cap = NULL;
    e->key = key;
    int8_t hi[CAP_ROWS];
    e->a = 99; e->b = e->bottom = -1; e->top = 99;
    for(int i = 0; i < CAP_ROWS; i++) {
        e->lo[i] = 99; hi[i] = -1;
        for(int k = 0; r[i]; k++, r[i] <<= 1) if(r[i] & 0x80000000u) { if(e->lo[i] == 99) e->lo[i] = (uint8_t)k; hi[i] = (int8_t)k; }
        if(e->lo[i] == 99) continue;
        if(e->lo[i] < e->a) e->a = (int8_t)e->lo[i];
        if(hi[i] > e->b) e->b = hi[i];
        if(e->top == 99) e->top = (int8_t)(i - CAP_UP);
        e->bottom = (int8_t)(i - CAP_UP);
    }
    for(int i = 0; i < CAP_ROWS; i++) {
        int m = hi[i];
        if(i && hi[i - 1] > m) m = hi[i - 1];
        if(i < CAP_ROWS - 1 && hi[i + 1] > m) m = hi[i + 1];
        e->near[i] = (uint8_t)(m < 0 ? 99 : m);
    }
    return e;
}
int os_close_raw(int x, int y, osfont_t font, uint16_t color, char const *s, int how, os_ink_t *ink)
{
    int const gap = font == OSF_MENU || font == OSF_BOLD ? 2 : 1, space = font == OSF_MENU || font == OSF_BOLD ? 6 : font == OSF_NARROW ? 5 : 4;
    uint8_t near[CAP_ROWS];             /* the letter before (a copy: this one may take its place in what is kept), and where it stands */
    int pat = 0, ptop = 0, pbottom = -1, end = x, top = 99, bottom = -99, first = 0, eight = 0;
    bool any = false, blank = true;
    if(how & CLOSE_DIGITS) { edges_t const *e = edges_of(font, "8", 1); eight = e->b - e->a + 1; }
#ifdef M2_HOST
    if((how & CLOSE_DRAW) && sim_raw_log) sim_raw_log(x, y, font + 16, s);
#endif
    while(*s) {
        uint8_t const c = (uint8_t)*s;
        int const len = (c == 0x7f || (c >= 0xe5 && c <= 0xe8)) && s[1] ? 2 : 1;
        char const ch[3] = { s[0], len == 2 ? s[1] : 0, 0 };
        s += len;
        if(c == ' ') { end += space; blank = true; continue; }
        edges_t const *e = edges_of(font, ch, len);
        if(e->b < 0) { end += space; blank = true; continue; }
        int a = e->a, b = e->b, at = end - a;
        if((how & CLOSE_DIGITS) && c >= '0' && c <= '9') {      /* a column of numbers: every digit as wide as an 8 */
            a -= (eight - (b - a + 1)) / 2;
            b = a + eight - 1;
            at = end - a + (blank ? 0 : gap);
        }
        else if(!blank) {
            at += gap - (gap > 1 ? 2 : 1);                      /* (their boxes at most two nearer than the gap) */
            int const i0 = (e->top > ptop - 1 ? e->top : ptop - 1) + CAP_UP, i1 = (e->bottom < pbottom + 1 ? e->bottom : pbottom + 1) + CAP_UP;
            for(int i = i0; i <= i1; i++) {                     /* (the rows where both have ink, or next to each other) */
                if(e->lo[i] == 99) continue;
                int const r = near[i];
                if(r != 99 && pat + r + 1 + gap - e->lo[i] > at) at = pat + r + 1 + gap - e->lo[i];
            }
        }
        memcpy(near, e->near, sizeof near);
        ptop = e->top; pbottom = e->bottom; pat = at;
        if(e->top < top) top = e->top;
        if(e->bottom > bottom) bottom = e->bottom;
        if(how & CLOSE_DRAW) run(at, y + e->dy, e->menu ? OSF_MENU : font, color, ch, 1);
        if(!any) first = at + a;
        any = true;
        blank = false;
        end = at + b + 1;
    }
    if(ink) *ink = any ? (os_ink_t){ (int16_t)first, (int16_t)(end - 1), (int16_t)(y + top), (int16_t)(y + bottom) } : (os_ink_t){ (int16_t)x, (int16_t)(x - 1), (int16_t)y, (int16_t)(y - 1) };
    return end;
}

/* V210FORMLOOK, V210FONTS: is this place's text in smooth letters (readtext.c), and are they open? */
uint8_t font_place;
#ifdef M2_HOST
__attribute__((weak)) bool rt_words(osfont_t f);
__attribute__((weak)) int rt_all_text(int x, int y, osfont_t f, uint16_t color, char const *s, int draw);
#define SMOOTH(f) (rt_words && rt_words(f))
#else
#define SMOOTH(f) rt_words(f)
#endif
int os_casio_raw(int x, int y, osfont_t font, uint16_t color, char const *str, int draw) { return run(x, y, font, color, str, draw); }
int os_text(int x, int y, osfont_t font, uint16_t color, char const *str)
{
    char const *t = TR(str);
#ifdef M2_HOST
    if(sim_lang_log) sim_lang_log(x, y, font, str, t);
#endif
    if(SMOOTH(font)) return x + rt_all_text(x, y, font, color, t, 1);
    return run(x, y, font, color, t, 1);
}

int os_text_width(osfont_t font, char const *str)
{
    if(SMOOTH(font)) return rt_all_text(0, 0, font, 0, TR(str), 0);
    return run(0, 0, font, 0, TR(str), 0);
}

int os_text_raw(int x, int y, osfont_t font, uint16_t color, char const *str)
{
#ifdef M2_HOST
    if(sim_raw_log) sim_raw_log(x, y, font, str);
#endif
    if(SMOOTH(font)) return x + rt_all_text(x, y, font, color, str, 1);
    return run(x, y, font, color, str, 1);
}

int os_text_raw_width(osfont_t font, char const *str)
{
    if(SMOOTH(font)) return rt_all_text(0, 0, font, 0, str, 0);
    return run(0, 0, font, 0, str, 0);
}

/* V210GLIDE (slide.h) */
#define CUT(f) ((f) == OSF_MENU || (f) >= OSF_MATH ? "\xe5\x94" : "...")
static int fit_casio(osfont_t f, char const *s, int w)        /* the bytes of s that leave room for the dots; -1: all of it fits. (once along it: a held arrow draws eight of them a frame) */
{
    int const gap = f == OSF_LARGE ? 2 : 0, d = run(0, 0, f, 0, CUT(f), 0) + gap;
    int n = 0, cut = 0, at = -gap;
    while(1) {
        if(at + d <= w) cut = n;
        if(at > w) return cut;
        uint8_t const c = (uint8_t)s[n];
        if(!c) return -1;
        if(c < 0x7f && f < OSF_MATH) { at += prop_char(0, 0, &fonts[f], c, 0, 0); n++; continue; }
        int const k = (c == 0x7f || (c >= 0xe5 && c <= 0xe8)) && s[n + 1] ? 2 : 1;
        char const one[3] = { s[n], k > 1 ? s[n + 1] : 0, 0 };
        at += run(0, 0, f, 0, one, 0) + gap;
        n += k;
    }
}
static int fit(osfont_t f, char const *s, int w)
{
    if(!SMOOTH(f)) return fit_casio(f, s, w);
    if(rt_all_text(0, 0, f, 0, s, 0) <= w) return -1;
    char t[160];
    int const d = rt_all_text(0, 0, f, 0, CUT(f), 0);
    int cut = 0;
    for(int n = 0; s[n] && n < (int)sizeof t - 3; ) {
        uint8_t const c = (uint8_t)s[n];
        int const k = (c == 0x7f || (c >= 0xe5 && c <= 0xe8)) && s[n + 1] ? 2 : 1;
        memcpy(t + n, s + n, (size_t)k);
        n += k;
        t[n] = 0;
        if(rt_all_text(0, 0, f, 0, t, 0) + d > w) break;
        cut = n;
    }
    return cut;
}
static void cut_at(char *out, int size, osfont_t f, char const *s, int n)
{
    if(n < 0) { n = (int)strlen(s); if(n > size - 1) n = size - 1; memmove(out, s, (size_t)n); out[n] = 0; return; }
    if(n > size - 4) n = size - 4;
    while(os_extras && n && s[n - 1] == ' ' && !(n > 1 && (uint8_t)s[n - 2] >= 0xe5)) n--;    /* (a character's second byte may be a space's) */
    memmove(out, s, (size_t)n);
    strcpy(out + n, CUT(f));
}
void text_cut(char *out, int size, osfont_t f, char const *s, int w) { cut_at(out, size, f, s, fit(f, s, w)); }
int row_fit_raw(int x, int y, osfont_t f, uint16_t c, char const *s, int w, int how)
{
    char t[160];
    int const n = fit(f, s, w);
    if(n < 0) return os_text_raw(x, y, f, c, s);
    if(how) SLIDE(slide_line)(x, y, f, c, s, w, 0, how, NULL);
    cut_at(t, sizeof t, f, s, n);
    return os_text_raw(x, y, f, c, t);
}
int row_fit(int x, int y, osfont_t f, uint16_t c, char const *s, int w, int how)
{
    char const *t = TR(s);
#ifdef M2_HOST
    if(sim_lang_log) sim_lang_log(x, y, f, s, t);
#endif
    return row_fit_raw(x, y, f, c, t, w, how);
}

int os_text_height(osfont_t font)
{
    return (font == OSF_MATH || font == OSF_LARGE) ? 24 : fonts[font].rows;
}
