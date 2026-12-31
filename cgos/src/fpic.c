/* V210FORMLOOK: the drawing beside a form (fpic.h) */
#include "fpic.h"
#include "formview.h"
#include "words.h"
#include "eqapp.h"
#include "lines.h"
#include "gt.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

#define RAD 0.017453292519943295
enum { K_LINE_, K_DASH_, K_ARROW_, K_ARC_, K_DOT_, K_LABEL_ };
typedef struct { uint8_t kind, part, side, only; int16_t x0, y0, x1, y1, r, a0, a1; char t[30], less[14]; } op_t;       /* places: sixteenths of a pixel, in the frame */
#define OPS 90
static struct {
    op_t *op;
    int n, x0, y0, x1, y1, size;                /* the room; the letters' size (words.h) */
    void (*draw)(fp_t const *);
    unsigned key;
    double ox, oy;                              /* where the drawing's 0, 0 is */
    bool ok;
} pic;
static fp_t now;
static bool only;
void fp_lit(bool on) { only = on; }
static uint32_t (*taken)[9];                    /* a bit for each pixel of the room with a line or a letter on it, while a drawing is made */
#define TROWS 208

/* row i of the drawing in the form it is beside */
static int row_of(int i)
{
    fv_look_t const *k = now.f->look;
    return !k->map || (i >= 200 && i != FP_NONE) ? i : i < k->nmap ? k->map[i] : FP_NONE;
}
static op_t *add(int kind, int part, double x0, double y0, double x1, double y1)
{
    if(!pic.op || pic.n >= OPS) return NULL;
    op_t *o = &pic.op[pic.n++];
    *o = (op_t){ .kind = (uint8_t)kind, .part = (uint8_t)row_of(part), .only = only, .x0 = (int16_t)lround((x0 + pic.ox) * 16), .y0 = (int16_t)lround((y0 + pic.oy) * 16),
                 .x1 = (int16_t)lround((x1 + pic.ox) * 16), .y1 = (int16_t)lround((y1 + pic.oy) * 16) };
    return o;
}
void fp_line(double x0, double y0, double x1, double y1, int part) { add(K_LINE_, part, x0, y0, x1, y1); }
void fp_dash(double x0, double y0, double x1, double y1, int part) { add(K_DASH_, part, x0, y0, x1, y1); }
void fp_arrow(double x0, double y0, double x1, double y1, int part) { add(K_ARROW_, part, x0, y0, x1, y1); }
void fp_dot(double x, double y, int part) { add(K_DOT_, part, x, y, x, y); }
void fp_arc(double cx, double cy, double r, double a0, double a1, int part)
{
    op_t *o = add(K_ARC_, part, cx, cy, cx, cy);
    if(o) { o->r = (int16_t)lround(r * 16); o->a0 = (int16_t)lround(a0); o->a1 = (int16_t)lround(a1); }
}
void fp_measure(double x0, double y0, double x1, double y1, int part)
{
    double const L = hypot(x1 - x0, y1 - y0), ux = L > 0 ? (x1 - x0) / L : 1, uy = L > 0 ? (y1 - y0) / L : 0;
    fp_line(x0, y0, x1, y1, part);
    fp_line(x0 - 3 * uy, y0 + 3 * ux, x0 + 3 * uy, y0 - 3 * ux, part);
    fp_line(x1 - 3 * uy, y1 + 3 * ux, x1 + 3 * uy, y1 - 3 * ux, part);
}
void fp_ground(double x0, double y0, double x1, double y1)
{
    double const L = hypot(x1 - x0, y1 - y0), ux = (x1 - x0) / L, uy = (y1 - y0) / L;
    fp_line(x0, y0, x1, y1, FP_NONE);
    for(double s = 6; s < L; s += 9) fp_line(x0 + s * ux, y0 + s * uy, x0 + (s - 4) * ux - 4 * uy, y0 + (s - 4) * uy + 4 * ux, FP_NONE);
}
static void copy(char *to, int size, char const *s)        /* (never half of a two-byte character) */
{
    int n = 0;
    while(s && s[n]) {
        uint8_t const c = (uint8_t)s[n];
        int const k = (c == 0x7f || (c >= 0xe5 && c <= 0xe8)) && s[n + 1] ? 2 : 1;
        if(n + k > size - 1) break;
        memcpy(to + n, s + n, (size_t)k);
        n += k;
    }
    to[n] = 0;
}
void fp_label(double x, double y, int side, char const *text, char const *less, int part)
{
    if(!text || !*text) text = less;
    if(!text || !*text) return;
    op_t *o = add(K_LABEL_, part, x, y, x, y);
    if(!o) return;
    o->side = (uint8_t)side;
    /* a text that is too long to be whole here is the short one's turn */
    copy(o->t, sizeof o->t, strlen(text) < sizeof o->t || !less ? text : less);
    copy(o->less, sizeof o->less, less);
}

//--- a form's rows ------------------------------------------------------------------------

char const *fp_text(int i) { return fv_text(now.f, row_of(i), now.answer); }
bool fp_has(int i) { return fv_has(now.f, row_of(i), now.answer); }
bool fp_gone(int i) { return fv_gone(now.f, row_of(i), now.answer); }
double fp_num(int i, double none) { return fv_num(now.f, row_of(i), now.answer, none); }
bool fp_pair(double *x, double *y) { return now.answer && fv_pair(x, y); }
double fp_at(int i, double x, bool *ok) { return fv_at(now.f, row_of(i), x, ok); }
int fp_pick(int i) { i = row_of(i); return i == FP_NONE ? 0 : i >= FP_IS(0) ? i - FP_IS(0) : now.f->picked(i); }
void fp_row(double x, double y, int side, int i)
{
    char const *sym = fv_sym(now.f, row_of(i)), *t = fp_text(i);
    fp_label(x, y, side, t ? t : sym, sym, i);
}

//--- a slope ------------------------------------------------------------------------------

fp_slope_t fp_slope(double angle, double x0, double y0, double x1)
{
    fp_slope_t k = { x0, y0, cos(angle * RAD), sin(angle * RAD), 0, 1 };
    k.len = (x1 - x0) / k.c;
    fp_line(x0, y0, x1, y0, FP_NONE);
    if(angle > 0) { fp_line(x1, y0, x1, y0 - k.len * k.s, FP_NONE); fp_line(x0, y0, x1, y0 - k.len * k.s, FP_NONE); }
    return k;
}
void fp_on(fp_slope_t const *k, double s, double u, double *x, double *y)
{
    *x = k->x + s * k->c - u * k->s;
    *y = k->y - s * k->s - u * k->c;
}
void fp_block(fp_slope_t const *k, double s, double half, int part, double *x, double *y)
{
    double px[4], py[4];
    for(int i = 0; i < 4; i++) fp_on(k, s + (i == 1 || i == 2 ? half : -half), i >= 2 ? 2 * half : 0, &px[i], &py[i]);
    for(int i = 0; i < 4; i++) fp_line(px[i], py[i], px[(i + 1) & 3], py[(i + 1) & 3], part);
    fp_on(k, s, half, x, y);
}
void fp_push(fp_slope_t const *k, double x, double y, double turn, double r0, double r1, int part, double *ex, double *ey)
{
    double const c = cos(turn * RAD), s = sin(turn * RAD), ux = k->c * c - k->s * s, uy = -(k->s * c + k->c * s);
    *ex = x + r1 * ux;
    *ey = y + r1 * uy;
    fp_arrow(x + r0 * ux, y + r0 * uy, *ex, *ey, part);
}

//--- room for the labels ------------------------------------------------------------------

static int spill;                       /* dots of the drawing outside its room */
char const *fp_unit(int i) { i = row_of(i); char const *const u = i < FP_IS(0) ? now.f->unit(i) : NULL; return u ? u : ""; }

//--- The normal distribution ---------------------------------------------------------------------------

#define BELL_Z 3.2
static double bell_y(fp_bell_t const *b, double z) { return b->y - b->h * exp(-z * z / 2); }
double fp_bell_x(fp_bell_t const *b, double z) { return b->x + b->s * (z > BELL_Z ? BELL_Z : z < -BELL_Z ? -BELL_Z : z); }
fp_bell_t fp_bell(fp_t const *p)
{
    double const h = p->h < p->w * 0.62 ? p->h : p->w * 0.62;
    fp_bell_t const b = { p->w / 2, p->h / 2 + h / 2 - 2, h - 12, p->w / 2 / BELL_Z };
    int const n = 26;
    for(int i = 0; i < n; i++) {
        double const z0 = BELL_Z * (2.0 * i / n - 1), z1 = BELL_Z * (2.0 * (i + 1) / n - 1);
        fp_line(fp_bell_x(&b, z0), bell_y(&b, z0), fp_bell_x(&b, z1), bell_y(&b, z1), FP_NONE);
    }
    fp_line(0, b.y, p->w, b.y, FP_NONE);
    return b;
}
void fp_shade(fp_bell_t const *b, double z0, double z1, int part)
{
    if(z1 < z0) { double const t = z0; z0 = z1; z1 = t; }
    int const x0 = (int)ceil(fp_bell_x(b, z0)), x1 = (int)floor(fp_bell_x(b, z1));
    for(int x = x0; x <= x1; x += 3) {
        double const y = bell_y(b, (x - b->x) / b->s) + 2;
        if(y < b->y - 1) fp_line(x, b->y, x, y, part);
    }
}
double fp_phi(double z) { return 0.5 * erfc(-z / sqrt(2)); }
double fp_z(double p)
{
    double a = -6, b = 6;
    for(int i = 0; i < 40; i++) { double const m = (a + b) / 2; if(fp_phi(m) < p) a = m; else b = m; }
    return a;
}

static void take(int x, int y)
{
    if(x < pic.x0 - 2 || x > pic.x1 + 2 || y < pic.y0 - 2 || y > pic.y1 + 2) spill++;
    x -= pic.x0; y -= pic.y0;
    if(x >= 0 && x < 288 && y >= 0 && y < TROWS) taken[y][x >> 5] |= 0x80000000u >> (x & 31);
}
static bool free_in(int x0, int y0, int x1, int y1)
{
    x0 -= pic.x0; x1 -= pic.x0; y0 -= pic.y0; y1 -= pic.y0;
    if(x0 < 0) x0 = 0;
    if(y0 < 0) y0 = 0;
    if(x1 > 287) x1 = 287;
    if(y1 > TROWS - 1) y1 = TROWS - 1;
    for(int y = y0; y <= y1; y++) for(int w = x0 >> 5; w <= x1 >> 5; w++) {
        uint32_t m = 0xffffffffu;
        if(w == x0 >> 5) m &= 0xffffffffu >> (x0 & 31);
        if(w == x1 >> 5) m &= 0xffffffffu << (31 - (x1 & 31));
        if(taken[y][w] & m) return false;
    }
    return true;
}
/* in 256ths of a pixel, and whole numbers all the way: the processor has none but these, and a dot in doubles took it 10 us (25 ms a key for a drawing) */
static void walk(int x0, int y0, int x1, int y1, void (*dot)(int x, int y), int dash)
{
    int const dx = x1 - x0, dy = y1 - y0, m = abs(dx) > abs(dy) ? abs(dx) : abs(dy), n = (m + 255) >> 8;
    int const sx = n ? dx * 256 / n : 0, sy = n ? dy * 256 / n : 0;
    int x = x0 * 256 + 0x8000, y = y0 * 256 + 0x8000;
    for(int i = 0, k = 0, on = 1; i <= n; i++, x += sx, y += sy) {
        if(on) dot(x >> 16, y >> 16);
        if(dash && ++k == dash) { k = 0; on = !on; }
    }
}
static unsigned root(unsigned v)        /* its whole part */
{
    unsigned r = 0;
    for(unsigned b = 1u << 30; b; b >>= 2) if(v >= r + b) { v -= r + b; r = (r >> 1) + b; } else r >>= 1;
    return r;
}
#define HEAD 7
static void shape(op_t const *o, void (*dot)(int x, int y))
{
    int const x0 = o->x0 * 16, y0 = o->y0 * 16, x1 = o->x1 * 16, y1 = o->y1 * 16;
    if(o->kind == K_LINE_ || o->kind == K_DASH_) walk(x0, y0, x1, y1, dot, o->kind == K_DASH_ ? 3 : 0);
    if(o->kind == K_ARROW_) {
        int const dx = x1 - x0, dy = y1 - y0, L = 4 * (int)root((unsigned)(dx / 4 * (dx / 4) + dy / 4 * (dy / 4))), h = L < HEAD * 256 ? L : HEAD * 256;
        int const ux = L ? dx * 1024 / L : 1024, uy = L ? dy * 1024 / L : 0;
        walk(x0, y0, x1 - h * ux / 2048, y1 - h * uy / 2048, dot, 0);
        for(int t = 0; t <= h; t += 128) {
            int const w = t * 110 / 256, bx = x1 - t * ux / 1024, by = y1 - t * uy / 1024, wx = w * uy / 1024, wy = w * ux / 1024;
            walk(bx + wx, by - wy, bx - wx, by + wy, dot, 0);
        }
    }
    if(o->kind == K_ARC_) {                 /* (turned from one dot to the next: a sine takes a tenth of a millisecond) */
        double const st = 40 * 16.0 / (o->r > 16 ? o->r : 16), cs = cos(st * RAD), sn = sin(st * RAD);
        double x = o->r * 16 * cos(o->a0 * RAD), y = o->r * 16 * sin(o->a0 * RAD);
        for(int n = (int)((o->a1 - o->a0) / st); n >= 0; n--) {
            double const t = x * cs - y * sn;
            dot((x0 + (int)x + 128) >> 8, (y0 - (int)y + 128) >> 8);
            y = x * sn + y * cs;
            x = t;
        }
    }
    if(o->kind == K_DOT_) for(int y = -2; y <= 2; y++) for(int x = -2; x <= 2; x++) if(x * x + y * y < 7) dot(((x0 + 128) >> 8) + x, ((y0 + 128) >> 8) + y);
}

#define CLEAR 3
#define APART 9        /* between two labels on one line: m and 2L are not m2L */
static struct { int16_t x0, y0, x1, y1; } said[24];
static int nsaid;
static bool alone(int x0, int y0, int x1, int y1)
{
    for(int i = 0; i < nsaid; i++) if(x0 - APART <= said[i].x1 && x1 + APART >= said[i].x0 && y0 <= said[i].y1 && y1 >= said[i].y0) return false;
    return true;
}
/* label o, text t: found: its pen's place, and its ink is taken */
static bool place(op_t *o, char const *t)
{
    static signed char const dx[] = { 0, 1, 1, 0, -1, -1, -1, 0, 1 }, dy[] = { 0, 0, -1, -1, -1, 0, 1, 1, 1 };
    os_ink_t k;
    wd_ink(pic.size, t, &k);
    int const w = k.x1 - k.x0 + 1, h = k.y1 - k.y0 + 1, x = (o->x0 + 8) >> 4, y = (o->y0 + 8) >> 4;
    int lx = x - w / 2, ly = y - h / 2;
    bool ok = (o->side == FP_IN || o->side == FP_HERE) && free_in(lx - 1, ly - 1, lx + w, ly + h);
    if(!ok && o->side == FP_HERE) return false;
    int const side = o->side == FP_IN ? FP_S : o->side;
    /* the nearest free place, a turn away from the side asked for as bad as 4 px further */
    for(int close = 0; !ok && close < 2; close++) for(int cost = 5; !ok && cost < 40; cost += 2) for(int turn = 0; !ok && turn < 8; turn++) {
        int const by = (turn + 1) / 2, s = (side - 1 + (turn & 1 ? by : 8 - by)) % 8 + 1, d = cost - 4 * by;
        if(d < 5 || d > 24) continue;
        int const e = dx[s] && dy[s] ? (d * 7 + 5) / 10 : d;
        lx = dx[s] > 0 ? x + e : dx[s] < 0 ? x - e - w + 1 : x - w / 2;
        ly = dy[s] > 0 ? y + e : dy[s] < 0 ? y - e - h + 1 : y - h / 2;
        ok = lx >= pic.x0 && ly >= pic.y0 && lx + w - 1 <= pic.x1 && ly + h - 1 <= pic.y1 && free_in(lx - CLEAR, ly - CLEAR, lx + w - 1 + CLEAR, ly + h - 1 + CLEAR) && (close || alone(lx, ly, lx + w - 1, ly + h - 1));
    }
    if(!ok) return false;
    if(!o->only) for(int r = 0; r < h; r++) for(int c = 0; c < w; c++) take(lx + c, ly + r);
    if(!o->only && nsaid < (int)(sizeof said / sizeof *said)) { said[nsaid].x0 = (int16_t)lx; said[nsaid].y0 = (int16_t)ly; said[nsaid].x1 = (int16_t)(lx + w - 1); said[nsaid++].y1 = (int16_t)(ly + h - 1); }
    o->x1 = (int16_t)(lx - k.x0);
    o->y1 = (int16_t)(ly - k.y0);
    return true;
}
/* one try: the drawing in a room with this margin. How bad: 1 for each label in its short text, 100 for one left out */
static int attempt(void (*draw)(fp_t const *), int margin, int size)
{
    pic.n = 0;
    pic.size = size;
    pic.ox = pic.x0 + margin;
    pic.oy = pic.y0 + margin;
    now.w = pic.x1 - pic.x0 - 2 * margin;
    now.h = pic.y1 - pic.y0 - 2 * margin;
    memset(taken, 0, TROWS * sizeof *taken);
    nsaid = 0;
    only = false;
    draw(&now);
    int bad = 0;
    spill = 0;
    for(int i = 0; i < pic.n; i++) if(pic.op[i].kind != K_LABEL_) shape(&pic.op[i], take);
    if(spill) bad += 50;                /* (a wider margin holds it) */
    for(int j = 0; j < 2 * pic.n; j++) {        /* (what is always there has its place first) */
        op_t *o = &pic.op[j % pic.n];
        if(o->kind != K_LABEL_ || o->only != (j >= pic.n)) continue;
        if(place(o, o->t)) continue;
        if(o->less[0] && strcmp(o->t, o->less) && place(o, o->less)) { strcpy(o->t, o->less); bad++; continue; }
        o->t[0] = 0;
        bad += 100;
    }
    return bad;
}
bool fp_make(struct fv_form const *f, void (*draw)(fp_t const *), int x0, int y0, int x1, int y1, bool answer, unsigned key)
{
    if(pic.ok && pic.key == key && pic.draw == draw && pic.x0 == x0 && pic.y0 == y0 && pic.x1 == x1 && pic.y1 == y1) return true;
    pic.ok = false;
    if(!pic.op) pic.op = malloc(OPS * sizeof *pic.op);
    taken = malloc(TROWS * sizeof *taken);
    if(!pic.op || !taken) { free(taken); taken = NULL; return false; }
    pic.x0 = x0; pic.y0 = y0; pic.x1 = x1; pic.y1 = y1; pic.key = key; pic.draw = draw;
    now = (fp_t){ .answer = answer, .f = f };
    static uint8_t const way[][2] = { { 14, WD_ROW }, { 20, WD_ROW }, { 14, WD_GREY }, { 20, WD_GREY }, { 27, WD_GREY } };
    int best = -1, least = 1 << 20;
    for(int i = 0; i < (int)(sizeof way / sizeof *way) && least; i++) {
        int const bad = attempt(draw, way[i][0], way[i][1]);
        if(bad < least) { least = bad; best = i; }
        if(least && i == (int)(sizeof way / sizeof *way) - 1 && best != i) attempt(draw, way[best][0], way[best][1]);
    }
#ifdef M2_HOST
    extern __attribute__((weak)) void sim_pic_log(int bad, int n);
    if(sim_pic_log) sim_pic_log(least, pic.n);
#endif
    free(taken);
    taken = NULL;
    return pic.ok = true;
}
static uint16_t ink;
static void put_dot(int x, int y) { eq_bar(x, y, x, y, ink); }
void fp_show(int lit)
{
    if(!pic.ok) return;
    int const box[4] = { pic.x0, pic.y0, pic.x1, pic.y1 };
    for(int pass = 0; pass < 2; pass++) for(int i = 0; i < pic.n; i++) {     /* (what is lit last: over the lines it meets) */
        op_t const *o = &pic.op[i];
        bool const on = o->part != FP_NONE && o->part == lit;
        if(on != (pass == 1) || (o->only && !on)) continue;
        ink = on ? EQ_BLUE : OS_BLACK;
        if(o->kind == K_LABEL_) { if(o->t[0]) wd_raw(o->x1, o->y1, pic.size, ink, o->t); continue; }
        double const x0 = o->x0 / 16.0, y0 = o->y0 / 16.0, x1 = o->x1 / 16.0, y1 = o->y1 / 16.0;
        if((o->kind == K_LINE_ || o->kind == K_DASH_) && fabs(x1 - x0) > .6 && fabs(y1 - y0) > .6 && ln_line(box, x0, y0, x1, y1, ink, o->kind == K_DASH_ ? GT_BROKEN : GT_THIN)) continue;
        if(o->kind == K_ARC_ && ln_arc(box, x0, y0, o->r / 16.0, o->a0 * RAD, o->a1 * RAD, ink, GT_THIN)) continue;
        shape(o, put_dot);
    }
}
void fp_free(void) { free(pic.op); memset(&pic, 0, sizeof pic); memset(&now, 0, sizeof now); }
