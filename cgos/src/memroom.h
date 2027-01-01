/* V200REAL: the heap when it runs short (memroom.c) */
#ifndef MEMROOM_H
#define MEMROOM_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

void mem_start(void);       /* at the start: from then on a malloc that would fail closes idle parts */

/* V300HEAP: in "_ld1" what stays lies at the end, what can be closed at the beginning (memroom.c says why). Nothing is closed for these three: */
void *mem_plain(size_t size);       /* a block at the end, as malloc gives them */
void *mem_like(size_t size, void const *like);      /* ... and at an address cg_codemap_place would leave as it is for that one: nothing is lost in front */
void *mem_low(size_t size);         /* ... at the beginning: for what its owner gives back when memory is wanted (parts.c: shut_one, lying) */
void *mem_fit(size_t size);         /* ... wherever it fits best, for the same: a part in pieces */
void *mem_goes(size_t size);        /* malloc, but at the beginning */
void *mem_idle(size_t size, bool all);      /* ... idle parts closed for it (all: also those the last few keys used), but never what the screen keeps (an animation's frame) or a script */
void *mem_keep(size_t size);        /* for what never goes again: apart from the parts, if there is room */
void *mem_stays(size_t size);        /* ... or what is too large to lie with the small things (the power-off's picture) */
void mem_running(void);     /* ... and the start has all it keeps: what is small lies apart from now on */

/* One area of the heap as it is now, counted block by block. false: there is no area i (0 on), or no more */
typedef struct {
    char const *name;
    uint32_t start, end, free, largest;     /* bytes; largest: the biggest block that malloc could give */
    int blocks;                             /* in use */
    bool whole;                             /* the chain of blocks is as it should be: false says something wrote over it */
} mem_area_t;
bool mem_area(int i, mem_area_t *out);
bool mem_big(mem_area_t *out);              /* the area the parts lie in, "_ld1" */
uint32_t mem_smallest(uint32_t least);      /* ... its smallest free block of at least so many bytes, 0: none */
/* its blocks in the order they lie: where each one's bytes begin, and how many, | 1: in use. 0: it has more than most */
typedef struct { uint32_t at, len; } mem_block_t;
int mem_blocks(mem_block_t *b, int most);
uint32_t mem_largest(void);                 /* of all the areas */
uint32_t mem_refused(void);                 /* the last request that got nothing (its bytes; 0: none yet) */

#endif
