/* GREATSAGE: the theme of Wukong, the Great Sage (greatsage.h) */
#include "os.h"
#include "theme.h"
#include "greatsage.h"
#include "batlog.h"                     /* os_rtc_s() */
#include "menuanim.h"
#include <stdlib.h>
#include <string.h>
#include "greatsage_art.h"

#define C8(h) (uint16_t)(((((h) >> 19) & 0x1f) << 11) | ((((h) >> 10) & 0x3f) << 5) | (((h) >> 3) & 0x1f))

bool sage_wall;
static uint8_t eye_col, eye_row, hairs, code_at, light;
static uint16_t presses;
enum { NIGHT, DAY, BLAZE };             /* light */
static bool blaze;
bool sage_on(void) { return theme_pal(theme_cur)->extras == EX_SAGE; }

/* what moves, a step at a time: the smoke a hair turns into a monkey in, his eyes shut, wind in the cloak, one of the hairs by on a cloud, the
   golden light from his eyes over the picture */
enum { STILL, SMOKE, BLINK, GUST, CLOUD, WAVE };
static struct { uint16_t after; uint8_t steps, ms, y0, y1; } const acts[] = {       /* after: ms without a key; its rows of the picture */
    [SMOKE] = { 700, 6, 70, 45, 118 }, [BLINK] = { 2500, 2, 90, 69, 77 }, [GUST] = { 3400, 24, 55, 90, 157 }, [CLOUD] = { 7000, 34, 35, 28, 70 },
    [WAVE] = { 0, 14, 40, 0, 216 },
};
static uint8_t act, step, next_act, light_was;
static bool hair_due, flown;            /* the last hair is not there yet; the cloud came by since HOME was opened */
static uint32_t still_at, step_at;      /* cg_ms(): the last key; the next step, or the next scene */
static void plan(void)                  /* the next one there is */
{
    act = STILL;
    do next_act++; while((next_act == SMOKE && !hair_due) || (next_act == CLOUD && flown));
    step_at = still_at + acts[next_act].after;
}
static void plan_all(void) { still_at = cg_ms(); next_act = STILL; plan(); }

//--- The picture -----------------------------------------------------------------
/* HOME's icons and names are over it, so no colour of it is lighter than what the page's text and icons can be read on (tests/greatsagetest.py) */
enum { P_HALO, P_MOON, P_HAND, P_CARVE, P_LIGHTS, P_DARK = P_LIGHTS, P_RIM, P_CLOAK, P_BAND, P_CLOTH, P_GLYPH, P_COUNT };
static uint16_t const lights[3][P_LIGHTS] = {
    { C8(0x221E30), C8(0x4C3C18), C8(0x142250), C8(0x3A5090) },     /* a gold moon over dark blue */
    { C8(0x34141E), C8(0x701C18), C8(0x1A2046), C8(0x44508C) },     /* a red sun */
    { C8(0x4A3010), C8(0x72500F), C8(0x2E2010), C8(0x6A4C1C) },
};
static uint16_t const skies[3] = { C8(0x0A1C48), C8(0x34142C), C8(0x4A300C) };        /* over the ground; the page's own colour at the top */
static uint16_t const fixed[P_COUNT - P_LIGHTS] = { C8(0x020308), C8(0xC89438), C8(0x6E101C), C8(0xA87A28), C8(0x80141E), C8(0xE0B048) };

typedef struct { int16_t at, ox, oy; uint8_t n, unit, c, shift; } shape_t;     /* its first of points[], how many, ... */
enum { AT_FAR = 5, AT_CLOAK = AT_FAR, AT_SAGE = AT_CLOAK + 7 };         /* before AT_FAR: what the name, the hairs and the cloud are in front of */
static shape_t const shapes[] SAGE_DATA = {
    { S_MOON, P_HALO, 0 }, { S_MOON, P_MOON, 0 }, { S_HAND, P_HAND, 0 }, { S_POLE, P_DARK, 0 }, { S_CLOTH, P_CLOTH, 0 },
    { S_CLOAK, P_CLOAK, 0 }, { S_STAFF, P_DARK, 0 }, { S_BAND1, P_BAND, 0 }, { S_BAND2, P_BAND, 0 }, { S_TAIL1, P_DARK, 0 }, { S_TAIL2, P_DARK, 0 },
    { S_SAGE, P_RIM, 0 }, { S_SAGE, P_DARK, 14 },       /* (the light on his edge: himself, a little lower right, over himself in gold) */
    { S_CROWN, P_BAND, 0 }, { S_BELT, P_BAND, 0 }, { S_CUFF1, P_BAND, 0 }, { S_CUFF2, P_BAND, 0 }, { S_ROCK, P_DARK, 0 },
};
/* where the hairs he plucks come down: x from the middle, the ground there */
static int16_t const ledges[4][2] = { { -104, 85 }, { 156, 105 }, { -145, 117 }, { -66, 113 } };

static uint8_t lit;                      /* the light in the row being made */
static uint16_t colour(int c) { return c < P_LIGHTS ? lights[lit][c] : fixed[c - P_LIGHTS]; }
/* the row y's place in the wave: below 0 it is past, 0 to 2 its edge */
static int wave(int y) { return (y < 72 ? 72 - y : y - 72) - 12 * step; }
static uint8_t light_at(int y) { return act == WAVE && wave(y) > 0 ? light_was : light; }

static uint16_t line[DWIDTH] __attribute__((aligned(4)));
typedef uint32_t __attribute__((may_alias)) two_t;
static int8_t cover[DWIDTH + 4] __attribute__((aligned(4)));        /* how much more of each pixel is inside than of the one before it, in sixteenths */

/* row y of a polygon, four lines to a pixel; its place and the length of a point's step in 16ths. Each side counts the pixels right of it in or
   out, by the way it goes; what is counted twice (a feather's bend) is once */
__attribute__((optimize("O2")))
static void polygon(shape_t const *s, int ox, int oy, int unit, int y, int c)
{
    static uint8_t reach[sizeof shapes / sizeof *shapes][2];        /* its first and last row, found once: most rows have few of the shapes */
    uint8_t *const re = reach[s - shapes];
    int const top = 16 * y - oy, w = FR_W;
    int lo = w, hi = 0, in = 0;
    uint8_t const *p = points + 2 * s->at;
    if(!re[1]) {
        re[0] = 255;
        for(int i = 0; i < s->n; i++) { if(p[2 * i + 1] < re[0]) re[0] = p[2 * i + 1]; if(p[2 * i + 1] > re[1]) re[1] = p[2 * i + 1]; }
    }
    if(top + 16 <= re[0] * unit || top > re[1] * unit) return;
    for(int i = 0, j = s->n - 1; i < s->n; j = i++) {
        int y0 = p[2 * j + 1] * unit, y1 = p[2 * i + 1] * unit, x0 = p[2 * j] * unit, x1 = p[2 * i] * unit;
        if((y0 <= top + 2 && y1 <= top + 2) || (y0 > top + 14 && y1 > top + 14)) continue;       /* (not in this row) */
        for(int l = top + 2; l < top + 16; l += 4) {
            if((y0 <= l) == (y1 <= l)) continue;
            int x = (ox + x0 + (l - y0) * (x1 - x0) / (y1 - y0) + 2) >> 2;
            if(x < 0) x = 0;
            if(x >= 4 * w) continue;
            int f = x & 3, whole = 4;
            x >>= 2;
            if(y1 < y0) { f = -f; whole = -4; }
            cover[x] += whole - f;
            cover[x + 1] += f;
            if(x < lo) lo = x;
            if(x > hi) hi = x;
        }
    }
    uint16_t const full = colour(c);
    for(int x = lo; x < w && (in || x <= hi + 1); x++) {
        in += cover[x];
        cover[x] = 0;
        int k = 2 * (in < 0 ? -in : in);
        if(k >= 32) {           /* (all inside: as it is, up to the next side) */
            line[x] = full;
            for(x++; x & 3 && x < w && !cover[x]; x++) line[x] = full;
            if(!(x & 3)) for(; x < w && !*(two_t const *)(cover + x); x += 4) *(two_t *)(line + x) = *(two_t *)(line + x + 2) = full * 0x10001u;
            for(; x < w && !cover[x]; x++) line[x] = full;
            x--;
        }
        else if(k) line[x] = theme_mix32(full, line[x], k);
    }
    cover[w] = 0;
}
/* sixteen bits from x, each so many pixels wide */
static void bits(int row, int x, int wide, uint16_t c)
{
    for(int i = 0; i < 16 * wide; i++, x++) if(row << i / wide & 0x8000 && x >= 0 && x < FR_W) line[x] = c;
}
/* the cloud, twice its size, its middle at x and its top at y0 */
static void cloud(int x, int y0, int y, uint16_t c)
{
    y -= y0;
    if((unsigned)y < 12) bits(sage_cloudlet[y >> 1], x - 16, 2, c);
}
/* one of his hairs as himself, a fifth of his size */
static void monkey(int x, int foot, int y)
{
    polygon(&shapes[AT_SAGE], 16 * x + HAIR_X, 16 * foot + HAIR_Y, 2, y, P_DARK);
}
/* the name in the hand's middle finger, as he once left his; the banner's words; the hairs; the cloud */
static void far_things(int mid, int y)
{
    if((unsigned)(y - 93) < 42) bits(carved[y - 93], mid - 107, 1, colour(P_CARVE));
    if((unsigned)(y - 151) < 40) bits(banner[y - 151], mid + 82, 1, colour(P_GLYPH));
    for(int k = 0; k < (lit == BLAZE ? 4 : hairs); k++) {
        int x = mid + ledges[k][0], foot = ledges[k][1];
        bool last = hair_due && k == hairs - 1;
        if(!last || (act == SMOKE && step > 2)) monkey(x, foot, y);
        if(last && act == SMOKE) for(int j = -1; j < 2; j++) cloud(x + j * 3 * step, foot - 12 - step - (j ? 0 : 2 * step), y, colour(P_BAND));
    }
    if(act == CLOUD) {
        int x = -30 + step * (FR_W + 60) / 33;
        if((y | 4) == 63) bits(0xFFF0, x - 66, 4, colour(P_BAND));
        monkey(x, 58, y);
        cloud(x, 56, y, colour(P_GLYPH));
    }
}

static uint16_t const *make_row(int y);
/* The finished picture, while HOME needs it: a row is only made again when something in it changed. An app that finds no memory gets
   it back (menuanim.c, as the kept frame); without it each row is made each time */
static struct { uint32_t look[DHEIGHT]; uint16_t px[DHEIGHT][DWIDTH]; } *kept;
static int kept_db;
bool sage_afresh;                       /* (the simulator's check of every frame: each row made again) */
int sage_held(void) { return kept ? (int)sizeof *kept : 0; }
void sage_give(void) { free(kept); kept = NULL; }
uint16_t const *sage_row(int y)
{
    if(!kept || !sage_wall || sage_afresh) return make_row(y);
    if(kept_db != FR_DB) { memset(kept->look, 0, sizeof kept->look); kept_db = FR_DB; }
    uint32_t look = sage_look(y + FR_Y);
    if(kept->look[y] != look) { memcpy(kept->px[y], make_row(y), FR_W * 2); kept->look[y] = look; }
    return kept->px[y];
}
__attribute__((optimize("O2")))
static uint16_t const *make_row(int y)
{
    int const w = FR_W, mid = w / 2;
    int k = y < 23 ? 0 : (y - 23) * 64 / (FR_H - 23);
    lit = light_at(y - FR_DB);
    /* the sky, a dither finer than the mix; at night some stars */
    uint16_t const sky[2] = { theme_mix32(skies[lit], C8(0x0A1030), (k + (y & 1)) >> 1), theme_mix32(skies[lit], C8(0x0A1030), (k + (~y & 1)) >> 1) };
    for(int x = 0; x < w; x += 2) { line[x] = sky[0]; line[x + 1] = sky[1]; }
    uint32_t h = (uint32_t)y * 2654435761u;
    if(lit == NIGHT && y < 130 && h >> 24 < 60) line[(h >> 8 & 0xffff) * w >> 16] = C8(0x7C8494);
    y -= FR_DB;             /* (Full Screen: the ground stays at the bottom) */
    for(int i = 0; i < (int)(sizeof shapes / sizeof *shapes); i++) {
        shape_t const *s = &shapes[i];
        int x = 16 * mid + s->ox + s->shift, oy = s->oy + s->shift, unit = s->unit;
        if(!i) { unit++; x -= 16 * 8; oy -= 16 * 8; }
        if(i == AT_FAR) far_things(mid, y);
        if(i == AT_CLOAK && act == GUST) {      /* a wave runs down its rows, strongest half way through */
            static int8_t const sine[8] = { 0, 11, 16, 11, 0, -11, -16, -11 };
            x += sine[(y / 4 - step) & 7] * (step < 12 ? step : 24 - step) / 2;
        }
        polygon(s, x, oy, unit, y, s->c);
    }
    /* his eyes, on the lit app (his head is turned to the left) */
    int e = y - 71 - eye_row;
    if(act != BLINK && (e == 0 || (lit == BLAZE && e == 1))) bits(0xC300, mid - 11 + eye_col, 1, lit == BLAZE ? 0xffff : C8(0xFFC440));
    e = act == WAVE ? wave(y) : 0;
    if(e > 0 && e < 4) for(int x = 0; x < w; x++) line[x] = theme_mix32(C8(0xFFC440), line[x], 24 - 6 * e);
    return line;
}

void sage_set(void)
{
    sage_give();
    presses = 0;
    hairs = code_at = 0;
    act = STILL;
    blaze = sage_wall = hair_due = false;
}
/* (only the rows that change are made again: his eyes are in seven, the rest moves in its own) */
uint32_t sage_look(int y)
{
    if(!sage_wall) return 0;
    y -= FR_Y + FR_DB;
    uint32_t h = 1 + light_at(y) * 2;
    for(int k = 0; k < hairs; k++)      /* (each only where it stands) */
        if((unsigned)(y - ledges[k][1] + 30) < 36) h += (8u << k) + (k == hairs - 1 && hair_due ? 128 : 0);
    if(y >= 71 && y < 76) h += (1 + eye_col + eye_row * 4) << 8;
    if(act == WAVE ? (unsigned)wave(y) < 4 : act && y >= acts[act].y0 && y < acts[act].y1)
        h += (uint32_t)(act * 64 + step) << 16;
    return h;
}

//--- HOME ------------------------------------------------------------------------
static void hour_light(void)
{
    int h = os_rtc_s() / 3600 % 24;
    light = blaze ? BLAZE : h >= 6 && h < 18 ? DAY : NIGHT;
}
void sage_home(int col, int row)
{
    if(!sage_on()) return;
    hour_light();
    if(!sage_wall && act != WAVE) plan_all();
    eye_col = col > 2 ? 2 : (uint8_t)(col ? 1 : 0);
    eye_row = (uint8_t)row;
    sage_wall = true;
    if(!kept && (kept = malloc(sizeof *kept))) memset(kept->look, 0, sizeof kept->look);
}
void sage_opened(void)
{
    flown = false;
    if(sage_on() && hairs < 4) { hairs++; hair_due = anim_on(); }
}
void sage_key(int k)
{
    static uint8_t const code[8] = { K_UP, K_UP, K_DOWN, K_DOWN, K_LEFT, K_RIGHT, K_LEFT, K_RIGHT };
    if(!sage_on()) return;
    hair_due = false;                   /* (no smoke then: it is there) */
    plan_all();
    code_at = k == code[code_at] ? code_at + 1 : k == K_UP ? 1 + (code_at == 2) : 0;
    if(code_at < 8) return;
    code_at = 0;
    blaze = !blaze;
    if(anim_on()) { act = WAVE; step = 0; step_at = cg_ms() + acts[WAVE].ms; light_was = light; }
}
int sage_wait(void)
{
    if(!sage_on() || !sage_wall || !anim_on() || (!act && next_act >= WAVE)) return -1;
    int left = (int)(step_at - cg_ms());
    return left > 1 ? left : 1;
}
bool sage_step(void)
{
    if(sage_wait() < 0 || (int)(step_at - cg_ms()) > 0) return false;
    if(!act) { act = next_act; step = 0; }
    else if(++step >= acts[act].steps) {
        if(act == SMOKE) hair_due = false;
        if(act == CLOUD) flown = true;
        plan();
    }
    if(act) step_at = cg_ms() + acts[act].ms;
    anim_none();
    dupdate();
    return true;
}

//--- Start-up --------------------------------------------------------------------
#define T_STAFF 384                     /* ms: a needle, as long as the screen is wide */
#define T_EYES  880                     /* ... it is two, and they part the dark */
#define T_FLY   1120                    /* his eyes open: a flash */
#define T_END   1216
#define FLY_MS  640                     /* one time in four a cloud comes by */
static bool flies;
static void put(uint16_t *pic, int y) { memcpy(pic + DWIDTH * y + FR_X, sage_row(y - FR_Y), FR_W * 2); }
int sage_start_pic(uint16_t *pic)
{
    act = BLINK;                        /* (his eyes are shut) */
    hour_light();
    for(int y = FR_Y; y < FR_Y + FR_H; y++) put(pic, y);
    act = STILL;
    flies = os_rtc_s() % 4 == 3;
    return T_END + flies * FLY_MS;
}
int sage_start(int ms, uint16_t *out, uint16_t const *pic, int rows[2])
{
    int const cy = DHEIGHT / 2, eye = FR_Y + FR_DB + 71 + eye_row;
    int a = 0, b = DHEIGHT, gap = 0, half = DWIDTH / 2, l = 0;
    if(ms < T_STAFF) half = 6 + ms * ms / 768;
    else if(ms < T_EYES) gap = (ms - T_STAFF) * (ms - T_STAFF) / 1920;
    else if(ms < T_FLY) {
        a = (eye - 3) & ~3; b = a + 8;
        l = ms - T_EYES < 80 ? (ms - T_EYES) / 2 : (T_FLY - 16 - ms) / 4;       /* the flash: as long as his shoulders are wide */
    }
    else {
        if(ms >= T_FLY + flies * FLY_MS || ms & 16) return 0;
        a = (eye - eye_row - 43) & ~3; b = a + 48;
        act = CLOUD; step = (uint8_t)((ms - T_FLY) * 33 / FLY_MS);
    }
    if(ms < T_EYES && gap < cy - 8) { a = (cy - gap - 8) & ~3; b = DHEIGHT - a; }
    for(int y = a; y < b; y++) {
        uint16_t *o = out + DWIDTH * y;
        int d = (y < cy ? cy - 1 - y : y - cy) - gap;       /* rows into the staff's half; below 0: between the two */
        if(ms < T_EYES && d >= 0) {
            memset(o, 0, DWIDTH * 2);
            if(d < 5) for(int x = -half; x < half; x++) {
                bool end = (x < 0 ? -x : x) > half - half / 5;
                o[DWIDTH / 2 + x] = d == 4 ? SAGE_TRIM : end ? C8(0xFFE080) : d < 2 ? C8(0xE0382C) : C8(0x9C1420);
            }
            continue;
        }
        if(ms >= T_EYES) put((uint16_t *)pic, y);       /* (his eyes are open in it from now on) */
        memcpy(o, pic + DWIDTH * y, DWIDTH * 2);
        int n = l >> (y < eye ? eye - y : y - eye);
        if(l > 0) for(int x = -n; x < n; x++) {
            uint16_t *q = o + FR_X + FR_W / 2 - 7 + eye_col + x;
            *q = theme_mix32(C8(0xFFD070), *q, 32 - (x < 0 ? -x : x) * 32 / n);
        }
    }
    act = STILL;
    rows[0] = a; rows[1] = b;
    return 1;
}

//--- Every screen ----------------------------------------------------------------
__attribute__((optimize("O2")))
void sage_over(uint16_t *dst, uint16_t const *src, int x0, int y, seg_t const *s, int n)
{
    static uint8_t const ring[8] = { 0x18, 0x24, 0x42, 0x81, 0x81, 0x42, 0x24, 0x18 };      /* linked rings, 8 x 8 */
    bool const trim = sage_trim(y), wall = sage_wall && !theme_fb_plain;
    uint16_t const *w = NULL;
    for(; n--; s++) {
        if(s->m & ~1) continue;
        int i = s->a;
        if(s->m) {              /* off every letter and icon */
            int const links = trim ? 255 : ring[(y - FR_Y) & 7];
            int end = y < FR_Y + 24 && !trim ? FR_X + FR_W - 40 - x0 : DWIDTH;     /* (none where the busy ring turns) */
            if(end > s->b) end = s->b;
            for(; i < end; i++)
                if(links >> ((x0 + i - FR_X) & 7) & 1 && !(src[i] | (i > s->a ? src[i - 1] : 0) | (i < s->b - 1 ? src[i + 1] : 0))) dst[i] = trim ? SAGE_TRIM : SAGE_MAIL;
            continue;
        }
        if(wall && !w) w = sage_row(y - FR_Y) + x0 - FR_X;
        if(!wall) {
            if(trim) for(; i < s->b; i++) if(src[i] == TH_T_SEL) dst[i] = SAGE_TRIM;
            continue;
        }
        bool const two = !(((uintptr_t)dst | (uintptr_t)src | (uintptr_t)w) & 3);      /* most of it is empty page: two pixels at once */
        for(; i < s->b; i++) {
            if(two && !(i & 1)) {
                while(i + 1 < s->b && *(two_t const *)(src + i) == 0xffffffff) { *(two_t *)(dst + i) = *(two_t const *)(w + i); i += 2; }
                if(i >= s->b) break;
            }
            int const c = src[i], g = c >> 11;
            if(c == 0xffff) dst[i] = w[i];
            else if(!c) continue;
            else if(trim && c == TH_T_SEL) dst[i] = SAGE_TRIM;
            else if(g == (c >> 6 & 31) && g == (c & 31) && !(i && src[i - 1] == TH_T_SEL)) dst[i] = theme_mix32(theme_pal(theme_cur)->ink, w[i], 32 - g);     /* half ink: a letter's edge (and not a lit box's) */
        }
    }
}
void sage_press(void) { presses++; }
/* seventy-two changes: another form each 72 keys */
sage_form_t const *sage_form(void) { return &forms[presses / 72 % (sizeof forms / sizeof *forms)]; }
char const *sage_line(void)
{
    static char const *const says[] = { "Equal to Heaven", "Hello, Destined One", "72 changes, 1 staff", "108,000 li a leap", "Only 500 years late" };
    return says[os_rtc_s() % 5];
}
