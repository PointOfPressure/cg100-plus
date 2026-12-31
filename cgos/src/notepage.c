/* CG100+ (V210TYPESET, V210NOTES): the page of a subject's note, what only it has: its lines of maths and the steps under each other, where its pages
   begin and end, its links, covered words and keys. It is laid out and drawn by cudb.c, as My files' are (notepage.h). In the part of the notes
   (CGNOTES.CGP): the core is nearly full, and no note opens without that part */
#include "notepage.h"
#include "osfont.h"
#include "theme.h"
#include "readtext.h"
#include "parts.h"
#include "coldstr.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* V210TYPESET: lines of maths ($$) in a subject's note. One wider than the page is in small letters, then goes on in the next row, before its last = or + that
   fits; and lines that begin with = are the steps of what is above them: their = stand under each other, as on paper */
static int split_at(expr_t const *x, int width)
{
    int best = 0, plus = 0, depth = 0, n = 0, lo = 0, hi;
    int16_t sign[64];                       /* the places it may go on at */
    for(int i = 0; i < x->n && n < 64; i++) {
        item_t const *it = &x->it[i];
        if(it->kind == IT_NOTE && it->code == ND_INT) depth++;              /* (an integral stays whole up to its dx) */
        if(it->kind != IT_CHAR) continue;
        if(it->code == 'd' && i + 1 < x->n && x->it[i + 1].kind == IT_CHAR && depth) depth--;
        depth += m2_opens(it->code) - (it->code == ')');
        int const kind = m2_sign_kind(it->code);
        if(i >= 2 && depth <= 0 && kind) sign[n++] = (int16_t)(kind == 2 ? i : -i);
    }
    for(hi = n; lo < hi; ) {                /* how many of them fit (V210SHEETS: each look measures the whole formula) */
        int const m = (lo + hi) / 2;
        if(m2_x_of(x, sign[m] < 0 ? -sign[m] : sign[m]) > width) hi = m;
        else lo = m + 1;
    }
    for(int i = 0; i < lo; i++) if(sign[i] > 0) best = sign[i]; else plus = -sign[i];
    return best && (!plus || m2_x_of(x, best) > width / 2) ? best : plus;
}
bool maths_rows(expr_t *x, int at, int len, int mark)
{
    int w, up, down, i;
    bool first = true;
    m2_measure(x, &w, &up, &down);
    if(w > MATHS_W) { m2_set_small(x); m2_measure(x, &w, &up, &down); }
    while(w > MATHS_W - !first * GO_ON && (i = split_at(x, MATHS_W - !first * GO_ON)) != 0) {
        expr_t *a = m2_copy_range(x, 0, i), *b = m2_copy_range(x, i, x->n);
        m2_free(x);
        if(!a || !b) { if(a) m2_free(a); if(b) m2_free(b); return false; }
        m2_set_small(a); m2_set_small(b);
        if(!maths_row(a, at, len, first, first ? mark : 0)) { m2_free(b); return false; }
        first = false;
        x = b;
        m2_measure(x, &w, &up, &down);
    }
    return maths_row(x, at, len, first, first ? mark : 0);
}
static expr_t *row_maths(int r) { return vrows[r].kind == ML_MATH && vrows[r].na == 1 ? maths[atoms[vrows[r].a0].math] : NULL; }
static bool goes_on(int r)                  /* a step of the line above: it begins with = */
{
    expr_t const *x = row_maths(r);
    return x && (!vrows[r].first || (x->it[0].kind == IT_CHAR && m2_sign_kind(x->it[0].code) == 2));
}
void line_up(void)
{
    for(int r = 0, last; r < nvrows; r = last + 1) {
        last = r;
        if(!row_maths(r)) continue;
        for(int q = r + 1; q < nvrows; q++) {       /* (words between two steps say what is done) */
            int const k = vrows[q].kind;
            if(goes_on(q)) last = q;
            else if(k == ML_MATH || k == ML_H1 || k == ML_H2 || k == ML_RULE || k == ML_BLOCK || k == ML_LINK) break;
        }
        if(last == r) continue;
        bool small = false;
        int left = 0, right = 0, off = 0;
        for(int q = r; q <= last; q++) if(row_maths(q)) small |= row_maths(q)->small;
        for(int q = r; q <= last; q++) {            /* all in letters of one size */
            expr_t *x = row_maths(q);
            if(!x) continue;
            int w, up, down, o = 0;
            if(small && !x->small) {
                m2_set_small(x);
                m2_measure(x, &w, &up, &down);
                atoms[vrows[q].a0].w = (int16_t)w;
                vrows[q].h = (int16_t)(up + down + 6);
            }
            w = atoms[vrows[q].a0].w;
            if(!vrows[q].first) o = -GO_ON;
            else if(q == r) for(int i = 1, depth = 0; i < x->n; i++) if(x->it[i].kind == IT_CHAR) {
                depth += m2_opens(x->it[i].code) - (x->it[i].code == ')');
                if(!depth && m2_sign_kind(x->it[i].code) == 2) { o = m2_x_of(x, i); break; }
            }
            if(q == r) off = o;
            if(o > left) left = o;
            if(w - o > right) right = w - o;
        }
        int const mark = vrows[r].blk == BK_GIVEN || vrows[r].blk == BK_LEARN ? GIVEN_W : 0, page = MATHS_W - mark;
        int eq = left + right <= page ? 4 + (page - left - right) / 2 + left : 4 + (page > right ? page - right : 0);
        for(int q = r; q <= last; q++) {
            if(!row_maths(q)) continue;
            int const w = atoms[vrows[q].a0].w;
            int x = eq - (q == r ? off : !vrows[q].first ? -GO_ON : 0);
            if(x + w > 4 + MATHS_W) x = 4 + MATHS_W - w;
            vrows[q].x = (int16_t)(x < 4 ? 4 : x);
        }
    }
    for(int r = 1; r < nvrows; r++) vrows[r].y = vrows[r - 1].y + vrows[r - 1].h;
}

/* V210TYPESET: where a page of a subject's note may begin and end: between two rows, two rows of a table, two lines of code, and anywhere in a drawing, never
   in a line or a formula. stop_at: the nearest such place from y on, down (d 1) or up (d -1) */
static int note_high(void) { return nvrows ? vrows[nvrows - 1].y + vrows[nvrows - 1].h : 0; }
static int row_of(int y)
{
    int lo = 0, hi = nvrows - 1;
    while(lo < hi) { int m = (lo + hi + 1) / 2; if(vrows[m].y <= y) lo = m; else hi = m - 1; }
    return lo;
}
static nfig_t *drawing_at(int r) { return vrows[r].kind == ML_BLOCK && nfig_stop(blocks[vrows[r].blk], 5, 1) == 5 ? blocks[vrows[r].blk] : NULL; }
int stop_at(int y, int d)
{
    if(y <= 0 || !nvrows) return 0;
    if(y >= note_high()) return note_high();
    vrow_t const *v = &vrows[row_of(y)];
    if(y == v->y || (v->h > VIEW_H && v->kind != ML_BLOCK)) return y;
    if(v->kind == ML_BLOCK) {
        int const in = nfig_stop(blocks[v->blk], y - v->y - 2, d);
        return d < 0 && in <= 0 ? v->y : d > 0 && in >= v->h ? v->y + v->h : v->y + in + 2;
    }
    return d < 0 ? v->y : v->y + v->h;
}
/* "4. Integrate:", and the formula is under it: they stay together. In a sheet (V210SHEETS) also the first line of words of a part: "Mean" */
static bool says_next(int r)
{
    vrow_t const *v = &vrows[r];
    if(!v->na || row_maths(r) || r + 1 >= nvrows || !row_maths(r + 1)) return false;
    if(nt.sheet && v->kind == ML_TEXT) {
        int q = r;
        while(q && !vrows[q].first) q--;
        if(!q || !row_maths(q - 1)) return true;
    }
    atom_t const *a = &atoms[v->a0 + v->na - 1];
    int e = a->at + a->len;
    while(e > a->at && (nb[e - 1] == ' ' || nb[e - 1] == '*')) e--;
    return e > a->at && nb[e - 1] == ':';
}
/* V210SHEETS: row r of a sheet belongs to the formula above it: its condition ("for |r| < 1"), the row that opens its screen. Not what
   says the next one ("Friction:") */
static bool with_above(int r)
{
    int const k = vrows[r].kind;
    if(!r || (k != ML_TEXT && k != ML_LINK) || !vrows[r].na) return false;
    int const over = vrows[r - 1].kind;
    if(k == ML_LINK) return over == ML_TEXT || over == ML_LINK || over == ML_MATH;
    if(over == ML_LINK) return false;       /* (its link ends a part) */
    int e = r;
    while(e + 1 < nvrows && !vrows[e + 1].first) e++;
    return !says_next(e) && (row_maths(r - 1) || with_above(r - 1) || (!vrows[r].first && vrows[r - 1].kind == k));
}
/* where the page that begins at scroll ends: what is only partly on it is on the next one. A heading goes with what is under it */
int page_end(int scroll)
{
    if(scroll + VIEW_H >= note_high()) return scroll + VIEW_H;
    int end = stop_at(scroll + VIEW_H, -1);
    if(end <= scroll) return scroll + VIEW_H;
    int r = row_of(end);
    if(vrows[r].y != end) {                 /* (in a table or a drawing; not behind a table's heading) */
        if(!nt.sheet || end - vrows[r].y > 56 || vrows[r].y - scroll < VIEW_H / 4) return end;
        end = vrows[r].y;
    }
    if(nt.sheet) while(r && vrows[r].kind == ML_TEXT && !vrows[r].first && vrows[r - 1].y - scroll > VIEW_H / 4) r--;     /* (a sentence too) */
    if(nt.sheet && (with_above(r) || (row_maths(r) && !vrows[r].first))) {       /* (a formula, its condition and its link: on one screen) */
        int q = r;
        while(with_above(q)) q--;
        while(q && !vrows[q].first) q--;
        if(vrows[q].y - scroll > VIEW_H / 4) r = q;
    }
    if(r && says_next(r - 1)) { int q = r - 1; while(q && !vrows[q].first) q--; if(vrows[q].y - scroll > (nt.sheet ? VIEW_H / 4 : VIEW_H / 2)) r = q; }
    while(r > 0 && (vrows[r - 1].kind == ML_H2 || vrows[r - 1].kind == ML_H1 || vrows[r - 1].kind == ML_GAP)) r--;
    while(vrows[r].y < end && vrows[r].kind == ML_GAP) r++;
    return vrows[r].y > scroll ? vrows[r].y : end;
}
static int next_page(int scroll)
{
    int y = stop_at(page_end(scroll), 1), r = row_of(y);       /* (down: past the line that closes a table) */
    if(y > vrows[r].y && drawing_at(r)) y = vrows[r].y > scroll ? vrows[r].y : y - rt_high();      /* (a drawing that was cut: from its top) */
    else if(y == vrows[r].y) while(r < nvrows - 1 && vrows[r].kind == ML_GAP) y = vrows[++r].y;
    int const max = note_max();
    return y > max ? max : y;
}
static int page_before(int scroll)
{
    int y = stop_at(scroll - VIEW_H, 1), r = row_of(y);
    if(y > vrows[r].y && drawing_at(r) && vrows[r].y + vrows[r].h < scroll) y = vrows[r].y + vrows[r].h;
    while(page_end(y) < scroll && r < nvrows) { int const z = stop_at(y + 1, 1); if(z >= scroll || z <= y) break; y = z; }
    return y < scroll ? y : stop_at(scroll - rt_high(), -1);
}

//--- V210NOTES: a subject's note (docs/NOTES.md) on the same page ----------------------------------------------------------------------

static bool row_seen(int r, int scroll)     /* all of it (of a very high one its top) is on the screen */
{
    int const y = vrows[r].y - scroll, end = page_end(scroll) - scroll;       /* (V210SHEETS: what is left for the next page is not seen) */
    return y >= 0 && (y + vrows[r].h <= (end < VIEW_H ? end : VIEW_H + 4) || (y < 24 && vrows[r].h > VIEW_H - 24));
}
static bool row_lights(int r) { return vrows[r].kind == ML_LINK || (vrows[r].kind == ML_BLOCK && nfig_lights(blocks[vrows[r].blk])); }
/* the next one from r on (d: 1, -1) that keys do something with and is on the screen; -1: none */
static int lit_from(int r, int d, int scroll)
{
    for(r += d; r >= 0 && r < nvrows; r += d) if(row_lights(r) && row_seen(r, scroll)) return r;
    return -1;
}
static void lit_again(int scroll, int d) { if(nt.lit < 0 || nt.lit >= nvrows || !row_seen(nt.lit, scroll)) nt.lit = d < 0 ? lit_from(nvrows, -1, scroll) : lit_from(-1, 1, scroll); }
/* covered words: the next one's row, or -1 when all are out */
static int covered_row(void)
{
    if(!nt.cover || nt.shown >= groups) return -1;
    for(int r = 0; r < nvrows; r++) for(int i = 0; i < vrows[r].na; i++) if(atoms[vrows[r].a0 + i].kind == nt.shown + 1) return r;
    return -1;
}
static void cover_all(bool on)
{
    nt.cover = on;
    nt.shown = 0;
    for(int i = 0; i < nblocks; i++) nfig_cover(blocks[i], on);
}
static int heading_pick(int scroll)         /* "Contents": the row gone to, -1 none */
{
    static char t[16][44];
    popitem_t it[16];
    int row[16], n = 0, now = 0;
    for(int r = 0; r < nvrows && n < 16; r++) if(vrows[r].kind == ML_H2 && vrows[r].first && vrows[r].na) {
        int const a = atoms[vrows[r].a0].at;
        int e = a;
        EOL(e);
        cudb_text(nb + a, e - a, t[n], sizeof *t);
        if(vrows[r].y <= scroll + VIEW_H / 2) now = n;
        row[n] = r;
        it[n] = (popitem_t){ t[n], NULL, 0 };
        n++;
    }
    if(!n) return -1;
    bool const whole = popup_whole_frame;
    popup_whole_frame = true;
    int const p = popup_list_own("Contents", it, n, now, draw_note_again);
    popup_whole_frame = whole;
    return p < 0 ? -1 : row[p];
}
static bool own_again(int *scroll)          /* laid out again; what was chosen in its drawings stays */
{
    int const n = nblocks, lit = nt.lit >= 0 ? vrows[nt.lit].at : -1;
    nfig_state_t *s = malloc((size_t)(n + 1) * sizeof *s);
    for(int i = 0; s && i < n; i++) nfig_keep(blocks[i], s + i);
    nt.want = 0;
    bool const ok = note_again(true, false, scroll);
    for(int i = 0; s && i < n && i < nblocks; i++) nfig_put(blocks[i], s + i);
    free(s);
    nt.lit = -1;
    for(int r = 0; r < nvrows && lit >= 0; r++) if(vrows[r].at == lit && row_lights(r)) { nt.lit = r; break; }
    return ok;
}
/* the lit drawing moves: only it is drawn, until a key comes */
static int lit_key(int scroll)
{
    if(nt.lit < 0 || vrows[nt.lit].kind != ML_BLOCK) return view_key();
    vrow_t const *v = &vrows[nt.lit];
    nfig_t *f = blocks[v->blk];
    int const y = TOP + v->y - scroll;
    uint32_t last = cg_ms();
    while(nfig_ms(f)) {
        int const due = (int)(last + (uint32_t)nfig_ms(f) - cg_ms());
        int const k = key_wait_timeout(due > 1 ? due : 1);
        if(k >= 0) { if(k == K_HOME) go_home = true; return k; }
        uint32_t const now = cg_ms();
        nfig_tick(f, (int)(now - last));
        last = now;
        m2_clip(pxy(TOP), pxy(FR_H - 1));
        M2_TEX(rt_maths());
        if(page_row(y, v->h, TOP, TO_PAGE)) {
            fill(4, y, VIEW_W - 8, y + v->h - 1, OS_WHITE);
            nfig_draw(f, pxx(12), pxy(y + 2), true);
            page_row_end();
        }
        m2_clip(0, DHEIGHT - 1);
        os_update_rows(pxy(y < TOP ? TOP : y), pxy(y + v->h > FR_H ? FR_H - 1 : y + v->h - 1), pxx(4), pxx(VIEW_W - 8));
    }
    return view_key();
}

/* V210SHEETS: the rows of a sheet down to y are there */
static bool laid_to(int y)
{
    if(!nt.sheet || nt.laid > nn || (y && note_high() >= y)) return true;
    nt.want = y;
    return note_layout(true, false);
}
#ifdef M2_HOST
void sim_first(void);                       /* sim.c: what it cost until now (SIM_COST) */
#else
#define sim_first() ((void)0)
#endif
/* where the line that begins at byte at is (note_y() goes by its first word, which a heading's # is before) */
static int line_y(int at)
{
    int r = nvrows - 1;
    while(r > 0 && vrows[r].at > at) r--;
    while(r > 0 && !vrows[r].first) r--;
    return nvrows ? vrows[r].y : 0;
}
#define AHEAD 72                            /* (what page_end() looks at behind the end of a screen) */

static void own_dump(void);
char const *cudb_view_text(char *text, int n, char const *title, int at, cudb_place_t *p)
{
    LATE(nview);
    static char to[160];
    char const *ret = NULL;
    memset(&nt, 0, sizeof nt);
    nt.on = true;
    nt.lit = -1;
    nt.sheet = p->sheet;
    nt.casio = p->casio;
    bool const lower = m2_lower, mid = m2_small_mid, line = m2_small_line;
    m2_lower = false;                       /* T is not t here, whatever Lowercase Letters says */
    m2_small_mid = m2_small_line = true;    /* a small fraction's bar is level with the words */
    bool const face = m2_notes_face(true);
    nb = text;
    nn = n;
    vtitle = title;
    note_cut = false;
    find_forget();
    if(nt.sheet) nt.want = (at > 0 ? 0 : p->y) + VIEW_H + AHEAD;
    if(!note_layout(true, false)) { nt.on = false; m2_lower = lower; m2_small_mid = mid; m2_small_line = line; m2_notes_face(face); note_free(); say("Not enough memory", NULL); return NULL; }
    while(at > 0 && nt.laid <= nn && (nt.laid <= at || note_high() < line_y(at) + VIEW_H + AHEAD)) if(!laid_to(note_high() + 1)) break;
    int maxs = note_max(), scroll = at >= 0 ? nt.sheet ? line_y(at) : note_y(at) : p->y;
    if(nt.sheet && at > 0) {                /* a formula that a search found: with its heading when both are on one screen */
        int const r = row_of(scroll);
        for(int h = r; h >= 0; h--) if(vrows[h].kind == ML_H2) { if(vrows[r].y + vrows[r].h - vrows[h].y <= VIEW_H) scroll = vrows[h].y; break; }
    }
    scroll = stop_at(scroll, -1);           /* (the place kept is from before other letters) */
    if(scroll > maxs) scroll = maxs;
    if(p->cover) cover_all(true);
    if(at < 0 && p->lit >= 0 && p->lit < nvrows && row_lights(p->lit)) nt.lit = p->lit;
    own_dump();
    while(1) {
        lit_again(scroll, 1);
        note_scroll = scroll;
        draw_note(scroll, false);
        dupdate();
        if(nt.sheet && nt.laid <= nn) {     /* (the screen is there: the rest, until a key comes. Then the scroll bar is exact) */
            sim_first();
            while(nt.laid <= nn && !os_key_there() && laid_to(note_high() + 1)) { }
            if(nt.laid > nn) { maxs = note_max(); draw_note(scroll, false); dupdate(); }
        }
        int k = lit_key(scroll);
        int const line = rt_high();
        if(!laid_to(k == K_DOWN ? scroll + line + VIEW_H + AHEAD : k == K_RIGHT || k == K_PGDOWN ? scroll + 2 * VIEW_H + AHEAD : k == K_TOOLS ? 0 : 1)) break;
        maxs = note_max();
        if(k == K_HOME) { ret = "HOME"; go_home = false; break; }
        if(k == K_BACK || k == K_AC) break;
        if(k == K_CATALOG) { ret = "find"; break; }
        if(rt_key(k)) { if(!own_again(&scroll)) break; maxs = note_max(); if(scroll > maxs) scroll = maxs; continue; }
        if(fnd.n > 1 && (k == K_NEXTTAB || k == K_PREVTAB)) { find_step(k == K_NEXTTAB ? 1 : -1); note_to_hit(maxs); scroll = note_scroll; continue; }
        if(k == K_TOOLS) {
            popitem_t it[6] = { { "Contents", NULL, 0 }, { nt.cover ? "Show the Answers" : "Cover the Answers", NULL, 0 }, { "Find", NULL, 0 }, { nt.sheet ? "Search" : "Search All Notes", NULL, 0 } };
            int m = 4;
            if(nt.sheet) memmove(it + 1, it + 2, --m * sizeof *it);     /* (a sheet has no answers) */
            if(rt_smooth()) it[m++] = rt_item();
            int const heavy = rt_maths() >= 0 ? m : -2;     /* V210TEX */
            if(heavy > 0) it[m++] = rt_bold_item();
            bool const whole = popup_whole_frame;
            popup_whole_frame = true;
            int r = popup_list_own("Tools", it, m, 0, draw_note_again);
            popup_whole_frame = whole;
            if(r == heavy) { rt_bold_turn(); continue; }         /* (its letters take the room they took: nothing moves) */
            if(nt.sheet && r > 0) r++;
            if(r == 0) { int const h = heading_pick(scroll); if(h >= 0) { scroll = vrows[h].y; nt.lit = -1; } }
            if(r == 1) cover_all(!nt.cover);
            if(r == 2) {
                char w[24] = "";
                if(ask_word(w) && note_find(w, CT_SHEET, true, note_byte(scroll), draw_note_again)) { note_to_hit(maxs); scroll = note_scroll; }
            }
            if(r == 3) { ret = "find"; break; }
            if(r == 4 && rt_choose(draw_note_again) && !own_again(&scroll)) break;
            maxs = note_max();
            if(scroll > maxs) scroll = maxs;
            continue;
        }
        nfig_t *const f = nt.lit >= 0 && vrows[nt.lit].kind == ML_BLOCK ? blocks[vrows[nt.lit].blk] : NULL;
        if(k == K_OK || k == K_EXE) {
            int const r = covered_row();
            if(f && nt.cover && nfig_show(f)) continue;
            if(r >= 0 && (row_seen(r, scroll) || nt.lit < 0)) {
                nt.shown++;
                if(!row_seen(r, scroll)) scroll = vrows[r].y > maxs ? maxs : vrows[r].y;
                continue;
            }
            if(f) { nfig_key(f, K_OK); continue; }
            if(nt.lit >= 0) {
                int a = vrows[nt.lit].at, e = a;
                EOL(e);
                while(a < e && !(nb[a] == ']' && nb[a + 1] == '(')) a++;
                while(e > a && nb[e - 1] != ')') e--;
                int const l = e - a - 3 < (int)sizeof to - 1 ? e - a - 3 : (int)sizeof to - 1;
                if(l > 0) { memcpy(to, nb + a + 2, (size_t)l); to[l] = 0; ret = to; break; }
            }
            continue;
        }
        if((k == K_LEFT || k == K_RIGHT) && f && nfig_key(f, k)) continue;
        int d = k == K_DOWN ? 1 : k == K_UP ? -1 : 0;
        if(d) {
            int const next = lit_from(nt.lit < 0 ? d > 0 ? -1 : nvrows : nt.lit, d, scroll);
            if(next >= 0 && nt.lit >= 0) { nt.lit = next; continue; }
            scroll = stop_at(scroll + d * line, d);
        }
        if(k == K_RIGHT || k == K_PGDOWN) scroll = next_page(scroll), d = 1;
        if(k == K_LEFT || k == K_PGUP) scroll = page_before(scroll), d = -1;
        if(scroll > maxs) scroll = maxs;
        if(scroll < 0) scroll = 0;
        lit_again(scroll, d);
        page_on(k, scroll, maxs + 1);
    }
    p->y = scroll;
    p->lit = (int16_t)nt.lit;
    p->cover = nt.cover;
    find_forget();
    note_free();
    memset(&nt, 0, sizeof nt);
    m2_lower = lower; m2_small_mid = mid; m2_small_line = line;
    m2_notes_face(face);
    return ret;
}
/* tools/notes.py: what is wrong in the note, how high it is, and one picture of it (SIM_NOTESHOT="scroll" or "scroll row step") */
#ifdef M2_HOST
static void blank_sign(int at)              /* V210NSEARCH: a sign of the formula at that byte left no picture (math2d.c) */
{
    char w[41];
    snprintf(w, sizeof w, "%s", nb + at);
    if(m2_blank) fprintf(stderr, "WRONG maths with a sign that is not drawn near byte %d: %s\n", at, w);
    m2_blank = 0;
}
static void own_dump(void)
{
    char const *s = getenv("SIM_NOTESHOT");
    if(!s) return;
    int scroll = 0, row = -1, step = 0;
    sscanf(s, "%d %d %d", &scroll, &row, &step);
    laid_to(0);
    if(scroll < 0) {                        /* (the list of it) */
        int bad = 0;
        fprintf(stderr, "NOTE rows %d high %d view %d line %d\n", nvrows, note_max() + VIEW_H, VIEW_H, rt_high());
        for(int y = 0, was = -1; y > was; was = y, y = next_page(y)) fprintf(stderr, "PAGE %d to %d\n", y, page_end(y));
        for(int r = 0; r < nvrows; r++) {
            if(vrows[r].kind == ML_BLOCK) {
                char w[40];
                snprintf(w, sizeof w, "drawing at byte %d", vrows[r].at);
                bad += nfig_check(blocks[vrows[r].blk], w);
                int steps = 1;
                nfig_state_t a, b;
                nfig_keep(blocks[vrows[r].blk], &a);
                while(nfig_key(blocks[vrows[r].blk], K_RIGHT)) { nfig_keep(blocks[vrows[r].blk], &b); if(b.step < steps) break; steps = b.step + 1; }
                nfig_put(blocks[vrows[r].blk], &a);
                fprintf(stderr, "ROWAT %d %d\n", r, vrows[r].at);
                fprintf(stderr, "BLOCK %d y %d h %d steps %d\n", r, vrows[r].y, vrows[r].h, steps);
            }
            else if(vrows[r].kind == ML_H2 && vrows[r].first) fprintf(stderr, "HEAD %d y %d at %d\n", r, vrows[r].y, vrows[r].at);
        }
        for(int i = 0; i < natoms; i++) if(atoms[i].font != F_MATH && memchr(nb + atoms[i].at, '$', (size_t)atoms[i].len)) { char w[41]; snprintf(w, sizeof w, "%s", nb + atoms[i].at); fprintf(stderr, "WRONG maths can't be read near byte %d: %s\n", atoms[i].at, w); }
        for(int r = 0; r < nvrows; r++) for(int i = 0; i < vrows[r].na; i++) {
            atom_t const *a = &atoms[vrows[r].a0 + i];
            int const wide = MATHS_W - (nt.on && vrows[r].kind == ML_MATH ? 0 : indent_of(vrows[r].kind) + (vrows[r].kind == ML_NUMBER && !vrows[r].first) * NUMBER_IN);      /* (a formula's own row is placed, not indented) */
            if(a->font == F_MATH && a->w > wide) fprintf(stderr, "WRONG maths wider than the page (%d of %d) near byte %d\n", a->w, wide, a->at);
        }
        m2_look = true;
        m2_blank = 0;
        for(int i = 0; i < natoms; i++) if(atoms[i].font == F_MATH) { m2_draw(maths[atoms[i].math], 0, 60, NULL); blank_sign(atoms[i].at); }
        exit(0);
    }
    if(row >= 0 && row < nvrows) {
        nt.lit = row;
        for(int i = 0; i < step; i++) nfig_key(blocks[vrows[row].blk], K_RIGHT);
        scroll = vrows[row].y;
    }
    if(row < 0) nt.lit = -1;
    draw_note(scroll, false);
    dupdate();
    void sim_dump(void);
    sim_dump();
}
void sim_note(void)
{
    FILE *f = fopen(getenv("SIM_NOTE") ? getenv("SIM_NOTE") : "", "rb");
    if(!f) { fprintf(stderr, "SIM_NOTE: no file\n"); exit(2); }
    char *t = malloc(300000);
    int n = (int)fread(t, 1, 299999, f);
    fclose(f);
    cudb_place_t p = { 0, -1, getenv("SIM_NOTECOVER") != NULL };
    char const *u = getenv("SIM_NOTETITLE") ? getenv("SIM_NOTETITLE") : "Note";
    char title[96];
    cudb_text(u, (int)strlen(u), title, sizeof title);      /* (as notes_title gives it) */
    char const *go = cudb_view_text(t, n, title, -1, &p);
    fprintf(stderr, "LEFT %s\n", go ? go : "(back)");
    free(t);
}
#else
static void own_dump(void) { }
#endif
