/* V200FONT: the letters of what is read (readtext.h) */
#include "readtext.h"
#include "rfont.h"
#include "osfont.h"
#include "settings.h"
#include "lang.h"
#include "parts.h"
#include "apps.h"
#include "tex.h"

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
    if((set_v[SI_TEXTYPE] != 1 && set_v[SI_SMOOTHALL] != 1) || !os_extras) return -1;       /* (V210FORMLOOK: Smooth Text is what is typed too) */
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

/* V210FORMLOOK: a word drawn for one of Casio's fonts, in smooth letters on the same base line */
bool rt_all(void)
{
    static uint32_t at;
    if(!os_extras || set_v[SI_SMOOTHALL] != 1 || !PART_QUIET(rfn) || !PART_QUIET(rfs)) return false;
    if(at != parts_keys()) { at = parts_keys(); PART_TOUCH(rfn); PART_TOUCH(rfs); }      /* V210ANIMMEM: in use */
    return true;
}
static int all_base(osfont_t f) { return f == OSF_MENU || f == OSF_BOLD ? RF_CASIO_BASE : f == OSF_NARROW ? 13 : 9; }
int rt_all_text(int x, int y, osfont_t f, uint16_t color, char const *s, int draw)
{
    bool const big = f == OSF_MENU || f == OSF_BOLD;
    return (big ? rfont_n : rfont_s)(x, y + all_base(f), color, s, f == OSF_BOLD || f == OSF_SERIF, draw);
}
os_ink_t rf_ink;
void rt_all_ink(osfont_t f, char const *s, int x, int y, os_ink_t *k)
{
    rf_ink = (os_ink_t){ 9999, -9999, 9999, -9999 };
    rt_all_text(x, y, f, 0, s, 2);
    *k = rf_ink.x1 < rf_ink.x0 ? (os_ink_t){ (int16_t)x, (int16_t)(x - 1), (int16_t)y, (int16_t)(y - 1) } : rf_ink;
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
