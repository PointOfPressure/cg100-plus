/* CG100+: the elements' data in the OS (elements.h) */
#include "elements.h"
#include "homesearch.h"
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#ifdef M2_HOST
extern uint8_t const *m2_os;
uint8_t const *el_os_at(uint32_t a) { return m2_os + (a - 0x80000000u); }
#else
uint8_t const *el_os_at(uint32_t a) { return (uint8_t const *)a; }
#endif
#define REC_AT    0x8069f58cu       /* 118 records of 52 bytes: symbol, configuration, flags, weight */
#define NAMES_AT  0x801a8be2u       /* 118 names, then two caption lines each */
#define PHOTO_AT  0x8072d87cu       /* 118 pointers to the photos' records */
#define OS_SIZE   11927552u
#define NSTR      (118 * 3)

uint8_t const *el_recs;
char const **el_strs;
uint8_t const *el_photos;
static bool tried;

static bool in_os(uint32_t a, uint32_t n) { return a >= 0x80000000u && a - 0x80000000u + n <= OS_SIZE && n <= OS_SIZE; }

/* a photo's record (192 x 96, 16 bits, kind 9, a zlib stream in the OS), or NULL */
uint8_t const *el_photo_rec(uint32_t a)
{
    if(!in_os(a, 16) || (a & 3)) return NULL;
    uint8_t const *r = el_os_at(a);
    if(be16(r) != PHOTO_W || be16(r + 2) != PHOTO_H || be16(r + 4) != 16 || r[6] != 9) return NULL;
    uint32_t n = be32(r + 8), p = be32(r + 12);
    if(n < 8 || n > PHOTO_B + 1024 || !in_os(p, n) || el_os_at(p)[0] != 0x78) return NULL;
    return r;
}

static bool photos_ok(uint8_t const *t)
{
    for(int i = 0; i < 118; i++) if(!el_photo_rec(be32(t + 4 * i))) return false;
    return true;
}

static bool recs_ok(uint8_t const *p)
{
    return !memcmp(p, "H\0\0\0", 4) && !memcmp(p + 52, "He\0\0", 4) && !memcmp(p + 104, "Li\0\0", 4)
        && !memcmp(p + 117 * 52, "Og\0\0", 4);
}

static bool strs_at(char const *p)
{
    if(memcmp(p, "Hydrogen\0Helium\0Lithium\0", 24)) return false;
    if(!el_strs) el_strs = malloc(NSTR * sizeof *el_strs);
    if(!el_strs) return false;
    for(int i = 0; i < NSTR; i++) {
        int n = 0;
        while(n < 64 && p[n]) n++;
        if(n == 64) { free(el_strs); el_strs = NULL; return false; }
        el_strs[i] = p;
        p += n + 1;
    }
    return true;
}

void el_find(void)
{
    if(tried) return;
    tried = true;
    if(recs_ok(el_os_at(REC_AT))) el_recs = el_os_at(REC_AT);
    bool s = strs_at((char const *)el_os_at(NAMES_AT));
    if(photos_ok(el_os_at(PHOTO_AT))) el_photos = el_os_at(PHOTO_AT);
#ifndef M2_HOST
    /* another OS (02.00): the same bytes elsewhere */
    for(uint32_t a = 0x80000000u; (!el_recs || !s || !el_photos) && a + 8192 < 0x80000000u + OS_SIZE; a += 2) {
        uint8_t const *p = el_os_at(a);
        if(!el_recs && !(a & 3) && p[0] == 'H' && recs_ok(p)) el_recs = p;
        if(!s && p[0] == 'H' && p[1] == 'y') s = strs_at((char const *)p);
        if(!el_photos && !(a & 3) && p[0] == 0x80 && photos_ok(p)) el_photos = p;
    }
#endif
}

/* V110SEARCH: the elements for HOME's search (the OS's own names and symbols) */
int hs_elements(void) { el_find(); return el_strs && el_recs ? 118 : 0; }
char const *hs_elem_name(int n) { el_find(); return el_strs && n >= 1 && n <= 118 ? ename(n) : ""; }
char const *hs_elem_sym(int n) { el_find(); return el_recs && n >= 1 && n <= 118 ? sym(n) : ""; }
