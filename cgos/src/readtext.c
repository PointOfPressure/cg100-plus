/* V200FONT: the letters of what is read (readtext.h) */
#include "readtext.h"
#include "rfont.h"
#include "osfont.h"
#include "settings.h"
#include "lang.h"
#include "parts.h"
#include "apps.h"
#include "tex.h"
#include "theme.h"
#include <string.h>
#ifdef M2_HOST
#include <stdio.h>
#endif

static bool smooth;
static uint8_t sign;                    /* 1: the size is to be said, 2: it is on the screen */
static bool held;
static int held_at;
static uint8_t const high[RT_SIZES] = { 16, 19, 23 }, base[RT_SIZES] = { 12, 14, 17 };

static uint8_t most = RT_LARGE;
int rt_size(void) { int const s = smooth && set_v[SI_TEXTSIZE] < RT_SIZES ? set_v[SI_TEXTSIZE] : RT_NORMAL; return smooth && s > most ? most : s; }
void rt_page(void)
{
    smooth = os_extras && set_v[SI_SMOOTHTEXT];
    if(!smooth) return;
    int const s = rt_size();
    smooth = s == RT_SMALL ? PART_QUIET(rfs) : s == RT_LARGE ? PART_QUIET(rfl) : PART_QUIET(rfn);
}
void rt_casio(void) { smooth = false; }
void rt_at_most(int s) { most = (uint8_t)s; rt_page(); }
bool rt_smooth(void) { return smooth; }
int rt_high(void) { return smooth ? high[rt_size()] : 20; }
int rt_base(void) { return smooth ? base[rt_size()] : 1 + RF_CASIO_BASE; }

static int run(int x, int y, uint16_t color, char const *s, bool bold, int draw)
{
    int const z = rt_size();
    return z == RT_SMALL ? rfont_s(x, y, color, s, bold, draw) : z == RT_LARGE ? rfont_l(x, y, color, s, bold, draw) : rfont_n(x, y, color, s, bold, draw);
}
#ifdef M2_HOST
bool rt_hush;                           /* (workview.c: its line is logged whole) */
__attribute__((weak)) void sim_raw_log(int x, int y, int font, char const *str);
#endif
int rt_text(int x, int y, uint16_t color, char const *s, bool bold)
{
    if(!smooth) {                       /* (bold: twice, a pixel apart: OSF_BOLD has no space or brackets) */
        os_text_raw(x, y + 1, OSF_MENU, color, s);
        if(bold) os_text_raw(x + 1, y + 1, OSF_MENU, color, s);
        return os_text_raw_width(OSF_MENU, s) + bold;
    }
#ifdef M2_HOST
    if(sim_raw_log && !rt_hush) sim_raw_log(x, y, OSF_MENU, s);
#endif
    return run(x, y + base[rt_size()], color, s, bold, 1);
}
int rt_width(char const *s, bool bold)
{
    return smooth ? run(0, 0, 0, s, bold, 0) : os_text_raw_width(OSF_MENU, s) + bold;
}

/* the maths' size, and its letters are open; -1: Casio's. line: no maths is on a line of its own at that size (45 KB less) */
int rt_maths_of(bool line)
{
    if(!smooth || !PART_QUIET(tex)) return -1;
    m2_tex_bold = set_v[SI_BOLDMATHS] == 1;
    int const s = rt_size();
    return (line ? tex_letters_line(s) : tex_letters(s)) ? s : -1;
}
int rt_maths(void) { return rt_maths_of(false); }
int rt_typing(void)
{
    if(set_v[SI_TEXTYPE] != 1 || !os_extras) return -1;        /* (V210FONTS: no other row switches it on) */
    if(!PART_IS_OPEN(texin) || !PART_IS_OPEN(tex) || !PART_IS_OPEN(texl)) {         /* (asked at every key: it is opened once, and a sum's memory comes first) */
        if(!parts_spare(RT_ROOM) || !PART_QUIET(tex) || !PART_QUIET(texin) || !tex_letters(TEX_TYPED)) return -1;
    }
    m2_tex_bold = set_v[SI_BOLDMATHS] == 1;
    return TEX_TYPED;
}
/* In a form, whose own parts are open: are its letters open too, or is there room without closing what it works with? */
bool rt_room(void)
{
    if(!os_extras || !set_v[SI_SMOOTHTEXT]) return true;
    int const s = set_v[SI_TEXTSIZE];
    if(PART_IS_OPEN(tex) && (s == RT_SMALL ? PART_IS_OPEN(rfs) : s == RT_LARGE ? PART_IS_OPEN(rfl) && PART_IS_OPEN(texm) : PART_IS_OPEN(rfn))) return true;
    return parts_spare(RT_ROOM - 16 * 1024);        /* (they take 204 KB. V210TEXIN: a dark theme with two subjects opened before had 250 left) */
}
popitem_t rt_bold_item(void) { return (popitem_t){ "Bold Maths", set_v[SI_BOLDMATHS] == 1 ? "On" : "Off", 0 }; }
void rt_bold_turn(void)
{
    set_v[SI_BOLDMATHS] = set_v[SI_BOLDMATHS] != 1;
    calc_save_settings();
}

static bool small;
void rt_label_page(void) { small = os_extras && set_v[SI_SMOOTHTEXT] && PART_QUIET(rfs); }
int rt_label(int x, int y, uint16_t color, char const *s, bool bold)
{
#ifdef M2_HOST
    if(sim_raw_log && !rt_hush) sim_raw_log(x, y, OSF_MENU, s);
#endif
    if(small) return rfont_s(x, y + base[RT_SMALL], color, s, bold, 1);
    os_text_raw(x, y, OSF_NARROW, color, s);
    if(bold) os_text_raw(x + 1, y, OSF_NARROW, color, s);
    return os_text_raw_width(OSF_NARROW, s) + bold;
}
int rt_label_width(char const *s, bool bold) { return small ? rfont_s(0, 0, 0, s, bold, 0) : os_text_raw_width(OSF_NARROW, s) + bold; }

static bool code;
void rt_code_page(void) { code = os_extras && set_v[SI_SMOOTHTEXT] && PART_QUIET(rfc); }
void rt_code(int x, int y, uint16_t color, char const *s)
{
#ifdef M2_HOST
    if(sim_raw_log && !rt_hush) sim_raw_log(x, y, OSF_MENU, s);
#endif
    if(code) { rfont_c(x, y + RT_CODE_BASE, color, s, 0, 1); return; }
    for(; *s; s++, x += RT_CODE_W) {
        uint8_t const c = (uint8_t)*s;
        bool const two = (c == 0x7f || (c >= 0xe5 && c <= 0xe8)) && s[1];
        if(two) s++;
        if(c != ' ') m2_small_char(x - FR_X, y - FR_Y, two ? (uint16_t)(c << 8 | (uint8_t)*s) : c, color);
    }
}

/* V210FONTS: the place that is drawn (osfont.h): are its words smooth, is its maths? */
bool font_words(void)
{
    if(!os_extras) return false;
    int const p = font_place;
    return p == FP_CASIO ? false : set_v[p == FP_BAR ? SI_FONTBAR : p == FP_FORM ? SI_FONTFORM : p == FP_NOTES ? SI_SMOOTHTEXT : SI_SMOOTHALL] == 1;
}
bool font_maths(void)
{
    if(!os_extras) return false;
    return font_place == FP_APP ? set_v[SI_TEXTYPE] == 2 : font_words();
}
/* ... and are the letters of that size open? One that can't be opened (no memory) is Casio's */
static bool big_open(osfont_t f)
{
    static uint32_t at[3];                  /* V210ANIMMEM: what this screen is written with is in use: said once a key */
    int const k = f == OSF_MENU || f == OSF_BOLD ? 0 : f < OSF_MATH ? 1 : 2;
    if(!(k == 0 ? PART_QUIET(rfn) : k == 1 ? PART_QUIET(rfs) : PART_QUIET(rfb))) return false;
    if(at[k] != parts_keys()) { at[k] = parts_keys(); if(k == 0) PART_TOUCH(rfn); else if(k == 1) PART_TOUCH(rfs); else PART_TOUCH(rfb); }
    return true;
}
bool lang_pictures(void) { return lang_cur || (os_extras && (set_v[SI_SMOOTHALL] == 1 || set_v[SI_FONTBAR] == 1 || set_v[SI_FONTFORM] == 1)); }
bool rt_words(osfont_t f) { return font_words() && big_open(f); }
bool m2_smooth(void)
{
    static uint8_t wait;                    /* (no room for them: asked again after some letters, not at each) */
    if(!font_maths()) return false;
    if(PART_IS_OPEN(rfb) && PART_IS_OPEN(rfm)) {
        static uint32_t at;
        if(at != parts_keys()) { at = parts_keys(); PART_TOUCH(rfb); PART_TOUCH(rfm); }
        return true;
    }
    if(wait) { wait--; return false; }
    if(parts_spare(RT_TYPED_ROOM) && PART_QUIET(rfb) && PART_QUIET(rfm)) return true;
    wait = 200;
    return false;
}
/* Casio's maths font in a line of words: a title is set as words are; numbers and names like y1 keep its cells of 18, so that what is under each other stays so */
static bool in_cells(char const *s)
{
    int row = 0;
    for(; *s; s++) {
        uint8_t const c = (uint8_t)*s;
        if(c == 0x7f || (c >= 0xe5 && c <= 0xe8)) {
            row = (c == 0xe5 || c == 0xe6) && s[1] && (uint8_t)s[1] < 0x90 && (uint8_t)s[1] != 0x51 && (uint8_t)s[1] != 0x4f ? row + 1 : 0;
            if(s[1]) s++;
        }
        else row = (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') ? row + 1 : 0;
        if(row > 1) return false;
    }
    return true;
}
static int big_text(int x, int y, osfont_t f, uint16_t color, char const *s, int draw)
{
    static rf_clip_t const all = { 0, 0, DWIDTH - 1, DHEIGHT - 1 };
    bool const cells = f == OSF_MATH && in_cells(s);
    int const x0 = x;
    for(int n; *s; s += n) {
        uint8_t const c = (uint8_t)*s;
        n = (c == 0x7f || (c >= 0xe5 && c <= 0xe8)) && s[1] ? 2 : 1;
        uint16_t code = n == 2 ? (uint16_t)(c << 8 | (uint8_t)s[1]) : c == '-' && !cells ? 0xe7ff : c;       /* (E-CON5: a hyphen, no minus) */
        rf_glyph_t g;
        int const wide = cells || n > 1 ? 0 : c == 'm' ? 1 : c == 'M' ? 2 : c == 'W' ? 3 : c == 'w' ? 4 : 0;       /* (these four are narrow in a cell) */
        if(wide) code = (uint16_t)(0xe7bf + wide);
        if(!rfont_b(code, 0, 0, 0, NULL, &g)) {         /* (a sign they haven't got) */
            char const one[3] = { s[0], n == 2 ? s[1] : 0, 0 };
            if(draw == 1) os_casio_raw(x, y, OSF_MATH, color, one, 1);
            g = (rf_glyph_t){ .x = 1, .y = -16, .w = 14, .h = 16, .adv = 18 };
        }
        else if(draw == 1) rfont_b(code, cells ? x + m2_smooth_x(code) - g.x : x, y + RF_BASE_B, color, &all, NULL);
        if(draw == 2 && g.w) {
            int const a = cells ? x + m2_smooth_x(code) : x + g.x, t = y + RF_BASE_B + g.y;
            if(a < rf_ink.x0) rf_ink.x0 = (int16_t)a;
            if(a + g.w - 1 > rf_ink.x1) rf_ink.x1 = (int16_t)(a + g.w - 1);
            if(t < rf_ink.y0) rf_ink.y0 = (int16_t)t;
            if(t + g.h - 1 > rf_ink.y1) rf_ink.y1 = (int16_t)(t + g.h - 1);
        }
        x += cells ? 18 : g.adv;
    }
    return x - x0;
}

#ifdef M2_HOST
extern __attribute__((weak)) int sim_casio;
__attribute__((weak)) void sim_casio_log(char const *what, int x, int y, char const *s);       /* sim.c: SIM_CASIOLOG */
#endif
/* V210FORMLOOK: a word drawn for one of Casio's fonts, in smooth letters on the same base line */
static int all_base(osfont_t f) { return f == OSF_MENU || f == OSF_BOLD ? RF_CASIO_BASE : f == OSF_NARROW ? 13 : 9; }
int rt_all_text(int x, int y, osfont_t f, uint16_t color, char const *s, int draw)
{
    bool const big = f == OSF_MENU || f == OSF_BOLD;
#ifdef M2_HOST
    if(draw == 1 && &sim_casio && sim_casio) sim_casio_log((char[3]){ '+', (char)('0' + f), 0 }, x, y, s);
#endif
    if(f >= OSF_MATH) return big_text(x, y, f, color, s, draw);
    return (big ? rfont_n : rfont_s)(x, y + all_base(f), color, s, f == OSF_BOLD || f == OSF_SERIF, draw);
}
os_ink_t rf_ink;
void rt_all_ink(osfont_t f, char const *s, int x, int y, os_ink_t *k)
{
    rf_ink = (os_ink_t){ 9999, -9999, 9999, -9999 };
    rt_all_text(x, y, f, 0, s, 2);
    *k = rf_ink.x1 < rf_ink.x0 ? (os_ink_t){ (int16_t)x, (int16_t)(x - 1), (int16_t)y, (int16_t)(y - 1) } : rf_ink;
}

/* V210FONTS: the round badge of a list, of HOME and of the cards: an even disc of d pixels, its top left at x, y of the panel, and a letter or a number in it,
   its ink in the middle both ways. What a pixel has of the disc: 8 x 8 points of it, from the centre; the size used last is kept */
#ifdef M2_HOST
void rt_badge_log(bool smooth, int x, int y, char c)       /* (for tests/v210fontstest.py: a badge drawn, in whose letters) */
{
    char w[8];
    snprintf(w, sizeof w, "%s%s", smooth ? "+" : "", "badge");
    if(&sim_casio && sim_casio && c) sim_casio_log(w, x, y, (char[2]){ c, 0 });
}
#endif
void rt_badge(int x, int y, int d, char c, uint16_t ink, uint16_t paper)
{
    rt_badge_log(true, x, y, c);
    static uint8_t part[12][12], of;
    int const half = (d + 1) / 2;
    if(d > 24) return;
    if(of != d) {
        of = (uint8_t)d;
        for(int j = 0; j < half; j++) for(int i = 0; i < half; i++) {
            int n = 0;
            for(int q = 0; q < 64; q++) {
                int const a = 8 * d - 16 * i - 2 * (q & 7) - 1, b = 8 * d - 16 * j - 2 * (q >> 3) - 1;      /* (in 16ths of a pixel) */
                n += a * a + b * b <= 64 * d * d;
            }
            part[j][i] = (uint8_t)(n / 2);
        }
    }
    bool const whole = x >= 0 && x + d <= DWIDTH;
    for(int j = 0; j < d; j++) {
        if((unsigned)(y + j) >= DHEIGHT) continue;
        uint8_t const *const q = part[j < half ? j : d - 1 - j];
        uint16_t *const p = gint_vram + DWIDTH * (y + j) + x;
        for(int i = 0; i < half; i++) {                     /* a pixel and its twin on the right; from the first full one on, the row is ink */
            int const k = q[i], o = d - 1 - i;
            if(!k) continue;
            if(k == 32 && whole) { for(uint16_t *v = p + i, *e = p + o; v <= e; v++) *v = ink; break; }
            if((unsigned)(x + i) < DWIDTH) p[i] = theme_blend(ink, p[i], k);
            if(o != i && (unsigned)(x + o) < DWIDTH) p[o] = theme_blend(ink, p[o], k);
        }
    }
    if(!c) return;
    char const t[2] = { c, 0 };
    rf_ink = (os_ink_t){ 9999, -9999, 9999, -9999 };
    rfont_s(0, 0, 0, t, 1, 2);
    rfont_s(x + (d - rf_ink.x1 + rf_ink.x0 - 1) / 2 - rf_ink.x0, y + (d - rf_ink.y1 + rf_ink.y0 - 1) / 2 - rf_ink.y0, paper, t, 1, 1);
}

/* V210FONTS: a formula Casio has as a picture, in smooth letters: _a a small letter under the line, a~ an arrow over the letter before it, {a} a root's line over a
   (its sign is written before it), [a|b] a fraction. x, y: the top left of the menu font's row it stands on; the x after it */
static uint16_t formula_ink[2];        /* (what \ changes to and back) */
static int formula_row(int x, int y, uint16_t c, char const *s, char const *end, bool draw)
{
    int last = x, root = -1;
    bool other = false;
    while(s < end) {
        char t[24];
        int n = 0;
        if(*s == '_') {
            bool const letter = (s[1] >= 'A' && s[1] <= 'Z') || (s[1] >= 'a' && s[1] <= 'z'), digit = s[1] >= '0' && s[1] <= '9';
            s++;
            if(letter || digit) t[n++] = (char)0xe7;
            else if((uint8_t)*s >= 0xe5 || *s == 0x7f) t[n++] = *s++;
            t[n++] = *s++;
            t[n] = 0;
            osfont_t const f = letter || digit ? OSF_MENU : OSF_SMALL;
            if(draw) os_text_raw(x, y + (letter || digit ? 3 : 6), f, c, t);
            x += os_text_raw_width(f, t);
            continue;
        }
        if(*s == '~') {
            int const m = (last + x) / 2;
            if(draw) { drect(m - 3, y + 1, m + 2, y + 1, c); dpixel(m, y - 1, c); dpixel(m + 1, y, c); dpixel(m + 1, y + 2, c); dpixel(m, y + 3, c); }
            s++;
            continue;
        }
        if(*s == '\\') { other = !other; if(draw) c = formula_ink[other]; s++; continue; }
        if(*s == '{') { root = x; s++; continue; }
        if(*s == '}') { if(draw) drect(root - 1, y + 1, x, y + 1, c); s++; continue; }
        if(*s == '[') {
            char const *mid = strchr(s, '|'), *e = strchr(s, ']');
            int const a = formula_row(0, 0, 0, s + 1, mid, false), b = formula_row(0, 0, 0, mid + 1, e, false), w = (a > b ? a : b) + 4;
            if(draw) {
                formula_row(x + (w - a) / 2, y - 12, c, s + 1, mid, true);
                formula_row(x + (w - b) / 2, y + 11, c, mid + 1, e, true);
                drect(x, y + 9, x + w - 1, y + 9, c);
            }
            x += w + 1;
            s = e + 1;
            continue;
        }
        char const *const from = s;
        while(s < end && n < 20 && !strchr("_~{}[\\", *s)) {
            if(s[1] == '~' && s > from) break;
            if((uint8_t)*s >= 0xe5 || *s == 0x7f) t[n++] = *s++;
            t[n++] = *s++;
        }
        t[n] = 0;
        last = x;
        if(draw) os_text_raw(x, y, OSF_MENU, c, t);
        x += os_text_raw_width(OSF_MENU, t);
    }
    return x;
}
int rt_formula(int x, int y, uint16_t c, char const *s) { return formula_row(x, y, c, s, s + strlen(s), true); }
void rt_formula2(int x, int w, int y, uint16_t c, uint16_t c2, char const *s)
{
    char const *const e = s + strlen(s);
    formula_ink[0] = c;
    formula_ink[1] = c2;
    formula_row(x + (w - formula_row(0, 0, 0, s, e, false)) / 2, y, c, s, e, true);
}

static bool set_size(int s)
{
    if(s < 0 || s >= RT_SIZES || s == rt_size()) return false;
    set_v[SI_TEXTSIZE] = (uint8_t)s;
    calc_save_settings();
    rt_page();
    return true;
}
bool rt_key(int k)
{
    if(!smooth || (k != K_PLUS && k != K_MINUS)) return false;
    sign = 1;
    return set_size(rt_size() + (k == K_PLUS ? 1 : -1));
}
int rt_hold(int at)
{
    if(!held) { held = true; held_at = at; }
    return held_at;
}
/* Three letters A in the status bar, small to large, the one in use lit: until the next key */
void rt_sign(void)
{
    FONT_PLACE(FP_BAR);
    if(sign != 1 || !smooth) { sign = 0; held = false; return; }
    sign = 2;
    static osfont_t const f[RT_SIZES] = { OSF_SMALL, OSF_MENU, OSF_MATH };
    static int8_t const top[RT_SIZES] = { 7, 2, -1 };     /* (on one base line) */
    int const w = 22, x0 = FR_X + FR_W - 3 * w - 3;
    drect(x0 - 6, FR_Y, FR_X + FR_W - 1, FR_Y + 21, OS_BLACK);
    for(int i = 0; i < RT_SIZES; i++) {
        bool const on = i == rt_size();
        if(on) drect(x0 + i * w, FR_Y + 2, x0 + i * w + w - 1, FR_Y + 20, OS_WHITE);
        os_text_raw(x0 + i * w + (w - os_text_raw_width(f[i], "A") + 1) / 2, FR_Y + top[i], f[i], on ? OS_BLACK : OS_WHITE, "A");
    }
}

bool rt_signed(void) { return sign == 2; }
static char const *const names[RT_SIZES] = { "Small", LANG_ID(474, "Normal"), "Large" };
popitem_t rt_item(void) { return (popitem_t){ "Text Size", names[rt_size()], 0 }; }
bool rt_choose(void (*behind)(void))
{
    popitem_t it[RT_SIZES];
    for(int i = 0; i < RT_SIZES; i++) it[i] = (popitem_t){ names[i], NULL, POP_CHECK_ANY | (i == rt_size() ? POP_CHECK : 0) };
    bool const whole = popup_whole_frame;
    popup_whole_frame = true;
    int const r = popup_list_own("Text Size:", it, RT_SIZES, rt_size(), behind);
    popup_whole_frame = whole;
    return r >= 0 && set_size(r);
}
bool rt_tools(int k, void (*behind)(void))
{
    if(k != K_TOOLS) return rt_key(k);
    if(!smooth) return false;
    popitem_t const it = rt_item();
    bool const whole = popup_whole_frame;
    popup_whole_frame = true;
    int const r = popup_list_own("Tools", &it, 1, 0, behind);
    popup_whole_frame = whole;
    return r == 0 && rt_choose(behind);
}
