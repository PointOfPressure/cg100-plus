/* V200REAL: memory that runs short is taken back from the parts nothing runs in, whoever asks for it.

   An open part (parts.h) keeps its memory until something needs it. Only opening another part, and Python, used to
   ask for it back; every other malloc() got nothing while more than a megabyte lay in parts that were only open: 3D
   Graph drew an empty box, Python said "Memory ERROR", a picture that could not be unpacked was drawn from address 0.
   So the area the parts lie in ("_ld1", the big one) gets a malloc of its own here: gint's, and when that has
   nothing, the other areas, then the part used least recently is closed, and again. (Through the area's own functions, not by the
   linker's --wrap: gint is link-time optimised with the rest, and its malloc() went past a wrapped kmalloc().)

   Not from an interrupt or with interrupts off (SR.IMASK or SR.BL set: closing a part changes the page table), and not
   when all that could be closed would not be enough. A part with code running in it, or its tables in use, is never
   closed (parts.c, busy). */
#include "memroom.h"
#include "parts.h"
#include <stdlib.h>
#include <string.h>

#ifndef M2_HOST
#include <gint/kmalloc.h>
#include "../../lib/codemap.h"

static uint32_t refused;
static void *(*heap_malloc)(size_t, void *), *(*heap_realloc)(void *, size_t, void *);     /* gint's (the same for every area) */
static void (*heap_free)(void *, void *);
/* Tests only: 1 closes every idle part at each request, so that whoever keeps an address in one is found out */
uint8_t volatile mem_stress;

static bool quiet_place(void)
{
    uint32_t sr;
    __asm__("stc sr, %0" : "=r"(sr));
    return !(sr & 0x100000F0u);
}

/* gint's own, for parts.c: nothing is closed for it, and nothing noted when there is none. (Counted as kmalloc counts, for kfree takes one off) */
static kmalloc_arena_t *big_, *first_;
static void *from(kmalloc_arena_t *a, size_t size)
{
    void *p = a && size ? heap_malloc(size, a->data) : NULL;
    if(p) a->stats.live_blocks++;
    return p;
}
void *mem_fit(size_t size) { return from(big_, size); }

/* V300HEAP: what stays and what can go lie at the two ends of the big area. gint gives the smallest free block that is large enough, from its
   beginning: the power-off's picture, taken in the first quiet moment, came to lie behind the four parts that were open by then, in the middle, and stayed
   there; what a form keeps for its next opening came between the parts. Two or three such blocks, and no megabyte was left for a script of the
   three there were; which, a few KB in the add-in's size decided (docs/reports/REPORT-v300heap.md). So
     - what can be closed or is given back before anything else (a part, a script's megabyte, giac) is taken from the lowest
       free block that is large enough, from its beginning: mem_low
     - everything else, for nobody knows how long it stays, from the highest one, at its end: malloc, mem_plain. (The notes' indexes too: among the
       parts, whatever wanted a large piece closed them with it, and each search read them again, 40 ms)
   gint's free blocks (kmalloc/arena_gint.c): 16 lists by size, the last two from 64 and from 256 bytes on; a free block's last word is the next one's
   address, and a block's first word its bytes (mem_area, below) */
enum { LAST = 1 << 26, USED = 1 << 25, AFTER_USED = 1 << 24 };      /* (a block's first word, above its bytes; the third: the one before it is in use) */
typedef uint32_t volatile word_t;
static word_t *head_of(uint32_t at) { return (word_t *)(uintptr_t)at; }
static uint32_t bytes_of(uint32_t at) { return *head_of(at) & 0xFFFFFFu; }
static word_t *end_of(uint32_t at) { return head_of(at + 4 + bytes_of(at)); }
static uint32_t next_of(uint32_t b) { return end_of(b)[-1] & ~3u; }
static void links(uint32_t b, uint32_t before, uint32_t next)        /* a free block's last words: its bytes if there is room for them, its neighbours in the list */
{
    uint32_t const n = bytes_of(b);
    word_t *const e = end_of(b);
    if(n > 8) e[-3] = n;
    e[-2] = before;
    e[-1] = next | (n == 8);
}
static word_t *list_of(word_t *lists, uint32_t n) { return lists + (n < 64 ? (n - 8) >> 2 : n < 256 ? 14 : 15); }
static void list_out(word_t *lists, uint32_t b)
{
    word_t *const l = list_of(lists, bytes_of(b));
    uint32_t const before = end_of(b)[-2], next = next_of(b);
    if(before) links(before, end_of(before)[-2], next);
    if(next) links(next, before, next_of(next));
    if(*l == b) *l = next;
}
static void list_in(word_t *lists, uint32_t b)
{
    word_t *const l = list_of(lists, bytes_of(b));
    uint32_t const first = *l;
    links(b, 0, first);
    if(first) links(first, b, next_of(first));
    *l = b;
}
/* size bytes of the free block at, front bytes behind its beginning (0, or 12 and more); what is left before and behind is free. at 0: NULL.
   (A function of its own, with gint_malloc's first two arguments: heapmap.py writes them down here) */
static __attribute__((noipa)) void *carve(uint32_t size, void *data, uint32_t at, uint32_t front)
{
    word_t *const lists = data;
    uint32_t to = 0;
    if(at) {
        uint32_t const last = *head_of(at) & LAST;
        uint32_t all = bytes_of(at), before = *head_of(at) & AFTER_USED, lost = all;
        list_out(lists, at);
        to = at + front;
        if(front) {
            *head_of(at) = before | (front - 4);
            list_in(lists, at);
            lost -= front - 4;
            all -= front;
            before = 0;
        }
        uint32_t const behind = all - size < 4 + 8 ? 0 : all - size;
        if(!behind) size = all;
        *head_of(to) = USED | before | size | (behind ? 0 : last);
        if(behind) {
            uint32_t const b = to + 4 + size;
            *head_of(b) = AFTER_USED | (behind - 4) | last;
            list_in(lists, b);
            lost -= behind - 4;
        }
        else if(!last) *head_of(to + 4 + size) |= AFTER_USED;
        word_t *const stats = head_of(lists[16]);       /* (free, in use, the most in use) */
        if(stats) {
            stats[0] -= lost;
            stats[1] += size;
            if(stats[1] > stats[2]) stats[2] = stats[1];
        }
        to += 4;
    }
    return (void *)(uintptr_t)to;
}
/* where in that free block: how far from its beginning. like: an address the block's has to agree with in its place in the data cache (codemap.h), 0: any */
static uint32_t front_of(uint32_t b, uint32_t size, bool low, uint32_t like)
{
    uint32_t const most = bytes_of(b) - size;
    if(!like) return low || most < 4 + 8 ? 0 : most;
    uint32_t const f = most - ((b + 4 + most - like) & (CG_PLACE - 1));       /* (past 0: none) */
    return f < 4 + 8 && f ? ~0u : f;
}
static uint32_t free_at(uint32_t size, bool low, uint32_t like)     /* the lowest or the highest free block with room for so many bytes, 0: none */
{
    word_t const *const lists = big_->data;
    uint32_t best = 0;
    for(int c = size < 256 ? 14 : 15; c < 16; c++)
        for(uint32_t b = lists[c]; b; b = next_of(b))
            if(bytes_of(b) >= size && (!best || (low ? b < best : b > best)) && front_of(b, size, low, like) <= bytes_of(b) - size) best = b;
    return best;
}
static void *place(size_t want, bool low, uint32_t like)
{
    uint32_t const size = want < 64 ? 64 : ((uint32_t)want + 3) & ~3u, at = want < 0x1000000u ? free_at(size, low, like) : 0;
    if(!at && want < 64 && !like) return heap_malloc(want, big_->data);
    return carve(size, big_->data, at, at ? front_of(at, size, low, like) : 0);
}
/* These ask the area's own function too (room_malloc), so there is one way in; it closes nothing for them. What is said beside the size: */
static struct { bool low, plain; uint32_t like; } how;
static void *ask(size_t size, bool low, uint32_t like)
{
    if(!big_ || !size) return NULL;
    how.low = low, how.plain = true, how.like = like;
    void *p = big_->malloc(size, big_->data);
    how.low = how.plain = false, how.like = 0;
    if(p) big_->stats.live_blocks++;
    return p;
}
void *mem_plain(size_t size) { return ask(size, false, 0); }
void *mem_low(size_t size) { return ask(size, true, 0); }
void *mem_like(size_t size, void const *like) { return ask(size, false, (uint32_t)(uintptr_t)like); }

static void *elsewhere(size_t size)
{
    static char const *const names[] = { "_ld2", "_ld3", "_ld4" };
    void *p = NULL;
    for(int i = 0; i < 3 && !p; i++) {
        kmalloc_arena_t *a = kmalloc_get_arena(names[i]);
        if(a) p = a->malloc(size, a->data);         /* (kfree finds the area by the address) */
    }
    return p;
}

static bool can_help(size_t size)
{
    mem_area_t a;
    return quiet_place() && mem_big(&a) && (a.free >= size || a.free + parts_idle(size - a.free) >= size);
}

static void *room_malloc(size_t size, void *data)
{
    (void)data;                         /* (the big area's) */
    bool const low = how.low;
    if(how.plain) return place(size, low, how.like);
    if(mem_stress && quiet_place()) while(parts_close_one()) { }
    void *p = place(size, low, 0);
    if(p) return p;
    p = elsewhere(size);
    if(!p && can_help(size)) {
        if(size >= 32 * 1024 && parts_make_hole(size + 8, true)) p = place(size, low, 0);
        while(!p && parts_close_one()) p = place(size, low, 0);
    }
    if(!p) refused = size;
    return p;
}
/* what can be given back at any time, but must be had */
void *mem_goes(size_t size)
{
    how.low = true;
    void *p = kmalloc(size, big_ ? "_ld1" : NULL);
    how.low = false;
    return p;
}

/* V210ANIMMEM: for a picture that is nice to have: idle parts are closed for it, but nothing that the screen or a script keeps goes */
void *mem_idle(size_t size, bool all)
{
    void *p = mem_plain(size);
    if(!p && quiet_place() && parts_make_hole(size + 8, all)) p = mem_plain(size);
    while(!p && quiet_place() && parts_close_idle(all)) p = mem_plain(size);
    return p;
}

/* V210PERF: malloc looks in "_uram" first, 320 KB, and the start filled it with what never goes again. So the little things an app keeps came to
   lie between the parts, wherever there was a gap, and after most of 2.1 had been opened once no megabyte in one piece was left for Python.
   Now the start leaves SMALLS of it free, and later on only what is small gets them */
enum { SMALLS = 128 * 1024, SMALL = 12 * 1024 };
static bool running;
/* ... and what is larger but never goes, an app's picture unpacked at its first use: asked for by this name */
void *mem_keep(size_t size)
{
    void *p = running ? from(first_, size) : NULL;
    return p ? p : running ? mem_stays(size) : malloc(size);
}
int mem_is_big(void const *p) { return big_ && (uint32_t)(uintptr_t)p > (uint32_t)(uintptr_t)big_->start && (uint32_t)(uintptr_t)p < (uint32_t)(uintptr_t)big_->end; }
/* V300HEAP: ... or at the end of the big area. With parts open up to there it came to lie below them, and stayed in the middle when they had gone: 18 KB
   of a form's pictures, and a script had 928 KB of its megabyte. So idle parts up there are closed for it, as for a part's variables (parts.c) */
void *mem_stays(size_t size)
{
    void *p = big_ ? kmalloc(size, "_ld1") : NULL;
    if(!p) return malloc(size);
    void *up = running && quiet_place() ? parts_far_up(size, (uint32_t)(uintptr_t)p + size) : NULL;
    if(up) kfree(p);
    return up ? up : p;
}
void mem_running(void) { running = true; }
static void *first_malloc(size_t size, void *data)
{
    void *p = heap_malloc(size, data);
    if(!p || (running && size <= SMALL)) return p;
    void *rest = heap_malloc(SMALLS, data);
    heap_free(rest ? rest : p, data);
    return rest ? p : NULL;
}

/* A block that can't grow in its own area: gint's krealloc() then takes a new one anywhere and copies, but never frees the old one,
   which is lost until CG100+ ends (and it reads past the old one's end). So it is done here, for every area */
static void *room_realloc(void *was, size_t size, void *data)
{
    uint32_t const at = (uint32_t)(uintptr_t)was - 4, had = bytes_of(at),
        v = *head_of(at) & 1u << 26 ? 1u << 25 : *head_of(at + 4 + had);        /* the block behind it */   /* (its bytes: the word before it, as in mem_area) */
    /* (V300HEAP: in the big area only where it lies: gint would take its next place anywhere) */
    bool const here = !big_ || data != big_->data || size <= had || (!(v & 1u << 25) && (v & 0xFFFFFFu) + 4 >= ((size + 3) & ~3u) - had);
    void *p = here ? heap_realloc(was, size, data) : NULL;
    if(p || !(p = kmalloc(size, NULL))) return p;
    memcpy(p, was, had < size ? had : size);
    kfree(was);
    return p;
}

void mem_start(void)
{
    static char const *const names[] = { "_uram", "_ld1", "_ld2", "_ld3", "_ld4" };
    kmalloc_arena_t *big = kmalloc_get_arena("_ld1");
    if(!big || heap_malloc) return;
    heap_malloc = big->malloc;
    heap_realloc = big->realloc;
    heap_free = big->free;
    big_ = big;
    big->malloc = room_malloc;
    kmalloc_arena_t *first = kmalloc_get_arena("_uram");
    if(first && first->malloc == heap_malloc) { first->malloc = first_malloc; first_ = first; }
    for(int i = 0; i < 5; i++) {
        kmalloc_arena_t *a = kmalloc_get_arena(names[i]);
        if(a && a->realloc == heap_realloc) a->realloc = room_realloc;
    }
}

uint32_t mem_refused(void) { return refused; }

static uint32_t least_, smallest;
/* gint's heap (its kmalloc/arena_gint.c): 16 list heads and a pointer, 7 words of statistics, then block after block, each a word
   (bit 26 the last, bit 25 in use, bits 0-23 its bytes) and its bytes. Only read, and never outside the area: a crash asks too */
bool mem_area(int i, mem_area_t *out)
{
    static char const *const names[] = { "_uram", "_ld1", "_ld2", "_ld3", "_ld4" };
    for(int k = 0; k < 5; k++) {
        kmalloc_arena_t *a = kmalloc_get_arena(names[k]);
        if(!a || i--) continue;
        uint32_t lo = (uint32_t)(uintptr_t)a->start, hi = (uint32_t)(uintptr_t)a->end, at = lo + 24 * 4;
        *out = (mem_area_t){ names[k], lo, hi, 0, 0, 0, false };
        if((lo & 3) || lo < 0x8C000000u || hi > 0x8C800000u || hi <= at) return true;
        while(at + 4 <= hi) {
            uint32_t v = *(uint32_t const *)(uintptr_t)at, n = v & 0xFFFFFFu;
            if((n & 3) || n > hi - at - 4) return true;
            if(v & 1u << 25) out->blocks++;
            else { out->free += n; if(n > out->largest) out->largest = n; if(n >= least_ && (!smallest || n < smallest)) smallest = n; }
            at += 4 + n;
            if(v & 1u << 26) { out->whole = at == hi; return true; }
        }
        return true;
    }
    return false;
}
int mem_blocks(mem_block_t *b, int most)
{
    mem_area_t a;
    int n = 0;
    if(!mem_big(&a) || !a.whole) return 0;
    for(uint32_t at = a.start + 24 * 4; n < most; n++) {
        uint32_t v = *(uint32_t const *)(uintptr_t)at, len = v & 0xFFFFFFu;
        b[n] = (mem_block_t){ at + 4, len | (v >> 25 & 1) };
        if(v & 1u << 26) return n + 1;
        at += 4 + len;
    }
    return 0;
}
#else
static uint32_t least_, smallest;
int mem_blocks(mem_block_t *b, int most) { (void)b; (void)most; return 0; }
void mem_start(void) { }
void mem_running(void) { }
void *mem_plain(size_t size) { return malloc(size); }
void *mem_low(size_t size) { return malloc(size); }
void *mem_fit(size_t size) { return malloc(size); }
void *mem_goes(size_t size) { return malloc(size); }
void *mem_idle(size_t size, bool all) { (void)all; return malloc(size); }
void *mem_keep(size_t size) { return malloc(size); }
void *mem_stays(size_t size) { return malloc(size); }
uint32_t mem_refused(void) { return 0; }
bool mem_area(int i, mem_area_t *out) { (void)i; (void)out; return false; }
#endif

uint32_t mem_smallest(uint32_t least)
{
    mem_area_t a;
    least_ = least;
    smallest = 0;
    return mem_big(&a) ? smallest : 0;
}
bool mem_big(mem_area_t *out)
{
    smallest = 0;
    for(int i = 0; mem_area(i, out); i++) { if(!strcmp(out->name, "_ld1")) return true; smallest = 0; }
    return false;
}
uint32_t mem_largest(void)
{
    mem_area_t a;
    uint32_t n = 0;
    for(int i = 0; mem_area(i, &a); i++) if(a.largest > n) n = a.largest;
    return n;
}
