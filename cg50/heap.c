/* The add-in's malloc: a list of blocks in order of address, first fit. Its own, not the OS's, so
 * that everything is gone when the add-in is, however it ended. */
#include "layer.h"

struct block { u32 size; u32 used; };           /* bytes after this header */
#define USED 0x55534544u                        /* so that a pointer that was never given out is seen */
#define NEXT(b) ((struct block *)((u8 *)((b) + 1) + (b)->size))
static u32 heap, heap_end;
#define FIRST ((struct block *)heap)
#define LAST  ((struct block *)heap_end)

void heap_reset(u32 from, u32 to)
{
    heap = from;
    heap_end = to;
    memset((void *)from, 0, to - from);         /* (an add-in that reads what it hasn't written: the same every time) */
    FIRST->size = to - from - sizeof(struct block);
    FIRST->used = 0;
}

void *heap_alloc(int want)
{
    u32 n = want <= 0 ? 8 : ((u32)want + 7) & ~7u;
    struct block *b, *c;

    if(n > heap_end - heap) return 0;
    for(b = FIRST; b < LAST; b = NEXT(b)) {
        if(b->used) continue;
        while((c = NEXT(b)) < LAST && !c->used) b->size += sizeof *c + c->size;
        if(b->size < n) continue;
        if(b->size >= n + 24) {
            c = (struct block *)((u8 *)(b + 1) + n);
            c->size = b->size - n - sizeof *c;
            c->used = 0;
            b->size = n;
        }
        b->used = USED;
        return b + 1;
    }
    return 0;
}

static struct block *of(void *p)
{
    struct block *b = (struct block *)p - 1;
    if((u32)p < heap + sizeof *b || (u32)p >= heap_end || ((u32)p & 7)) return 0;
    return b->used == USED ? b : 0;
}

void heap_free(void *p)
{
    struct block *b = of(p);
    if(b) b->used = 0;
}

void *heap_realloc(void *p, int n)
{
    struct block *b;
    void *q;

    if(!p) return heap_alloc(n);
    if(!(b = of(p))) return 0;
    if((u32)n <= b->size) return p;
    if(!(q = heap_alloc(n))) return 0;
    memcpy(q, p, b->size);
    b->used = 0;
    return q;
}
