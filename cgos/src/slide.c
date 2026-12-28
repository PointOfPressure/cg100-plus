/* V210GLIDE: a row whose text is cut shows all of it when somebody stands on it: it slides (Sayer, 27 Dec: "it should show full the line
   and just scroll, fast-ish so u see the full line").

   As the typing cursor's glide (caret.c), it is only on the way to the panel: VRAM has the row as it was drawn, cut, so no screen knows of
   it, and a list costs what it did. row_fit (osfont.c) says which text of the frame is cut and lit. Its line is drawn once, when its time
   comes, into a picture as long as the line; a step sends the row's own strip out of it. The steps are time-outs of the key wait: a key is
   seen as soon as without them, puts the strip back (a millisecond) and is handled. While a key repeats nothing begins.

   0.4 s, then to the left in even steps, 1 s at the end, back at once; three times, then it rests. A title once. One line at a time: the
   title, then the name and the line under it take turns (Sayer, 27 Dec: "two scrolling at once is a bit weird"). With Selector Animation off
   (or the power saver) it goes in jumps, a second each. */
#include "os.h"
#include "theme.h"
#include "math2d.h"
#include "menuanim.h"
#include "caret.h"
#include "slide.h"
#include <stdlib.h>
#include <string.h>

#define FIRST_MS 400                    /* before it goes */
#define STAY_MS 1000                    /* at the end */
#define STEP_MS 16                      /* the clock's tick: a step a frame */
#define STEP_PX 2                       /* 125 pixels a second */
#define OVERLAP 40                      /* a jump leaves this much of what was there */
#define ROUNDS 3

typedef struct {
    int16_t x, y, w, h;
    int16_t all, from;                  /* the whole line's width; what is left out in front of it at rest */
    int16_t off;
    osfont_t font;
    uint16_t ink;
    void (*draw)(int x, int y, char const *s);
    uint16_t *pic;                      /* all x h, in VRAM's colours */
    uint32_t at;                        /* the next step */
    uint8_t phase, round, rounds;
    bool fresh, on, timed, shown;       /* drawn, not sent yet; on the panel; at is set; the panel's strip is not VRAM's */
    char s[424];
} line_t;
enum { WAITS, GOES, STAYS };
static line_t lines[ROW_TITLE];          /* the lit row, its second line, the title */
#define TITLE (&lines[ROW_TITLE - 1])
static char title_was[24];
#define EACH(l) for(line_t *l = lines; l < lines + ROW_TITLE; l++)
#ifdef M2_HOST
bool slide_making;
#endif

static void drop(line_t *l) { free(l->pic); l->pic = NULL; l->on = false; }

void slide_line(int x, int y, osfont_t f, uint16_t c, char const *s, int w, int from, int how, void (*draw)(int x, int y, char const *s))
{
    line_t *l = how ? &lines[how - 1] : NULL;
    int const h = os_text_height(f), all = os_text_raw_width(f, s) + (draw ? 4 : 0);       /* (a word in bold is a pixel wider) */
    if(!os_extras || !l || x < 0 || y < 0 || x + w > DWIDTH || y + h > DHEIGHT || w < 16 || all <= w || strlen(s) >= sizeof l->s) return;
    drop(l);
    l->x = (int16_t)x; l->y = (int16_t)y; l->w = (int16_t)w; l->h = (int16_t)h;
    l->all = (int16_t)all;
    l->from = (int16_t)(from > all - w ? all - w : from);
    l->font = f;
    l->ink = c;
    l->draw = draw;
    l->rounds = how == ROW_TITLE ? 1 : ROUNDS;
    strcpy(l->s, s);
    l->fresh = true;
}

void slide_clear(void) { EACH(l) l->fresh = false; }

void slide_again(void) { EACH(l) if(l->on) l->fresh = true; }

static void show(line_t *l, int off);
void slide_sent(int x0, int y0, int x1, int y1)
{
    EACH(l) {
        bool const title = l == TITLE, over = l->y <= y1 && l->y + l->h > y0 && l->x <= x1 && l->x + l->w > x0;
        /* (a piece of it, the clock say: the rest is as drawn too) */
        if(over && l->shown && (l->x < x0 || l->x + l->w - 1 > x1 || l->y < y0 || l->y + l->h - 1 > y1)) show(l, -1);
        if(!l->fresh) {
            if(over) { drop(l); l->shown = false; if(title) *title_was = 0; }
            continue;
        }
        l->fresh = l->timed = l->shown = false;
        l->phase = WAITS;
        l->round = 0;
        l->on = true;
        if(!title) continue;
        /* the page is drawn again: it is the title it was, but for what stands before or after it (not saved, a page's number) */
        char const *s = l->s + (*l->s == '*');
        if(!strncmp(s, title_was, sizeof title_was - 1)) l->on = false;
        else strncpy(title_was, s, sizeof title_was - 1);   /* (its last byte stays 0) */
    }
}
bool slide_out(void) { EACH(l) if(l->shown) return true; return false; }

/* The line's picture: drawn in VRAM at its own rows, a screen's width at a time, and VRAM as it was after it */
static __attribute__((noinline)) bool slide_picture(line_t *l)
{
    int const y0 = l->y < 2 ? 0 : l->y - 2, y1 = l->y + l->h + 2 > DHEIGHT ? DHEIGHT : l->y + l->h + 2;     /* (2: an accent over a capital) */
    size_t const n = (size_t)(y1 - y0) * DWIDTH * 2;
    uint16_t *keep = malloc(n), *vram = gint_vram + DWIDTH * y0;
    l->pic = malloc((size_t)l->all * l->h * 2);
    if(!keep || !l->pic) { free(keep); free(l->pic); l->pic = NULL; return false; }
    panel_done();
    memcpy(keep, vram, n);
    /* what the letters stand on: the colour of more than half of it (a lit row's has the theme's tag by now) */
    uint16_t bg = 0;
    int votes = 0;
    for(int r = 0; r < l->h; r++) for(int c = 0; c < l->w; c++) {
        uint16_t const v = gint_vram[DWIDTH * (l->y + r) + l->x + c];
        if(!votes) bg = v;
        votes += v == bg ? 1 : -1;
    }
    uint16_t const ink = bg == TH_T_SEL ? TH_T_SEL_INK : bg == TH_T_BLK ? TH_T_BLK_INK : OS_WHITE;
#ifdef M2_HOST
    slide_making = true;
#endif
    for(int at = 0; at < l->all; at += l->w) {
        int const w = l->all - at < l->w ? l->all - at : l->w;
        for(int r = 0; r < l->h; r++) for(int c = 0; c < l->w; c++) gint_vram[DWIDTH * (l->y + r) + l->x + c] = bg;
        if(l->draw) l->draw(l->x - at, l->y, l->s);
        else os_text_raw(l->x - at, l->y, l->font, l->ink, l->s);
        for(int r = 0; r < l->h; r++) {
            uint16_t const *v = gint_vram + DWIDTH * (l->y + r) + l->x;
            uint16_t *p = l->pic + l->all * r + at;
            for(int c = 0; c < w; c++) p[c] = v[c] == OS_WHITE ? ink : v[c];
        }
    }
#ifdef M2_HOST
    slide_making = false;
#endif
    memcpy(vram, keep, n);
    free(keep);
    return true;
}

/* the strip on the panel: the line from off on; -1: as the screen has it */
static void show(line_t *l, int off)
{
    static uint16_t px[DWIDTH] __attribute__((aligned(4)));
    panel_done();
    anim_begin(l->x, l->y, l->x + l->w - 1, l->y + l->h - 1);
    for(int r = 0; r < l->h; r++) {
        int const y = l->y + r;
        uint16_t const *s = off < 0 ? gint_vram + DWIDTH * y + l->x : l->pic + l->all * r + off;
        if(theme_cur) theme_row(px, s, l->x, l->w, y);
        else memcpy(px, s, (size_t)l->w * 2);
        anim_put(px, l->w);
        anim_keep_box(l->x, y, l->x + l->w - 1, y, px, 0);
    }
    anim_end();
    l->shown = off >= 0;
#ifdef M2_HOST
    if(slide_shown) slide_shown(l->x, l->y, l->w, l->h, off, l->all - l->w);
#endif
}

void slide_key(void)
{
    EACH(l) {
        if(l->shown) show(l, -1);
        free(l->pic);
        l->pic = NULL;
        l->timed = false;
        l->phase = WAITS;
        l->round = 0;
        if(l == TITLE) l->on = false;       /* (a title: when the page opens, not after a key) */
    }
}

static int first_ms(void) { return anim_glides() ? FIRST_MS : STAY_MS; }
/* whose turn it is: the one on its way, else the title, else the one that went the least often */
static line_t *turn(void)
{
    line_t *t = NULL;
    EACH(l) {
        if(!l->on) continue;
        if(l->phase != WAITS) return l;
        if(!t || l == TITLE || l->round < t->round) t = l;
    }
    return t;
}
int slide_next(void)
{
    line_t *l = turn();
    if(!l) return -1;
    uint32_t const now = cg_ms();
    if(!l->timed) { l->timed = true; l->at = now + (uint32_t)first_ms(); }
    int const left = (int)(l->at - now);
    return left < 0 ? 0 : left;
}
void slide_step(void)
{
    uint32_t const now = cg_ms();
    line_t *l = turn();
    if(!l || !l->timed || (int)(l->at - now) > 0) return;
    if(l->phase == WAITS && key_repeat_left() >= 0) { l->at = now + 50; return; }     /* an arrow is held: it is on its way */
    int const end = l->all - l->w;
    if(l->phase == STAYS) {
        l->phase = WAITS;
        bool const again = ++l->round < l->rounds;
        show(l, again && l->from ? 0 : -1);         /* (the second time from its beginning, whatever was shown of it) */
        if(!again) drop(l);
        l->timed = false;
        if((l = turn())) { l->timed = true; l->at = now + (uint32_t)first_ms(); }
        return;
    }
    if(l->phase == WAITS) {
        if(!l->pic && !slide_picture(l)) { l->on = false; return; }
        l->off = l->round ? 0 : l->from;
        l->phase = GOES;
        l->at = now;
    }
    if(anim_glides()) {
        l->off = (int16_t)(l->off + STEP_PX);
        l->at += STEP_MS;
        if((int)(now - l->at) > STEP_MS) l->at = now + STEP_MS;     /* (something took longer: on from here, no jump) */
    }
    else {
        l->off = (int16_t)(l->off + (l->w > 2 * OVERLAP ? l->w - OVERLAP : l->w));
        l->at = now + STAY_MS;
    }
    if(l->off >= end) { l->off = (int16_t)end; l->phase = STAYS; l->at = now + STAY_MS; }
    show(l, l->off);
}
