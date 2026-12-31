/* V210FORMALL: drawings that forms of more than one file share (fpic.h). The numbers are the fields of the form each is for */
#ifndef LK_DRAW_H
#define LK_DRAW_H
#include "fpic.h"
void lkd_normal(fp_t const *p);         /* XS_NORMAL: the part asked for */
void lkd_ntest(fp_t const *p);          /* XS_NTEST: the critical region, and where the sample is */
void lkd_btest(fp_t const *p);          /* XS_BTEST: the bars, those that count drawn thick */
void lkd_bdist(fp_t const *p);          /* XS_BDIST: the same */
void lkd_triangle(fp_t const *p);       /* XS_TRIANGLE */
void lkd_sector(fp_t const *p);         /* XS_SECTOR, and the Formula Solver's */
void lkd_circle(fp_t const *p);         /* XS_CIRCLE */
void lkd_area(fp_t const *p);           /* XS_AREA */
void lkd_events(fp_t const *p);         /* XS_COND: two sets */
void lkd_sets(fp_t const *p);           /* XS_P3VENN: two or three */
void lkd_regions(fp_t const *p);        /* XS_VENN */
#endif
