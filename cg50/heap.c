/* The add-in's malloc: a list of blocks in order of address, first fit. Its own, not the OS's, so
 * that everything is gone when the add-in is, however it ended. */
#include "layer.h"

struct block { u32 size; u32 used; };           /* bytes after this header */
#define USED 0x55534544u                        /* so that a pointer that was never given out is seen */
#define NEXT(b) ((struct block *)((u8 *)((b) + 1) + (b)->size))
#define FIRST ((struct block *)HEAP)
#define LAST  ((struct block *)HEAP_END)

void heap_reset(void)
{
    FIRST->size = HEAP_END - HEAP - sizeof(struct block);
    FIRST->used = 0;
}

void *heap_alloc(int want)
{
    u32 n = want <= 0 ? 8 : ((u32)want + 7) & ~7u;
    struct block *b, *c;

    if(n > HEAP_END - HEAP) return 0;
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
    if((u32)p < HEAP + sizeof *b || (u32)p >= HEAP_END || ((u32)p & 7)) return 0;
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
