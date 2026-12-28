/* CG100+ (V110AUDITMATHS, V210PACK): the elements' names, records and photos, which are the OS's own, read from it at run time (dbtable.c says how they lie).
   In the core, for HOME's search has their names; the Periodic Table itself is in Casio's apps' part */
#ifndef ELEMENTS_H
#define ELEMENTS_H
#include <stdint.h>

#define PHOTO_W   192
#define PHOTO_H   96
#define PHOTO_B   (PHOTO_W * PHOTO_H * 2)

extern uint8_t const *el_recs;          /* 118 records of 52 bytes; NULL: not found (el_find looks) */
extern char const **el_strs;            /* 118 names, then two caption lines each; NULL: not found */
extern uint8_t const *el_photos;        /* 118 pointers to the photos' records; NULL: not found */
void el_find(void);
uint8_t const *el_photo_rec(uint32_t a);        /* a photo's record at this address, or NULL if there is none */
uint8_t const *el_os_at(uint32_t a);            /* the OS's byte there */

static inline uint32_t be16(uint8_t const *p) { return (uint32_t)p[0] << 8 | p[1]; }
static inline uint32_t be32(uint8_t const *p) { return be16(p) << 16 | be16(p + 2); }
static inline char const *sym(int n) { return el_recs ? (char const *)el_recs + 52 * (n - 1) : ""; }
static inline uint8_t const *config(int n) { return el_recs ? el_recs + 52 * (n - 1) + 4 : (uint8_t const *)""; }
static inline int flags(int n) { return el_recs ? el_recs[52 * (n - 1) + 34] << 8 | el_recs[52 * (n - 1) + 35] : 0; }
static inline char const *def_weight(int n) { return el_recs ? (char const *)el_recs + 52 * (n - 1) + 36 : ""; }
static inline char const *ename(int n) { return el_strs ? el_strs[n - 1] : ""; }
static inline char const *caption(int n, int line) { return el_strs ? el_strs[118 + 2 * (n - 1) + line] : ""; }
#endif
