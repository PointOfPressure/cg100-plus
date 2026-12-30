/* V200ANIM: offstyle.h. The pictures are drawn a few rows a step while the calculator waits (offfx.c). */
#include "os.h"
#include "settings.h"
#include "theme.h"
#include "boot.h"
#include "owner.h"
#include "offstyle.h"
#include "osfont.h"
#include "greatsage.h"
#include "inflate.h"
#include <stdlib.h>
#include <string.h>

#define W DWIDTH
#define H DHEIGHT
#define ROWS 4                          /* a step */
int file_read(char const *name, void *buf, int max);
int file_size(char const *name);

/* V210OFF: the theme's own colour, as light: its lit row's, or, where that is black or a grey, its icons'. The brightest
   channel is full. (Its "accent" is a blue in every theme) */
void off_tint(uint8_t c[3])
{
    palette_t const *p = theme_pal(theme_cur);
    uint16_t const from[2] = { p->sel, p->ic1 };
    int v[3] = { 0 }, top = 0;
    for(int k = 0; k < 2; k++) {
        v[0] = (from[k] >> 11) * 255 / 31; v[1] = (from[k] >> 5 & 63) * 255 / 63; v[2] = (from[k] & 31) * 255 / 31;
        int low = 255;
        top = 1;
        for(int i = 0; i < 3; i++) { if(v[i] > top) top = v[i]; if(v[i] < low) low = v[i]; }
        if(top - low > 40) break;
    }
    for(int i = 0; i < 3; i++) c[i] = (uint8_t)(v[i] * 255 / top);
    if(c[2] == 255 && c[1] < 96) c[1] = 96;             /* (pure blue is too dark to glow) */
}

/* ---- Your Own: a file made by tools/mkanim.py. All numbers big-endian:
     "CGAN", u8 1, u8 0, u16 width, u16 height, u16 frames, u16 ms a frame, u16 0, u32 bytes in all
     then each frame: u32 its bytes, and words: 2 bits what (0 pixels as they are, 1 one colour, 2 as the frame before)
     and 14 bits how many pixels, then the pixels or the colour; in all width x height of them.
   It is looked at from end to end before it is used: afterwards the drawing trusts it. */
#define OWN_HEAD 20
static int be16(uint8_t const *p) { return p[0] << 8 | p[1]; }
static uint32_t be32(uint8_t const *p) { return (uint32_t)p[0] << 24 | p[1] << 16 | p[2] << 8 | p[3]; }

int own_check(uint8_t const *d, int n)
{
    if(n > OWN_MAX) return 3;
    if(n < OWN_HEAD || memcmp(d, "CGAN", 4) || d[4] != 1 || be32(d + 16) != (uint32_t)n) return 2;
    int w = be16(d + 6), h = be16(d + 8), frames = be16(d + 10), per = be16(d + 12), at = OWN_HEAD;
    if(w < 1 || h < 1 || !frames || per < 10) return 2;
    if(w > W || h > H) return 3;
    if(frames * per > OWN_MS) return 4;
    for(int f = 0; f < frames; f++) {
        if(n - at < 4) return 2;
        uint32_t len = be32(d + at);
        at += 4;
        if(len & 1 || len > (uint32_t)(n - at)) return 2;
        int end = at + (int)len, left = w * h;
        while(at < end) {
            int v = be16(d + at), what = v >> 14, k = v & 0x3fff;
            at += 2;
            if(!k || k > left || what == 3) return 2;
            left -= k;
            int more = what == 0 ? 2 * k : what == 1 ? 2 : 0;
            if(more > end - at) return 2;
            at += more;
        }
        if(left) return 2;
    }
    return at == n ? 0 : 2;
}
char const *own_error(int e)
{
    static char const *const t[] = { "", "No file", "File damaged", "File too big", "Longer than 2 seconds" };
    return t[e >= 0 && e < 5 ? e : 2];
}

typedef struct { uint8_t *d; int n, w, h, frames, per, at, k; } own_t;     /* at: frame k's place in d */
static own_t own_off, own_start;
/* (also found next to the My files folder: where a file dropped on the calculator lands) */
static char const *own_where(char const *name)
{
    char const *top = strrchr(name, '\\') + 1;
    return file_size(name) <= 0 && file_size(top) > 0 ? top : name;
}
static void own_free(own_t *o) { free(o->d); memset(o, 0, sizeof *o); }
static int own_load(own_t *o, char const *name)
{
    own_free(o);
    name = own_where(name);
    int n = file_size(name), e;
    if(n <= 0) return 1;
    if(n > OWN_MAX) return 3;
    if(!(o->d = malloc(n))) return 3;
    e = file_read(name, o->d, n) == n ? own_check(o->d, n) : 2;
    if(e) { own_free(o); return e; }
    o->n = n;
    o->w = be16(o->d + 6); o->h = be16(o->d + 8); o->frames = be16(o->d + 10); o->per = be16(o->d + 12);
    o->at = OWN_HEAD;
    return 0;
}
int own_find(char const *name)
{
    own_t o = { 0 };
    int e = own_load(&o, name);
    own_free(&o);
    return e;
}
static void own_rewind(own_t *o) { o->at = OWN_HEAD; o->k = 0; }
/* the next frame into pic, over the one before */
__attribute__((optimize("O2")))
static void own_next(own_t *o, uint16_t *pic)
{
    uint8_t const *p = o->d + o->at + 4, *end = p + be32(p - 4);
    uint16_t *row = pic + (H - o->h) / 2 * W + (W - o->w) / 2, *q = row, *e = row + o->w;
    while(p < end) {
        int v = be16(p), what = v >> 14, k = v & 0x3fff;
        p += 2;
        uint16_t c = what == 1 ? (uint16_t)be16(p) : 0;
        if(what == 1) p += 2;
        while(k > 0) {
            int n = e - q < k ? (int)(e - q) : k;
            k -= n;
            if(what == 2) q += n;
            else if(what == 1) while(n-- > 0) *q++ = c;
            else for(; n > 0; n--, p += 2) *q++ = (uint16_t)be16(p);
            if(q == e) { row += W; q = row; e = row + o->w; }
        }
    }
    o->at = (int)(end - o->d);
    o->k++;
}

/* ---- what is chosen */
bool off_name_set(void)
{
    char t[2][OWNER_MAX];
    owner_read(t[0], t[1]);
    for(int i = 0; i < 2; i++) for(char const *s = t[i]; *s; s++) if(*s != ' ') return true;
    return false;
}
static int8_t own_bad;                  /* 1: the file is not right: CG100+'s, until something changes */
static int name_there = -1;             /* (asked once: owner_changed asks again) */
void off_styles_changed(void) { own_bad = 0; name_there = -1; own_free(&own_off); }
int off_style(void)
{
    int s = set_v[SI_OFFANIM];
    if(s >= ST_COUNT || s == ST_GONE1 || s == ST_GONE2) return ST_CG;
    if(s == ST_NAME) {
        if(name_there < 0) name_there = off_name_set();
        if(!name_there) return ST_CG;
    }
    if(s == ST_OWN && own_bad) return ST_CG;
    return s;
}
bool off_moves(void) { int s = off_style(); return s != ST_OFF && s != ST_CASIO; }
int off_fx(void) { return off_moves() && set_v[SI_OFFFX] == FX_FADE ? FX_FADE : FX_CRT; }
/* the theme's colour is in it: 0x1000000 and the colour, else 0 */
static uint32_t tint_of(int s, int fx)
{
    if(s < ST_SCREEN || (s != ST_NAME && fx == FX_FADE)) return 0;      /* (Off, CG100+, Casio) */
    uint8_t c[3];
    off_tint(c);
    return 1u << 24 | (uint32_t)c[0] << 16 | c[1] << 8 | c[2];
}
bool off_tinted(void) { return tint_of(off_style(), off_fx()) != 0; }
/* (asked at every wake-up: the style once) */
uint32_t off_key(void)
{
    int s = off_style(), fx = set_v[SI_OFFFX] == FX_FADE ? FX_FADE : FX_CRT;
    return tint_of(s, fx) ^ (uint32_t)(s | fx << 4 | 1 << 7) << 24;
}

/* what the picture is made of, in a word (the OS hook's file keeps it, oshook.c): the style, the effect and the theme's
   colours, the name, the file */
static uint32_t sum(uint32_t h, void const *p, int n)
{
    for(int i = 0; i < n; i++) h = (h ^ ((uint8_t const *)p)[i]) * 0x01000193;
    return h;
}
uint32_t off_sum(void)
{
    int s = off_style();
    uint32_t h = (0x811C9DC5u ^ (uint32_t)(s | off_fx() << 4)) * 0x01000193, c = tint_of(s, off_fx());
    h = sum(h, &c, sizeof c);
    if(s == ST_CG || s == ST_NAME) {
        char t[2][OWNER_MAX];
        memset(t, 0, sizeof t);
        owner_read(t[0], t[1]);
        for(int i = 0; i < 2; i++) h = sum(h, t[i], (int)strlen(t[i]) + 1);
    }
    if(s == ST_OWN) {
        /* (its size and its start: a file is not read whole at every start for this) */
        uint8_t b[1024];
        char const *name = own_where(OWN_OFF);
        int n = file_size(name), k = file_read(name, b, sizeof b);
        h = sum(h ^ (uint32_t)n, b, k > 0 ? k : 0);
    }
    return h;
}

/* ---- as an effect of offfx.c: the picture (or the file's frames), then the effect */
#ifdef M2_HOST
static uint16_t *cached(uint16_t const *p) { return (uint16_t *)p; }
static void uncache(uint16_t const *p) { (void)p; }
#else
static uint16_t *cached(uint16_t const *p) { return (uint16_t *)(((uint32_t)p & 0x1fffffff) | 0x80000000); }
/* what the cache still has of a frame written past it: dropped */
static void uncache(uint16_t const *p)
{
    uint32_t a = (uint32_t)cached(p);
    for(uint32_t l = a; l < a + W * H * 2; l += 32) __asm__ volatile("ocbp @%0" :: "r"(l) : "memory");
}
#endif

static uint16_t const *pic;             /* what goes to black */
static uint16_t const *pic_row(int y) { return pic + y * W; }
static int lit0, lit1;
#define LIVE_HOLD 112                   /* Your Screen stands so long: several frames are ready before the first one goes out */
static bool dirty;                      /* the first picture has been drawn over (a file's frames) */

static bool gen_prep(uint16_t *first, int step);
static bool gen_begin(uint16_t const *first);
static int gen_frame(int ms, uint16_t *out, int rows[2]);
static void gen_end(void) { off_end(); boot_still_drop(); }
static off_effect_t gen = { "style", 0, 0, false, gen_prep, gen_begin, gen_frame, gen_end };

/* how long a picture takes to go */
static int fx_len(int fx) { return fx == FX_CRT ? OFF_MS - OFF_HOLD_MS : FADE_MS; }

off_effect_t const *off_chosen(void)
{
    if(!os_off_anim()) return NULL;
    int s = off_style(), e = off_fx();
    if((s == ST_CG || s == ST_NAME) && e == FX_CRT) return &off_crt;
    gen.live = s == ST_SCREEN;
    return &gen;
}

static bool gen_prep(uint16_t *first, int step)
{
    int s = off_style();
    if(step == 0) {
        if(off_fx() == FX_CRT) tube_ahead(); else off_end();
        dirty = false;
        gen.hold = s == ST_SCREEN ? off_fx() == FX_CRT ? LIVE_HOLD : 0 : OFF_HOLD_MS;
        gen.ms = gen.hold + fx_len(off_fx());
        if(s == ST_OWN) {
            if(own_load(&own_off, OWN_OFF)) { own_bad = 1; return false; }     /* (off_key is another now: CG100+'s is made) */
            own_next(&own_off, first);
            if(own_off.frames > 1) gen.hold = (own_off.frames * own_off.per + OFF_FRAME_MS - 1) / OFF_FRAME_MS * OFF_FRAME_MS;
            gen.ms = gen.hold + fx_len(off_fx());
        }
        return s != ST_SCREEN && s != ST_OWN;
    }
    return boot_still_step(first, step - 1, s == ST_NAME);
}

static bool pic_tube(void)
{
    uint8_t c[3];
    off_tint(c);
    return tube_begin(pic_row, c, NULL, 0);
}
static bool gen_begin(uint16_t const *first)
{
    if(gen.live) {
        if(!theme_make_ready()) return false;
        pic = cached(theme_ready_frame());
    }
    else { uncache(first); pic = cached(first); }
    lit0 = 0; lit1 = H;
    return off_fx() == FX_FADE || pic_tube();
}

/* Fade's moment t into out */
static int fade_frame(int t, uint16_t *out, int rows[2])
{
    if(t >= FADE_MS && lit1 == lit0) { rows[0] = rows[1] = 0; return 0; }
    for(int y = 0; y < H; y++) fade_row(t, y, out + y * W, pic + y * W);
    lit0 = lit1 = 0;
    if(t < FADE_MS) lit1 = H;
    rows[0] = 0; rows[1] = H;
    return 1;
}

/* a file's frames up to the one of the moment ms; false: the same one still */
static bool own_to(own_t *o, int ms, uint16_t *p)
{
    int k = ms / o->per + 1;
    if(k > o->frames) k = o->frames;
    if(k <= o->k) return false;
    while(o->k < k) own_next(o, p);
    return true;
}

static int gen_frame(int ms, uint16_t *out, int rows[2])
{
    rows[0] = rows[1] = 0;
    if(own_off.d && !gen.live && off_style() == ST_OWN && own_off.k < own_off.frames) {
        dirty = true;
        bool more = own_to(&own_off, ms, (uint16_t *)pic);
        if(own_off.k == own_off.frames && off_fx() == FX_CRT) pic_tube();      /* (its last frame is what closes) */
        if(ms < gen.hold) {
            if(!more) return 0;
            memcpy(out, pic, W * H * 2);
            rows[1] = H;
            return 1;
        }
    }
    if(ms < gen.hold) return 0;
    ms -= gen.hold;
    return off_fx() == FX_FADE ? fade_frame(ms, out, rows) : off_frame(ms + OFF_HOLD_MS, out, rows);
}
/* after it has played (or was stopped): is the first picture still there? */
bool off_first_whole(void)
{
    if(dirty) own_rewind(&own_off);
    return !dirty;
}

/* ---- the picture that goes to black, for the OS hook (oshook.c): the first one, or a file's last frame */
static uint16_t *goes;                  /* the file's frames so far */
static own_t goes_own;
static bool goes_wait;
void off_goes_done(void) { free(goes); goes = NULL; own_free(&goes_own); }
bool off_goes_wait(void) { return goes_wait; }
uint16_t const *off_goes(bool first)
{
    goes_wait = true;
    if(off_style() != ST_OWN) {
        if(off_prep_due()) { off_prep_step(); return NULL; }
        goes_wait = false;
        return off_picture();
    }
    if(first && !goes) {
        goes = calloc(W * H, 2);
        if(!goes || own_load(&goes_own, OWN_OFF)) { off_goes_done(); goes_wait = false; return NULL; }
    }
    if(goes && goes_own.k < goes_own.frames) { own_next(&goes_own, goes); return NULL; }
    goes_wait = false;
    return goes;
}

/* ---- Start-up Animation */
#define SU_DOT  80                      /* the dot: four times as fast as it goes out */
#define SU_AHEAD 96                     /* CG100+'s picture opens in frames of 35 ms: so far ahead when it starts */
#define SU_HOLD 192                     /* CG100+'s mark stands */
#define SU_MIX  112                     /* then the screen comes through it */
#define SU_TUBE (SU_DOT + OFF_SHRINK_MS + OFF_BEAT_MS + OFF_SQUASH_MS)
bool start_due;
static uint16_t const *su_f;            /* the first screen */
static int su_kind, su_ms, sage_ms;
static uint16_t *su_first;
bool start_anim_on(void) { return os_extras && set_v[SI_STARTANIM] && set_v[SI_STARTANIM] < SU_COUNT && set_v[SI_POWERMODE] != 0
    && (set_v[SI_STARTANIM] != SU_SAGE || sage_on()); }

static bool su_prep(uint16_t *first, int step) { (void)first; (void)step; return false; }
static bool su_begin(uint16_t const *first)
{
    (void)first;
    pic = su_kind == SU_CG || su_kind == SU_OWN || su_kind == SU_SAGE ? cached(su_first) : cached(su_f);
    lit0 = lit1 = 0;
    if(su_kind == SU_CG && !off_begin(pic)) return false;
    if(su_kind == SU_CRT && !pic_tube()) return false;
    if(su_kind == SU_CG || su_kind == SU_CRT) off_backwards();
    return true;
}
void anim_mix(uint16_t *d, uint16_t const *a, uint16_t const *b, int k);       /* menuanim.c: a row, k eighths of b */
static int mix_at(int t, int len, uint16_t *out, int rows[2])
{
    int k = 1 + t * 7 / len;
    if(k > 7) k = 7;
    uint16_t const *f = cached(su_f);
    for(int y = 0; y < H; y++) anim_mix(out + y * W, pic + y * W, f + y * W, k);
    rows[0] = 0; rows[1] = H;
    return 1;
}
static int su_frame(int ms, uint16_t *out, int rows[2])
{
    rows[0] = rows[1] = 0;
    if(ms >= su_ms) return 0;           /* (the screen itself is next) */
    if(su_kind == SU_OWN) {
        int len = own_start.frames * own_start.per;
        if(ms >= len) return mix_at(ms - len, SU_MIX, out, rows);
        if(!own_to(&own_start, ms, (uint16_t *)pic)) return 0;
        memcpy(out, pic, W * H * 2);
        rows[1] = H;
        return 1;
    }
    if(su_kind == SU_SAGE) return ms < sage_ms ? sage_start(ms, out, pic, rows) : mix_at(ms - sage_ms, SU_MIX, out, rows);
    if(su_kind == SU_FADE) return fade_frame(FADE_MS - ms, out, rows);
    if(ms < SU_TUBE) {
        /* the tube backwards: the dot, the line, the picture opens */
        int t = SU_TUBE - ms, dot = t - (SU_TUBE - SU_DOT);
        return off_frame(dot > 0 ? OFF_MS - OFF_DOT_MS + dot * (OFF_DOT_MS / SU_DOT) : OFF_HOLD_MS + t - 1, out, rows);
    }
    ms -= SU_TUBE;
    if(ms < SU_HOLD) {                  /* open: the mark itself, once */
        if(ms >= OFF_FRAME_MS) return 0;
        memcpy(out, pic, W * H * 2);
        rows[1] = H;
        return 1;
    }
    return mix_at(ms - SU_HOLD, SU_MIX, out, rows);
}
static off_effect_t su = { "start", 0, 0, false, su_prep, su_begin, su_frame, gen_end };

off_effect_t const *start_effect(uint16_t const *f)
{
    if(!start_anim_on()) return NULL;
    su_kind = set_v[SI_STARTANIM];
    if(su_kind != SU_FADE) off_prep_again();    /* (the tube and its colour are the off's too) */
    su_f = f;
    /* V200CRASH: before the frame buffers take the free RAM (su_begin was refused it) */
    if(su_kind == SU_CG || su_kind == SU_CRT) { if(!tube_ahead()) su_kind = SU_FADE; }
    if(su_kind == SU_OWN || su_kind == SU_CG || su_kind == SU_SAGE) {
        if(su_kind == SU_OWN && !own_start.d && own_load(&own_start, OWN_START)) su_kind = tube_ahead() ? SU_CG : SU_FADE;
        if(su_kind == SU_FADE) {}
        else if(!(su_first = off_first_frame())) su_kind = SU_FADE;
        else {
            memset(su_first, 0, W * H * 2);
            if(su_kind == SU_CG) {
                free((void *)boot_owner);       /* (no name on it; the off makes its own again) */
                boot_owner = NULL;
                for(int i = 0; boot_still_step(su_first, i, false); i++) {}
            }
            else if(su_kind == SU_SAGE) sage_ms = sage_start_pic(su_first);
            else own_rewind(&own_start);
            uncache(su_first);
        }
    }
    su_ms = su_kind == SU_OWN ? own_start.frames * own_start.per + SU_MIX : su_kind == SU_SAGE ? sage_ms + SU_MIX
          : su_kind == SU_CG ? SU_TUBE + SU_HOLD + SU_MIX
          : su_kind == SU_CRT ? SU_TUBE : FADE_MS;
    su.ms = su_ms;
    su.hold = su_kind == SU_CG ? SU_AHEAD : 0;
    return &su;
}
void start_changed(void) { own_free(&own_start); }
