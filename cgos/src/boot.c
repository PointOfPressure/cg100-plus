/* BOOT1/BOOT3: the mark at rest, and CG100+'s power-off.

   The mark (Sayer, 8 Dec: "a custom 3d cg100+ boot screen that looks super
   high quality and clean"): the C of the Casio Unlocked mark, a solid
   extruded in 3D, face-on, lit from the upper left, a soft red glow behind it,
   scanlines on its face; the wordmark "CG100+" (white, the + red) beside it.
   BOOT1 turned it in as a boot screen; BOOT3 (Sayer, 9 Dec: "remove our power
   on screen and only have a power off one") keeps only the picture at rest,
   which the power-off starts from. Drawn live, once, in fixed point (no float,
   no libm, no picture: the shapes are about 3 KB of edges in boot_geom.h,
   tools/mkboot.py):
   - the C: its outline (98 points) at the front and the back, a side wall per
     edge, projected in perspective (the walls the C's place off the middle
     shows). Walls turned away are dropped; the rest are drawn back to front;
   - anti-aliasing: 16 samples a pixel (4 sub-rows, 4 samples each, every
     sample at its own x: 16 levels on every edge). A row's polygons are
     filled into four byte-per-sample rows as ids (even-odd spans), then each
     pixel is resolved: one id (most pixels) is one colour, else the 16 are
     added up. Shared edges leave no seams, since every sample has one owner;
   - shading: Lambert from one light for the walls, the front face per row (a
     slight top-to-bottom fall-off and the scanlines), the glow a separable
     Gaussian;
   - output: an ordered 4x4 dither into RGB565, so the glow has no bands.
   The colours are the brand's (black, white, red #ff1a08) in every theme: the
   picture goes to the panel past the theme's palette.

   The power-off (BOOT3, below boot_still): that picture, held, then an old
   TV's switch-off in red. */
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include "os.h"
#include "boot.h"
#include "boot_geom.h"
#include <stdlib.h>
#ifdef M2_HOST
#include <stdio.h>
#endif

/* V1PWR: where a row is drawn. CG100+ draws into a whole panel (gint_vram,
   off_frame's out); the OS hook (cgos/hook/offhook.c, BOOT_HOOK) has no room
   for one: each row is drawn into one buffer and handed on as it is done
   (boot_row_done), a frame's rows announced first (boot_rows) */
#ifdef BOOT_HOOK
uint16_t *boot_row(int y);
void boot_row_done(int y, uint16_t *row);
void boot_rows(int y0, int y1);
void *boot_hook_alloc(unsigned n);       /* (offhook.c: from the hook's area) */
#define BOOT_ROW(base, y)       boot_row(y)
#define BOOT_ROW_DONE(y, row)   boot_row_done(y, row)
#define BOOT_ROWS(y0, y1)       boot_rows(y0, y1)
#else
#define BOOT_ROW(base, y)       ((base) + (y) * W)
#define BOOT_ROW_DONE(y, row)   ((void)0)
#define BOOT_ROWS(y0, y1)       ((void)0)
#endif

#define W DWIDTH
#define H DHEIGHT
#define CX (W / 2)              /* the panel's middle: the line and the dot */
#define CY (H / 2)
#define MARK_PX 19456           /* the pixels of the still's two boxes (off_boxes) */

/* ---- layout (panel pixels) */
#define MARK_CX   94            /* the C's centre at rest */
#define MARK_CY   112
#define DEPTH     760           /* extrusion, model units (the C is 2048 high) */
#define CAM_D     6400          /* camera to the C's centre at rest */
#define FOCAL     258           /* px: the C's front face ~86 px high at rest */
#define TEXT_X    162           /* wordmark's left end, px (C 104 px + 16 + text 192: centred) */
#define TEXT_BASE 125           /* and its baseline */

/* brand colours */
#define RED_R 255
#define RED_G 26
#define RED_B 8

/* ---- the frame's polygons */
typedef struct { int32_t x0, y0, h, slope; } edge_t;     /* y0 top, 1/64 px; h > 0; slope Q16 */
typedef struct {
    uint16_t e0, n;             /* edges eidx[e0 .. e0+n) */
    uint8_t id, big;            /* big: 1 + its active-edge list (A[]), 0 for a wall (4 edges) */
    int16_t py0, py1, px0, px1; /* pixel box, ends excluded */
    int32_t key;                /* depth: drawn far to near */
} poly_t;
/* a big outline (the C's faces, the letters): its edges sorted by top, and
   those that cross the current row (so a row tests a few, not all 98) */
#define MAXBIG 10
typedef struct { uint16_t next, nact; uint16_t act[40]; } aet_t;

/* V210OFF: the picture "Name" (name_begin) has other letters: a big one, and up to 38 small ones */
#if defined(BOOT_HOOK) || defined(BOOT_NO_PLAY)
#define MAXPT BOOT_MARK_N
#define MAXE  (3 * BOOT_MARK_N + BOOT_TEXT_PTS + 8)
#define MAXEI (6 * BOOT_MARK_N + BOOT_TEXT_PTS + 8)
#define MAXP  (BOOT_MARK_N + 2 + BOOT_TEXT_GLYPHS)
#else
#define WITH_NAME
#define MAXPT 200
/* (V300HEAP: room for as many edges as the picture has: CG100+'s own needs an eighth of the other's, still_room) */
#define OWN_E  (3 * BOOT_MARK_N + BOOT_TEXT_PTS + 8)
#define OWN_EI (6 * BOOT_MARK_N + BOOT_TEXT_PTS + 8)
#define NAME_E  5100
#define NAME_EI 5700
#define MAXE  (sh->most_e)
#define MAXEI (sh->most_ei)
#define MAXP  (MAXPT + 2 + 40)
#endif

/* ids: 0 the background, 1 the front face (shaded per pixel), 2.. flat colours */
#define ID_BG    0
#define ID_FRONT 1
#define ID_PAL   2
#define MAXID    (ID_PAL + MAXP + 2)

/* the shapes: only while the still is drawn (V210OFF: from the heap; they stood in static RAM) */
typedef struct {
#ifdef WITH_NAME
    int most_e, most_ei;
    uint16_t *eidx, *tmp;       /* behind E */
#else
    edge_t E[MAXE];
#endif
    poly_t P[MAXP];
    aet_t A[MAXBIG];
#ifndef WITH_NAME
    uint16_t eidx[MAXEI], tmp[MAXEI];
#endif
    uint8_t order[MAXP];        /* the order they are drawn in */
    /* a flat id: colour premultiplied (r | b << 16, g | bgweight << 16),
       bgweight = 256 - alpha: what is left of the background under it */
    uint32_t pal_rb[MAXID], pal_gw[MAXID];
    uint16_t pal565[MAXID][16];         /* an opaque id's pixel, per dither step */
    int32_t fx[MAXPT], fy[MAXPT], bx[MAXPT], by[MAXPT], fz[MAXPT], bz[MAXPT];
    int16_t fe[MAXPT], be[MAXPT], ce[MAXPT];
    uint8_t sb[4][W * 4 + 4] __attribute__((aligned(4)));       /* a row's samples: four sub-rows of 4 a pixel, an id each */
#ifdef WITH_NAME
    edge_t E[];
#endif
} shapes_t;
static shapes_t *sh;
#define E      (sh->E)
#define P      (sh->P)
#define A      (sh->A)
#define eidx   (sh->eidx)
#define order  (sh->order)
#define pal_rb (sh->pal_rb)
#define pal_gw (sh->pal_gw)
#define pal565 (sh->pal565)
#define sb     (sh->sb)
static int ne, nei, np, nbig, nid;

/* the light's colour: the glow, the beam, the big letter. CG100+'s own is the brand's red; the other pictures have the
   theme's (V210OFF: tint_from) */
typedef struct {
    uint8_t c[3], hot[3], rim[3], glow[3];      /* itself, and the beam's core, rim and glow */
    uint8_t fall[3];            /* how far each channel falls away as the picture closes (Q8) */
    uint8_t main;               /* the channel that is full: past full ... */
    uint8_t white[3];           /* ... the others get so much of it (Q2): it turns white */
} tint_t;
#define RED_TINT { { RED_R, RED_G, RED_B }, { 255, 232, 218 }, { 255, 44, 24 }, { 255, 22, 6 }, { 0, 225, 240 }, 0, { 0, 4, 3 } }
static tint_t const red = RED_TINT;
static tint_t tint = RED_TINT;
static void tint_from(uint8_t const c[3])
{
    if(!c || (c[0] == RED_R && c[1] == RED_G && c[2] == RED_B)) { tint = red; return; }
    for(int i = 0; i < 3; i++) {
        int v = c[i], w = 255 - v;
        tint.c[i] = (uint8_t)v;
        tint.hot[i] = (uint8_t)(255 - (w * 31 >> 8));
        tint.rim[i] = (uint8_t)(v + (w * 18 >> 8));
        tint.glow[i] = (uint8_t)(v - (v * w >> 11));
        tint.fall[i] = (uint8_t)(w * 250 >> 8);
    }
    int m = tint.main = c[0] == 255 ? 0 : c[1] == 255 ? 1 : 2;
    tint.white[0] = !m ? 0 : m == 1 ? 4 : 3;
    tint.white[1] = m == 1 ? 0 : 4;
    tint.white[2] = m == 2 ? 0 : 3;
}
static int mark_cx = MARK_CX;           /* the big letter's middle: the glow's */

static uint8_t const bayer[4][4] = { {0, 8, 2, 10}, {12, 4, 14, 6}, {3, 11, 1, 9}, {15, 7, 13, 5} };

/* r, g, b: 16 x 8-bit (0..4080); d: the dither step */
static inline uint16_t out565(int r, int g, int b, int d)
{
    int r5 = (r + d * 8) >> 7, g6 = (g + d * 4) >> 6, b5 = (b + d * 8) >> 7;
    if(r5 > 31) r5 = 31;
    if(g6 > 63) g6 = 63;
    if(b5 > 31) b5 = 31;
    return (uint16_t)(r5 << 11 | g6 << 5 | b5);
}

static int add_edge(int32_t xa, int32_t ya, int32_t xb, int32_t yb)
{
    if(ya == yb || ne >= MAXE) return -1;
    if(ya > yb) { int32_t t = xa; xa = xb; xb = t; t = ya; ya = yb; yb = t; }
    edge_t *e = &E[ne];
    e->x0 = xa; e->y0 = ya; e->h = yb - ya;
    int32_t dx = xb - xa, dy = yb - ya;
    /* |dx| < 2^16 here: one 32-bit division */
    e->slope = dx >= -32767 && dx <= 32767 ? (dx * 65536) / dy : (int32_t)(((int64_t)dx << 16) / dy);
    return ne++;
}

static poly_t *poly_begin(int id, bool big)
{
    poly_t *p = &P[np];
    order[np] = np;
    np++;
    p->e0 = nei; p->n = 0; p->id = id; p->big = 0;
    if(big && nbig < MAXBIG) { p->big = ++nbig; A[nbig - 1].next = A[nbig - 1].nact = 0; }
    p->py0 = p->px0 = 0x7fff; p->py1 = p->px1 = -0x8000;
    p->key = 0;
    return p;
}
static void poly_edge(poly_t *p, int e)
{
    if(e >= 0 && nei < MAXEI) { eidx[nei++] = e; p->n++; }
}
static void poly_pt(poly_t *p, int32_t x, int32_t y)
{
    int px = x >> 6, py = y >> 6;
    if(px < p->px0) p->px0 = px;
    if(px + 1 > p->px1) p->px1 = px + 1;
    if(py < p->py0) p->py0 = py;
    if(py + 1 > p->py1) p->py1 = py + 1;
}
/* a big outline's edges, by the row they start on (a counting sort: the
   active-edge lists only need them in row order) */
static void poly_end(poly_t *p)
{
    if(!p->big || p->n < 2) return;
    static uint16_t count[H + 2];
    uint16_t *s = &eidx[p->e0];
    int r0 = p->py0 < 0 ? 0 : p->py0, r1 = p->py1 > H ? H : p->py1;
    if(r1 <= r0) return;
    for(int r = r0; r <= r1 + 1; r++) count[r - r0] = 0;
    for(int i = 0; i < p->n; i++) {
        int r = E[s[i]].y0 >> 6;
        r = r < r0 ? 0 : r > r1 ? r1 - r0 + 1 : r - r0;
        count[r + 1]++;
    }
    for(int r = 1; r <= r1 - r0 + 1; r++) count[r] += count[r - 1];
    for(int i = 0; i < p->n; i++) {
        int r = E[s[i]].y0 >> 6;
        r = r < r0 ? 0 : r > r1 ? r1 - r0 + 1 : r - r0;
        sh->tmp[count[r]++] = s[i];
    }
    memcpy(s, sh->tmp, p->n * sizeof *s);
}

static int new_id(int r, int g, int b, int alpha)
{
    if(nid >= MAXID) return ID_BG;
    if(alpha > 256) alpha = 256;
    if(r > 255) r = 255;
    pal_rb[nid] = (uint32_t)((r * alpha) >> 8) | (uint32_t)((b * alpha) >> 8) << 16;
    pal_gw[nid] = (uint32_t)((g * alpha) >> 8) | (uint32_t)(256 - alpha) << 16;
    if(alpha == 256)
        for(int d = 0; d < 16; d++) pal565[nid][d] = out565(r << 4, g << 4, b << 4, d);
    return nid++;
}

/* ---- the picture's state */
static int front_r, front_g, front_b;           /* the front face, lit */
static uint8_t gx[W], gy[H];                     /* the glow's two halves, Q8 */
static uint8_t frow[H][3];                       /* the front face's colour on each row (fall-off, scanlines) */
static uint16_t frow565[H][4];                   /* ... as pixels, per dither step of the row */
/* the glow: 64 levels; its colour (8-bit) and, per dither step, its pixel */
static uint8_t bg8[64][3];
static uint16_t bglut[64][16];

/* ---- the 3D part: model -> camera -> panel */
#define fx (sh->fx)
#define fy (sh->fy)
#define bx (sh->bx)
#define by (sh->by)
#define fz (sh->fz)                             /* camera depth, model units */
#define bz (sh->bz)

static void project(int x, int y, int z, int cy, int sy, int cp, int sp, int dist, int32_t *ox, int32_t *oy, int32_t *oz)
{
    /* yaw about the vertical axis, then pitch about the horizontal one */
    int x1 = (x * cy + z * sy) >> 15;
    int z1 = (-x * sy + z * cy) >> 15;
    int y2 = (y * cp - z1 * sp) >> 15;
    int z2 = (y * sp + z1 * cp) >> 15;
    int Z = z2 + dist;
    if(Z < 256) Z = 256;
    int inv = (1 << 30) / Z;                     /* one division a point */
    *ox = mark_cx * 64 + (int32_t)(((int64_t)x1 * (FOCAL * 64) * inv) >> 30);
    *oy = MARK_CY * 64 - (int32_t)(((int64_t)y2 * (FOCAL * 64) * inv) >> 30);
    *oz = Z;
}

/* light: towards the upper left, in front; Q14 */
#define LX (-6010)
#define LY 7345
#define LZ (-13355)
static int lit(int nx, int ny, int nz)          /* normal Q14 -> brightness Q8, 256 = as the front at rest */
{
    int d = (nx * LX + ny * LY + nz * LZ) >> 14;      /* Q14 */
    if(d < 0) d = 0;
    int b = 4096 + ((12288 * d) >> 14);               /* ambient 0.25 + diffuse 0.75 */
    return (b * 256) / (4096 + ((12288 * 13355) >> 14));
}

/* the C at rest: face-on (no yaw, no pitch: cos 32767, sin 0, Q15). pt: its outline, ring: how many points each of its
   rings has (V210OFF: a letter with holes has more than one; they go the other way round) */
static void build_mark(int16_t const (*pt)[2], uint8_t const *ring, int rings)
{
    int const dist = CAM_D;
    int const cy = 32767, sy = 0, cp = 32767, sp = 0;

    int n = 0;
    for(int i = 0; i < rings; i++) n += ring[i];
    for(int k = 0; k < n; k++) {
        project(pt[k][0], pt[k][1], -DEPTH / 2, cy, sy, cp, sp, dist, &fx[k], &fy[k], &fz[k]);
        project(pt[k][0], pt[k][1], DEPTH / 2, cy, sy, cp, sp, dist, &bx[k], &by[k], &bz[k]);
    }
    /* the front face's normal (0,0,-1) (it faces us) */
    int nfx = -sy, nfy = (int)(((int64_t)cy * sp) >> 15), nfz = -(int)(((int64_t)cy * cp) >> 15);

    /* edges: front ring, back ring, front-to-back joins */
    int16_t *fe = sh->fe, *be = sh->be, *ce = sh->ce;
#define EACH_POINT(k, j) for(int i_ = 0, a_ = 0; i_ < rings; a_ += ring[i_++]) \
        for(int k = a_, j; j = k + 1 < a_ + ring[i_] ? k + 1 : a_, k < a_ + ring[i_]; k++)
    EACH_POINT(k, j) {
        fe[k] = add_edge(fx[k], fy[k], fx[j], fy[j]);
        be[k] = add_edge(bx[k], by[k], bx[j], by[j]);
        ce[k] = add_edge(fx[k], fy[k], bx[k], by[k]);
    }

    int w0 = np;
    EACH_POINT(k, j) {
        /* the wall under edge k: its outward normal (the ring is anticlockwise, y up) */
        int ex = pt[j][0] - pt[k][0], ey = pt[j][1] - pt[k][1];
        int a = ex < 0 ? -ex : ex, b = ey < 0 ? -ey : ey;
        int len = a > b ? a + (b >> 1) - (b >> 3) : b + (a >> 1) - (a >> 3);   /* ~|e| */
        if(len < 1) continue;
        int nx = ey * 16384 / len, ny = -ex * 16384 / len;      /* Q14 */
        int tx = (nx * cy) >> 15, tz = (-nx * sy) >> 15;
        int ty = (ny * cp - tz * sp) >> 15, tz2 = (ny * sp + tz * cp) >> 15;
        /* faces us if the normal points against the line of sight to the wall */
        int mx = (pt[k][0] + pt[j][0]) / 2, my = (pt[k][1] + pt[j][1]) / 2;
        int x1 = (mx * cy) >> 15, z1 = (-mx * sy) >> 15;
        int y2 = (my * cp - z1 * sp) >> 15, z2 = (my * sp + z1 * cp) >> 15;
        if((int64_t)tx * x1 + (int64_t)ty * y2 + (int64_t)tz2 * (z2 + dist) >= 0) continue;
        /* the walls a little darker than the face, so the edge reads */
        int s = lit(tx, ty, tz2) * 78 / 100;
        poly_t *p = poly_begin(new_id(tint.c[0] * s >> 8, tint.c[1] * s >> 8, tint.c[2] * s >> 8, 256), false);
        poly_edge(p, fe[k]); poly_edge(p, ce[j]); poly_edge(p, be[k]); poly_edge(p, ce[k]);
        poly_pt(p, fx[k], fy[k]); poly_pt(p, fx[j], fy[j]); poly_pt(p, bx[k], by[k]); poly_pt(p, bx[j], by[j]);
        p->key = fz[k] + fz[j] + bz[k] + bz[j];
        if(!p->n) np--;
    }
    /* walls: far first (insertion sort of the order) */
    for(int i = w0 + 1; i < np; i++) {
        uint8_t v = order[i];
        int j = i - 1;
        while(j >= w0 && P[order[j]].key < P[v].key) { order[j + 1] = order[j]; j--; }
        order[j + 1] = v;
    }
    poly_t *p = poly_begin(ID_FRONT, true);
    for(int k = 0; k < n; k++) { poly_edge(p, fe[k]); poly_pt(p, fx[k], fy[k]); }
    poly_end(p);
    int l = lit(nfx >> 1, nfy >> 1, nfz >> 1);
    front_r = tint.c[0] * l >> 8; front_g = tint.c[1] * l >> 8; front_b = tint.c[2] * l >> 8;
    if(front_r > 255) front_r = 255;
    if(front_g > 255) front_g = 255;
    if(front_b > 255) front_b = 255;
}

/* the wordmark: white, the + red */
static void build_text(void)
{
    int const dy = 0;
    for(int g = 0; g < BOOT_TEXT_GLYPHS; g++) {
        bool plus = g == BOOT_TEXT_GLYPHS - 1;
        poly_t *p = poly_begin(plus ? new_id(RED_R, RED_G, RED_B, 256) : new_id(255, 255, 255, 256), true);
        for(int r = boot_text_glyph[g][0]; r < boot_text_glyph[g][0] + boot_text_glyph[g][1]; r++) {
            int first = boot_text_ring[r][0], n = boot_text_ring[r][1];
            for(int k = 0; k < n; k++) {
                int i = first + k, j = first + (k + 1 < n ? k + 1 : 0);
                int32_t xa = TEXT_X * 64 + boot_text_pt[i][0] * 4, ya = TEXT_BASE * 64 + boot_text_pt[i][1] * 4 + dy;
                int32_t xb = TEXT_X * 64 + boot_text_pt[j][0] * 4, yb = TEXT_BASE * 64 + boot_text_pt[j][1] * 4 + dy;
                poly_edge(p, add_edge(xa, ya, xb, yb));
                poly_pt(p, xa, ya);
            }
        }
        poly_end(p);
        if(!p->n) np--;
    }
}

#ifdef WITH_NAME
/* ---- V210OFF: the picture "Name": the first letter of the User Name as the C is, in the theme's colour, and the name beside
   it as the wordmark is. The letters are outlines, tools/mknamefont.py says how they are kept */
#include "owner.h"
#include "inflate.h"
#include "offstyle.h"
extern uint8_t const namefont_z[];
extern int const namefont_len, namefont_zlen, namefont_n;
#define NAME_CAP    80          /* a capital's height in the outlines: the name's ... */
#define BIG_CAP     180         /* ... and the big letter's */
#define BIG_PX      84          /* the big letter on the panel (the C: 88) */
#define NAME_PX     26          /* the name's capitals at most, as CG100+'s */
#define NAME_LEAST  11          /* smaller than this: the first word alone */
#define NAME_GAP    16
#define NAME_EDGE   24          /* a margin each side */
typedef struct {
    int n;
    uint8_t const *at[256];     /* each glyph, from its set */
    int16_t pt[MAXPT][2];       /* the big letter, model units */
    uint8_t ring[8];
    uint8_t d[];
} letters_t;

/* a glyph's end */
static uint8_t const *glyph_end(uint8_t const *p)
{
    int rings = p[4];
    p += 5;
    if(rings == 0xff) return p + 4;
    for(; rings > 0; rings--) {
        int n = *p++;
        p += (n + 7) / 8;
        for(n *= 2; n > 0; n--) p += *p == 0x80 ? 3 : 1;
    }
    return p;
}
static uint8_t const *glyph(letters_t const *l, int set, int page, int code)
{
    for(int i = 0; i < l->n; i++) if(l->at[i][0] == set && l->at[i][1] == page && l->at[i][2] == code) return l->at[i];
    return NULL;
}
static int outline_num(uint8_t const **p)
{
    int v = (int8_t)*(*p)++;
    if(v != -128) return v;
    v = (int16_t)((*p)[0] << 8 | (*p)[1]);
    *p += 2;
    return v;
}
/* glyph g, moved by dx, dy, each curve as segs lines: each point to put(x, y, start of a ring), 16 to a unit */
static void outline(letters_t const *l, uint8_t const *g, int dx, int dy, int segs, void (*put)(int x, int y, bool start))
{
    int rings = g[4], x = dx, y = dy;
    uint8_t const *p = g + 5;
    if(rings == 0xff) {
        outline(l, l->at[p[0]], dx, dy, segs, put);
        outline(l, l->at[p[1]], dx + (int8_t)p[2], dy + (int8_t)p[3], segs, put);
        return;
    }
    for(; rings > 0; rings--) {
        int n = *p++, x0 = 0, y0 = 0, cx = 0, cy = 0, px = 0, py = 0;
        uint8_t const *on = p;
        bool ctrl = false;
        p += (n + 7) / 8;
        for(int i = 0; i <= n; i++) {
            bool line = i == n || (on[i >> 3] & (0x80 >> (i & 7)));
            int qx = x0, qy = y0;
            if(i < n) { x += outline_num(&p); y += outline_num(&p); qx = x * 16; qy = y * 16; }
            if(!i) { x0 = px = qx; y0 = py = qy; put(qx, qy, true); continue; }
            if(ctrl) {
                /* the curve from p, bent by c, to here or to the middle of two control points */
                int ex = line ? qx : (cx + qx) / 2, ey = line ? qy : (cy + qy) / 2;
                for(int s = 1; s <= segs; s++) {
                    int a = segs - s, w = segs * segs;
                    if(s == segs && i == n) break;                      /* (the ring's start again) */
                    put((px * a * a + cx * 2 * a * s + ex * s * s) / w, (py * a * a + cy * 2 * a * s + ey * s * s) / w, false);
                }
                px = ex; py = ey;
            }
            else if(line && i < n) { put(qx, qy, false); px = qx; py = qy; }
            ctrl = !line;
            cx = qx; cy = qy;
        }
    }
}

/* the big letter's points */
static letters_t *big_to;
static int big_n, big_rings, big_x0, big_x1, big_y0, big_y1;
static void big_put(int x, int y, bool start)
{
    if(start && big_rings < 8) big_to->ring[big_rings++] = 0;
    if(big_n >= MAXPT) { big_n++; return; }
    big_to->ring[big_rings - 1]++;
    if(x < big_x0) big_x0 = x;
    if(x > big_x1) big_x1 = x;
    if(y < big_y0) big_y0 = y;
    if(y > big_y1) big_y1 = y;
    big_to->pt[big_n][0] = (int16_t)x; big_to->pt[big_n++][1] = (int16_t)y;
}

/* the name's: straight into a polygon, at text_x, text_y (1/64 px), text_q: Q12 1/64 px to a point's step */
static poly_t *text_poly;
static int text_x, text_y, text_q, ring_x, ring_y, last_x, last_y;
static void text_close(void) { poly_edge(text_poly, add_edge(last_x, last_y, ring_x, ring_y)); }
static bool text_open;
static void text_put(int x, int y, bool start)
{
    x = text_x + (x * text_q >> 12);
    y = text_y - (y * text_q >> 12);
    if(start) { if(text_open) text_close(); ring_x = x; ring_y = y; text_open = true; }
    else poly_edge(text_poly, add_edge(last_x, last_y, x, y));
    poly_pt(text_poly, x, y);
    last_x = x; last_y = y;
}

/* a text's next letter; the big set has capitals only */
static uint8_t const *letter_at(letters_t const *l, char const *s, int set, int *len)
{
    int c = (uint8_t)s[0], page = 0;
    *len = 1;
    if(c >= 0xe5 && c <= 0xe8 && s[1]) { page = c; c = (uint8_t)s[1]; *len = 2; }
    else if(c == 0x7f && s[1]) { *len = 2; c = '?'; }
    if(set && page == 0xe6) page = 0xe5;
    if(set && !page && c >= 'a' && c <= 'z') c -= 32;
    uint8_t const *g = glyph(l, set, page, c);
    return g || set ? g : glyph(l, 0, 0, '?');
}
static int text_units(letters_t const *l, char const *s)
{
    int w = 0;
    for(int len; *s; s += len) w += letter_at(l, s, 0, &len)[3];
    return w;
}
static void text_line(letters_t const *l, char const *s, int x, int base, int cap, int grey, int segs)
{
    int id = new_id(grey, grey, grey, 256);
    text_x = x * 64; text_y = base * 64;
    text_q = cap * 64 * 4096 / (NAME_CAP * 16);
    for(int len; *s; s += len) {
        uint8_t const *g = letter_at(l, s, 0, &len);
        text_poly = poly_begin(id, false);
        text_open = false;
        outline(l, g, 0, 0, segs, text_put);
        if(text_open) text_close();
        if(!text_poly->n) np--;
        text_x += g[3] * 16 * text_q >> 12;
    }
}
/* s without spaces at its ends */
static char *trim(char *s)
{
    while(*s == ' ') s++;
    for(int n = (int)strlen(s); n > 0 && s[n - 1] == ' ' && !(n > 1 && (uint8_t)s[n - 2] >= 0xe5); ) s[--n] = 0;
    return s;
}

static int name_begin(void)
{
    char b[2][OWNER_MAX];
    uint8_t c[3];
    off_tint(c);
    tint_from(c);
    mark_cx = CX;
    owner_read(b[0], b[1]);
    char *name = trim(b[0]), *org = trim(b[1]);
    if(!*name) { name = org; org = b[1] + OWNER_MAX - 1; *org = 0; }
    letters_t *l = malloc(sizeof *l + namefont_len);
    if(!l || zinflate(l->d, namefont_len, namefont_z, namefont_zlen) != namefont_len) { free(l); return 0; }
    l->n = 0;
    for(uint8_t const *p = l->d; l->n < namefont_n && l->n < 256; p = glyph_end(p)) l->at[l->n++] = p;

    /* the first letter or digit; a name of signs only has none, and stands alone in the glow */
    uint8_t const *big = NULL;
    int len = 0, all = (int)strlen(name);
    for(char const *s = name; *s && !big; s += len) big = letter_at(l, s, 1, &len);
    int iw = 0, ih = 0;
    if(big) {
        big_to = l;
        for(int segs = 4; segs; segs--) {
            big_n = big_rings = 0;
            big_x0 = big_y0 = 0x7fff; big_x1 = big_y1 = -0x7fff;
            outline(l, big, 0, 0, segs, big_put);
            if(big_n <= MAXPT) break;
        }
        /* to model units about its middle: 2048 of them are 88 px on its front face */
        int const q = BIG_PX * (CAM_D - DEPTH / 2) * 16 / FOCAL, mid = (big_x0 + big_x1) / 2;     /* (Q4 units a capital) */
        for(int i = 0; i < big_n; i++) {
            l->pt[i][0] = (int16_t)((l->pt[i][0] - mid) * q / (BIG_CAP * 256));
            l->pt[i][1] = (int16_t)((l->pt[i][1] - BIG_CAP * 8) * q / (BIG_CAP * 256));
        }
        iw = (big_x1 - big_x0) * BIG_PX / (BIG_CAP * 16);
        ih = (big_y1 - big_y0) * BIG_PX / (BIG_CAP * 16) + 6;
        if(all == len) *name = 0;       /* one letter: itself */
    }
    int room = W - 2 * NAME_EDGE - (iw ? iw + NAME_GAP : 0), most = big ? NAME_PX : NAME_PX + 8, cap = 0, tw = 0, cap2 = 0, w2 = 0;
    for(int cut = 0; *name; cut++) {
        int u = text_units(l, name);
        cap = room * NAME_CAP / (u ? u : 1);
        if(cap > most) cap = most;
        char *sp = strchr(name, ' ');
        if(cut || cap >= NAME_LEAST || !sp) { tw = u * cap / NAME_CAP; break; }
        *sp = 0;
    }
    if(big && cap < 7) cap = tw = 0;    /* (nobody can read that: the big letter alone) */
    if(*org) {
        int u = text_units(l, org);
        cap2 = room * NAME_CAP / u;
        int m = cap ? cap * 6 / 10 : 12;
        if(m < 8) m = 8;
        if(cap2 > m) cap2 = m;
    }
    /* (the closing picture has room for so many pixels of its boxes: off_boxes) */
    int gap = 0;
    while(1) {
        gap = cap && cap2 ? cap * 9 / 20 + 3 : 0;
        w2 = cap2 ? text_units(l, org) * cap2 / NAME_CAP : 0;
        int w = tw > w2 ? tw : w2, h = (cap + cap2) * 14 / 10 + gap + 2;
        if(cap <= NAME_LEAST || (iw + 4) * ih + (w + 4) * h <= MARK_PX) break;
        cap--;
        if(cap2 > 8 && cap2 > cap * 6 / 10) cap2--;
        tw = text_units(l, name) * cap / NAME_CAP;
    }
    int w = tw > w2 ? tw : w2, x = (W - (iw + (iw && w ? NAME_GAP : 0) + w)) / 2;
    if(big) {
        mark_cx = x + iw / 2;
        build_mark((int16_t const (*)[2])l->pt, l->ring, big_rings);
        x += iw + NAME_GAP;
    }
    int const first = np, base = CY - (cap + gap + cap2) / 2 + cap, segs = all + strlen(org) > 14 ? 2 : 3;
    if(cap) text_line(l, name, x, base, cap, 255, segs);
    if(cap2) text_line(l, org, x, base + gap + cap2, cap2, 170, segs);
    free(l);
    return first;
}
#endif

/* ---- rasterising: four sub-rows of 4 samples a pixel, an id a sample */
/* n bytes of v from p: the middle in words, 4 at a time */
static inline void fill(uint8_t *p, int v, int n)
{
    while(n > 0 && ((uintptr_t)p & 3)) { *p++ = v; n--; }
    uint32_t w = (uint32_t)v * 0x01010101u, *q = (uint32_t *)p;
    for(; n >= 16; n -= 16, q += 4) { q[0] = w; q[1] = w; q[2] = w; q[3] = w; }
    for(; n >= 4; n -= 4) *q++ = w;
    p = (uint8_t *)q;
    while(n-- > 0) *p++ = v;
}

static void spans(int id, int j, int32_t *xs, int n)
{
    int off = j * 4 + 2;
    for(int k = 0; k + 1 < n; k += 2) {
        int n0 = (xs[k] - off + 15) >> 4, n1 = (xs[k + 1] - off + 15) >> 4;
        if(n0 < 0) n0 = 0;
        if(n1 > W * 4) n1 = W * 4;
        if(n1 > n0) fill(&sb[j][n0], id, n1 - n0);
    }
}

/* the front face's inside on this row: pixels all 16 of whose samples it
   covers (the 4 sub-rows' spans, intersected); resolve() fills them at once */
static int16_t fin[8];
static int nfin;

static void inside(int j, int32_t const *xs, int n)
{
    int16_t v[8];
    int nv = 0;
    int off = j * 4 + 2;
    for(int k = 0; k + 1 < n && nv < 8; k += 2) {
        int n0 = (xs[k] - off + 15) >> 4, n1 = (xs[k + 1] - off + 15) >> 4;
        int a = (n0 + 3) >> 2, b = n1 >> 2;
        if(a < 0) a = 0;
        if(b > W) b = W;
        if(b > a) { v[nv++] = a; v[nv++] = b; }
    }
    if(j == 0) { memcpy(fin, v, nv * sizeof *v); nfin = nv; return; }
    int16_t o[8];
    int no = 0;
    for(int i = 0; i < nfin; i += 2)
        for(int k = 0; k < nv; k += 2) {
            int a = fin[i] > v[k] ? fin[i] : v[k], b = fin[i + 1] < v[k + 1] ? fin[i + 1] : v[k + 1];
            if(b > a && no < 8) { o[no++] = a; o[no++] = b; }
        }
    memcpy(fin, o, no * sizeof *o);
    nfin = no;
}

static void fill_row(poly_t *p, int py)
{
    int32_t xs[40];
    uint16_t const *el = &eidx[p->e0];
    int nel = p->n;
    if(p->big) {
        /* the edges that cross this row: drop those that ended, take those that start */
        aet_t *a = &A[p->big - 1];
        int32_t top = py * 64, bot = top + 64;
        int k = 0;
        for(int i = 0; i < a->nact; i++) {
            edge_t const *e = &E[a->act[i]];
            if(e->y0 + e->h > top) a->act[k++] = a->act[i];
        }
        a->nact = k;
        while(a->next < p->n && E[el[a->next]].y0 < bot) {
            edge_t const *e = &E[el[a->next]];
            if(e->y0 + e->h > top && a->nact < 40) a->act[a->nact++] = el[a->next];
            a->next++;
        }
        el = a->act;
        nel = a->nact;
    }
    for(int j = 0; j < 4; j++) {
        int32_t ys = py * 64 + j * 16 + 8;
        int n = 0;
        for(int i = 0; i < nel; i++) {
            edge_t const *e = &E[el[i]];
            uint32_t dy = (uint32_t)(ys - e->y0);
            if(dy >= (uint32_t)e->h) continue;
            int32_t x = e->x0 + (int32_t)(((int64_t)dy * e->slope) >> 16);
            if(n < 40) {
                int k = n++;
                while(k > 0 && xs[k - 1] > x) { xs[k] = xs[k - 1]; k--; }
                xs[k] = x;
            }
        }
        spans(p->id, j, xs, n);
        if(p->id == ID_FRONT) inside(j, xs, n);
    }
}


/* the front face on row y: 8-bit channels, times n samples */
static inline void front_at(int y, int n, int *r, int *g, int *b)
{
    *r = frow[y][0] * n; *g = frow[y][1] * n; *b = frow[y][2] * n;
}
/* the glow: sigma 54 px across, 40 px down, about the C */
#define GLOW_SX 54
#define GLOW_SY 40

/* the background from a to b on a row: the glow (gx[] is one value for 4
   pixels: it is smooth, and the dither does the rest) or black */
static void __attribute__((noinline)) background(uint16_t *row, int a, int b, int gyv, uint8_t const *br)
{
    if(b <= a) return;
    if(!gyv) { memset(row + a, 0, (b - a) * 2); return; }
    int x = a;
    for(; x < b && (x & 3); x++) row[x] = bglut[(gx[x] * gyv) >> 10][br[x & 3]];
    int d0 = br[0], d1 = br[1], d2 = br[2], d3 = br[3];
    for(; x + 4 <= b; x += 4) {
        uint16_t const *l = bglut[(gx[x] * gyv) >> 10];
        row[x] = l[d0]; row[x + 1] = l[d1]; row[x + 2] = l[d2]; row[x + 3] = l[d3];
    }
    for(; x < b; x++) row[x] = bglut[(gx[x] * gyv) >> 10][br[x & 3]];
}

/* a pixel with more than one thing in it: its 16 samples added up (a sub-row
   with one id in all 4 counts at once). pal_rb / pal_gw hold the background as
   (0, 256 << 16) and the front face as (0, 0): it is counted in nf */
static uint16_t __attribute__((noinline)) mixed(int x, int y, int gyv, int d)
{
    uint32_t rb = 0, gw = 0;
    int nf = 0;
    for(int j = 0; j < 4; j++) {
        uint32_t v = ((uint32_t const *)sb[j])[x];
        int id = v & 0xff;
        if(v == (uint32_t)id * 0x01010101u) {
            rb += pal_rb[id] << 2; gw += pal_gw[id] << 2; nf += (id == ID_FRONT) << 2;
            continue;
        }
        uint8_t const *s = &sb[j][x * 4];
        for(int k = 0; k < 4; k++) {
            id = s[k];
            rb += pal_rb[id]; gw += pal_gw[id]; nf += id == ID_FRONT;
        }
    }
    int gi = (gx[x] * gyv) >> 10;
    int w = gw >> 16;                      /* the background's share, x 256 */
    int R = (rb & 0xffff) + ((bg8[gi][0] * w) >> 8);
    int G = (gw & 0xffff) + ((bg8[gi][1] * w) >> 8);
    int B = (rb >> 16) + ((bg8[gi][2] * w) >> 8);
    if(nf) {
        int fr, fg, fb;
        front_at(y, nf, &fr, &fg, &fb);
        R += fr; G += fg; B += fb;
    }
    return out565(R, G, B, d);
}

/* the front face, all of it, from a to b: its colour, dithered */
static void __attribute__((noinline)) front_run(uint16_t *row, int a, int b, int y)
{
    uint16_t const *f565 = frow565[y];
    for(int x = a; x < b; x++) row[x] = f565[x & 3];
}

/* a row's pixels from x0 to x1, from its samples: most hold one thing only */
static void __attribute__((noinline)) resolve_px(uint16_t *row, int x0, int x1, int y, int gyv)
{
    uint8_t const *br = bayer[y & 3];
    uint32_t const *w0 = (uint32_t const *)sb[0], *w1 = (uint32_t const *)sb[1];
    uint32_t const *w2 = (uint32_t const *)sb[2], *w3 = (uint32_t const *)sb[3];
    int x = x0;
    while(x < x1) {
        uint32_t a = w0[x];
        if(!(a | w1[x] | w2[x] | w3[x])) {
            /* a run of background */
            int s = x;
            for(x++; x < x1 && !(w0[x] | w1[x] | w2[x] | w3[x]); x++) {}
            background(row, s, x, gyv, br);
            continue;
        }
        if(a == w1[x] && a == w2[x] && a == w3[x]) {
            int id = a & 0xff;
            if(a == (uint32_t)id * 0x01010101u && id != ID_FRONT) {
                int w = pal_gw[id] >> 16;
                if(!w) { row[x] = pal565[id][br[x & 3]]; x++; continue; }
                int gi = (gx[x] * gyv) >> 10;
                row[x] = out565(((pal_rb[id] & 0xffff) + ((bg8[gi][0] * w) >> 8)) << 4,
                                ((pal_gw[id] & 0xffff) + ((bg8[gi][1] * w) >> 8)) << 4,
                                ((pal_rb[id] >> 16) + ((bg8[gi][2] * w) >> 8)) << 4, br[x & 3]);
                x++;
                continue;
            }
        }
        row[x] = mixed(x, y, gyv, br[x & 3]);
        x++;
    }
}

/* the row from x0 to x1: the front face's inside at once, the rest by pixel */
static void resolve(uint16_t *row, int x0, int x1, int y, int gyv)
{
    for(int i = 0; i < nfin; i += 2) {
        int a = fin[i] < x0 ? x0 : fin[i], b = fin[i + 1] > x1 ? x1 : fin[i + 1];
        if(b <= a) continue;
        resolve_px(row, x0, a, y, gyv);
        front_run(row, a, b, y);
        x0 = b;
    }
    resolve_px(row, x0, x1, y, gyv);
}


/* ---- V110FIXES: the owner's name */
boot_owner_t const *boot_owner;
static bool owner_bit(uint8_t const *b, int x) { x -= OWNER_X; return b[x >> 3] & (0x80 >> (x & 7)); }
static void owner_row(int y, uint16_t *row)
{
    if(!boot_owner || y < OWNER_Y || y >= OWNER_Y + OWNER_H) return;
    uint8_t const *b = boot_owner->bits[y - OWNER_Y];
    for(int x = OWNER_X + boot_owner->x0; x < OWNER_X + boot_owner->x1; x++) if(owner_bit(b, x)) row[x] = 0xffff;
}

/* ---- the picture at rest */
static int mark_box[2][4];      /* the C's and the wordmark's boxes, x0 y0 x1 y1 (ends excluded) */
#define GLOW_AMP   70           /* the glow at the C: 0.27 */
#define STRIPE_AMP 200          /* the scanlines: 2 rows in 6 darker by this (Q8) ... */
#define STRIPE_Y   (MARK_CY + 60)   /* ... above this row */

/* V200SNAP: in two steps, so that it can be drawn ahead a few rows at a time (offfx.c): the shapes, then the rows in
   order, from 0 */
static int still_y0, still_y1;
#ifdef WITH_NAME
static int name_begin(void);            /* (its text's first shape) */
static bool name_on;                    /* the picture is Name's, not CG100+'s */
#endif
/* the glow about the big letter, in its colour */
static void glow_begin(void)
{
    for(int x = 0; x < W; x++) {
        /* one value for 4 pixels (background() draws them together) */
        int d = ((x & ~3) | 2) - mark_cx; if(d < 0) d = -d;
        int i = d * 64 / GLOW_SX;
        gx[x] = i > 256 ? 0 : boot_gauss[i];
    }
    for(int y = 0; y < H; y++) {
        int d = y - MARK_CY; if(d < 0) d = -d;
        int i = d * 64 / GLOW_SY;
        gy[y] = i > 256 ? 0 : boot_gauss[i];
    }
    for(int i = 0; i < 64; i++) {
        int v = i * GLOW_AMP;                    /* x 63 x 256 */
        int r = tint.c[0] * v / (63 * 256), g = tint.c[1] * v / (63 * 256), b = tint.c[2] * v / (63 * 256);
        bg8[i][0] = r; bg8[i][1] = g; bg8[i][2] = b;
        for(int d = 0; d < 16; d++) bglut[i][d] = out565(r * 16, g * 16, b * 16, d);
    }
}
static void still_begin(void)
{
#if defined(BOOT_NO_PLAY) && !defined(BOOT_HOOK)
    static shapes_t shapes;
    sh = &shapes;
#endif
    ne = nei = np = nbig = 0;
    nid = ID_PAL;
    pal_rb[ID_BG] = 0; pal_gw[ID_BG] = 256u << 16;
    pal_rb[ID_FRONT] = 0; pal_gw[ID_FRONT] = 0;
    int nmark;
#ifdef WITH_NAME
    if(name_on) nmark = name_begin();
    else
#endif
    {
        static uint8_t const one[1] = { BOOT_MARK_N };
        tint = red;
        mark_cx = MARK_CX;
        build_mark(boot_mark, one, 1);
        nmark = np;
        build_text();
    }
    glow_begin();
    /* the boxes the C and the wordmark are in (BOOT3: outside them the
       picture is the glow alone) */
    for(int b = 0; b < 2; b++) {
        int *r = mark_box[b];
        r[0] = W; r[1] = H; r[2] = 0; r[3] = 0;
        for(int i = b ? nmark : 0; i < (b ? np : nmark); i++) {
            if(P[i].px0 < r[0]) r[0] = P[i].px0;
            if(P[i].py0 < r[1]) r[1] = P[i].py0;
            if(P[i].px1 > r[2]) r[2] = P[i].px1;
            if(P[i].py1 > r[3]) r[3] = P[i].py1;
        }
        if(r[0] < 0) r[0] = 0;
        if(r[1] < 0) r[1] = 0;
        if(r[2] > W) r[2] = W;
        if(r[3] > H) r[3] = H;
    }

    int front_y0 = H, front_y1 = 0;
    for(int i = 0; i < np; i++)
        if(P[i].id == ID_FRONT) { front_y0 = P[i].py0 < 0 ? 0 : P[i].py0; front_y1 = P[i].py1 > H ? H : P[i].py1; }
    for(int y = front_y0; y < front_y1; y++) {
        /* 6% lighter at the top of the C, 8% darker at its foot; the
           scanlines: 2 rows in 6, aligned on the C */
        int s = 256 + ((MARK_CY - y) * 22) / 43;
        s = s < 200 ? 200 : s > 300 ? 300 : s;
        if(y < STRIPE_Y && (y - MARK_CY + 300) % 6 >= 4) s = (s * (256 - STRIPE_AMP)) >> 8;
        int r = (front_r * s) >> 8, g = (front_g * s) >> 8, b = (front_b * s) >> 8;
        frow[y][0] = r > 255 ? 255 : r; frow[y][1] = g > 255 ? 255 : g; frow[y][2] = b > 255 ? 255 : b;
        for(int k = 0; k < 4; k++) frow565[y][k] = out565(frow[y][0] << 4, frow[y][1] << 4, frow[y][2] << 4, bayer[y & 3][k]);
    }
    still_y0 = H; still_y1 = 0;
    for(int i = 0; i < np; i++) {
        if(P[i].py0 < still_y0) still_y0 = P[i].py0;
        if(P[i].py1 > still_y1) still_y1 = P[i].py1;
    }
}

static void still_rows_to(uint16_t *out, int from, int to)
{
    (void)out;                  /* (the OS hook's rows go straight to the panel) */
    int y0 = still_y0, y1 = still_y1;
    for(int y = from; y < to; y++) {
        uint16_t *row = BOOT_ROW(out, y);
        uint8_t const *br = bayer[y & 3];
        int gyv = gy[y];
        /* the polygons on this row and their extent */
        int cx0 = W, cx1 = 0;
        if(y >= y0 && y < y1)
            for(int i = 0; i < np; i++)
                if(y >= P[i].py0 && y < P[i].py1) {
                    if(P[i].px0 < cx0) cx0 = P[i].px0;
                    if(P[i].px1 > cx1) cx1 = P[i].px1;
                }
        if(cx0 < 0) cx0 = 0;
        if(cx1 > W) cx1 = W;
        if(cx1 <= cx0) { background(row, 0, W, gyv, br); owner_row(y, row); BOOT_ROW_DONE(y, row); continue; }

        for(int j = 0; j < 4; j++) fill(&sb[j][cx0 * 4], ID_BG, (cx1 - cx0) * 4);
        nfin = 0;
        int ax0 = W, ax1 = 0;               /* what is drawn over the front face */
        bool past = false;
        for(int i = 0; i < np; i++) {
            poly_t *p = &P[order[i]];
            if(y >= p->py0 && y < p->py1) {
                fill_row(p, y);
                if(past) { if(p->px0 < ax0) ax0 = p->px0; if(p->px1 > ax1) ax1 = p->px1; }
            }
            if(p->id == ID_FRONT) past = true;
        }
        if(ax1 > ax0 && nfin) {
            /* keep the inside only where nothing is drawn over it */
            int16_t o[8];
            int no = 0;
            for(int i = 0; i < nfin; i += 2) {
                if(fin[i] < ax0 && no < 8) { o[no++] = fin[i]; o[no++] = fin[i + 1] < ax0 ? fin[i + 1] : ax0; }
                if(fin[i + 1] > ax1 && no < 8) { o[no++] = fin[i] > ax1 ? fin[i] : ax1; o[no++] = fin[i + 1]; }
            }
            memcpy(fin, o, no * sizeof *o);
            nfin = no;
        }
        background(row, 0, cx0, gyv, br);
        background(row, cx1, W, gyv, br);
        resolve(row, cx0, cx1, y, gyv);
        owner_row(y, row);
        BOOT_ROW_DONE(y, row);
    }
}

#ifndef WITH_NAME
void boot_still(void)
{
    still_begin();
#ifdef BOOT_HOOK
    still_rows_to(NULL, 0, H);          /* (each row goes to the panel as it is drawn) */
#else
    still_rows_to(gint_vram, 0, H);
#endif
}
#endif
/* (the shapes' own names end here) */
#undef E
#undef P
#undef A
#undef eidx
#undef order
#undef pal_rb
#undef pal_gw
#undef pal565
#undef sb
#undef fx
#undef fy
#undef bx
#undef by
#undef fz
#undef bz

/* ==== BOOT3: the power-off (Sayer, 9 Dec: "our power off screen js be the
   still image, and then a crt close, like the power off on old tvs, but red";
   "people are gonna be seeing this every day")

   The screen cuts to the mark at rest (boot_still), held; then an old TV's
   switch-off in red:
   - the squash: the picture closes to a line about the middle row, fast and
     faster (the field's collapse). Each row of it is its rows of the picture
     added up (area-weighted: no row is skipped, so the scanlines never beat),
     so it gets brighter as it narrows, and redder (green and blue fall away,
     red that overflows turns white-hot). Black stays black. In its last rows
     the beam itself comes in: a hot line the width of the panel;
   - the line shrinks to the middle, faster and faster, its core thickening
     into a dot at the very end;
   - the dot fades with its glow, and the panel is black, every
     pixel.
   The beam is a capsule: a segment (half length hl) about the panel's middle,
   with a hot core (radius rc, red-white), a red rim, and a red glow (two
   Gaussians, by distance squared: tables). The line is a long capsule, the
   dot one of length 0, so one becomes the other with nothing jumping.
   Light is added in 16 x 8-bit per channel and dithered (4x4 ordered) into
   RGB565: the glow has no bands.

   Cheap enough for every frame (62.5 a second on the calculator): outside the
   C's and the wordmark's boxes the picture is its glow alone, a separable
   Gaussian (boot_still's gx x gy): a row of the squash is then gx times its
   rows' gy added up, one table look-up a pixel (glut: the glow's light to a
   pixel, per dither step). Only inside the boxes are the picture's own
   pixels added up (kept in markpx: the still itself is drawn over by the
   player's second buffer). Each frame draws only the rows lit now or lit in
   the frame before (those go black), and says which: the player sends just
   those, in one transfer. */
#define T_SQUASH OFF_HOLD_MS
#define T_BEAT   (T_SQUASH + OFF_SQUASH_MS)
#define T_SHRINK (T_BEAT + OFF_BEAT_MS)
#define T_DOT    (T_SHRINK + OFF_SHRINK_MS)

/* the look */
#define LINE_HH  256            /* the squash ends at this half height, Q8 px (2 rows) */
#define BEAM_HH  (24 * 256)     /* the beam comes in from this half height down */
#define GAIN     200            /* brighter as it narrows: 1 + (rows per row - 1) x this, Q8 */
#define REDDEN_G 225            /* green and blue fall away (Q8, at the end of the squash) */
#define REDDEN_B 240
#define SPILL    110            /* red past full turns white by this (Q8) */
#define HL0      ((W / 2 + 12) * 16)    /* the line's half length, Q4 px: its glow ends off the panel */
#define LINE_R   16             /* the hot core's radius, Q4 px: on the line (rows 111, 112) ... */
#define DOT_R    36             /* ... and as a dot (2.25 px) ... */
#define END_R    18             /* ... as it goes out */
#define RIM_W    16             /* the red rim outside the core, Q4 px */
#define G1_LINE  170            /* the glow (sigma 4.5 px): on the line ... */
#define G1_DOT   230            /* ... at the dot */
#define G2_DOT   80             /* the halo (sigma 14 px), at the dot only */
/* V210OFF: any picture goes the same way, in the theme's colour (tube_begin): its rows are added up pixel by pixel, its
   colours go over into the beam's, its upper and lower end are soft and light spills past them */
#define EDGE_MIN 2              /* how soft the ends are, px: at first ... */
#define EDGE_MAX 9              /* ... and closed */
#define VEIL     1300           /* the beam's own light all over a dark picture as it closes (16 x 8-bit) */
#define SPILL_SG 7              /* the spilt light's sigma, px */
#define SPILL_REACH 17
#define PAST_N    76            /* (255 x SPILL_AMP >> 9, and one) */
#define PAL_MOST  2048          /* a screen has 5 to 250 colours */
#define SPILL_AMP 150           /* ... and how much of the ends' own light it is (Q8) */
#define TAPS TUBE_ROWS          /* rows of the picture in one: 224 to 37 is the most */

/* the beam's tables: the glows by distance squared (Q2 px^2), the root (Q4
   px) of i / 16 px^2 for the core */
#define G1_REACH 11             /* px: past this the glows are 0 (boot_gauss: 2.45 sigma) */
#define G2_REACH 34
#define G1_N (G1_REACH * G1_REACH * 4 + 1)
#define G2_N (G2_REACH * G2_REACH * 4 + 1)
#define CORE_N (7 * 7 * 16)     /* up to 7 px */

/* the squash's picture: the boxes' pixels (the C's, then the wordmark's),
   each as R | G << 11 | B << 22 (so that two rows' worth add up in one
   word), and on each of their rows where they are more than the glow; the
   glow's light (8-bit red, 0..GLUT_N-1) as a pixel per dither step (its red
   past full turning white) */
#define GLUT_N  512
static int box[2][4], box_at[2];
static int glow_x1;             /* the glow's columns: [0, glow_x1) */

static uint16_t const *off_src;  /* the still (for the first frame) */
static int lit0, lit1;           /* the rows that may be lit on the panel now [lit0, lit1) */
static bool off_shown;           /* the first frame (the still, whole) has gone out */

/* the tables and rows above, 87 KB: only while it plays (off_begin to
   off_end), not standing in RAM */
typedef struct {
    int32_t lr[W], lg[W], lb[W];        /* a row's light, 16 x 8-bit per channel */
    uint32_t acc[W], trb[W], tg[W];     /* a box's sums: packed (32 rows' shares at most), then red | blue << 16 and green */
    uint16_t bar[GLUT_N][3];            /* the glow's light per channel */
    uint8_t glow1[G1_N], glow2[G2_N], sq4[CORE_N];
    uint8_t ends[2][W / 4];             /* a whole picture: the light of its upper and lower end, 4 columns each */
    union {
        struct {
            uint16_t glut[4][GLUT_N][4];        /* [row & 3][light][column & 3] */
            uint16_t mspan[2][H][2];
        };
        struct {                        /* a whole picture (whole_line): */
            uint32_t row_new[H][4];     /* which four pixels aren't as the four before them, a bit each */
            uint16_t pal_key[PAL_MOST];         /* the colours it has */
            uint16_t past_px[4][PAST_N][4];     /* [row & 3]: the light past its ends */
        };
    };
    uint32_t markpx[];                  /* (as many as its boxes have) */
} crt_t;
enum { CRT_STILL = offsetof(crt_t, markpx) };
static crt_t *crt;
static void beam_tables(void);
#define markpx (crt->markpx)
#define glut   (crt->glut)
#define mspan  (crt->mspan)
#define row_new  (crt->row_new)
#define pal_key  (crt->pal_key)
#define past_px  (crt->past_px)
#define pal_now  ((uint16_t *)markpx)   /* what each is now */
#define lr     (crt->lr)
#define lg     (crt->lg)
#define lb     (crt->lb)
#define acc    (crt->acc)
#define trb    (crt->trb)
#define tg     (crt->tg)
#define glow1  (crt->glow1)
#define glow2  (crt->glow2)
#define sq4    (crt->sq4)
#define bar    (crt->bar)
#define ends   (crt->ends)

static bool whole;              /* a whole picture (tube_begin), not the still with its boxes and glow */
static tube_src_t whole_row;    /* its rows; NULL: it can't be read (the OS hook's Your Screen) */
static uint16_t const *whole_pal;       /* its rows are numbers of these colours (NULL: colours) */
static int pal_n;
static bool pal_all;            /* too many colours for the list */
static int whole_lit;           /* how light it is, Q8 */
static int whole_grey;          /* how much of it isn't black, Q8: black stays black, as the still's does */

static int isqrt(uint32_t v)
{
    uint32_t r = 0, b = 1u << 30;
    while(b > v) b >>= 2;
    while(b) {
        if(v >= r + b) { v -= r + b; r = (r >> 1) + b; }
        else r >>= 1;
        b >>= 2;
    }
    return (int)r;
}

/* Q16 */
static int smooth16(int u) { return (int)(((int64_t)u * u >> 16) * (3 * 65536 - 2 * u) >> 16); }
static int sq16(int u) { return (int)(((int64_t)u * u) >> 16); }
static int prog16(int t, int t0, int len)
{
    if(t <= t0) return 0;
    if(t >= t0 + len) return 65536;
    return (int)(((int64_t)(t - t0) << 16) / len);
}

/* light (16 x 8-bit) to a pixel: the tint's own channel past full turns white by spill */
static inline uint16_t emit(int R, int G, int B, int spill, int d)
{
    int top = tint.main == 0 ? R : tint.main == 1 ? G : B;
    if(top > 4080 && spill) {
        int s = ((top - 4080) * spill) >> 8;
        R += (s * tint.white[0]) >> 2; G += (s * tint.white[1]) >> 2; B += (s * tint.white[2]) >> 2;
    }
    return out565(R, G, B, d);
}
/* emit() where it isn't called for every pixel: one copy, not one each */
static uint16_t __attribute__((noinline)) emit_some(int r, int g, int b, int spill, int d) { return emit(r, g, b, spill, d); }

#if defined(BOOT_HOOK)
static void *crt_alloc(unsigned n) { return boot_hook_alloc(n); }
static void crt_free(void *p) { (void)p; }
#elif defined(M2_HOST) || defined(BOOT_NO_PLAY)
static void *crt_alloc(unsigned n) { return malloc(n); }
static void crt_free(void *p) { free(p); }
#else
#include <gint/kmalloc.h>
#include "memroom.h"
/* from the loader's free RAM (_ld1) if it has room, else the default arena */
static void *crt_alloc(unsigned n)
{
    void *p = kmalloc_get_arena("_ld1") ? mem_stays(n) : NULL;
    return p ? p : kmalloc(n, NULL);
}
static void crt_free(void *p) { kfree(p); }
#endif

/* memory for the still with so many pixels in its boxes; or for a whole picture: PAL_PX */
#ifdef BOOT_HOOK
#define PAL_PX (512 / 2)        /* (the packed picture's colours, oshook.c) */
#else
#define PAL_PX (65536 / 2)
#endif
static int crt_px;
static bool crt_get(int px)
{
    if(crt && px > crt_px) off_end();
    if(crt) return true;
    crt = crt_alloc(CRT_STILL + px * 4);
    crt_px = px;
    if(crt) beam_tables();
    return crt != NULL;
}
static int box_px(void)
{
    int n = 0;
    for(int b = 0; b < 2; b++) {
        int w = mark_box[b][2] - mark_box[b][0], h = mark_box[b][3] - mark_box[b][1];
        if(w > 0 && h > 0) n += w * h;
    }
    return n < MARK_PX ? n : MARK_PX;
}

static void off_rewind(uint16_t const *still)
{
    whole = false;
    off_src = still;
    off_shown = false;
    lit0 = 0; lit1 = H;
}

void off_backwards(void) { off_shown = true; lit0 = lit1 = 0; }

void off_end(void)
{
    if(crt) crt_free(crt);
    crt = NULL;
}

/* the boxes' places in markpx (V1PWR: apart, so the OS hook can take the
   still a row at a time as it is drawn) */
static void off_boxes(void)
{
    int at = 0;
    for(int b = 0; b < 2; b++) {
        memcpy(box[b], mark_box[b], sizeof box[b]);
        int w = box[b][2] - box[b][0], h = box[b][3] - box[b][1];
        if(w <= 0 || h <= 0 || at + w * h > crt_px) { box[b][2] = box[b][0]; box[b][3] = box[b][1]; continue; }
        box_at[b] = at;
        at += w * h;
    }
}

/* the boxes' pixels on row r of the still */
static void off_still_row(int r, uint16_t const *row)
{
    for(int b = 0; b < 2; b++) {
        if(r < box[b][1] || r >= box[b][3]) continue;
        int w = box[b][2] - box[b][0], y = r - box[b][1], at = box_at[b], m0 = w, m1 = 0;
        for(int x = 0; x < w; x++) {
            uint32_t c = row[box[b][0] + x];
            markpx[at + y * w + x] = (c >> 11) | (c & 0x7e0) << 6 | (c & 31) << 22;
            /* (the glow there is the glow's own: the rows' glow draws it) */
            if(c != bglut[(gx[box[b][0] + x] * gy[r]) >> 10][bayer[r & 3][(box[b][0] + x) & 3]]) {
                if(x < m0) m0 = x;
                m1 = x + 1;
            }
        }
        mspan[b][y][0] = box[b][0] + (m1 > m0 ? m0 : 0);
        mspan[b][y][1] = box[b][0] + (m1 > m0 ? m1 : 0);
    }
}

/* the glow's tables, in its colour */
static void off_tables(void)
{
    glow_x1 = W;
    while(glow_x1 > 0 && !gx[glow_x1 - 1]) glow_x1--;
    glow_x1 = (glow_x1 + 3) & ~3;       /* (gx is one value for 4 columns) */
    for(int i = 0; i < GLUT_N; i++) {
        for(int j = 0; j < 3; j++) bar[i][j] = (uint16_t)(i * 16 * tint.c[j] / 255);
        for(int p = 0; p < 4; p++)
            for(int j = 0; j < 4; j++) glut[p][i][j] = emit_some(bar[i][0], bar[i][1], bar[i][2], SPILL, bayer[p][j]);
    }
}
static void beam_tables(void)
{
    /* sigma 4.5 px and 14 px: boot_gauss's index is distance x 64 / sigma */
    for(int j = 0; j < G1_N; j++) { int i = isqrt((uint32_t)j << 8) * 4 / 9; glow1[j] = i > 256 ? 0 : boot_gauss[i]; }
    for(int j = 0; j < G2_N; j++) { int i = isqrt((uint32_t)j << 8) * 2 / 14; glow2[j] = i > 256 ? 0 : boot_gauss[i]; }
    for(int i = 0; i < CORE_N; i++) sq4[i] = isqrt((uint32_t)i << 4);
}

/* V210OFF: the same for any picture. ahead(): its memory and the beam's tables, any time before; then tube_begin and off_frame
   from OFF_HOLD_MS on (the picture is on the panel already) */
bool tube_ahead(void) { return crt_get(PAL_PX); }
static int light_of(uint16_t c)         /* its brightest channel, 0 to 31 */
{
    int r = c >> 11, g = c >> 6 & 31, b = c & 31;
    return r > g ? r > b ? r : b : g > b ? g : b;
}
bool tube_begin(tube_src_t src, uint8_t const c[3], uint16_t const *pal, int npal)
{
    if(!tube_ahead()) return false;
    whole = true;
    whole_row = src;
    whole_pal = pal;
    pal_n = npal;
    pal_all = false;
    tint_from(c);
    off_shown = true;
    lit0 = 0; lit1 = H;
    whole_lit = whole_grey = 0;
    memset(ends, 90, sizeof ends);      /* (not to be read: a light of its own) */
    for(int i = 0; i < PAST_N; i++) for(int j = 0; j < 16; j++)
        past_px[j >> 2][i][j & 3] = out565(i * tint.c[0] >> 3, i * tint.c[1] >> 3, i * tint.c[2] >> 3, bayer[j >> 2][j & 3]);
    if(!src) return true;
    int sum[2][W / 4], all = 0, some = 0;
    memset(sum, 0, sizeof sum);
    if(!pal) memset(pal_now, 0, 65536 * 2);
    for(int y = 0; y < H; y++) {
        uint16_t const *s = src(y);
        uint32_t const *l = (uint32_t const *)s;
        uint32_t *m = row_new[y], a = ~l[0], b = 0;
        memset(m, 0, 16);
        for(int x = 0; x < W / 4; x++, l += 2) {
            if(l[0] == a && l[1] == b) continue;
            m[x >> 5] |= 1u << (31 - (x & 31));
            a = l[0]; b = l[1];
            for(int i = 0; i < 4 && !pal; i++) {
                uint16_t c = s[x * 4 + i];
                if(pal_now[c]) continue;
                pal_now[c] = 1;
                if(pal_n < PAL_MOST) pal_key[pal_n++] = c; else pal_all = true;
            }
        }
        if(y % 6 != 2) continue;
        for(int x = 0; x < W / 4; x++) {
            int c = s[x * 4 + (y & 3)], v = light_of(pal ? pal[c] : (uint16_t)c);
            all += v;
            some += v > 0;
            if(y < 30) sum[0][x] += v;
            else if(y >= H - 30) sum[1][x] += v;
        }
    }
    if(pal_all) pal_n = 4096;
    whole_lit = all * 256 / (37 * (W / 4) * 31);
    whole_grey = some * 256 / (37 * (W / 4));
    /* each end's light, smeared sideways as light is */
    for(int e = 0; e < 2; e++) for(int x = 0; x < W / 4; x++) {
        int a = 0, n = 0;
        for(int d = -6; d <= 6; d++) if(x + d >= 0 && x + d < W / 4) { int w = 7 - (d < 0 ? -d : d); a += sum[e][x + d] * w; n += w; }
        ends[e][x] = (uint8_t)(a * 255 / (n * 5 * 31));
    }
    return true;
}

bool off_begin(uint16_t const *still)
{
    if(!crt_get(box_px())) return false;
    off_rewind(still);
    /* the boxes' pixels (boot_still drew the still: its boxes and glow are
       this picture's) */
    off_boxes();
    for(int r = 0; r < H; r++) off_still_row(r, still + r * W);
    off_tables();
    return true;
}

typedef struct {
    int hh;                     /* the picture's half height, Q8 px (0: none) */
    int kq, g;                  /* its rows per row and its gain, Q8 */
    int mr, mg, mb, spill;      /* its sums to light (Q8), its spill */
    int hl, rc;                 /* the beam: half length, core radius (Q4 px) */
    int ci, g1, g2;             /* core, glow, halo (Q8; all 0: no beam) */
    int own, sum[3];            /* a whole picture: its own colours' part and the tint's, Q12 light to a sum's step */
    int veil, soft, end;        /* the beam's light all over it; how soft its ends are (Q8 px), the light past them (Q8) */
} look_t;

static void look_at(int ms, look_t *k)
{
    memset(k, 0, sizeof *k);
    if(ms >= OFF_MS) return;
    if(ms < T_BEAT) {
        int u = prog16(ms + OFF_FRAME_MS, T_SQUASH, OFF_SQUASH_MS);     /* (V200SNAP: each part moves from its first frame) */
        int hh = (int)(((int64_t)(H / 2 * 256) * (65536 - sq16(u))) >> 16);  /* faster and faster */
        if(hh < LINE_HH) hh = LINE_HH;
        k->hh = hh;
        int kq = (H * 256 * 128) / hh;
        int g = 256 + (((kq - 256) * GAIN) >> 8);
        int m = smooth16(u) >> 8;
        k->kq = kq; k->g = g;
        int64_t base = (int64_t)4080 * 256 * g;
        k->mr = (int)(base / (31 * 16 * (int64_t)kq));
        k->mr = (int)((int64_t)k->mr * (256 - ((tint.fall[0] * m) >> 8)) >> 8);
        k->mg = (int)(base / (63 * 16 * (int64_t)kq) * (256 - ((tint.fall[1] * m) >> 8)) >> 8);
        k->mb = (int)(base / (31 * 16 * (int64_t)kq) * (256 - ((tint.fall[2] * m) >> 8)) >> 8);
        if(whole) {
            /* a dark picture gets brighter as it narrows, as the still does; a light one has the colour sooner and dims:
               it must not flash */
            int dark = 256 - whole_lit, gain = 256 + ((g - 256) * (dark * dark >> 8) >> 8), t = 256 - m;
            t = (t * dark + (t * t >> 8) * whole_lit) >> 8;
            gain = gain * (256 - (whole_lit * (256 - t) >> 10)) >> 8;
            int one = 4080 * 4096 / 992;                /* (a sum of 32 shares: 992 is full) */
            k->own = (one * gain >> 8) * t >> 8;
            for(int i = 0; i < 3; i++) k->sum[i] = ((one * gain >> 8) * (256 - t) >> 8) * tint.c[i] / 255;
            k->soft = (EDGE_MIN * 256 + (EDGE_MAX - EDGE_MIN) * m) * (128 + whole_lit) >> 7;       /* (the lighter, the softer: it would be seen) */
            if(k->soft > hh / 2) k->soft = hh / 2;
            k->veil = ((VEIL * (dark * dark >> 8) >> 8) * (m * m >> 8) >> 8) * whole_grey >> 8;
            k->end = (SPILL_AMP * (m < 64 ? m * 4 : 256) >> 8) * (256 - (whole_lit * 5 >> 3)) >> 8;    /* (never brighter than itself) */
        }
        k->spill = (SPILL * m) >> 8;
        int b = prog16(BEAM_HH - hh, 0, BEAM_HH - LINE_HH);
        k->ci = smooth16(b) >> 8;
        k->hl = HL0;
        k->rc = LINE_R;
        k->g1 = (G1_LINE * k->ci) >> 8;
        if(u >= 65536) k->hh = 0;       /* (V200SNAP: closed: the beam covers it, and adding it up took 70 ms) */
        return;
    }
    k->ci = 256;
    k->spill = SPILL;
    if(ms < T_SHRINK) {
        k->hl = HL0; k->rc = LINE_R; k->g1 = G1_LINE;
        return;
    }
    if(ms < T_DOT) {
        int u = prog16(ms + OFF_FRAME_MS, T_SHRINK, OFF_SHRINK_MS);
        int left = 65536 - (u + 3 * sq16(u)) / 4;           /* faster and faster */
        k->hl = (int)(((int64_t)(W * 8) * left) >> 16);     /* (from the panel's edge: past it nothing would be seen to move) */
        int c = 65536 - left;                               /* how far it has closed */
        int c2 = sq16(c), c4 = sq16(c2), c6 = (int)(((int64_t)c4 * c2) >> 16);
        k->rc = LINE_R + (((DOT_R - LINE_R) * c6) >> 16);   /* thicker only at the very end */
        k->g1 = G1_LINE + (((G1_DOT - G1_LINE) * c2) >> 16);
        k->g2 = (G2_DOT * (int)(((int64_t)c2 * c) >> 16)) >> 16;      /* the halo as it closes */
        return;
    }
    /* the dot: out (the core first; the glow lingers) */
    int v = prog16(ms + OFF_FRAME_MS, T_DOT, OFF_DOT_MS + OFF_FRAME_MS);
    int a = 65536 - v, a2 = sq16(a);
    k->hl = 0;
    k->rc = DOT_R - (((DOT_R - END_R) * v) >> 16);
    k->ci = a2 >> 8;
    k->g1 = (G1_DOT * ((a2 + a) >> 1)) >> 16;
    k->g2 = (G2_DOT * a) >> 16;
    k->spill = (SPILL * a) >> 16;
}

static bool beam_on(look_t const *k) { return k->ci || k->g1 || k->g2; }

/* how far the beam's light reaches from its segment, Q4 px */
static int beam_reach(look_t const *k)
{
    int reach = (k->g2 ? G2_REACH : G1_REACH) * 16, cr = k->rc + RIM_W + 16;
    return cr > reach ? cr : reach;
}

/* n times 4 columns of the glow (apart: with registers of its own it takes half the time) */
static void __attribute__((noinline, optimize("O2"))) glow_row(uint32_t *o, uint8_t const *g, int n, int crow, uint32_t const *t)
{
    int const most = (GLUT_N - 1) * 2;
    for(; n > 0; n--, g += 4, o += 2) {
        int i = *g * crow >> 16 << 1;
        if(i > most) i = most;
        o[0] = t[i]; o[1] = t[i + 1];
    }
}

/* emit() for a pixel whose tint channel is over full, apart: the boxes' four copies below share it. That channel stays full; what is
   over goes into the other two. sd: the spill and the dither */
static uint16_t __attribute__((noinline, optimize("O2"))) emit_px(int r, int g, int b, int sd)
{
    int const m = tint.main, d = sd & 255, s = ((m == 0 ? r : m == 1 ? g : b) - 4080) * (sd >> 8) >> 8;
    int r5 = 31, g6 = 63, b5 = 31;
    if(m != 0) { r5 = (r + (s * tint.white[0] >> 2) + d * 8) >> 7; if(r5 > 31) r5 = 31; }
    if(m != 1) { g6 = (g + (s * tint.white[1] >> 2) + d * 4) >> 6; if(g6 > 63) g6 = 63; }
    if(m != 2) { b5 = (b + (s * tint.white[2] >> 2) + d * 8) >> 7; if(b5 > 31) b5 = 31; }
    return (uint16_t)(r5 << 11 | g6 << 5 | b5);
}

/* the squash on output row y: false if it is black there. light: its light
   into lr/lg/lb over [*e0, *e1) (the beam is added after); else its pixels
   straight into o, all of the row */
static bool __attribute__((noinline, optimize("O2"))) squash_row(look_t const *k, int y, uint16_t *o, bool light, int *e0, int *e1)
{
    int top = CY * 256 - k->hh, bot = CY * 256 + k->hh;
    int v0 = y * 256 > top ? y * 256 : top, v1 = (y + 1) * 256 < bot ? (y + 1) * 256 : bot;
    if(v1 <= v0) return false;
    /* the rows of the picture under it, Q8, and their shares (Q4) */
    uint32_t span = 2 * k->hh;      /* (both at most H * 256: the product has room in 32 bits, and a 64-bit division takes 5 times as long) */
    int s0 = (int)((uint32_t)(v0 - top) * (H * 256) / span), s1 = (int)((uint32_t)(v1 - top) * (H * 256) / span);
    if(s1 > H * 256) s1 = H * 256;
    int r0 = s0 >> 8, r1 = (s1 - 1) >> 8;
    if(r1 - r0 > 255) r1 = r0 + 255;
    uint8_t w[256];
    int gs = 0;
    for(int r = r0; r <= r1; r++) {
        int lo = s0 > r * 256 ? s0 : r * 256, hi = s1 < (r + 1) * 256 ? s1 : (r + 1) * 256;
        w[r - r0] = (hi - lo + 8) >> 4;
        gs += w[r - r0] * gy[r];
    }
    /* the glow: gx times this (the light, 8-bit red, is gx x crow >> 16) */
    int crow = gs ? (int)(((int64_t)1142400 * k->g * gs) / ((int64_t)16128 * 16 * k->kq)) : 0;
    bool inb[2];
    int a = crow ? 0 : W, z = crow ? glow_x1 : 0;
    for(int b = 0; b < 2; b++) {
        inb[b] = r1 >= box[b][1] && r0 < box[b][3] && box[b][2] > box[b][0];
        if(inb[b]) { if(box[b][0] < a) a = box[b][0]; if(box[b][2] > z) z = box[b][2]; }
    }
    /* V110FIXES: the name is under the wordmark, so its columns are added up with that box's */
    boot_owner_t const *own = boot_owner && r1 >= OWNER_Y && r0 < OWNER_Y + OWNER_H ? boot_owner : NULL;
    int nx0 = 0, nx1 = 0;
    if(own) {
        inb[1] = true;
        nx0 = OWNER_X + own->x0; nx1 = OWNER_X + own->x1;
        if(nx0 < a) a = nx0;
        if(nx1 > z) z = nx1;
    }
    if(z <= a) return false;
    uint8_t const *br = bayer[y & 3];
    if(light) {
        *e0 = a; *e1 = z;
        for(int x = a; x < z; x++) {
            int i = (gx[x] * crow) >> 16;
            if(i >= GLUT_N) i = GLUT_N - 1;
            lr[x] = bar[i][0]; lg[x] = bar[i][1]; lb[x] = bar[i][2];
        }
    }
    else {
        /* 4 columns at a time (one gx; the 4 pixels of a row's dither) */
        a &= ~3;
        z = (z + 3) & ~3;
        memset(o, 0, a * 2);
        memset(o + z, 0, (W - z) * 2);
        uint16_t const (*g)[4] = glut[y & 3];
        int gz = crow ? (z < glow_x1 ? z : glow_x1) : a;
        glow_row((uint32_t *)(o + a), gx + a, (gz - a) >> 2, crow, (uint32_t const *)g);
        if(gz < z) memset(o + gz, 0, (z - gz) * 2);
    }
    /* the boxes: the picture's own pixels added up (and the glow's where a
       row of it is outside the box), over the glow; only the columns where
       it is more than the glow on one of the rows (the glow drew the rest) */
    for(int b = 0; b < 2; b++) {
        if(!inb[b]) continue;
        int x0 = box[b][0], bw = box[b][2] - x0, m0 = W, m1 = 0;
        for(int r = r0 > box[b][1] ? r0 : box[b][1]; r <= r1 && r < box[b][3]; r++) {
            uint16_t const *s = mspan[b][r - box[b][1]];
            if(!w[r - r0] || s[1] <= s[0]) continue;
            if(s[0] < m0) m0 = s[0];
            if(s[1] > m1) m1 = s[1];
        }
        bool named = b && own;
        if(named) { if(nx0 < m0) m0 = nx0; if(nx1 > m1) m1 = nx1; }
        if(m1 <= m0) continue;
        /* shares of 32 at most in the packed word, then into trb/tg */
        int cw = 0, nfl = 0;
        for(int x = m0; x < m1; x++) acc[x] = 0;
        for(int r = r0; r <= r1; r++) {
            uint32_t wr = w[r - r0];
            if(!wr) continue;
            if(cw + (int)wr > 32) {
                for(int x = m0; x < m1; x++) {
                    uint32_t c = acc[x];
                    uint32_t rb = (c & 2047) | (c >> 22) << 16, g = (c >> 11) & 2047;
                    if(nfl) { trb[x] += rb; tg[x] += g; } else { trb[x] = rb; tg[x] = g; }
                    acc[x] = 0;
                }
                nfl++; cw = 0;
            }
            cw += wr;
            if(r >= box[b][1] && r < box[b][3]) {
                uint32_t const *p = markpx + box_at[b] + (r - box[b][1]) * bw - x0;
                int e = named && box[b][2] < m1 ? box[b][2] : m1;     /* (past the box: the glow, too faint to add) */
                int x = named && x0 > m0 ? x0 : m0;
                for(; x + 4 <= e; x += 4) {     /* (four at a time: a third less, and it is most of a frame) */
                    acc[x] += wr * p[x]; acc[x + 1] += wr * p[x + 1]; acc[x + 2] += wr * p[x + 2]; acc[x + 3] += wr * p[x + 3];
                }
                for(; x < e; x++) acc[x] += wr * p[x];
            }
            else if(named && r >= OWNER_Y && r < OWNER_Y + OWNER_H) {
                uint8_t const *nb = own->bits[r - OWNER_Y];
                uint32_t const c = wr * (31u | 0x7e0u << 6 | 31u << 22);
                for(int i = own->x0 >> 3; i <= (own->x1 - 1) >> 3; i++) {
                    uint32_t *a8 = acc + OWNER_X + i * 8;
                    for(uint32_t m = (uint32_t)nb[i] << 24; m; m <<= 1, a8++) if((int32_t)m < 0) *a8 += c;
                }
            }
            else if(gy[r]) {
                uint8_t const *d = bayer[r & 3];
                for(int x = m0; x < m1; x++) {
                    uint32_t c = bglut[(gx[x] * gy[r]) >> 10][d[x & 3]];
                    acc[x] += wr * ((c >> 11) | (c & 0x7e0) << 6 | (c & 31) << 22);
                }
            }
        }
        if(nfl) {
            for(int x = m0; x < m1; x++) {
                uint32_t c = acc[x];
                trb[x] += (c & 2047) | (c >> 22) << 16; tg[x] += (c >> 11) & 2047;
            }
        }
        if(light) {
            for(int x = m0; x < m1; x++) {
                uint32_t c = acc[x];
                int sr = c & 2047, sg = (c >> 11) & 2047, sb = c >> 22;
                if(nfl) { sr = trb[x] & 0xffff; sb = trb[x] >> 16; sg = tg[x]; }
                lr[x] = (sr * k->mr) >> 8; lg[x] = (sg * k->mg) >> 8; lb[x] = (sb * k->mb) >> 8;
            }
            continue;
        }
        /* out565 and emit with the sums' scaling in one step:
           ((s x m >> 8) + d x 8) >> 7 is (s x m + d x 2048) >> 15 */
        int const mr = k->mr, mg = k->mg, mb = k->mb, spill = k->spill, lead = tint.main;
        int const most = spill ? 4080 * 256 + 255 : 0x7fffffff;     /* past it the tint's channel spills (emit) */
#define SUMS_PIX(X, D) do { \
            uint32_t c = acc[X]; \
            int sr = c & 2047, sg = (c >> 11) & 2047, sb = c >> 22; \
            int vr = sr * mr, vg = sg * mg, vb = sb * mb; \
            int r5 = (vr + (D) * 2048) >> 15, g6 = (vg + (D) * 1024) >> 14, b5 = (vb + (D) * 2048) >> 15; \
            if(r5 >= 31 || g6 >= 63 || b5 >= 31) {      /* full: cut off, or the tint's channel spills */ \
                if((lead == 0 ? vr : lead == 1 ? vg : vb) > most) { o[X] = emit_px(vr >> 8, vg >> 8, vb >> 8, spill << 8 | (D)); break; } \
                if(r5 > 31) r5 = 31; \
                if(g6 > 63) g6 = 63; \
                if(b5 > 31) b5 = 31; \
            } \
            o[X] = (uint16_t)(r5 << 11 | g6 << 5 | b5); \
        } while(0)
        int x = m0;
        while(x < m1) {
            if(!nfl && !(x & 3)) {
                int const d0 = br[0], d1 = br[1], d2 = br[2], d3 = br[3];
                for(; x + 4 <= m1; x += 4) { SUMS_PIX(x, d0); SUMS_PIX(x + 1, d1); SUMS_PIX(x + 2, d2); SUMS_PIX(x + 3, d3); }
                if(x >= m1) break;
            }
            /* the odd ones at the ends; and sums of more than 32 shares (fewer rows) */
            uint32_t c = acc[x];
            uint32_t rb = nfl ? trb[x] : (c & 2047) | (c >> 22) << 16;
            int sg = nfl ? (int)tg[x] : (int)(c >> 11 & 2047);
            o[x] = emit_some(((int)(rb & 0xffff) * mr) >> 8, (sg * mg) >> 8, ((int)(rb >> 16) * mb) >> 8, spill, br[x & 3]);
            x++;
        }
#undef SUMS_PIX
    }
    return true;
}

/* the beam's light at a pixel dx, dy (Q4 px) from its segment */
static inline void beam_at(look_t const *k, int dx, int dy2, int c3[6], int *R, int *G, int *Bl)
{
    int d2 = dx * dx + dy2;                                     /* Q8 px^2 */
    int r = 0, g = 0, b = 0;
    int j = d2 >> 6;
    int gl = (j < G1_N ? k->g1 * glow1[j] : 0) + (j < G2_N ? k->g2 * glow2[j] : 0);   /* Q16 */
    if(gl) { gl >>= 8; r = tint.glow[0] * gl; g = tint.glow[1] * gl; b = tint.glow[2] * gl; }
    int i = d2 >> 4;
    if(k->ci && i < CORE_N) {
        int d = sq4[i];
        int c = (k->rc - d + 8) * 16, cr = (k->rc + RIM_W - d + 8) * 16;
        c = c < 0 ? 0 : c > 256 ? 256 : c;
        cr = cr < 0 ? 0 : cr > 256 ? 256 : cr;
        r += c3[0] * c + c3[3] * (cr - c); g += c3[1] * c + c3[4] * (cr - c); b += c3[2] * c + c3[5] * (cr - c);
    }
    *R = r >> 4; *G = g >> 4; *Bl = b >> 4;
}

/* the beam alone on row y: its pixels, all of the row. Along the segment the light is the same on the whole row: worked out
   once; only the two ends pixel by pixel */
__attribute__((optimize("O2")))
static void beam_row(look_t const *k, int y, uint16_t *o)
{
    int dy = y * 16 + 8 - CY * 16; if(dy < 0) dy = -dy;        /* Q4 px */
    int reach = beam_reach(k);
    int a = 0, b = 0;
    if(dy < reach) {
        int rx = isqrt((uint32_t)(reach * reach - dy * dy)) + 16;   /* Q4 px beyond the segment */
        a = (CX * 16 - k->hl - rx) >> 4; b = ((CX * 16 + k->hl + rx) >> 4) + 1;
        if(a < 0) a = 0;
        if(b > W) b = W;
    }
    if(b <= a) { memset(o, 0, W * 2); return; }
    /* the segment: |x * 16 + 8 - CX * 16| <= hl */
    int ia = (CX * 16 - k->hl - 8 + 15 + 4096) / 16 - 256, ib = (CX * 16 + k->hl - 8 + 4096) / 16 - 256 + 1;
    if(ia < a) ia = a;
    if(ib > b) ib = b;
    if(ib < ia) ib = ia;
    int c3[6];
    for(int i = 0; i < 3; i++) { c3[i] = (tint.hot[i] * k->ci) >> 8; c3[i + 3] = (tint.rim[i] * k->ci) >> 8; }
    int dy2 = dy * dy, R, G, Bl;
    uint8_t const *br = bayer[y & 3];
    memset(o, 0, a * 2);
    memset(o + b, 0, (W - b) * 2);
    for(int x = a; x < b; x++) {
        if(x == ia && ib > ia) {
            beam_at(k, 0, dy2, c3, &R, &G, &Bl);
            uint16_t v[4];
            for(int j = 0; j < 4; j++) v[j] = emit_some(R, G, Bl, k->spill, br[j]);
            for(; x < ib; x++) o[x] = v[x & 3];
            if(x >= b) break;
        }
        int dx = x * 16 + 8 - CX * 16; if(dx < 0) dx = -dx;
        dx -= k->hl; if(dx < 0) dx = 0;
        beam_at(k, dx, dy2, c3, &R, &G, &Bl);
        o[x] = emit(R, G, Bl, k->spill, br[x & 3]);
    }
}

/* the beam's light on row y while it is as wide as the panel: the same all along */
static void beam_in(look_t const *k, int y, int v[3])
{
    int dy = y * 16 + 8 - CY * 16, c3[6];
    for(int i = 0; i < 3; i++) { c3[i] = (tint.hot[i] * k->ci) >> 8; c3[i + 3] = (tint.rim[i] * k->ci) >> 8; }
    beam_at(k, 0, dy * dy, c3, &v[0], &v[1], &v[2]);
}

/* V210OFF: the same for a whole picture. A row of it is keys (its colours; in the OS hook the numbers of its colours), and what
   each colour is by now is worked out once a frame (whole_map), so a pixel is looked up. A row of the frame is one, two or four
   of the picture's, evenly over what it covers. Nearly all of a screen is runs: four pixels as the four before them are
   copied (row_new says which are not). As squash_row does it a frame of HOME took 95 ms */
static void whole_map(look_t const *k)
{
    int v0 = k->veil * tint.c[0] >> 8, v1 = k->veil * tint.c[1] >> 8, v2 = k->veil * tint.c[2] >> 8;
    for(int i = 0; i < pal_n; i++) {
        /* (more colours than a list holds: 4096 stand for all) */
        uint32_t key = pal_all ? (uint32_t)((i & 0xf00) << 4 | (i & 0xf0) << 3 | (i & 15) << 1) : whole_pal ? (uint32_t)i : pal_key[i];
        uint32_t c = whole_pal ? whole_pal[i] : key;
        int r = c >> 11, g = c >> 5 & 63, b = c & 31, l = light_of((uint16_t)c);
        uint16_t o = out565(((r * k->own + l * k->sum[0]) >> 7) + v0, (((g * k->own >> 1) + l * k->sum[1]) >> 7) + v1,
                            ((b * k->own + l * k->sum[2]) >> 7) + v2, 8);
        pal_now[key] = o;
        if(pal_all) for(uint32_t j = 1; j < 16; j++) pal_now[key | (j & 8) << 8 | (j & 6) << 4 | (j & 1)] = o;
    }
}
static void __attribute__((noinline, optimize("O2"))) fill4(uint32_t *q, uint32_t a, uint32_t b, int n)
{
    for(; n >= 4; n -= 4, q += 8) { q[0] = a; q[1] = b; q[2] = a; q[3] = b; q[4] = a; q[5] = b; q[6] = a; q[7] = b; }
    for(; n > 0; n--, q += 2) { q[0] = a; q[1] = b; }
}
/* n rows of the picture in one: two pixels a word */
static inline uint32_t two_now(uint16_t const *now, uint32_t c) { return (uint32_t)now[c >> 16] << 16 | now[c & 0xffff]; }
static inline uint32_t half(uint32_t a, uint32_t b) { return (a & b) + (((a ^ b) & 0xf7def7deu) >> 1); }
static void __attribute__((noinline, optimize("O2"))) rows_in_one(uint32_t const *const *p, int n, uint32_t const *fresh, uint32_t *o)
{
    uint16_t const *now = pal_now;
    uint32_t bits = 0;
    for(int x = 0; x < W / 2; ) {
        if(!(x & 63)) bits = *fresh++;
        if((int32_t)bits >= 0) {
            int e = x;
            do { x += 2; bits += bits; } while((int32_t)bits >= 0 && (x & 63) && x < W / 2);
            fill4(o + e, o[e - 2], o[e - 1], (x - e) >> 1);
            continue;
        }
        bits += bits;
        for(int e = x + 2; x < e; x++) {
            uint32_t c = p[0][x], v = two_now(now, c);
            if(n == 2) { uint32_t d = p[1][x]; if(d != c) v = half(v, two_now(now, d)); }
            else if(n > 2) {
                uint32_t d = p[1][x], e = p[2][x], f = p[3][x];
                if((c ^ d) | (c ^ e) | (c ^ f)) v = half(half(v, two_now(now, d)), half(two_now(now, e), two_now(now, f)));
            }
            o[x] = v;
        }
    }
}
static bool __attribute__((noinline, optimize("O2"))) whole_line(look_t const *k, int y, uint16_t *o, bool beam)
{
    int dy = y * 256 + 128 - CY * 256, in = k->hh - (dy < 0 ? -dy : dy);        /* how far inside its end, Q8 px */
    int f = in <= 0 ? 0 : in >= k->soft ? 256 : in * 256 / k->soft, i = -in * 64 / (SPILL_SG * 256);
    f = f * f * (768 - 2 * f) >> 16;
    int const spilt = in > 0 ? k->end * (256 - f) >> 8 : i <= 256 ? boot_gauss[i] * k->end >> 8 : 0;
    uint32_t fresh[4] = { 0 };
    if(!f && !spilt && !beam) return false;
    if(f && whole_row) {
        uint32_t const *p[4];
        int step = (H * 128 * 256) / k->hh;     /* the picture's rows in one, Q8 */
        int n = step < 640 ? 2 : 4, at = (y * 256 - CY * 256 + k->hh) * step / 256 + step / (2 * n);
        for(int i = 0; i < n; i++, at += step / n) {
            int r = at < 0 ? 0 : at >> 8;
            if(r >= H) r = H - 1;
            p[i] = (uint32_t const *)whole_row(r);
            for(int j = 0; j < 4; j++) fresh[j] |= row_new[r][j];
        }
        if(n == 2 && p[0] == p[1]) n = 1;
        rows_in_one(p, n, fresh, (uint32_t *)o);
        if(f == 256 && !beam) return true;
    }
    else memset(o, 0, W * 2);
    uint8_t const *side = ends[dy > 0], *br = bayer[y & 3];
    if(!beam) {
        /* its soft end and the light past it: never more than full together */
        uint32_t const part = (uint32_t)f >> 3, two = 0x7e0f81f;
        for(int g = 0; g < W / 4; g++, o += 4) {
            uint16_t const *s = past_px[y & 3][side[g] * spilt >> 9];
            if(!f) { ((uint32_t *)o)[0] = ((uint32_t const *)s)[0]; ((uint32_t *)o)[1] = ((uint32_t const *)s)[1]; continue; }
            for(int j = 0; j < 4; j++) {
                uint32_t c = o[j];
                c = ((c | c << 16) & two) * part >> 5 & two;
                o[j] = (uint16_t)((c | c >> 16) + s[j]);
            }
        }
        return true;
    }
    /* the beam over it, as wide as the panel: the same light all along */
    int add[3], was = -1;
    beam_in(k, y, add);
    for(int g = 0; g < W / 4; g++, o += 4) {
        int e = side[g] * spilt >> 9 << 5;
        if(e == was && !(fresh[g >> 5] << (g & 31) >> 31)) { ((uint32_t *)o)[0] = ((uint32_t *)o)[-2]; ((uint32_t *)o)[1] = ((uint32_t *)o)[-1]; continue; }
        was = e;
        int e0 = add[0] + (e * tint.c[0] >> 8), e1 = add[1] + (e * tint.c[1] >> 8), e2 = add[2] + (e * tint.c[2] >> 8);
        for(int j = 0; j < 4; j++) {
            int c = o[j];
            o[j] = emit(((c >> 11) * 132 * f >> 8) + e0, ((c >> 5 & 63) * 65 * f >> 8) + e1, ((c & 31) * 132 * f >> 8) + e2, k->spill, br[j]);
        }
    }
    return true;
}

/* row y of the frame k: lit rows [n0, n1), the beam's [b0, b1) */
__attribute__((optimize("O2")))
static inline void off_row(look_t const *k, int y, uint16_t *o, int n0, int n1, int b0, int b1)
{
    if(y < n0 || y >= n1) { memset(o, 0, W * 2); return; }
    bool beam = y >= b0 && y < b1;
    int e0 = W, e1 = 0;
    if(whole && k->hh) { if(!whole_line(k, y, o, beam)) memset(o, 0, W * 2); return; }
    if(!k->hh || !squash_row(k, y, o, beam, &e0, &e1)) {
        if(beam) beam_row(k, y, o);           /* the beam alone */
        else memset(o, 0, W * 2);
        return;
    }
    if(!beam) return;
    /* the beam's light over it: as wide as the panel now, the same all along */
    int v[3];
    uint16_t alone[4];
    uint8_t const *br = bayer[y & 3];
    beam_in(k, y, v);
    for(int j = 0; j < 4; j++) alone[j] = emit_some(v[0], v[1], v[2], k->spill, br[j]);
    for(int x = 0; x < e0; x++) o[x] = alone[x & 3];
    for(int x = e0; x < e1; x++) o[x] = emit(lr[x] + v[0], lg[x] + v[1], lb[x] + v[2], k->spill, br[x & 3]);
    for(int x = e1; x < W; x++) o[x] = alone[x & 3];
}

__attribute__((optimize("O2")))
int off_frame(int ms, uint16_t *out, int rows[2])
{
    rows[0] = rows[1] = 0;
    if(!off_shown) {
        /* the cut: the still, all of the panel */
        off_shown = true;
        if(out != off_src) memcpy(out, off_src, W * H * 2);
        lit0 = 0; lit1 = H;
        rows[1] = H;
        return 1;
    }
    if(ms < T_SQUASH) return 0;                 /* held */
    look_t k;
    look_at(ms, &k);
    /* the rows lit now: the picture's band and the beam's */
    int n0 = H, n1 = 0, b0 = H, b1 = 0;
    if(k.hh) { n0 = (CY * 256 - k.hh) >> 8; n1 = (CY * 256 + k.hh + 255) >> 8; }
    if(k.hh && whole) { n0 -= SPILL_REACH; n1 += SPILL_REACH; }
    if(beam_on(&k)) {
        int r = (beam_reach(&k) + 15) / 16;
        b0 = CY - r; b1 = CY + r;
        if(b0 < n0) n0 = b0;
        if(b1 > n1) n1 = b1;
    }
    if(n0 < 0) n0 = 0;
    if(n1 > H) n1 = H;
    if(n1 <= n0) n0 = n1 = 0;
    /* to send: those and the ones lit before (4 at a time: the transfer's unit) */
    int s0 = H, s1 = 0;
    if(lit1 > lit0) { s0 = lit0; s1 = lit1; }
    if(n1 > n0) { if(n0 < s0) s0 = n0; if(n1 > s1) s1 = n1; }
    if(s1 <= s0) { lit0 = lit1 = 0; return 0; }
    s0 &= ~3; s1 = (s1 + 3) & ~3;
    if(s1 > H) s1 = H;
    if(k.hh && whole) whole_map(&k);
    int const over = whole && !whole_row ? k.hh : 0;    /* (a picture that can't be read: its rows stay as they are) */
    bool open = false;
    for(int y = s0; y < s1; y++) {
        if((y < CY ? CY - 1 - y : y - CY) * 256 + 256 <= over) { open = false; continue; }
        if(!open) { BOOT_ROWS(y, s1); open = true; }
        uint16_t *o = BOOT_ROW(out, y);
        off_row(&k, y, o, n0, n1, b0, b1);
        BOOT_ROW_DONE(y, o);
    }
    lit0 = n0; lit1 = n1;
    rows[0] = s0; rows[1] = s1;
    return 1;
}

/* ---- V200SNAP: as an effect (offfx.h): drawn ahead, a few ms a step */
#if !defined(BOOT_NO_PLAY) && !defined(BOOT_HOOK)
#include "offfx.h"
#define STEP_ROWS 4
/* V200ANIM: the still alone (offstyle.c: with the other effects, and at the start) */
/* V300HEAP: it is drawn in the tube's own memory where that is there: its tables are made after it. 132 KB of its own, asked for in a quiet moment of
   a form that had all there was, got nothing, and the power-off was to begin with a black picture */
static bool in_tube;
static unsigned still_room(bool name) { return sizeof(shapes_t) + (name ? NAME_E : OWN_E) * sizeof(edge_t) + (name ? NAME_EI : OWN_EI) * 2 * sizeof(uint16_t); }
void boot_still_drop(void)
{
    if(!in_tube) free(sh);
    else if(sh && crt) beam_tables();
    in_tube = false;
    sh = NULL;
}
bool boot_still_step(uint16_t *first, int step, bool name)
{
    if(step == 0) {
        boot_still_drop();
        unsigned const size = still_room(name);
        in_tube = crt && size <= (unsigned)CRT_STILL + crt_px * 4u;
        sh = in_tube ? (void *)crt : malloc(size);
        if(!sh) return false;
        sh->most_e = name ? NAME_E : OWN_E;
        sh->most_ei = name ? NAME_EI : OWN_EI;
        sh->eidx = (uint16_t *)(sh->E + sh->most_e);
        sh->tmp = sh->eidx + sh->most_ei;
        name_on = name;
        still_begin();
        return true;
    }
    if(step > H / STEP_ROWS || !sh) return false;
    still_rows_to(first, (step - 1) * STEP_ROWS, step * STEP_ROWS);
    if(step == H / STEP_ROWS) boot_still_drop();
    return true;
}
static bool crt_prep(uint16_t *first, int step)
{
    int const rows = H / STEP_ROWS;
    if(step == 0) {                     /* (enough for both) */
        int const all = ((int)still_room(off_style() == ST_NAME) - CRT_STILL + 3) / 4, boxes = box_px();
        boot_still_drop();
        crt_get(all > boxes ? all : boxes);
    }
    if(step <= rows) return boot_still_step(first, step, off_style() == ST_NAME);
    step -= rows + 1;
    if(step == 0) { if(crt_get(box_px())) off_boxes(); return crt != NULL; }
    if(step <= rows) {
        for(int r = (step - 1) * STEP_ROWS; r < step * STEP_ROWS; r++) off_still_row(r, first + r * W);
        return true;
    }
    off_tables();
    return false;
}
static bool crt_begin(uint16_t const *first)
{
    if(!crt) return false;
    off_rewind(first);
    int r[2];
    off_frame(0, (uint16_t *)first, r);         /* (the first picture is on the panel already) */
    return true;
}
/* for the OS hook (oshook.c): what the still ready now is made with, and only its colour */
void boot_look(boot_look_t *o)
{
    memcpy(o->c, tint.c, 3);
    o->cx = (int16_t)mark_cx;
    for(int b = 0; b < 2; b++) for(int i = 0; i < 4; i++) o->box[b][i] = (int16_t)mark_box[b][i];
}
static void crt_end(void) { off_end(); boot_still_drop(); }
off_effect_t const off_crt = { "CG100+", OFF_HOLD_MS, OFF_MS, false, crt_prep, crt_begin, off_frame, crt_end };
#endif
