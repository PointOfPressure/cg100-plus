/* V200CORE: opening and closing the parts (parts.h) */
#include "parts.h"
#include "unlz.h"
#include "inflate.h"
#include "subject.h"
#include "notes.h"
#include "elog.h"
#include "menuanim.h"
#include "memroom.h"
#include "formio.h"
#include "theme.h"
#include "python.h"
#include "os.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char const *part_why(int why)
{
    return why == PART_MISSING ? "It isn't installed"
        : why == PART_OTHER ? "It's from another version of CG100+"
        : why == PART_DAMAGED ? "Its file is damaged"
        : why == PART_MEMORY ? "Not enough memory" : "";
}

/* V210PARTERR: a part's message was the last thing said, and no key has been waited for since. Its stubs gave 0 to whoever called them, and what
   those make of it ("Memory ERROR", "No Solution") isn't so: popup.c and calc.c show nothing until the next key wait (os_wait_begin) */
bool part_told;

bool parts_ahead_on;
uint32_t parts_turn;
/* V210ANIMMEM: keys so far, and parts_turn at the last few: what was used since then is what this screen is made of */
enum { KEYS_LATELY = 4 };
static uint32_t keys, turn_at[KEYS_LATELY];
void parts_key(void) { turn_at[keys++ % KEYS_LATELY] = parts_turn; }
uint32_t parts_keys(void) { return keys; }

uint8_t parts_hush;
static __attribute__((unused)) void can_not(char const *title, int why, void (*behind)(void))
{
    if(parts_hush) { parts_hush = 2; return; }
    void popup_message(char const *l1, char const *l2, void (*behind)(void));
    static char t[72];
    if(part_told && !FIO_ON) return;
    snprintf(t, sizeof t, why == PART_DAMAGED ? "%s is damaged" : why == PART_OTHER ? "%s is from another version of CG100+" : "Can't open %s", title);
    /* V210NEWCORE: a file that was replaced while CG100+ runs is right at its next start; one that isn't then is for the app */
    popup_message(t, why == PART_DAMAGED ? PART_REPAIR : why == PART_OTHER ? PART_AGAIN : part_why(why), behind);
    part_told = !FIO_ON;             /* (whoever fills a form in gets the first words said: formio.h) */           /* (after it: the message waits for a key itself) */
}

#ifdef CG_LATE_TEST
void late_test_open(char const *name);          /* (tests/latetest.py: a simulator whose parts are closed until something opens them) */
bool late_test_is_open(late_t const *p);
bool late_test_uses(late_t const *p, int more);
void late_test_peek(bool on);
#endif
#if !defined CG_COLD
static void const *in_row(uint8_t const *row, int at) { void const *p; memcpy(&p, row + at, sizeof p); return p; }
/* what coldlink.py does for the calculator */
part_kept_t const *part_kept(part_keep_t const *k)
{
    static struct { part_keep_t const *k; part_kept_t v; } was[32];
    int w = 0;
    for(; w < 32 && was[w].k; w++) if(was[w].k == k) return &was[w].v;
    if(w == 32) { fprintf(stderr, "part_kept: more tables than places\n"); abort(); }
    char const **t = NULL;
    int n = 0;
    char *raw = NULL;
#ifdef CG_LATE_TEST
    static long raws[8][64];
    late_test_peek(true);                   /* (and here copies, as on the calculator: the part may be closed) */
    if(k->raw && k->n == 1 && k->size <= (int)sizeof raws[0]) { raw = (char *)raws[w & 7]; memcpy(raw, k->at, k->size); }
    #define KEEP(s) strdup(s)
#else
    #define KEEP(s) (s)
#endif
    for(int pass = 0; pass < 2; pass++) {
        if(pass && !(t = malloc((size_t)(n * k->texts + 1) * sizeof *t))) break;
        n = 0;
        for(int i = 0; i < k->n; i++) {
            uint8_t const *a = (uint8_t const *)k->at + i * k->size;
            bool deep = k->in[0].size, deeper = k->in[1].size;
            for(int g = 0; g < (deep ? a[k->in[0].cnt] : 1); g++) {
                uint8_t const *b = deep ? (uint8_t const *)in_row(a, k->in[0].ptr) + g * k->in[0].size : a;
                for(int j = 0; j < (deeper ? b[k->in[1].cnt] : 1); j++, n++) {
                    uint8_t const *c = deeper ? (uint8_t const *)in_row(b, k->in[1].ptr) + j * k->in[1].size : b;
                    for(int x = 0; pass && x < k->texts; x++) { char const *s = in_row(c, k->text[x]); t[n * k->texts + x] = s ? KEEP(s) : ""; if(raw) memcpy(raw + i * k->size + k->text[x], &t[n * k->texts + x], sizeof s); }
                }
            }
        }
    }
    was[w].k = k;
    was[w].v = (part_kept_t){ t ? n : 0, t, raw ? raw : k->raw ? k->at : NULL };
#ifdef CG_LATE_TEST
    late_test_peek(false);
#endif
    return &was[w].v;
}
char *part_texts(part_keep_t const *k, int *len)
{
    char *o = NULL;
    int n = 0;
#ifdef CG_LATE_TEST
    late_test_peek(true);
#endif
    for(int pass = 0; pass < 2; pass++) {
        if(pass && !(o = malloc((size_t)n + 1))) break;
        n = 0;
        for(int i = 0; i < k->n; i++) {
            uint8_t const *a = (uint8_t const *)k->at + i * k->size;
            bool deep = k->in[0].size, deeper = k->in[1].size;
            for(int g = 0; g < (deep ? a[k->in[0].cnt] : 1); g++) {
                uint8_t const *b = deep ? (uint8_t const *)in_row(a, k->in[0].ptr) + g * k->in[0].size : a;
                for(int j = 0; j < (deeper ? b[k->in[1].cnt] : 1); j++) {
                    uint8_t const *c = deeper ? (uint8_t const *)in_row(b, k->in[1].ptr) + j * k->in[1].size : b;
                    #define PUT_(s) do { char const *s_ = (s); size_t l_ = strlen(s_); if(pass) memcpy(o + n, s_, l_); n += (int)l_; } while(0)
                    #define END_(c) do { if(pass) o[n] = (c); n++; } while(0)
                    char const *t = in_row(c, k->text[0]), *const *l = k->texts > 1 ? in_row(c, k->text[1]) : NULL;
                    if(t) PUT_(t);
                    END_(0);
                    if(k->texts < 2) continue;
                    for(int x = 0; l && l[x]; x++) { if(x) END_('\n'); PUT_(l[x]); }
                    END_(0);
                    #undef PUT_
                    #undef END_
                }
            }
        }
    }
#ifdef CG_LATE_TEST
    late_test_peek(false);
#endif
    *len = o ? n : 0;
    return o;
}
#endif

#if defined CG_COLD && !defined M2_HOST
#include "cg.h"
#include "../../lib/codemap.h"
#include "giac_run.h"
#include <gint/kmalloc.h>

char *part_texts(part_kept_t const *k, int *len)
{
    uint8_t const *z = k->raw;              /* (coldlink.py: how many packed bytes, the bytes) */
    char *o = part_malloc((size_t)k->n + 1);
    *len = o && zinflate_packed((uint8_t *)o, k->n, z + 4, z[0] << 24 | z[1] << 16 | z[2] << 8 | z[3]) == k->n ? k->n : 0;
    return o;
}
extern part_t const part_list[];
extern char const part_set[];           /* "CGSET:1a2b3c4d" */
enum { PARTS_MAX = 64, PAGE = 4096, HEAD = 96, ROW = 32 };        /* (a bit each in users; coldlink.py stops a build with more) */
enum { READ_PIECE = 64 * 1024 };      /* about 36 ms on the calculator */
enum { PIECES = 16, LEAST = 5 * PAGE };
static struct { void *raw, **more; uint32_t used; uint8_t *vars; } open_[PARTS_MAX];        /* more: the blocks of a part that is in pieces; vars: the block of its variables */
/* A part that would not open: its stubs say so at once, with no look at storage each time. part_open_ (its app is
   opened) looks again, and so does the next stub after parts_look_again */
static uint8_t part_failed[PARTS_MAX];
static uint8_t part_seen[PARTS_MAX];        /* its file: 1 there, 2 not; 0 nobody asked yet */
static uint8_t giac_seen;                   /* the same for giac's */
static bool missed[PARTS_MAX];              /* V200SELFTEST: those that were asked for and not there */

static int index_of(late_t const *p)
{
    static uint8_t last[32];            /* (V300HEAP: where it was by its address: a search asks for a few of them thousands of times, 3 ms of each) */
    uint8_t *const was = &last[(uint32_t)(uintptr_t)p / sizeof *p & 31];
    if(p && part_list[*was].pack == p) return *was;
    for(int i = 0; i < PARTS_MAX && part_list[i].pack; i++) if(part_list[i].pack == p) return *was = (uint8_t)i;
    return -1;
}

/* coldlink.py's word_sum: over the packed bytes, whole words, then the bytes left. Turned by one bit, for that is one instruction */
__attribute__((optimize("O2")))
static uint32_t sum(uint8_t const *p, int n)
{
    uint32_t s = 0x43472B;
    uint32_t const *w = (uint32_t const *)p;
    #define ADD(v) s = (s << 1 | s >> 31) + (v)
    for(; n >= 32; n -= 32) { ADD(*w++); ADD(*w++); ADD(*w++); ADD(*w++); ADD(*w++); ADD(*w++); ADD(*w++); ADD(*w++); }
    for(; n >= 4; n -= 4) ADD(*w++);
    for(p = (uint8_t const *)w; n > 0; n--) ADD(*p++);
    #undef ADD
    return s;
}

/* Is anything running in it, or in a part that calls it? The stubs count the calls (coldlink.py, stubs) */
static bool busy(part_t const *q)
{
    for(int i = 0; i < PARTS_MAX && part_list[i].pack; i++) if((q->users[i >> 5] >> (i & 31) & 1) && part_list[i].pack->done[1]) return true;
    return false;
}
bool part_uses(late_t const *p, int more)
{
    if(index_of(p) < 0 || !*p->done) return false;
    p->done[1] += more;
    return true;
}
/* Calls into it that will never return: a script that was stopped, with the stack it ran on */
extern struct part_call { int32_t *part, *back; } part_calls[], *part_top;
void part_forget_(late_t const *p)
{
    struct part_call *to = part_calls;
    if(index_of(p) < 0) return;
    for(struct part_call *c = part_calls; c < part_top; c++) if(c->part != p->done) *to++ = *c;
    part_top = to;
    p->done[1] = 0;
}

/* V210PARTERR: a part in as many blocks of the heap as it takes. It is only ever read at its own addresses, page by page through the table
   (codemap.h), so its memory need not be in one piece; the heap has long-lived blocks here and there, and after a few apps "Can't open Further
   Maths" was said with 1.5 MB free, none of it 700 KB long. Its pages and the one behind them (cg100.cmake), for the packed bytes' end */
static uint32_t pages_of(part_t const *q) { return ((uint32_t)q->len + PAGE - 1) / PAGE + 1; }
static void scatter_free(int i)
{
    part_t const *q = &part_list[i];
    cg_codemap_part(q->pack->ram, pages_of(q) * PAGE, NULL);
    for(int k = 0; k < PIECES; k++) if(open_[i].more[k]) kfree(open_[i].more[k]);
    kfree(open_[i].more);
    open_[i].more = NULL;
}
/* the pages of the part, from at on, that the block raw holds (left: how many there are yet), and where they begin */
static uint32_t piece(uint8_t const *at, void *raw, uint32_t left, uint8_t **mem)
{
    uint32_t const len = ((uint32_t const *)raw)[-1] & 0xFFFFFFu;       /* (its bytes: the word before it, as in memroom.c) */
    *mem = cg_codemap_place(at, raw);
    uint32_t const n = (uint32_t)((uint8_t *)raw + len - *mem) / PAGE;
    return n < left ? n : left;
}
static bool scatter(int i)
{
    part_t const *q = &part_list[i];
    uint8_t *at = q->pack->ram;
    uint32_t left = pages_of(q);
    void **more = kmalloc(PIECES * sizeof *more, "_ld1");
    if(!more) return false;
    memset(more, 0, PIECES * sizeof *more);
    open_[i].more = more;
    for(int k = 0; left && k < PIECES; k++) {
        /* (the small blocks first: what works in the part wants some of 96 KB) */
        uint32_t most = mem_smallest(LEAST), want = left * PAGE + CG_PLACE - 1;
        if(!most) break;
        if(want > most) want = most & ~3u;
        uint8_t *raw = mem_fit(want);
        if(!raw) break;
        more[k] = raw;
        uint8_t *mem;
        uint32_t n = piece(at, raw, left, &mem);
        if(!cg_codemap_part(at, n * PAGE, mem)) break;
        at += n * PAGE;
        left -= n;
    }
    if(left) scatter_free(i);
    return !left;
}
/* V210PERF: where the byte at off of a part in pieces lies in the heap, and how many follow it there: the OS writes only to the heap's addresses,
   so a file is read to these. (Until then by way of a block of its own, 9 ms for Further Maths) */
static uint8_t *piece_at(int i, uint32_t off, uint32_t *run)
{
    uint8_t *at = part_list[i].pack->ram, *mem = NULL;
    uint32_t left = pages_of(&part_list[i]);
    for(int k = 0; k < PIECES && open_[i].more[k] && left; k++) {
        uint32_t const n = piece(at, open_[i].more[k], left, &mem);
        if(off < n * PAGE) { *run = n * PAGE - off; return mem + off; }
        off -= n * PAGE;
        at += n * PAGE;
        left -= n;
    }
    *run = 0;
    return NULL;
}

static uint32_t shut_at[PARTS_MAX];      /* the key it was closed at, + 1 */
static void shut(int i)
{
    part_t const *q = &part_list[i];
    shut_at[i] = keys + 1;
    *q->pack->done = 0;
    if(open_[i].more) scatter_free(i);
    else {
        cg_codemap_part(q->pack->ram, (uint32_t)q->len, NULL);
        kfree(open_[i].raw);
    }
    open_[i].raw = NULL;
}

/* the open part used least recently that nothing runs in (or giac, or the notes' indexes); false: there is none */
static bool lately;                     /* what was used in the last few keys stays */
static bool stays(uint32_t used) { return lately && used > turn_at[keys % KEYS_LATELY]; }
static bool shut_idle(int keep)
{
    int best = -1;
    for(int i = 0; i < PARTS_MAX && part_list[i].pack; i++)
        if(i != keep && open_[i].raw && (best < 0 || open_[i].used < open_[best].used) && !stays(open_[i].used) && !busy(&part_list[i])) best = i;
    uint32_t when = 0;
    bool const giac = giac_idle(&when) && !stays(when) && (best < 0 || when < open_[best].used);
    /* V210PERF: the subjects' notes' indexes, by when they were used last */
    if(notes_held() && !stays(notes_turn) && notes_turn < (giac ? when : best >= 0 ? open_[best].used : ~0u)) return notes_give();
    if(giac) { giac_close(); return true; }
    if(best >= 0) shut(best);
    return best >= 0;
}
/* V210PARTERR: then the pictures the screen keeps, and what a script left */
static bool shut_one(int keep) { return shut_idle(keep) || theme_give() || anim_give() || py_give(); }

/* The heap's blocks in the order they lie, and whose each is. 0: more than MOST */
enum { MOST = 256, FREE = -1, STAYS = -2, TEXTS = PARTS_MAX + NSJ };       /* a part, PARTS_MAX + s: the index of subject s, TEXTS: the notes' page texts for the search */
static int lying(mem_block_t *b, int8_t *who, int keep, bool notes)
{
    int const n = mem_blocks(b, MOST);
    for(int i = 0; i < n; i++) who[i] = b[i].len & 1 ? STAYS : FREE;
    #define MINE_(p, id) do { for(int i_ = 0; i_ < n; i_++) if(b[i_].at == (uint32_t)(uintptr_t)(p)) who[i_] = (int8_t)(id); } while(0)
    for(int i = 0; i < PARTS_MAX && part_list[i].pack; i++) {
        if(notes || i == keep || !open_[i].raw || stays(open_[i].used) || busy(&part_list[i])) continue;
        if(!open_[i].more) MINE_(open_[i].raw, i);
        else for(int k = 0; k < PIECES; k++) if(open_[i].more[k]) MINE_(open_[i].more[k], i);
    }
    for(int s = 0; !notes_used && !stays(notes_turn) && s < NSJ; s++) if(notes_ix[s].b) { MINE_(notes_ix[s].b, PARTS_MAX + s); MINE_(notes_ix[s].sums, PARTS_MAX + s); }
    #undef MINE_
    for(int i = 0; i < n; i++) if(who[i] == STAYS && note_texts_has((void const *)(uintptr_t)b[i].at)) who[i] = TEXTS;
    return n;
}
static void close_run(int8_t const *who, int from, int to)
{
    for(int i = from; i <= to; i++) {
        if(who[i] == FREE) continue;
        if(who[i] == TEXTS) note_texts_give();       /* (all of them: they are looked into together) */
        else if(who[i] >= PARTS_MAX) { if(notes_ix[who[i] - PARTS_MAX].b) notes_drop(who[i] - PARTS_MAX); }
        else if(open_[who[i]].raw) shut(who[i]);
    }
}

/* V210PERF: size bytes in one piece. One part after the other, the longest unused first, closed nearly all of them for Python's 1.35 MB, as the
   free memory lay between them; and each takes 10 to 150 ms to open again. So the stretch of the heap is looked for that is free but for idle
   parts and the notes' indexes, those not used for the longest time; of several, the one with the least to close. false: there is none */
static bool make_hole(uint32_t size, int keep, uint32_t notes)     /* notes: not 0: only of the notes' memory, and at most so much of it */
{
    mem_block_t b[MOST];
    int8_t who[MOST];
    int const n = lying(b, who, keep, notes);
    uint32_t newest = ~0u, least = ~0u;
    int from = -1, to = -1;
    for(int i = 0; i < n; i++) {
        uint32_t all = 0, close = 0, used = 0;
        for(int j = i; j < n && who[j] != STAYS; j++) {
            uint32_t const len = b[j].len & ~3u, u = who[j] == FREE ? 0 : who[j] < PARTS_MAX ? open_[who[j]].used : notes_turn;
            all += len + (j > i ? 4 : 0);
            if(who[j] != FREE) close += len;
            if(u > used) used = u;
            if(used > newest) break;
            if(all < size) continue;
            if(used < newest || close < least) { newest = used; least = close; from = i; to = j; }
            break;
        }
    }
    if(from < 0 || (notes && least > notes)) return false;
    close_run(who, from, to);
    return true;
}

/* size bytes as far up as the heap has room, but above that address; what is only open up there is closed for it. NULL: there is none */
static void *far_up(uint32_t size, int keep, uint32_t above)
{
    mem_block_t b[MOST];
    int8_t who[MOST];
    int from = -1, to = -1;
    for(int i = lying(b, who, keep, false) - 1; i >= 0 && b[i].at > above && from < 0; i--) {
        uint32_t all = 0;
        for(int j = i; j >= 0 && who[j] != STAYS && from < 0; j--) {
            all += (b[j].len & ~3u) + 4;
            if(all >= size + 4) { from = j; to = i; }
        }
    }
    if(from < 0) return NULL;
    close_run(who, from, to);
    void *p = mem_plain(size);              /* (V300HEAP: the highest there is) */
    if(p && (uint32_t)(uintptr_t)p > above) return p;
    kfree(p);
    return NULL;
}

static uint32_t vars_size(int i) { return ((uint32_t)(part_list[i].vars_end - part_list[i].vars) + PAGE - 1) & ~(uint32_t)(PAGE - 1); }
/* a part's variables into that memory: zeros at first, as they are later. They are read and written at their own addresses only */
static bool vars_into(int i, uint8_t *raw)
{
    if(!raw) return false;
    uint8_t *const at = part_list[i].vars, *was = open_[i].vars, *mem = cg_codemap_place(at, raw);
    uint32_t const size = vars_size(i);
    krealloc(raw, (size_t)(mem - raw) + size);          /* (shorter: it stays where it is) */
    if(!was) memset(mem, 0, size);
    else {
        if(!cg_codemap_part(at, size, NULL)) { kfree(raw); return false; }      /* (writes them back out of the data cache) */
        memcpy(mem, cg_codemap_place(at, was), size);
    }
    if(!cg_codemap_part(at, size, mem)) {
        kfree(raw);
        if(was) cg_codemap_part(at, size, cg_codemap_place(at, was));
        return false;
    }
    kfree(was);
    open_[i].vars = raw;
    return true;
}
/* V300HEAP: room for a part's variables wherever they begin in it, for just their bytes: up to 8 KB in front of each part's were lost */
static uint8_t *exact(int i, uint8_t *raw)
{
    kfree(raw);
    uint8_t *to = mem_like(vars_size(i), part_list[i].vars);
    return to ? to : mem_plain(vars_size(i) + CG_PLACE - 1);
}
/* V210PERF: They never go, so they lie at the heap's end. But one taken while there was no room up there lies below, in the way of Python's
   megabyte. Then they move up, one after the other from the last on. false: none did.
   V300HEAP: and with them the pictures an app unpacked at its first use (packed_assets.c), taken while the heap was full of parts something ran in */
bool assets_up(void *(*up)(uint32_t size, int keep, uint32_t above), int keep);
static bool tidy(int keep)
{
    bool any = assets_up(far_up, keep);
    uint32_t last = ~0u;
    while(1) {
        int best = -1;
        #define AT_(i) ((uint32_t)(uintptr_t)open_[i].vars)
        for(int i = 0; i < PARTS_MAX && part_list[i].pack; i++) if(open_[i].vars && AT_(i) < last && (best < 0 || AT_(i) > AT_(best))) best = i;
        if(best < 0) return any | assets_up(far_up, keep);      /* (and into what those left) */
        last = AT_(best);
        #undef AT_
        uint8_t *raw = far_up(vars_size(best) + CG_PLACE - 1, keep, last);
        if(raw && vars_into(best, exact(best, raw))) any = true;
    }
}
static void *room_or_none(uint32_t size, int keep)
{
    void *p = mem_low(size);
    if(!p && (make_hole(size + 8, keep, 0) || (tidy(keep) && make_hole(size + 8, keep, 0)))) p = mem_low(size);
    while(!p && shut_one(keep)) p = mem_low(size);
    if(!p && tidy(keep)) p = mem_low(size);   /* (there is room for them to move to now) */
    return p;
}
static void *room(uint32_t size, int keep)
{
    void *p = room_or_none(size, keep);
    return p ? p : mem_goes(size);              /* (which notes that there is none) */
}
bool parts_close_one(void) { return shut_one(-1); }
bool parts_close_idle(bool all)
{
    lately = !all;
    bool const did = shut_idle(-1);
    lately = false;
    return did;
}
bool parts_make_hole(uint32_t size, bool all)
{
    lately = !all;
    bool const did = make_hole(size, -1, 0);
    lately = false;
    return did;
}
void *parts_far_up(uint32_t size, uint32_t above) { return far_up(size, -1, above); }
/* (a part that is open is not opened again, so its turn stood still: the letters of every text looked like the part unused for the longest time) */
void part_touch_(late_t const *p)
{
    int const i = index_of(p);
    if(i >= 0 && *p->done) open_[i].used = ++parts_turn;
}
__attribute__((noinline))               /* (tests/v210perfemu.py calls it) */
uint32_t parts_idle(uint32_t enough)
{
    uint32_t n = 0;
    for(int i = 0; i < PARTS_MAX && part_list[i].pack; i++) if(open_[i].raw && !busy(&part_list[i])) n += (uint32_t)part_list[i].len;
    uint32_t when;
    if(giac_idle(&when)) n += giac_held();      /* (V200GIAC: shut_one closes it too) */
    n += (uint32_t)anim_held() + py_held() + notes_held();
    return n >= enough ? n : n + (uint32_t)theme_held();        /* (which looks at every pixel in a dark theme, 20 ms) */
}
/* that much is free, or would be with what nothing runs in closed */
bool parts_spare(uint32_t size)
{
    mem_area_t a;
    if(!mem_big(&a)) return true;
    return a.free >= size || a.free + parts_idle(size - a.free) >= size;
}
int parts_open_names(char *t, int size)
{
    int n = 0;
    t[0] = 0;
    for(int i = 0; i < PARTS_MAX && part_list[i].pack && n < size; i++)
        if(open_[i].raw) n += snprintf(t + n, (size_t)(size - n), "%s%s %dK%s", n ? ", " : "", part_list[i].title, (int)(part_list[i].len >> 10), busy(&part_list[i]) ? " in use" : "");
    return n;
}

int parts_missed(char *t, int size)
{
    int n = 0, k = 0;
    t[0] = 0;
    for(int i = 0; i < PARTS_MAX && part_list[i].pack; i++)
        if(missed[i]) { if(k < size) k += snprintf(t + k, (size_t)(size - k), "%s%s", n ? ", " : "", part_list[i].title); n++; }
    return n;
}

void *parts_alloc(uint32_t size) { return room(size, -1); }
void parts_make_room(uint32_t size)
{
    void *p = room(size, -1);
    if(p) kfree(p);
}
static bool text_up(char **mine, uint32_t n, int keep)
{
    void *up = *mine ? far_up(n, keep, (uint32_t)(uintptr_t)*mine) : NULL;
    if(!up) return false;
    memcpy(up, *mine, n);
    kfree(*mine);
    *mine = up;
    return true;
}
/* ... for a part's work, given to it: beside the part while that is open. Where it lies in the way it is opened again, somewhere else. NULL: none.
   A script's own text was taken before its megabyte, in the middle of the only room for one as often as not: it goes up to the variables then */
void *parts_room_(late_t const *with, uint32_t size, char **mine, uint32_t n)
{
    int i = 0;
    while(i < PARTS_MAX && part_list[i].pack && part_list[i].pack != with) i++;
    bool const there = i < PARTS_MAX && part_list[i].pack && open_[i].raw;
    void *p = there ? mem_low(size) : NULL;
    if(!p && there && make_hole(size + 8, i, 0)) p = mem_low(size);
    if(!p && text_up(mine, n, there ? i : -1) && there && make_hole(size + 8, i, 0)) p = mem_low(size);
    if(!p) p = room_or_none(size, -1);
    /* (all is closed now, and the variables lie further up: the text can be the one thing left in the middle. V210ANIMMEM: 992 KB of the megabyte) */
    if(!p && text_up(mine, n, -1)) p = mem_low(size);
    return p ? p : room(size, -1);
}

/* The memory of a part's variables: zeros from its first opening on, and never given back, for they keep their values while it is closed */
static bool vars(int i)
{
    uint32_t const want = vars_size(i) + CG_PLACE - 1;
    if(open_[i].vars || !vars_size(i)) return true;
    uint8_t *raw = mem_like(vars_size(i), part_list[i].vars);
    if(!raw && (raw = room(want, i))) raw = exact(i, raw);
    return raw && vars_into(i, raw);
}

/* One block for all of it: the packed bytes are read to its end and unpacked to its start (coldlink.py has tried that they don't meet) */
static int open_part(int i)
{
    part_t const *q = &part_list[i];
    uint32_t size = ((uint32_t)q->len + PAGE - 1) & ~(uint32_t)(PAGE - 1);
    uint32_t at = (uint32_t)(q->len + (q->zlen >> 8) + 64 - q->zlen + 3) & ~3u, all = at + (uint32_t)q->zlen + 1;       /* (unlz looks at the byte behind them) */
    /* (V200DIM took the variables of every part at the first opening of any, 246 KB, as one taken later lay in the way of a part in one block.
       V210PARTERR: it can be in several now, and nobody pays for what isn't opened) */
    uint32_t const most = all > size ? all : size;
    uint8_t *raw = NULL;
    bool in_pieces = false;
    if(vars(i)) while(1) {
        mem_area_t a;
        bool big = mem_big(&a);
        if((!big || a.largest >= most + CG_PLACE - 1) && (raw = mem_goes(most + CG_PLACE - 1))) break;
        /* (one or two indexes are read again sooner than a large part is opened in pieces: 20 ms more) */
        if(big && make_hole(most + CG_PLACE + 8, i, 160 * 1024)) continue;
        if(big && a.free >= (pages_of(q) + 2) * PAGE && all <= pages_of(q) * PAGE && scatter(i)) { raw = open_[i].more[0]; in_pieces = true; break; }
        /* V210ANIMMEM: closed since the last key and wanted again: two parts that one picture needs would close each other at every text. The
           screen's own pictures go first then */
        if(shut_at[i] == keys + 1 && (theme_give() || anim_give())) continue;
        if(!shut_one(i)) break;
    }
    if(!raw) { ELOG(elog_part, q->file, q->name, PART_MEMORY, 0, (int)most, 0, 0); return PART_MEMORY; }
    uint8_t *mem = in_pieces ? q->pack->ram : cg_codemap_place(q->pack->ram, raw), *z = mem + at;
    /* the sum the add-in was linked with says whether it will do; what the file says it is, only why it won't */
    /* V200CATBACK: in pieces: no key is seen while the OS reads, and one tapped in the middle of a long read would be lost */
    int why = PART_OK, n = 0;
    uint32_t got_sum = 0;
    while(n < q->zlen) {
        uint32_t run = READ_PIECE;
        uint8_t *to = in_pieces ? piece_at(i, at + (uint32_t)n, &run) : z + n;
        if(run > READ_PIECE) run = READ_PIECE;
        int got = file_read_part(q->file, q->at + n, to, q->zlen - n < (int)run ? q->zlen - n : (int)run);
        if(got <= 0) { if(!n) n = got; break; }
        n += got;
    }
    if(n != q->zlen || (got_sum = sum(z, n)) != q->sum) {
        /* (V210PARTERR: nothing read, but its first bytes are there: cut off before this block, not "not installed") */
        uint32_t run;
        uint8_t *head = in_pieces ? piece_at(i, 0, &run) : mem;
        int h = file_read_part(q->file, 0, head, HEAD);
        why = n < 0 && h < 0 ? PART_MISSING : h == HEAD && !memcmp(head, "CGPARTS\1", 8) && memcmp(head + 16, part_set + 6, 8) ? PART_OTHER : PART_DAMAGED;
    }
    else if(unlz(mem, z, n) != q->len) why = PART_DAMAGED;
    /* (cg_codemap_part writes the memory back out of the data cache; at the new addresses nothing older may be in the instruction cache) */
    else if(!in_pieces && !cg_codemap_part(q->pack->ram, size, mem)) why = PART_MEMORY;
    if(why) {
        if(in_pieces) scatter_free(i); else kfree(raw);
        if(why != PART_MISSING) ELOG(elog_part, q->file, q->name, why, n < 0 ? 0 : n, (int)q->zlen, got_sum, q->sum);        /* V210PARTERR (not installed is no error) */
        return why;
    }
    open_[i].raw = raw;
    uint32_t a = (uint32_t)q->pack->ram;
    if(in_pieces) for(uint32_t l = a; l < a + size; l += 32) __asm__ volatile("ocbwb @%0" :: "r"(l) : "memory");      /* (written at these addresses) */
    __asm__ volatile("synco" ::: "memory");
    for(uint32_t l = a; l < a + size; l += 32) __asm__ volatile("icbi @%0" :: "r"(l) : "memory");
    *q->pack->done = 1;
    return PART_OK;
}

int part_open_(late_t const *p, char const *name)
{
    (void)name;
    int i = index_of(p);
    if(i < 0) return PART_OK;           /* (not a part: it is in the add-in) */
    if(!*p->done) {
        int why = open_part(i);
        part_failed[i] = why == PART_MEMORY ? 0 : (uint8_t)why;      /* (there may be memory the next time, and asking for it reads nothing) */
        if(why == PART_MISSING) { part_seen[i] = 2; missed[i] = true; }
        if(why) return why;
    }
    open_[i].used = ++parts_turn;
    return PART_OK;
}
bool part_is_open_(late_t const *p) { return index_of(p) < 0 || *p->done; }
bool part_ready_(late_t const *p, char const *name, void (*behind)(void))
{
    int why = part_open_(p, name), i = index_of(p);
    if(why) can_not(part_list[i].title, why, behind);
    return !why;
}
bool part_need_at(int32_t *done) { for(int i = 0; i < PARTS_MAX && part_list[i].pack; i++) if(part_list[i].pack->done == done) return part_need(part_list[i].pack); return false; }
bool part_need(late_t const *p)
{
    int i = index_of(p);
    if(i < 0 || *p->done) return true;
    int why = part_failed[i] ? part_failed[i] : part_open_(p, "");
    if(why) can_not(part_list[i].title, why, NULL);
    return !why;
}

int part_state_(late_t const *p, char const *name)
{
    int i = index_of(p);
    if(i < 0 || *p->done) return PART_OK;
    if(!part_there_(p, name)) return PART_MISSING;
    return part_failed[i] ? part_failed[i] : PART_MEMORY;
}
void part_run(void (*f)(void))
{
    for(int i = 0; i < PARTS_MAX && part_list[i].pack; i++) {
        late_t const *p = part_list[i].pack;
        if((uint32_t)f - (uint32_t)p->ram >= (uint32_t)part_list[i].len) continue;
        if(part_open_(p, "")) return;
        p->done[1]++;
        f();
        p->done[1]--;
        return;
    }
    f();
}
bool parts_ahead(void)
{
    enum { SPARE = 1024 * 1024 };           /* (what a script takes: nothing has to be closed for it) */
    static int at = -2;
    while(at < PARTS_MAX && (at < 0 || part_list[at].pack)) {
        /* (V210FORMLOOK: Statistics and Spreadsheet first, so that they are what trim() closes for a form, and Graph stays) */
        int first = 0;
        if(at < 0) while(part_list[first].pack && strcmp(part_list[first].name, at == -2 ? "stat" : "sheet")) first++;
        part_t const *q = &part_list[at < 0 ? first : at];
        at++;
        mem_area_t a;
        if(!q->pack || !strcmp(q->name, "fview")) continue;         /* (only a form needs that one; here it took the room of one of Casio's apps) */
        if(*q->pack->done || (strcmp(q->file, "CGCASIO.CGP") && strcmp(q->file, "CGAPPS.CGP") && strcmp(q->file, "CGFORMS.CGP")) || !part_there_(q->pack, "")) continue;
        if(!mem_big(&a) || a.largest < (uint32_t)q->len + SPARE) break;
        if(part_open_(q->pack, "") == PART_OK) return true;
    }
    at = PARTS_MAX;
    return false;
}
bool part_quiet_(late_t const *p, char const *name)
{
    int i = index_of(p);
    if(i < 0 || *p->done) return true;
    return !part_failed[i] && part_there_(p, name) && part_open_(p, name) == PART_OK;
}

/* V210PARTERR: an app or a search opens, and nothing runs in any part yet. A form of Further Maths needs three at once, and the symbolic maths' own
   memory. While a form runs, the parts it could call can't be closed, a subject's that was only looked at before it neither; so when
   there would not be that much, they go now, the one used least recently first.
   V210PERF: only those: one that no form calls (3D Graph, Geometry ...) is closed when its memory is wanted, also while a form runs. It
   counts as free here, but for the largest, which may be the app the form is opened from. Closing whichever was the oldest cost Casio's apps
   60 ms each in a dark theme, as often the one that was being opened */
static void trim(void)
{
    #define FORMS_(i) (!strcmp(part_list[i].name, "solve") || !strcmp(part_list[i].name, "furth") || !strcmp(part_list[i].name, "cas"))
    #define LOOKS_(i) (!strcmp(part_list[i].name, "fview") || !strcmp(part_list[i].name, "flook"))
    /* (256 KB of work, what lies between the blocks, and some for the screens; their small things have memroom.c's 128 KB. With 336 a form's result
       could find 228 KB, and its maths letters ask for 240 (rt_room): 48 more. Casio's apps have 107 KB in hand before one of them would go.
       V210FORMLOOK: a search, a subject's list, or Calculate, whose TOOLS has the questions: a form is what comes next, and it needs its looks too, and 48 more: with 384 it had 214 left in pieces
       of 51, and the symbolic maths asks for 67 in one: "Memory ERROR". For an app that is opened it is as it was: with the looks counted Statistics
       closed Graph, whose code draws its scatter graph. No form of Further Maths opens from inside one) */
    bool const form_next = os_cur_app <= 0;
    uint32_t need = (form_next ? 432 : 352) * 1024, forms[2] = { 0, 0 };
    for(int i = 0; i < PARTS_MAX && part_list[i].pack; i++) {
        if(open_[i].raw && busy(&part_list[i])) return;
        if(!FORMS_(i) && !(form_next && LOOKS_(i))) continue;
        need += (uint32_t)part_list[i].len + (open_[i].vars ? 0 : (uint32_t)(part_list[i].vars_end - part_list[i].vars) + 2 * PAGE);
        forms[i >> 5] |= 1u << (i & 31);
    }
    while(1) {
        mem_area_t a;
        if(!mem_big(&a)) return;
        uint32_t have = a.free + (uint32_t)anim_held() + py_held() + notes_held(), most = 0;
        int best = -1;
        for(int i = 0; i < PARTS_MAX && part_list[i].pack; i++) {
            if(!open_[i].raw) continue;
            part_t const *q = &part_list[i];
            bool const of_form = FORMS_(i) || LOOKS_(i), any_time = !of_form && !(q->users[0] & forms[0]) && !(q->users[1] & forms[1]);
            if(of_form || any_time) have += (uint32_t)q->len;
            if(any_time) { if((uint32_t)q->len > most) most = (uint32_t)q->len; }
            else if(of_form) continue;
            else if(best < 0 || open_[i].used < open_[best].used) best = i;
        }
        if(best < 0 || have >= need + most || have + (uint32_t)theme_held() >= need + most) return;     /* (theme_held: slow) */
        shut(best);
    }
    #undef FORMS_
    #undef LOOKS_
}
/* (what is there stays there, as far as a list needs to know: one that went is found out when it is opened) */
static void trim(void);
void parts_look_again(void)
{
    trim();
    for(int i = 0; i < PARTS_MAX; i++) if(part_seen[i] == 2) part_seen[i] = 0;
    memset(part_failed, 0, sizeof part_failed);
    giac_look_again();
}
/* One search of storage for all of them (V210NOTES: and for the subjects' notes, which are asked for again when giac's is) */
static uint16_t notes_seen;                     /* a bit each; NSJ's: looked */
static void look(void)
{
    enum { FILES = PARTS_MAX + 24 };            /* (giac's, the languages' and the notes' too: 16 now) */
    file_find_t *f = malloc(FILES * sizeof *f);
    cg_file_watch = GIAC_PART_FILE;             /* (from now on) */
    int n = f ? file_find("CG*.CGP", f, FILES) : -1;
    for(int k = -1; k < 0 || (k < PARTS_MAX && part_list[k].pack); k++) {
        uint8_t *seen = k < 0 ? &giac_seen : &part_seen[k];
        if(*seen == 1) continue;
        *seen = n < 0 ? 1 : 2;                  /* (no memory to look: as if it is, and opening it says) */
        for(int j = 0; j < n; j++) if(!strcmp(f[j].name, k < 0 ? GIAC_PART_FILE : part_list[k].file)) *seen = 1;
    }
    notes_seen = 1 << NSJ;
    for(int j = 0; j < n; j++) for(int s = 0; s < NSJ; s++) if(!strcmp(f[j].name, notes_file[s])) notes_seen |= (uint16_t)(1 << s);
    free(f);
}
uint32_t notes_files(void) { if(!notes_seen) look(); return notes_seen; }
bool part_there_(late_t const *p, char const *name)
{
    (void)name;
    int i = index_of(p);
    if(i < 0 || *p->done) return true;
    if(!part_seen[i]) look();
    if(part_seen[i] != 1) missed[i] = true;
    return part_seen[i] == 1;
}
/* most have no giac: "not there" is kept when a search opens (parts_look_again), or each one would ask the OS, which also takes a computer
   off the cable. It is asked again after what can bring the file: a cable, and CG100+'s own file calls (giac_run.c, see) */
void giac_file_again(void) { if(giac_seen == 2) giac_seen = 0; notes_seen = 0; notes_give(); }
bool giac_file_there(void)
{
    if(!giac_seen) look();
    return giac_seen == 1;
}

#else
void part_forget_(late_t const *p) { (void)p; }
#ifdef CG_LATE_TEST
bool part_uses(late_t const *p, int more) { return late_test_uses(p, more); }
#else
bool part_uses(late_t const *p, int more) { (void)p; (void)more; return false; }
#endif
void parts_look_again(void) { }
uint32_t notes_files(void)                      /* SIM_NOTES: the folder they are in */
{
#ifdef M2_HOST
    static uint32_t seen = 1u << 31;
    extern __typeof__(notes_file) notes_file __attribute__((weak));     /* (the test programs are linked without subject.c) */
    char const *d = getenv("SIM_NOTES");
    if(!d || !&notes_file) return 0;
    for(int s = 0; seen >> 31 && s < NSJ; s++) {
        char p[512];
        snprintf(p, sizeof p, "%s/%s", d, notes_file[s]);
        FILE *f = fopen(p, "rb");
        if(f) { seen |= 1u << s; fclose(f); }
    }
    return seen &= ~(1u << 31);
#else
    return 0;
#endif
}
static int why_not(char const *name)            /* SIM_NOPART=name,name: not there; name=2: from another build, and so on (PART_*) */
{
#ifdef M2_HOST
    static char const *e_;
    if(!e_ && !(e_ = getenv("SIM_NOPART"))) e_ = "";       /* (once: a search asks for each of its rows) */
    int n = *e_ ? (int)strlen(name) : 0;
    for(char const *e = e_; *e; e += strcspn(e, ","), e += *e == ',')
        if(!strncmp(e, name, n) && (!e[n] || e[n] == ',' || e[n] == '=')) return e[n] == '=' ? atoi(e + n + 1) : PART_MISSING;
#else
    (void)name;
#endif
    return PART_OK;
}
bool part_there_(late_t const *p, char const *name) { (void)p; return why_not(name) != PART_MISSING; }
bool part_ready_(late_t const *p, char const *name, void (*behind)(void))
{
    int why = part_open_(p, name);
    static char const casio[] = "graph solid stat sheet data prob";         /* (CGCASIO.CGP's) */
    if(why) can_not(strstr(casio, name) ? "Casio's apps" : name[0] == 'p' && name[1] == 'y' ? "Python" : name[0] == 'p' ? "Physics" : name[0] == 'b' ? "Biology" : name[0] == 'c' && name[1] == 'h' ? "Chemistry" : name[0] == 'g' ? "GCSE Maths" : !strcmp(name, "casapp") ? "CAS" : name[0] == 'c' && name[1] == 's' ? "Computer Science" : name[0] == 'a' ? "Geometry, Financial" : name[0] == 'f' && name[1] == 'u' ? "Further Maths" : name[0] == 'u' ? "Units" : !strcmp(name, "sci") ? "Subject Forms" : !strncmp(name, "tex", 3) || name[0] == 'r' ? "Smooth Text" : "A-level Maths", why, behind);
    return !why;
}
bool part_need(late_t const *p) { (void)p; return true; }
void parts_make_room(uint32_t size) { (void)size; }
void *parts_room_(late_t const *with, uint32_t size, char **mine, uint32_t n) { (void)with; (void)size; (void)mine; (void)n; return NULL; }
bool parts_close_one(void) { return false; }
bool parts_close_idle(bool all) { (void)all; return false; }
void *parts_far_up(uint32_t size, uint32_t above) { (void)size; (void)above; return NULL; }
bool parts_make_hole(uint32_t size, bool all) { (void)size; (void)all; return false; }
void part_touch_(late_t const *p) { (void)p; }
uint32_t parts_idle(uint32_t enough) { (void)enough; return 0; }
bool parts_spare(uint32_t size) { (void)size; return true; }
bool parts_ahead(void) { return false; }
int parts_open_names(char *t, int size) { (void)size; t[0] = 0; return 0; }
#ifdef CG_LATE_TEST
bool part_is_open_(late_t const *p) { return late_test_is_open(p); }
bool part_quiet_(late_t const *p, char const *name) { return part_open_(p, name) == PART_OK; }
int part_state_(late_t const *p, char const *name) { (void)p; return why_not(name); }
#else
bool part_is_open_(late_t const *p) { (void)p; return true; }
#endif
int part_open_(late_t const *p, char const *name)
{
    (void)p;
#ifdef CG_LATE_TEST
    late_test_open(name);
#endif
    return why_not(name);
}
#endif
