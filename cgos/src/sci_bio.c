/* CG100+: Biology on HOME: AQA A-level Biology 7402's calculations (sci.h says how the forms work; the
   specification's sections and the form for each are in docs/reports/REPORT-sci-bio.md). The probabilities and
   critical values are Statistics' own (statdist.c), the mean and standard deviation too (statmath.h).
   Conclusions are in the words of AQA's mark schemes: the probability that the difference is due to chance. */
#include "sci.h"
#include "statdist.h"
#pragma GCC diagnostic ignored "-Wunused-function"
#include "statmath.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define N_(x) (int)(sizeof x / sizeof *x)
#define NEW (ON_EDX | ON_OCR)
#define FOR_NEW "" FOR_EDX FOR_OCR           /* (the "": tools/langlist.py reads the macros that have a string) */
/* What a board has otherwise (sci.h, HOW TO ADD A BOARD). The boards' documents: OCR's Mathematical Skills Handbook for Biology 1.6 (May 2022), Pearson's
   A level Biology Student Maths Guide (October 2019). Edexcel is one setting for two courses: Biology A (9BN0) and Biology B (9BI0) */
enum { K_SHC = 1, K_LEVELS, K_LEVU, K_RSMIN, K_RSMAX, K_RANK1, K_RS4, K_NO_R, K_WPOS, K_TEN, K_LOG2, K_G, K_PEQ };
static sci_const_t const consts[] = {
    { K_SHC, 0, 4.18 },
    { K_LEVELS, 0, 0 }, { K_LEVELS, ON_EDX, 1 }, { K_LEVELS, ON_OCR, 2 },   /* the row of level()'s table */
    { K_LEVU, 0, 1 }, { K_LEVU, ON_OCR, 100 },                              /* its levels as printed: 0.05, or 5 % */
    { K_RSMIN, 0, 5 }, { K_RSMIN, ON_OCR, 4 }, { K_RSMAX, 0, 15 }, { K_RSMAX, NEW, 60 },    /* Spearman's table, pairs */
    { K_RANK1, 0, 0 }, { K_RANK1, NEW, 1 },     /* rank 1 is the highest value (OCR page 32, Pearson page 44) */
    { K_RS4, 0, 0 }, { K_RS4, NEW, 1 },         /* rs is compared as written, to 4 places: 0.8857 is equal to 0.8857 */
    { K_NO_R, 0, 0 }, { K_NO_R, ON_OCR, 1 },    /* Pearson's r isn't needed (OCR page 29) */
    { K_WPOS, 0, 0 }, { K_WPOS, ON_EDX, 1 },    /* a water potential may be over 0, in a xylem or under pressure (Pearson page 14) */
    { K_TEN, 0, 0 }, { K_TEN, NEW, 1 },         /* Q10 is R2/R1 of two rates 10 degrees apart (OCR specification page 18, Pearson page 16) */
    { K_LOG2, 0, 0.301 },                       /* log10 of 2, as Pearson's growth constant has it (page 22) */
    { K_G, 0, 9.81 },
    { K_PEQ, 0, 1 }, { K_PEQ, ON_EDX, 0 },      /* P equal to the level is significant (Pearson page 37: only a P under it is) */
    { K_WHOLE3, ON_ALEVEL, 1 }, { 0 } };
#define MU "\xe6\x4b"
#define PI_ "\xe6\x4f"
#define PSI "\xe6\x57"
#define SUM "\xe5\x51"
#define CHI2 "\xe6\x56" S2
#define XBAR "\xc2"
#define PM "\xe5\xbe"
#define DEG "\x9c" "C"
#define PIFIELD(...) { 'p', PI_, PI_, NULL, SF_DEF | SF_EXACT | SF_POS, .def = 3.14159, __VA_ARGS__ }

//--- Units -----------------------------------------------------------------------------------------
/* Small lengths and areas are worked out in \xe6\x4bm or mm, as biology does; the first with k = 1 is the one worked in */

static sci_unit_t const U_MIC[] = { { "mm", 1e3, 0 }, { MU "m", 1, 0 }, { "nm", 1e-3, 0 }, { "cm", 1e4, 0 }, { "m", 1e6, 0 }, { 0 } };
static sci_unit_t const U_MM[] = { { "mm", 1, 0 }, { "cm", 10, 0 }, { MU "m", 1e-3, 0 }, { "nm", 1e-6, 0 }, { "m", 1e3, 0 }, { 0 } };
static sci_unit_t const U_MM2[] = { { "mm" S2, 1, 0 }, { "cm" S2, 100, 0 }, { MU "m" S2, 1e-6, 0 }, { "nm" S2, 1e-12, 0 }, { "m" S2, 1e6, 0 }, { 0 } };
static sci_unit_t const U_MM3[] = { { "mm" S3, 1, 0 }, { "cm" S3, 1e3, 0 }, { 0 } };
static sci_unit_t const U_H[] = { { "h", 1, 0 }, { "min", 1 / 60.0, 0 }, { "days", 24, 0 }, { "weeks", 168, 0 }, { 0 } };
static sci_unit_t const U_MIN[] = { { "min", 1, 0 }, { "h", 60, 0 }, { "s", 1 / 60.0, 0 }, { "days", 1440, 0 }, { "weeks", 10080, 0 }, { 0 } };
static sci_unit_t const U_SEC[] = { { "s", 1, 0 }, { "ms", 1e-3, 0 }, { "min", 60, 0 }, { "h", 3600, 0 }, { "days", 86400, 0 }, { "weeks", 604800, 0 }, { 0 } };
static sci_unit_t const U_PERS[] = { { "s" S_1, 1, 0 }, { "min" S_1, 1 / 60.0, 0 }, { 0 } };
static sci_unit_t const U_PERMIN[] = { { "min" S_1, 1, 0 }, { 0 } };
static sci_unit_t const U_FLOW[] = { { "cm" S3 " min" S_1, 1, 0 }, { "dm" S3 " min" S_1, 1e3, 0 }, { 0 } };
static sci_unit_t const U_VOLC[] = { { "cm" S3, 1, 0 }, { "dm" S3, 1e3, 0 }, { "mm" S3, 1e-3, 0 }, { 0 } };
static sci_unit_t const U_FLOWD[] = { { "dm" S3 " min" S_1, 1, 0 }, { "cm" S3 " min" S_1, 1e-3, 0 }, { 0 } };
static sci_unit_t const U_VOLD[] = { { "dm" S3, 1, 0 }, { "cm" S3, 1e-3, 0 }, { 0 } };
static sci_unit_t const U_WP[] = { { "kPa", 1, 0 }, { "MPa", 1e3, 0 }, { 0 } };
static sci_unit_t const U_CELLS[] = { { "per cm" S3, 1, 0 }, { FOR_OCR "CFU cm" S_3, 1, 0 }, { FOR_OCR "PFU cm" S_3, 1, 0 }, { "per mm" S3, 1e3, 0 }, { "per dm" S3, 1e-3, 0 }, { 0 } };
static sci_unit_t const U_TO1[] = { { ": 1", 1, 0 }, { 0 } };
static sci_unit_t const U_CMASS[] = { { "g dm" S_3, 1, 0 }, { "mg dm" S_3, 1e-3, 0 }, { "ppm", 1e-3, 0 }, { "%", 10, 0 }, { "mg cm" S_3, 1, 0 }, { MU "g cm" S_3, 1e-3, 0 }, { MU "g dm" S_3, 1e-6, 0 }, { 0 } };
static sci_unit_t const U_BP[] = { { "bases", 1, 0 }, { "kilobases", 1e3, 0 }, { 0 } };
static sci_unit_t const U_DNALEN[] = { { "nm", 1, 0 }, { MU "m", 1e3, 0 }, { "mm", 1e6, 0 }, { 0 } };
static sci_unit_t const U_PERG[] = { { "J g" S_1, 1, 0 }, { "kJ g" S_1, 1e3, 0 }, { 0 } };
static sci_unit_t const U_DEG[] = { { DEG, 1, 0 }, { 0 } };
static sci_unit_t const U_HEATC[] = { { "J cm" S_3 " \x9c" "C" S_1, 1, 0 }, { 0 } };
static sci_unit_t const U_EN[] = { { "kJ", 1, 0 }, { "J", 1e-3, 0 }, { "MJ", 1e3, 0 }, { 0 } };
static sci_unit_t const U_SPD[] = { { "m s" S_1, 1, 0 }, { "mm s" S_1, 1e-3, 0 }, { "mm min" S_1, 1e-3 / 60, 0 }, { "cm s" S_1, 1e-2, 0 }, { "km h" S_1, 1 / 3.6, 0 }, { 0 } };
static sci_unit_t const U_IMP[] = { { "impulses s" S_1, 1, 0 }, { 0 } };
static sci_unit_t const U_DOSE[] = { { "mg", 1, 0 }, { "g", 1e3, 0 }, { MU "g", 1e-3, 0 }, { 0 } };
static sci_unit_t const U_DPK[] = { { "mg kg" S_1, 1, 0 }, { "g kg" S_1, 1e3, 0 }, { MU "g kg" S_1, 1e-3, 0 }, { 0 } };
/* frequencies: genotypes in %, alleles from 0 to 1 */
static sci_unit_t const U_GEN[] = { { "%", 1, 0 }, { "(0 to 1)", 100, 0 }, { 0 } };
static sci_unit_t const U_ALL[] = { { "", 1, 0 }, { "%", 0.01, 0 }, { 0 } };
/* Convert a Unit */
static sci_unit_t const U_CA[] = { { "mm" S2, 1, 0 }, { "cm" S2, 100, 0 }, { "m" S2, 1e6, 0 }, { MU "m" S2, 1e-6, 0 }, { "nm" S2, 1e-12, 0 }, { "ha", 1e10, 0 }, { "km" S2, 1e12, 0 }, { 0 } };
static sci_unit_t const U_CV[] = { { "mm" S3, 1, 0 }, { "cm" S3, 1e3, 0 }, { "dm" S3, 1e6, 0 }, { "m" S3, 1e9, 0 }, { MU "m" S3, 1e-9, 0 }, { 0 } };
static sci_unit_t const U_CM[] = { { "g", 1, 0 }, { "mg", 1e-3, 0 }, { MU "g", 1e-6, 0 }, { "ng", 1e-9, 0 }, { "kg", 1e3, 0 }, { "tonnes", 1e6, 0 }, { 0 } };
static sci_unit_t const U_CP[] = { { "kJ m" S_2, 1, 0 }, { "kJ ha" S_1, 1e-4, 0 }, { "MJ ha" S_1, 0.1, 0 }, { "kJ km" S_2, 1e-6, 0 }, { 0 } };

/* Units that a choice of the form names (.sync): "per what", "in what" */
static char un[5][40];
static sci_unit_t uA[] = { { un[0], 1, 0 }, { 0 } }, uB[] = { { un[1], 1, 0 }, { 0 } }, uC[] = { { un[2], 1, 0 }, { 0 } };
static sci_unit_t uT[] = { { "s", 1, 0 }, { "min", 60, 0 }, { "h", 3600, 0 }, { "days", 86400, 0 }, { "weeks", 604800, 0 }, { "years", 31536000, 0 }, { 0 } };
static sci_unit_t uL[] = { { "m", 1, 0 }, { "cm", 1, 0 }, { "mm", 1, 0 }, { MU "m", 1, 0 }, { 0 } };
static sci_unit_t uS[] = { { "m" S2, 1, 0 }, { "ha", 1, 0 }, { "km" S2, 1, 0 }, { "cm" S2, 1, 0 }, { "mm" S2, 1, 0 }, { 0 } };
#define UN(i, ...) snprintf(un[i], sizeof un[i], __VA_ARGS__)

#define RATE_PER "min|s|h|day|week|year|10 years"
static char const *per_time(int o)          /* its unit; the times' units then count in it */
{
    static char const *const n[] = { "min" S_1, "s" S_1, "h" S_1, "day" S_1, "week" S_1, "year" S_1, "per 10 years" };
    static double const s[] = { 60, 1, 3600, 86400, 604800, 31536000, 315360000 };
    static double const u[] = { 1, 60, 3600, 86400, 604800, 31536000 };
    for(int i = 0; i < 6; i++) uT[i].k = u[i] / s[o];
    return n[o];
}

//--- Helpers of the calcs ----------------------------------------------------------------------------

/* column c of the table: its numbers in v; how many (gaps left out) */
static int column(int c, double *v)
{
    int n = 0;
    for(int r = 0; r < SCI_ROWS; r++) if(!isnan(sci_num(r, c))) v[n++] = sci_num(r, c);
    return n;
}
/* columns 0 and 1 as pairs; -1: a row has only one of them */
static int pairs(double *x, double *y)
{
    int n = 0;
    for(int r = 0; r < SCI_ROWS; r++) {
        bool a = !isnan(sci_num(r, 0)), b = !isnan(sci_num(r, 1));
        if(a != b) return -1;
        if(a) { x[n] = sci_num(r, 0); y[n++] = sci_num(r, 1); }
    }
    return n;
}
static bool half_row(void) { return sci_fail("A value is missing", "Each row needs both numbers"); }

/* The levels of significance that the boards' tables print, .arg says which: 0 of t, r and rs, 1 of chi-squared, 2 of any
   (OCR's handbook pages 65 to 67, Pearson's guide page 38) */
#define LEVELS_AQA "0.05|0.01|0.001" FOR_EDX "0.1|0.05|0.01"
#define LEVELS LEVELS_AQA FOR_OCR "10 % (P=0.1)|5 % (P=0.05)|2 % (P=0.02)|1 % (P=0.01)"
#define LEVELS_CHI LEVELS_AQA FOR_OCR "10 % (P=0.1)|5 % (P=0.05)|2.5 % (P=0.025)|1 % (P=0.01)|0.5 % (P=0.005)"
#define LEVELS_ANY LEVELS_AQA FOR_OCR "10 % (P=0.1)|5 % (P=0.05)|2.5 % (P=0.025)|2 % (P=0.02)|1 % (P=0.01)|0.5 % (P=0.005)"
#define LEVEL "Probability" FOR_NEW "Significance level"
#define LEVEL_5 { 'l', NEW, BY_DEF, 1 }     /* they start at 0.05 */
#define ROWS_26 { '#', NEW, BY_ROWS, SCI_ROWS }
static double level(void)
{
    static double const l[3][3][6] = {
        { { 0.05, 0.01, 0.001 }, { 0.05, 0.01, 0.001 }, { 0.05, 0.01, 0.001 } },
        { { 0.1, 0.05, 0.01 }, { 0.1, 0.05, 0.01 }, { 0.1, 0.05, 0.01 } },
        { { 0.1, 0.05, 0.02, 0.01 }, { 0.1, 0.05, 0.025, 0.01, 0.005 }, { 0.1, 0.05, 0.025, 0.02, 0.01, 0.005 } } };
    return l[(int)sci_k(K_LEVELS)][sci_arg][sci_opt('l')];
}
static char const *lev(void)                /* as the board writes it: 0.05, 5 % */
{
    static char t[16];
    snprintf(t, sizeof t, "%s%s", sci_n(level() * sci_k(K_LEVU), 0), sci_own("" FOR_OCR " %"));
    return t;
}
/* the critical value printed with the question goes before the one worked out: printed tables are rounded, and Pearson's for rs has others at 0.01 */
#define GIVEN { 'K', FOR_NEW "Critical value given", NULL, NULL, SF_POS | SF_IN | SF_EXACT, .ph = "(if there is one)" }
static bool given_r(void) { return sci_v('K') > 1 ? sci_fail("Check the values:", "A critical value here is 1 at most") : true; }
static bool clash;                          /* the value given says otherwise than the test's own P: only one of them is shown */
static double critical_value(double s, double own)
{
    double const c = sci_has('K') ? sci_v('K') : own, a = fabs(s) / (1 - 1e-9);
    clash = (a >= c) != (a >= own);
    if(clash && fabs(c - own) > 0.01 * own) {       /* (nearer than that it is a table's rounding) */
        char t[60];
        snprintf(t, sizeof t, "Check your critical value: %s at %s", sci_n(own, 4), lev());
        sci_check("!%s", t);
    }
    return c;
}
static char const *cv(double c) { return sci_n(c, sci_has('K') ? 0 : 4); }

/* the end of every test: s against the critical value c, in the words that earn the marks.
   what: "difference", "association", "correlation"; nul: what the null hypothesis says there isn't */
static bool verdict(char const *sym, double s, double c, char const *what, char const *nul)
{
    double a = fabs(s);
    bool sig = a >= c * (1 - 1e-9);
    sci_line("%s is %s the critical value (%s %s %s)", sym, sig ? a > c * (1 + 1e-9) ? "greater than" : "equal to" : "less than",
             sci_n(a, 4), sig ? a > c * (1 + 1e-9) ? ">" : "=" : "<", cv(c));
    sci_line(FOR_EDX "P%s%s", sig ? a > c * (1 + 1e-9) ? "<" : "\x10" : ">", lev());
    sci_line("There is %s %s probability that the %s is due to chance", sig ? "less than" : "more than", lev(), what);
    if(sig && a <= c * (1 + 1e-9)) sci_line("(equal to the critical value: %s or less)", lev());
    if(sig) sci_line(FOR_OCR "Significant at the %s level: %s %% confidence", lev(), sci_n(100 - 100 * level(), 0));
    sci_line(sig ? "Reject the null hypothesis: there is a significant %s" : "Accept the null hypothesis: there is no significant %s", nul);
    sci_ans_text("Result", sig ? "significant" : "not significant");
    sci_ans_text("Null hypothesis", sig ? "reject" : "accept");
    return sig;
}

//=== Biological molecules (3.1) ========================================================================

static sci_field_t const ph_f[] = {
    { 'P', "pH", "pH", NULL, SF_DP2 },
    { 'H', "[H\xe5\xcb]", "[H\xe5\xcb]", SU_CONC, SF_POS },
    { 'Q', "pH of another", "pH(2)", NULL, SF_DP2 },
    { 'K', "[H\xe5\xcb] of another", "[H\xe5\xcb](2)", SU_CONC, SF_POS },
    { 'R', "Times more H\xe5\xcb in it", "[H\xe5\xcb](2)/[H\xe5\xcb](1)", NULL, SF_POS },
};
static char const *const ph_e[] = { "H=10^(-P)", "K=10^(-Q)", "R=K/H", 0 };

static sci_field_t const bases_f[] = {
    { 'X', "Percentages of", NULL, NULL, 0, .opts = "double-stranded DNA|one strand of DNA" },
    { 'A', "Adenine (A)", "A", U_GEN, SF_PCT | SF_GE0, .when = 'X', .on = 1 },
    { 'T', "Thymine (T)", "T", U_GEN, SF_PCT | SF_GE0, .when = 'X', .on = 1 },
    { 'C', "Cytosine (C)", "C", U_GEN, SF_PCT | SF_GE0, .when = 'X', .on = 1 },
    { 'G', "Guanine (G)", "G", U_GEN, SF_PCT | SF_GE0, .when = 'X', .on = 1 },
    { 'a', "Strand 1: A", "A(1)", U_GEN, SF_PCT, .when = 'X', .on = 2 },
    { 't', "Strand 1: T", "T(1)", U_GEN, SF_PCT, .when = 'X', .on = 2 },
    { 'c', "Strand 1: C", "C(1)", U_GEN, SF_PCT, .when = 'X', .on = 2 },
    { 'g', "Strand 1: G", "G(1)", U_GEN, SF_PCT, .when = 'X', .on = 2 },
    { 'b', "Strand 2: A", "A(2)", U_GEN, SF_PCT, .when = 'X', .on = 2 },
    { 'u', "Strand 2: T", "T(2)", U_GEN, SF_PCT, .when = 'X', .on = 2 },
    { 'd', "Strand 2: C", "C(2)", U_GEN, SF_PCT, .when = 'X', .on = 2 },
    { 'h', "Strand 2: G", "G(2)", U_GEN, SF_PCT, .when = 'X', .on = 2 },
};
static char const *const bases_e[] = { "X0:T=A", "X0:G=C", "X0:C=(100-2*A)/2",
    "X1:u=a", "X1:b=t", "X1:h=c", "X1:d=g", "X1:g=100-a-t-c", "X1:h=100-b-u-d", 0 };

static sci_field_t const gene_f[] = {
    { 'B', "DNA, base pairs", "DNA bases", U_BP, SF_POS | SF_CNT, .say = "DNA: %s counted as pairs. Bases of both strands: halve them first" },
    { 'I', "Bases in introns", "introns", U_BP, SF_GE0 | SF_SOFT, .ph = "(none)" },
    { 'M', "Bases in mRNA", "mRNA bases", U_BP, SF_POS | SF_CNT },
    { 'S', "Stop codon in it", NULL, NULL, 0, .opts = "not counted|yes: 1 codon less" },
    { 'N', "Amino acids", "amino acids", NULL, SF_POS | SF_CNT },
    { 'K', "Base pairs in a turn", "pairs in a turn", NULL, SF_DEF | SF_EXACT | SF_POS, .def = 10 },
    { 'Z', "Length of a turn", "length of a turn", U_DNALEN, SF_DEF | SF_EXACT | SF_POS, .def = 3.4 },
    { 'L', "Length of the DNA", "length", U_DNALEN, SF_POS, 1 },
};
static char const *const gene_e[] = { "M=B-I", "S0:N=M/3", "S1:N=M/3-1", "L=B/K*Z", 0 };
static bool gene(void)
{
    bool given = sci_has('B') || sci_has('M');          /* (from a measured length it is only about) */
    bool N = sci_has('N');
    if(!sci_solve_eqs()) return false;
    double n = sci_v('N');
    if(!N && !isnan(n) && !sci_opt('S')) sci_check("The stop codon is not taken off");
    if(given && !isnan(n) && fabs(n - floor(n + 0.5)) > 1e-6) return sci_fail("Not whole codons", "3 bases code for each amino acid");
    return true;
}

/* C1V1=C2V2, with the water to add; a concentration in moles or in mass */
static sci_field_t const dil_f[] = {
    { 'Q', "Concentrations in", NULL, NULL, 0, .opts = "mol dm" S_3 "|g dm" S_3 ", ppm, %" },
    { 'c', "Conc. of stock", "c(stock)", SU_CONC, SF_POS, .when = 'Q', .on = 1 },
    { 'd', "Conc. wanted", "c(wanted)", SU_CONC, SF_POS, .when = 'Q', .on = 1 },
    { 'g', "Conc. of stock", "c(stock)", U_CMASS, SF_POS, .when = 'Q', .on = 2 },
    { 'h', "Conc. wanted", "c(wanted)", U_CMASS, SF_POS, .when = 'Q', .on = 2 },
    { 'V', "Total volume", "V(total)", U_VOLC, SF_POS | SF_EXACT },
    { 'v', "Volume of stock", "V(stock)", U_VOLC, SF_POS },
    { 'w', "Volume of water", "V(water)", U_VOLC, SF_GE0 },
    { 'F', "Dilution factor", "dilution factor", NULL, SF_POS },
};
static char const *const dil_e[] = { "Q0:v=d*V/c", "Q1:v=h*V/g", "w=V-v", "F=V/v", 0 };
static bool diluted(void)                   /* 0.001 typed for 1 in 1000 would make the answer a million times too small */
{
    if(sci_peek('D') < 1 || sci_peek('F') < 1) return sci_fail("Dilution factor", "must be 1 or more (1 in 1000 is 1000)");
    if(!sci_solve_eqs()) return false;
    return sci_peek('D') < 1 - 1e-9 || sci_peek('F') < 1 - 1e-9 ? sci_fail("Check the values:", "They give a dilution factor under 1") : true;
}

#define ANY_CONC "mol dm" S_3 "|g dm" S_3 "|%|cells per cm" S3 "|units"
static char const *any_conc(int o)
{
    static char const *const n[] = { "mol dm" S_3, "g dm" S_3, "%", "per cm" S3, "" };
    return n[o];
}
static void series_sync(void) { UN(0, "%s", any_conc(sci_opt('U'))); }
static sci_field_t const series_f[] = {
    { 'U', "Concentrations in", NULL, NULL, 0, .opts = ANY_CONC },
    { 'C', "Conc. at the start", "c(start)", uA, SF_POS },
    { 'f', "Dilution each time", "dilution", NULL, SF_POS | SF_EXACT, .ph = "(1 in 10: 10)", .say = "Each dilution: 1 in %s in all (1 part and 9 of water is 1 in 10)" },
    { 'n', "Number of dilutions", "n", NULL, SF_POS | SF_EXACT | SF_CNT },
    { 'E', "Conc. after them all", "c(end)", uA, SF_POS },
    { 'V', "Volume in each tube", "V(tube)", U_VOLC, SF_POS | SF_EXACT },
    { 'v', "Volume moved on", "V(moved)", U_VOLC, SF_POS },
    { 'w', "Water in each tube", "V(water)", U_VOLC, SF_POS },
};
static char const *const series_e[] = { "E=C/f^n", "v=V/f", "w=V-v", 0 };
static bool series(void)
{
    if(sci_has('f') && sci_v('f') <= 1) return sci_fail("Dilution each time", "must be more than 1 (1 in 10 is 10)");
    if(sci_has('n') && sci_v('n') != floor(sci_v('n'))) return sci_fail("Number of dilutions", "must be a whole number");
    if(!sci_solve_eqs()) return false;
    double c = sci_v('C'), f = sci_v('f'), n = sci_v('n');
    if(!isnan(n) && fabs(n - floor(n + 0.5)) > 0.02) return sci_fail("Check the values:", "It is not a whole number of dilutions");
    if(!isnan(c) && !isnan(f)) for(int i = 1; i <= (isnan(n) ? 5 : (int)(n + 0.5)) && i <= 10; i++)
        sci_line("After %d: %s %s", i, sci_n(c / pow(f, i), 0), un[0]);
    return true;
}

static sci_field_t const sol_f[] = {
    { 'c', "Concentration", "c", U_CMASS, SF_GE0 },
    { 'a', "less the one before", "c(before)", U_CMASS, SF_SOFT | SF_GE0, .def = 0, .ph = "(for a change)" },
    { 'V', "Volume of solution", "V", U_VOLD, SF_POS | SF_EXACT },
    { 'm', "Mass in it", "mass", U_CM, 0, 1 },
};
static char const *const sol_e[] = { "m=(c-a)*V", 0 };

/* a rate: any amount, per any time, and per gram or area too */
#define AMOUNTS "cm" S3 "|mm" S3 "|g|mg|mm|" MU "m|" MU "mol|%|km" S2 "|" MU "g|(units)"
static char const *amount_of(int o)
{
    static char const *const n[] = { "cm" S3, "mm" S3, "g", "mg", "mm", MU "m", MU "mol", "%", "km" S2, MU "g", "" };
    return n[o];
}
static char const *const per_size[] = { "", " g" S_1, " kg" S_1, " cm" S_2, " m" S_2, " mm" S_2 }, *const size_of[] = { "", "g", "kg", "cm" S2, "m" S2, "mm" S2 };
static void rate_sync(void)
{
    char const *a = amount_of(sci_opt('U')), *t = per_time(sci_opt('W'));
    UN(0, "%s", a);
    UN(1, "%s%s%s", a, a[0] ? " " : "", t);
    UN(2, "%s", size_of[sci_opt('X')]);
    UN(3, "%s%s%s%s", a, per_size[sci_opt('X')], a[0] || sci_opt('X') ? " " : "", t);
}
static sci_unit_t uR[] = { { un[3], 1, 0 }, { 0 } };
static sci_field_t const rate_f[] = {
    { 'U', "Amount in", NULL, NULL, 0, .opts = AMOUNTS },
    { 'a', "Amount at start", "start", uA },
    { 'b', "Amount at end", "end", uA },
    { 'c', "or the change", "change", uA },
    { 't', "Time taken", "t", uT, SF_POS, 1 },
    { 'W', "Rate per", NULL, NULL, 0, .opts = RATE_PER },
    { 'R', "Rate", "rate", uB },
    { 'X', "Also for each", NULL, NULL, 0, .opts = "nothing else|g|kg|cm" S2 "|m" S2 "|mm" S2 },
    { 'm', "Mass or area", "mass or area", uC, SF_POS, .when = 'X', .on = 62 },
    { 'S', "Rate for each", "rate for each", uR, .when = 'X', .on = 62 },
};
static char const *const rate_e[] = { "c=b-a", "R=c/t", "S=R/m", 0 };

static sci_field_t const inv_f[] = {
    { 't', "Time taken", "t", SU_TIME, SF_POS },
    { 'k', "Divide into", "k", NULL, SF_DEF | SF_EXACT | SF_POS, .def = 1 },
    { 'R', "Rate", "rate", U_PERS, SF_POS },
};
static char const *const inv_e[] = { "R=k/t", 0 };

static sci_field_t const q10_f[] = {
    { 'r', "Rate at the lower T", "rate(1)" FOR_OCR "R\xe5\xd1", NULL, SF_POS },
    { 't', "Lower temperature", "T(1)", U_DEG, SF_EXACT, .ph = FOR_NEW "(or 10 " DEG " apart)" },
    { 'R', "Rate at the higher T", "rate(2)" FOR_OCR "R\xe5\xd2", NULL, SF_POS },
    { 'T', "Higher temperature", "T(2)", U_DEG, SF_EXACT },
    { 'Q', "Q\xe5\xd1\xe5\xd0", "Q\xe5\xd1\xe5\xd0", NULL, SF_POS },
};
static char const *const q10_e[] = { "Q=(R/r)^(10/(T-t))", FOR_NEW "?t:Q=R/r", 0 };
static bool q10(void)
{
    if(sci_has('t') && sci_has('T') && sci_v('T') <= sci_v('t')) return sci_fail("Check the values:", "T(2) must be the higher temperature");
    if((sci_has('Q') && sci_v('Q') == 1) || (sci_has('r') && sci_has('R') && sci_v('r') == sci_v('R') && !(sci_has('t') && sci_has('T'))))
        return sci_fail("Can't be worked out", "The rate doesn't change with temperature");
    if(sci_k(K_TEN) && sci_has('T') && !sci_has('t') && !sci_has('Q')) return sci_fail("A value is missing", "Both temperatures, or neither");
    if(!sci_solve_eqs()) return false;
    if(!sci_has('t') && !sci_has('T')) sci_check("!No temperatures: the rates are taken as 10 " DEG " apart");
    return true;
}

/* sci.c's Rf Value, with what moved in the boards' words */
static sci_field_t const rf_f[] = {
    { 's', "Distance of the spot" FOR_NEW "Moved by solute", "spot" FOR_NEW "solute", SU_LEN, SF_POS, 1 },
    { 'f', "Distance of solvent" FOR_NEW "Moved by solvent", "solvent", SU_LEN, SF_POS, 1 },
    { 'R', "Rf", "Rf", NULL, SF_POS },
};

/* a colorimeter's calibration line: two points of it, then the sample */
static void calib_sync(void) { UN(0, "%s", any_conc(sci_opt('U'))); }
static sci_field_t const calib_f[] = {
    { 'U', FOR_NEW "Concentrations in", NULL, NULL, 0, .opts = ANY_CONC },
    { 'a', "Conc. at point 1", "c\xe5\xd1", uA, SF_GE0, .ph = "(on the line)" },
    { 'y', "Reading at point 1", "A\xe5\xd1", NULL, SF_GE0, .ph = "(absorbance)" },
    { 'b', "Conc. at point 2", "c\xe5\xd2", uA, SF_GE0 },
    { 'z', "Reading at point 2", "A\xe5\xd2", NULL, SF_GE0 },
    { 'G', "Gradient of the line", "gradient", NULL, SF_STEP },
    { 'A', "Reading of the sample", "A", NULL, SF_GE0 },
    { 'c', "Conc. of the sample", "c", uA, SF_GE0 },
};
static char const *const calib_e[] = { "G=(z-y)/(b-a)", "c=a+(A-y)/G", 0 };
static bool calibration(void)
{
    if(sci_has('a') && sci_has('b') && sci_v('a') == sci_v('b')) return sci_fail("Check the values:", "The two concentrations are the same");
    if(sci_has('y') && sci_has('z') && sci_v('y') == sci_v('z')) return sci_fail("Check the values:", "The two readings are the same");
    if(!sci_solve_eqs()) return false;
    double A = sci_v('A'), y = sci_v('y'), z = sci_v('z');
    if(A > fmax(y, z) || A < fmin(y, z)) sci_check("The sample is outside the two points: the line may bend there");
    return true;
}
/* vitamin C: the same volume of DCPIP loses its colour with the same mass of it (Biology A, core practical 2; the specification has no formula) */
static sci_field_t const vitc_f[] = {
    { 'c', FOR_EDX "Standard: conc.", "c(standard)", U_CMASS, SF_POS, 4 },
    { 'v', "Standard: volume used", "V(standard)", U_VOLC, SF_POS },
    { 'w', "Juice: volume used", "V(juice)", U_VOLC, SF_POS },
    { 'C', "Juice: conc.", "c(juice)", U_CMASS, SF_POS, 4 },
    { 'V', "Volume of the drink", "V(drink)", U_VOLC, SF_POS, .ph = "(if asked)" },
    { 'm', "Vitamin C in it", "mass", U_CM, SF_POS, 1 },
};
static char const *const vitc_e[] = { "C=c*v/w", "m=C*V/1000", 0 };

//=== Cells (3.2) =======================================================================================

#define REAL_SIZE "Actual size" FOR_NEW "Size of real object", "actual size" FOR_NEW "real size"
static sci_field_t const mag_f[] = {
    { 'I', "Size of image", "image size", U_MIC, SF_POS },
    { 'A', REAL_SIZE, U_MIC, SF_POS, 1 },
    { 'M', "Magnification", "magnification", NULL, SF_POS, .lo = 0.2, .hi = 1e7 },
    { 'u', "Uncertainty, ruler " PM, "uncertainty of image", U_MIC, SF_POS | SF_IN, .ph = "(if asked)" },
    { 'U', "Uncertainty, size " PM, "uncertainty of size", U_MIC, SF_POS, 1 },
};
static char const *const mag_e[] = { "M=I/A", "U=u/M", 0 };

static sci_field_t const bar_f[] = {
    { 'b', "Scale bar, measured", "bar measured", U_MIC, SF_POS },
    { 'L', "Scale bar, its label", "bar's label", U_MIC, SF_POS, 1 },
    { 'M', "Magnification", "magnification", NULL, SF_POS, .lo = 0.2, .hi = 1e7 },
    { 'I', "Size of image", "image size", U_MIC, SF_POS },
    { 'A', REAL_SIZE, U_MIC, SF_POS, 1 },
};
static char const *const bar_e[] = { "M=b/L", "A=I/M", 0 };

static sci_field_t const eye_f[] = {
    { 's', "One stage division", "stage division", U_MIC, SF_DEF | SF_EXACT | SF_POS, .def = 0.01, .say = "One stage division: %s in the unit on its row" },
    { 'a', "Stage divisions", "stage divisions", NULL, SF_POS | SF_EXACT, .ph = "(that line up)" },
    { 'b', "Same, in eyepiece", "eyepiece divisions", NULL, SF_POS | SF_EXACT },
    { 'C', "One eyepiece division", "1 eyepiece division", U_MIC, SF_POS, 1 },
    { 'n', "Object, in eyepiece", "eyepiece divisions of it", NULL, SF_POS },
    { 'A', REAL_SIZE, U_MIC, SF_POS, 1 },
};
static char const *const eye_e[] = { "C=a*s/b", "A=n*C", 0 };

static sci_field_t const mit_f[] = {
    { 'm', "Cells in mitosis", "cells in mitosis", NULL, SF_GE0 | SF_EXACT | SF_CNT, .ph = "(or in the stage)" },
    { 't', "Total cells seen", "total cells", NULL, SF_POS | SF_EXACT | SF_CNT },
    { 'I', FOR_AQA "Mitotic index", "mitotic index", NULL, SF_GE0 },
    { 'J', FOR_NEW "Mitotic index", "mitotic index", U_GEN, SF_PCT },
    { 'c', "Length of cell cycle", "cell cycle", U_H, SF_POS, .ph = "(if asked)" },
    { 's', "Time in the stage", "time", U_H, SF_POS },
};
static char const *const mit_e[] = { FOR_AQA "I=m/t", FOR_AQA "s=I*c", FOR_NEW "J=100*m/t", FOR_NEW "s=J/100*c", 0 };
static bool mitotic(void)
{
    if(sci_has('m') && sci_has('t') && sci_v('m') > sci_v('t')) return sci_fail("Check the values:", "More cells in mitosis than cells in all");
    if(sci_has('I') && sci_v('I') > 1) return sci_fail("Mitotic index", "is from 0 to 1 (15 % is 0.15)");
    if(!sci_solve_eqs()) return false;
    return sci_v('I') <= 1 || isnan(sci_v('I')) ? true : sci_fail("Check the values:", "The index would be over 1");
}

static sci_field_t const count_f[] = {
    { 'c', "Cells or colonies", "count", NULL, SF_POS | SF_EXACT, .ph = "(mean count)" },
    { 'v', "Volume counted", "volume", U_VOLC, SF_POS },
    { 'a', FOR_NEW "or square: its side", "side", U_MM, SF_POS | SF_IN, .ph = "(haemocytometer)", .hi = 5 },
    { 'h', FOR_NEW "Depth of the square", "depth", U_MM, SF_POS | SF_IN, .hi = 1 },
    { 'D', "Dilution factor", "dilution factor", NULL, SF_DEF | SF_EXACT | SF_POS, .def = 1, .say = "Dilution factor counted: %s" },
    { 'N', "Cells in the original" FOR_NEW "Cells in original", "cells", U_CELLS, SF_POS },
    { 'W', "Whole volume", "whole volume", U_VOLC, SF_POS, .ph = "(if asked)" },
    { 'T', "Cells in all of it", "total", NULL, SF_POS },
};
static char const *const count_e[] = { FOR_NEW "v=a^2*h/1000", "N=c*D/v", "T=N*W", 0 };

static sci_field_t const wp_f[] = {
    { 'w', "Water potential " PSI, PSI, U_WP },
    { 's', "Solute potential " PSI "s" FOR_EDX "Osmotic potential " PI_, PSI "s" FOR_EDX PI_, U_WP, .lo = -1e5, .hi = -5 },
    { 'p', "Pressure potential " PSI "p" FOR_EDX "Turgor pressure P", PSI "p" FOR_EDX "P", U_WP },
    { 'b', PSI " of the other side", NULL, U_WP, SF_IN, .ph = "(which way?)" FOR_NEW "(if asked)" },
};
static char const *const wp_e[] = { "w=s+p" FOR_EDX "w=p+s", 0 };
static bool water(void)
{
    if(sci_has('s') && sci_v('s') > 0) return sci_fail("Solute potential" FOR_EDX "Osmotic potential", "is 0 or negative: put the minus");
    bool const over = sci_k(K_WPOS);
    if(!over && ((sci_has('b') && sci_v('b') > 0) || (sci_has('w') && sci_v('w') > 0))) return sci_fail("Water potential", "is 0 or negative: put the minus");
    if(!(sci_has('w') && sci_has('b') && !sci_has('s') && !sci_has('p')) && !sci_solve_eqs()) return false;
    if(sci_v('s') > 0) return sci_fail("Check the values:", "The solute potential would be over 0" FOR_EDX "The osmotic potential would be over 0");
    if(over && (sci_v('w') > 0 || sci_v('b') > 0)) sci_check("!Over 0: is a minus missing?");
    else if(sci_v('w') > 0) return sci_fail("Check the values:", "The water potential would be over 0");
    if(!sci_has('b')) return true;
    double w = sci_v('w'), b = sci_v('b');
    if(sci_z(w - b, fabs(b)) == 0) w = b;       /* -1.1+0.4 is -0.7 */
    sci_line("Water moves by osmosis from the higher (less negative) water potential to the lower");
    sci_line(w == b ? "%s=%s kPa: no net movement" : w > b ? "%s > %s kPa: out of the first, into the other" : "%s < %s kPa: from the other, into the first", sci_n(w, 0), sci_n(b, 0));
    sci_ans_text("Water moves", w == b ? "no net movement" : w > b ? "to the other side" : "in from the other side");
    return true;
}

/* tissue in solutions: % change in mass, and the concentration of no change (its water potential) */
static sci_grid_t const osm_g = { 9, 3, { "Conc.", "Mass, start" FOR_NEW "Start", "Mass, end" FOR_NEW "End" }, "nnn" };
static sci_field_t const osm_f[] = {
    { 'U', "Concentrations in", NULL, NULL, 0, .opts = ANY_CONC },
};
static bool osmosis(void)
{
    double x[SCI_ROWS], y[SCI_ROWS];
    int n = 0, cut = 0;
    char t[34];
    for(int r = 0; r < 9; r++) {
        double c = sci_num(r, 0), a = sci_num(r, 1), b = sci_num(r, 2);
        if(isnan(c) && isnan(a) && isnan(b)) continue;
        if(isnan(a) || isnan(b)) return sci_fail("A value is missing", "Each row needs both masses" FOR_NEW "Each row needs the start and the end");
        if(!(a > 0) || !(b > 0)) return sci_fail("A mass" FOR_NEW "A mass or length", "must be more than 0");
        y[n] = 100 * (b - a) / a;
        x[n] = c;
        sci_line("%% change=" SFRAC("%s-%s", "%s") S_X "100=%s %%", sci_n(b, 0), sci_n(a, 0), sci_n(a, 0), sci_n(y[n], 3));
        snprintf(t, sizeof t, isnan(c) ? "%% change" : "%% change at %s", sci_n(c, 0));
        sci_ans(t, y[n], "%", 0);
        n++;
    }
    if(!n) return sci_fail("Not enough values", "Fill in the masses, a row for each piece");
    for(int i = 1; i < n; i++) if(isnan(x[i]) != isnan(x[0])) return sci_fail("A value is missing", "The concentration of each, or of none");
    if(n < 2 || isnan(x[0])) return true;
    for(int i = 1; i < n; i++) if(x[i] <= x[i - 1]) { sci_line("For the point of no change: put the concentrations in order, lowest first"); return true; }
    double at = 0;
    int k = 0;
    for(int i = 0; i < n; i++) if(y[i] == 0) { at = x[i]; cut++; }
    for(int i = 1; i < n; i++) if(y[i] * y[i - 1] < 0) { at = x[i - 1] + (x[i] - x[i - 1]) * y[i - 1] / (y[i - 1] - y[i]); cut++; k = i; }
    if(cut != 1) { sci_line(cut ? "The change is 0 at more than one place: draw the graph" : "The change is never 0: no point of no change"); return true; }
    if(k) sci_line("Straight line from %s to %s: no change at %s", sci_n(x[k - 1], 0), sci_n(x[k], 0), sci_n(at, 0));
    sci_line("No change in mass: the solution and the tissue have the same water potential" FOR_NEW "No change: the solution and the tissue have the same water potential");
    sci_ans("No change at", at, any_conc(sci_opt('U')), 0);
    return true;
}

/* plant fibres (Biology A, core practical 8): in N and mm, so the strength is in N mm-2=MPa */
static sci_unit_t const U_HUNG[] = { { "g", 1e-3, 0 }, { "kg", 1, 0 }, { 0 } };
static sci_unit_t const U_N[] = { { "N", 1, 0 }, { 0 } };
static sci_unit_t const U_NKG[] = { { "N kg" S_1, 1, 0 }, { 0 } };
static sci_unit_t const U_STRESS[] = { { "MPa", 1, 0 }, { "N m" S_2, 1e-6, 0 }, { "N mm" S_2, 1, 0 }, { "kPa", 1e-3, 0 }, { 0 } };
static sci_field_t const fibre_f[] = {
    { 'M', FOR_EDX "Mass that breaks it", "m", U_HUNG, SF_POS },
    { 'g', "Gravity g", "g", U_NKG, SF_DEF | SF_EXACT | SF_POS, .k = K_G, .lo = 9.7, .hi = 10 },
    { 'F', "Force that breaks it", "force", U_N, SF_POS },
    { 'n', "Fibres side by side", "n", NULL, SF_DEF | SF_EXACT | SF_POS | SF_WHOLE, .def = 1, .say = "Fibres counted: %s" },
    { 'd', "Diameter of a fibre", "d", U_MM, SF_POS, .hi = 20 },
    PIFIELD(),
    { 'A', "Area of one fibre", "area", U_MM2, SF_POS },
    { 's', "Tensile strength", "strength", U_STRESS, SF_POS },
};
static char const *const fibre_e[] = { "F=M*g", "A=p*(d/2)^2", "s=F/(n*A)", 0 };

static sci_field_t const conv_f[] = {
    { 'Q', "Quantity", NULL, NULL, 0, .opts = "Length|Area|Volume|Mass|Time|Energy|Energy per area|Concentration" },
    { 'a', "Length", "length", U_MM, SF_GE0, .when = 'Q', .on = 1 },     { 'b', "in this unit", "length", U_MM, SF_GE0, 2, .when = 'Q', .on = 1 },
    { 'c', "Area", "area", U_CA, SF_GE0, .when = 'Q', .on = 2 },         { 'd', "in this unit", "area", U_CA, SF_GE0, 1, .when = 'Q', .on = 2 },
    { 'e', "Volume", "volume", U_CV, SF_GE0, .when = 'Q', .on = 4 },     { 'f', "in this unit", "volume", U_CV, SF_GE0, 1, .when = 'Q', .on = 4 },
    { 'g', "Mass", "mass", U_CM, SF_GE0, .when = 'Q', .on = 8 },         { 'h', "in this unit", "mass", U_CM, SF_GE0, 1, .when = 'Q', .on = 8 },
    { 'i', "Time", "time", U_SEC, SF_GE0, .when = 'Q', .on = 16 },       { 'j', "in this unit", "time", U_SEC, SF_GE0, 1, .when = 'Q', .on = 16 },
    { 'k', "Energy", "energy", U_EN, SF_GE0, .when = 'Q', .on = 32 },    { 'l', "in this unit", "energy", U_EN, SF_GE0, 1, .when = 'Q', .on = 32 },
    { 'm', "Energy per area", "energy", U_CP, SF_GE0, .when = 'Q', .on = 64 }, { 'n', "in this unit", "energy", U_CP, SF_GE0, 1, .when = 'Q', .on = 64 },
    { 'o', "Concentration", "conc.", U_CMASS, SF_GE0, .when = 'Q', .on = 128 }, { 'q', "in this unit", "conc.", U_CMASS, SF_GE0, 1, .when = 'Q', .on = 128 },
};
static char const *const conv_e[] = { "b=a", "d=c", "f=e", "h=g", "j=i", "l=k", "n=m", "q=o", 0 };

//=== Exchange and transport (3.3) =======================================================================

static void sav_sync(void)
{
    static char const *const u[] = { MU "m", "mm", "cm", "m", "nm" };
    UN(0, "%s", u[sci_opt('U')]);
    UN(1, "%s" S2, un[0]);
    UN(2, "%s" S3, un[0]);
}
static sci_field_t const sav_f[] = {
    { 'X', "Shape", NULL, NULL, 0, .opts = "Cube|Cuboid|Sphere|Cylinder|Areas are given" },
    { 'U', "Lengths in", NULL, NULL, 0, .opts = MU "m|mm|cm|m|nm" },
    { 'l', "Length of a side", "l", uA, SF_POS, .when = 'X', .on = 3 },
    { 'w', "Width", "w", uA, SF_POS, .when = 'X', .on = 2 },
    { 'd', "Diameter", "d", uA, SF_POS, .when = 'X', .on = 12 },
    { 'r', "or radius", "r", uA, SF_POS, .when = 'X', .on = 12 },
    { 'h', "Height or length", "h", uA, SF_POS, .when = 'X', .on = 10 },
    { 'E', "Ends counted", NULL, NULL, 0, .opts = "both|one|none", .when = 'X', .on = 8 },
    PIFIELD(.when = 'X', .on = 12),
    { 'A', "Surface area", "A", uB, SF_POS },
    { 'V', "Volume", "V", uC, SF_POS },
    { 'R', "Surface area:volume", "SA:V", U_TO1, SF_POS },
};
static char const *const sav_e[] = { "X2:r=d/2", "X3:r=d/2", "X0:A=6*l^2", "X0:V=l^3", "X1:A=2*l*w+2*l*h+2*w*h", "X1:V=l*w*h",
    "X1:l=(A/2-w*h)/(w+h)", "X1:w=(A/2-l*h)/(l+h)", "X1:h=(A/2-l*w)/(l+w)", "X2:A=4*p*r^2", "X2:V=4/3*p*r^3",
    "X3:E0:A=2*p*r*h+2*p*r^2", "X3:E1:A=2*p*r*h+p*r^2", "X3:E2:A=2*p*r*h", "X3:V=p*r^2*h", "R=A/V", "X0:l=6/R", "X2:r=3/R", 0 };

static sci_field_t const circ_f[] = {
    { 'd', "Diameter", "d", U_MM, SF_POS },
    { 'r', "or radius", "r", U_MM, SF_POS },
    PIFIELD(),
    { 'A', "Area", "A", U_MM2, SF_POS },
    { 'C', "Circumference", "C", U_MM, SF_POS },
    { 'W', "Area of the whole", "whole area", U_MM2, SF_POS | SF_IN, .ph = "(for a %)" },
    { 'P', "% of the whole", "%", U_GEN, SF_PCT },
};
static char const *const circ_e[] = { "r=d/2", "A=p*r^2", "C=2*p*r", "P=100*A/W", 0 };

/* Fick's law (Biology A 2.1): no units in the specification, so the question's own */
static sci_field_t const fick_f[] = {
    { 'X', FOR_EDX "Work out", NULL, NULL, 0, .opts = "the rate|how many times faster" },
    { 'A', "Surface area", "area", NULL, SF_POS, .when = 'X', .on = 1 },
    { 'd', "Conc. difference", "difference", NULL, SF_POS, .when = 'X', .on = 1 },
    { 'x', "Thickness", "thickness", NULL, SF_POS, .when = 'X', .on = 1 },
    { 'k', "Diffusion constant", "k", NULL, SF_DEF | SF_EXACT | SF_POS, .def = 1, .when = 'X', .on = 1 },
    { 'R', "Rate of diffusion", "rate", NULL, SF_POS, .when = 'X', .on = 1 },
    { 'a', "Area: times", "area", NULL, SF_POS | SF_EXACT, .ph = "(empty: the same)", .when = 'X', .on = 2 },
    { 'c', "Difference: times", "difference", NULL, SF_POS | SF_EXACT, .ph = "(empty: the same)", .when = 'X', .on = 2 },
    { 't', "Thickness: times", "thickness", NULL, SF_POS | SF_EXACT, .ph = "(half: 0.5)", .when = 'X', .on = 2 },
    { 'F', "Rate: times", "rate", NULL, SF_POS, .when = 'X', .on = 2 },
};
static char const *const fick_e[] = { "R=k*A*d/x", "F=a*c/t", 0 };
static bool fick(void)
{
    if(sci_opt('X')) {
        int none = 0;
        for(char const *s = "act"; *s; s++) none += !sci_has(*s);
        if(none == 3) return sci_fail("Not enough values", "Fill in what changes, and how many times");
        if(sci_has('F') && none > 1) return sci_fail("Not enough values", "Fill in 1 for what stays the same");
        if(!sci_has('F') && none) {
            for(char const *s = "act"; *s; s++) if(!sci_has(*s)) sci_set(*s, 1);
            sci_check("Left empty: taken as unchanged");
        }
    }
    return sci_solve_eqs();
}
/* body mass index and waist-to-hip ratio (Biology A 1.16) */
static sci_unit_t const U_BODY[] = { { "kg", 1, 0 }, { "g", 1e-3, 0 }, { 0 } };
static sci_unit_t const U_TALL[] = { { "m", 1, 0 }, { "cm", 1e-2, 0 }, { 0 } };
static sci_unit_t const U_ROUND[] = { { "cm", 1, 0 }, { "mm", 0.1, 0 }, { "m", 100, 0 }, { 0 } };
static sci_unit_t const U_BMI[] = { { "kg m" S_2, 1, 0 }, { 0 } };
static sci_field_t const bmi_f[] = {
    { 'm', FOR_EDX "Body mass", "mass", U_BODY, SF_POS, .lo = 2, .hi = 400 },
    { 'h', "Height", "height", U_TALL, SF_POS, .lo = 0.4, .hi = 2.6 },
    { 'B', "Body mass index, BMI", "BMI", U_BMI, SF_POS, .lo = 8, .hi = 90 },
    { 'w', "Waist", "waist", U_ROUND, SF_POS, .lo = 20, .hi = 250 },
    { 'q', "Hip", "hip", U_ROUND, SF_POS, .lo = 20, .hi = 250 },
    { 'R', "Waist-to-hip ratio", "waist/hip", NULL, SF_POS },
};
static char const *const bmi_e[] = { "B=m/h^2", "R=w/q", 0 };

static sci_field_t const co_f[] = {
    { 'T', "Time of one beat", "t", U_SEC, SF_POS | SF_EXACT, .ph = "(from a graph)", .lo = 0.04, .hi = 6 },
    { 'H', "Heart rate", "heart rate", U_PERMIN, SF_POS, .lo = 10, .hi = 1500 },
    { 'V', "Stroke volume", "stroke volume", U_VOLC, SF_POS, .lo = 1, .hi = 3000 },
    { 'C', "Cardiac output", "cardiac output", U_FLOW, SF_POS, .lo = 100, .hi = 1e6 },
};
static char const *const co_e[] = { "H=60/T", "C=V*H", 0 };
/* the fraction of a full ventricle that is pumped out, from 0 to 1; two hearts compared */
static sci_unit_t const U_EF[] = { { "(0 to 1)", 100, 0 }, { "%", 1, 0 }, { 0 } };
static sci_field_t const ef_f[] = {
    { 'B', "Volume when full", "full volume", U_VOLC, SF_POS, .lo = 1, .hi = 5000 },
    { 'E', "Ejection fraction, EF", "EF", U_EF, SF_PCT },
    { 'S', "Stroke volume", "stroke volume", U_VOLC, SF_POS },
    { 'b', "Compared: full", "full volume(2)", U_VOLC, SF_POS, .ph = "(healthy heart)" },
    { 'e', "Compared: EF", "EF(2)", U_EF, SF_PCT },
    { 's', "Compared: stroke vol.", "stroke volume(2)", U_VOLC, SF_POS },
    { 'P', "Change from that", "% change", U_GEN },
};
static char const *const ef_e[] = { "S=B*E/100", "s=b*e/100", "P=100*(S-s)/s", 0 };

static sci_field_t const pv_f[] = {
    { 'T', "Time of one breath", "t", U_SEC, SF_POS | SF_EXACT, .ph = "(from a graph)", .lo = 0.1, .hi = 60 },
    { 'B', "Breathing rate", "breathing rate", U_PERMIN, SF_POS, .lo = 1, .hi = 600 },
    { 'V', "Tidal volume", "tidal volume", U_VOLD, SF_POS, .lo = 1e-3, .hi = 30 },
    { 'P', "Pulmonary ventilation" FOR_EDX "Minute ventilation" FOR_OCR "Ventilation rate", "ventilation rate" FOR_EDX "minute ventilation", U_FLOWD, SF_POS, .lo = 0.01, .hi = 2000 },
};
static char const *const pv_e[] = { "B=60/T", "P=V*B", 0 };

/* the bubble of a potometer, the liquid of a respirometer */
static sci_unit_t uV[] = { { un[1], 1, 0 }, { un[2], 1e3, 0 }, { 0 } }, uW[] = { { un[3], 1, 0 }, { un[4], 1e3, 0 }, { 0 } };
static void tube_sync(void)
{
    char const *t = per_time(sci_opt('W')), *s = per_size[sci_opt('X')];
    UN(0, "%s", size_of[sci_opt('X')]);
    UN(1, "mm" S3 " %s", t);
    UN(2, "cm" S3 " %s", t);
    UN(3, "mm" S3 "%s %s", s, t);
    UN(4, "cm" S3 "%s %s", s, t);
}
static sci_field_t const tube_f[] = {
    { 'd', "Diameter of tube", "d", U_MM, SF_POS },
    { 'r', "or its radius", "r", U_MM, SF_POS | SF_IN },
    { 'l', "Distance moved", "l", U_MM, SF_POS },
    PIFIELD(),
    { 'V', "Volume", "V", U_MM3, SF_POS },
    { 't', "Time taken", "t", uT, SF_POS, 1 },
    { 'W', "Rate per", NULL, NULL, 0, .opts = RATE_PER },
    { 'R', "Rate", "rate", uV, SF_POS },
    { 'X', "Also for each", NULL, NULL, 0, .opts = "nothing else|g|kg|cm" S2 "|m" S2 "|mm" S2 },
    { 'm', "Mass or area", "mass or area", uA, SF_POS, .when = 'X', .on = 62 },
    { 'S', "Rate for each", "rate for each", uW, SF_POS, .when = 'X', .on = 62 },
};
static char const *const tube_e[] = { "d=2*r", "V=p*(d/2)^2*l", "R=V/t", "S=R/m", 0 };

//=== Variation and biodiversity (3.4) ====================================================================

static sci_grid_t const div_g = { 15, 1, { "Number of each species, n" }, "n" };
static sci_field_t const div_f[] = {
    { 'X', "Formula", NULL, NULL, 0, .opts = "d=N(N-1)/" SUM "n(n-1)|d=1-" SUM "(n/N)" S2 FOR_NEW "D=N(N-1)/" SUM "n(n-1)|D=1-" SUM "(n/N)" S2 },
    { 'G', "The question gives", NULL, NULL, 0, .opts = "each species|N and " SUM "n(n-1)", .when = 'X', .on = 1 },
    { 'N', "All organisms, N", "N", NULL, SF_POS | SF_EXACT, .when = 'G', .on = 2 },
    { 'S', SUM "n(n-1)", NULL, NULL, SF_POS | SF_EXACT, .when = 'G', .on = 2 },
};
#define BIO_DIV "Index of diversity" FOR_OCR "Simpson's Index, D"
#define DIV_N "=" SFRAC("N(N-1)", SUM "n(n-1)") "=" SFRAC("%s" S_X "%s", "%s") "=%s"
/* species richness: how many there are; evenness: how alike their shares are (OCR 4.2.1c, Edexcel A 4.2) */
static void richness(double const *v, int k, double N)
{
    char t[220] = "";
    int n = 0;
    for(int i = 0; i < k; i++) if(v[i] > 0) {
        int o = (int)strlen(t);
        snprintf(t + o, sizeof t - o, "%s%s", n++ ? ", " : "", sci_n(100 * v[i] / N, 3));
    }
    sci_ans_text(FOR_NEW "Species richness", sci_n(n, 0));
    sci_line(FOR_NEW "Species richness: %s species", sci_n(n, 0));
    sci_line(FOR_OCR "Their shares: %s %%", t);
    sci_line(FOR_OCR "Evenness: the more alike the shares, the more even the community");
}
static bool diversity(void)
{
    double v[SCI_ROWS], N = 0, s = 0;
    int k = column(0, v), form = sci_opt('X');
    char t[160] = "";
    if(!form && sci_opt('G')) {
        if(!sci_has('N') || !sci_has('S')) return sci_fail("Not enough values", "Fill in N and " SUM "n(n-1)");
        N = sci_v('N');
        s = sci_v('S');
        if(s > N * (N - 1)) return sci_fail("Check the values:", SUM "n(n-1) is more than N(N-1)");
        if(k) sci_check("Not used: the table");
        sci_line("d" DIV_N FOR_NEW "D" DIV_N, sci_n(N, 0), sci_n(N - 1, 0), sci_n(s, -7), sci_n(N * (N - 1) / s, 0));
        sci_ans(BIO_DIV, N * (N - 1) / s, "", 3);
        return true;
    }
    if(k < 2) return sci_fail("Not enough values", "One number for each species, 2 or more");
    for(int i = 0; i < k; i++) {
        if(v[i] < 0) return sci_fail("A number", "can't be negative");
        if(!form && v[i] != floor(v[i])) return sci_fail("Numbers of organisms are whole", "For a biomass use the other formula");
        N += v[i];
    }
    if(!(N > 0)) return sci_fail("Check the values:", "They are all 0");
    for(int i = 0; i < k; i++) {
        int o = (int)strlen(t);
        s += form ? (v[i] / N) * (v[i] / N) : v[i] * (v[i] - 1);
        if(o < 118) snprintf(t + o, sizeof t - o, form ? "%s(%s/%s)" S2 : "%s%s" S_X "%s", i ? "+" : "", sci_n(v[i], 0), form ? sci_n(N, 0) : sci_n(v[i] - 1, 0));
        else if(o < 150 && t[o - 1] != '.') strcat(t, "+...");
    }
    sci_line("N=%s", sci_n(N, 0));
    if(!form) {
        if(!(s > 0)) return sci_fail("Can't be worked out", "No species has 2 or more: " SUM "n(n-1)=0");
        sci_line(SUM "n(n-1)=%s=%s", t, sci_n(s, -7));
        sci_line("d" DIV_N FOR_NEW "D" DIV_N, sci_n(N, 0), sci_n(N - 1, 0), sci_n(s, -7), sci_n(N * (N - 1) / s, 0));
        sci_ans(BIO_DIV, N * (N - 1) / s, "", 3);
        richness(v, k, N);
        return true;
    }
    sci_line(SUM "(n/N)" S2 "=%s=%s", t, sci_n(s, 0));
    sci_line("d=1-%s=%s" FOR_NEW "D=1-%s=%s", sci_n(s, 0), sci_n(1 - s, 0));
    sci_ans(BIO_DIV, 1 - s, "", 3);
    sci_line(FOR_NEW "Near 1: a high diversity; near 0: a low one");
    richness(v, k, N);
    return true;
}

/* genetic diversity: OCR 4.2.1e counts gene loci, Edexcel's Biology A 4.2 heterozygotes */
static sci_field_t const gdiv_f[] = {
    { 'a', FOR_OCR "Polymorphic gene loci" FOR_EDX "Heterozygotes", FOR_OCR "polymorphic loci" FOR_EDX "heterozygotes", NULL, SF_GE0 | SF_WHOLE | SF_CNT },
    { 'b', FOR_OCR "All gene loci" FOR_EDX "Individuals in all", FOR_OCR "all loci" FOR_EDX "all individuals", NULL, SF_POS | SF_WHOLE | SF_CNT },
    { 'P', FOR_OCR "Genetic diversity" FOR_EDX "Heterozygosity index", FOR_OCR "genetic diversity" FOR_EDX "H", U_ALL, SF_GE0 },
};
static char const *const gdiv_e[] = { "P=a/b", 0 };
static bool gdiv(void)
{
    if((sci_has('a') && sci_has('b') && sci_v('a') > sci_v('b')) || (sci_has('P') && sci_v('P') > 1)) return sci_fail("Check the values:", "It can't be more than all of them");
    return sci_solve_eqs();
}

static sci_field_t const chrom_f[] = {
    { 'D', "Diploid number, 2n", "2n", NULL, SF_POS | SF_EXACT | SF_CNT | SF_WHOLE },
    { 'n', "Homologous pairs, n", "n", NULL, SF_POS | SF_EXACT | SF_CNT | SF_WHOLE },
    { 'G', "Different gametes", "combinations", NULL, SF_POS | SF_EXACT | SF_CNT },
    { 'F', "After fertilisation", "combinations", NULL, SF_POS | SF_EXACT | SF_CNT },
};
static char const *const chrom_e[] = { "n=D/2", "G=2^n", "F=G^2", 0 };
static bool chromosomes(void)
{
    if(!sci_solve_eqs()) return false;
    double n = sci_v('n');
    return fabs(n - floor(n + 0.5)) < 0.01 ? true : sci_fail("Check the values:", "It is not a whole number of pairs");
}

/* one column, so that EXE goes from a value to the next; the frequencies are asked for */
static sci_grid_t const mean_g = { 15, 2, { "Value", "Frequency" }, "nx", .more = 'F' };
static sci_field_t const mean_f[] = { { 'F', "Frequencies", NULL, NULL, 0, .opts = "none: each value once|in a second column" } };
/* the figures of v that end at decimal place dp: one place more than the data for a mean and a median, the same for a range. The SD has 3 figures, as in the boards'
   examples (OCR's handbook: 2.53 from whole numbers) */
static int places(double v, int dp)
{
    int const n = v ? (int)floor(log10(fabs(v)) + 1e-9) + 1 + dp : 1;
    return n < 1 ? 1 : n > 10 ? 10 : n;
}
static bool mean_sd(void)
{
    double x[SCI_ROWS], f[SCI_ROWS];
    int k = 0, some = 0, freq = sci_opt('F');
    char t[80] = "";
    for(int r = 0; r < SCI_ROWS; r++) {
        double a = sci_num(r, 0), b = freq ? sci_num(r, 1) : NAN;
        if(isnan(a) && isnan(b)) continue;
        if(isnan(a)) return sci_fail("A value is missing", "A frequency needs its value");
        if(!isnan(b) && (b < 0 || b != floor(b))) return sci_fail("A frequency", "must be a whole number, 0 or more");
        some += !isnan(b);
        x[k] = a;
        f[k++] = isnan(b) ? 1 : b;
    }
    if(some && some < k) return sci_fail("A value is missing", "Fill in every frequency");
    sm_one_t *o = malloc(sizeof *o);
    if(!o) return sci_fail("Memory ERROR", "");
    bool ok = k && sm_one(x, f, k, o);
    double n = ok ? o->count : 0;
    if(n < 2) { free(o); return sci_fail("Not enough values", "Fill in 2 values or more"); }
    double ss = o->ssd * o->ssd * (n - 1);
    int d = 0;                                          /* the data's decimal places, 0s at the end too: 2.0 has 1 */
    for(int i = 0; i < k; i++) for(; d < 5 && fabs(x[i] * pow(10, d) - floor(x[i] * pow(10, d) + 0.5)) > 1e-6; d++) { }
    for(int r = 0; r < SCI_ROWS; r++) {
        char const *p = strchr(sci_cell(r, 0), '.');
        int const z = p ? (int)strspn(p + 1, "0123456789") : 0;
        if(z > d && !p[z + 1]) d = z < 5 ? z : 5;
    }
    sci_line("Mean " XBAR "=" SFRAC(SUM "x", "n") "=" SFRAC("%s", "%s") "=%s", sci_n(o->sum, -7), sci_n(n, 0), sci_n(o->mean, 0));
    sci_line(SUM "(x-" XBAR ")" S2 "=%s", sci_n(ss, 0));
    sci_line("s=\3" SFRAC(SUM "(x-" XBAR ")" S2, "n-1") "\2=\3" SFRAC("%s", "%s") "\2=%s", sci_n(ss, 0), sci_n(n - 1, 0), sci_n(o->ssd, 0));
    sci_line(FOR_EDX "Mean" PM "SD: %s" PM "%s", sci_n(o->mean, places(o->mean, d + 1)), sci_n(o->ssd, 3));
    sci_line(FOR_NEW "Mean" PM "1 SD: %s to %s (about 68 %% of the data)", sci_n(o->mean - o->ssd, 0), sci_n(o->mean + o->ssd, 0));
    sci_line(FOR_EDX "Mean" PM "1.96 SD: %s to %s (95 %% of the data)", sci_n(o->mean - 1.96 * o->ssd, 0), sci_n(o->mean + 1.96 * o->ssd, 0));
    sci_line("Mean" PM "2 SD: %s to %s (over 95 %% of the data)" FOR_EDX FOR_OCR "Mean" PM "2 SD: %s to %s (about 95 %% of the data)", sci_n(o->mean - 2 * o->ssd, 0), sci_n(o->mean + 2 * o->ssd, 0));
    sci_ans("Mean", o->mean, "", places(o->mean, d + 1));
    sci_ans("Standard deviation", o->ssd, "", 3);
    sci_ans(FOR_AQA "Standard error", o->ssd / sqrt(n), "", 3);
    sci_ans("Median", o->med, "", places(o->med, d + 1));
    if(o->modef > 1 && o->nmode <= 3) {
        for(int i = 0; i < o->nmode; i++) snprintf(t + strlen(t), sizeof t - strlen(t), "%s%s", i ? ", " : "", sci_n(o->mode[i], 0));
        sci_ans_text("Mode", t);
    }
    else sci_ans_text("Mode", "none");
    sci_ans("Range", o->max - o->min, "", places(o->max - o->min, d));
    free(o);
    return true;
}

static sci_field_t const over_f[] = {
    { 'W', "The question gives", NULL, NULL, SF_ASK, .opts = "(choose)|1 SD, bars of 2 SD|2 SD|1 SD or SE, bars of 1" FOR_EDX "(choose)|1 SD, bars of 2 SD|2 SD|1 SD, bars of 1 SD" },
    { 'm', "Mean of A", "mean", NULL },
    { 's', "SD, 2 SD or SE of A" FOR_EDX "SD or 2 SD of A", "SD", NULL, SF_GE0, .ph = "(as it is given)" },
    { 'M', "Mean of B", "mean", NULL },
    { 'S', "SD, 2 SD or SE of B" FOR_EDX "SD or 2 SD of B", "SD", NULL, SF_GE0, .ph = "(as it is given)" },
};
#define NO_OVERLAP "The bars do not overlap: the difference is likely to be significant, not due to chance" \
    FOR_EDX "The bars do not overlap: there is a significant difference between the means"
static bool overlap(void)
{
    if(!sci_has('m') || !sci_has('s') || !sci_has('M') || !sci_has('S')) return sci_fail("Not enough values", "Fill in both means and both SDs");
    double k = sci_opt('W') == 1 ? 2 : 1, a0 = sci_v('m') - k * sci_v('s'), a1 = sci_v('m') + k * sci_v('s'), b0 = sci_v('M') - k * sci_v('S'), b1 = sci_v('M') + k * sci_v('S');
    char t[34];
    if(k == 2) sci_line("The bars are " PM "2 SD: twice the SD each way");
    sci_line("A: %s" PM "%s: from %s to %s", sci_n(sci_v('m'), 0), sci_n(k * sci_v('s'), 0), sci_n(a0, 0), sci_n(a1, 0));
    sci_line("B: %s" PM "%s: from %s to %s", sci_n(sci_v('M'), 0), sci_n(k * sci_v('S'), 0), sci_n(b0, 0), sci_n(b1, 0));
    double gap = fmax(a0 - b1, b0 - a1), z = sci_z(gap, fabs(a1) + fabs(b1));
    bool o = z <= 0;
    if(z == 0) sci_check("!They just touch: counted as an overlap");
    sci_line(o ? "The bars overlap: the difference is not likely to be significant, it could be due to chance" FOR_EDX "The bars overlap: there is no significant difference between the means"
               : sci_opt('W') < 3 ? NO_OVERLAP
               : NO_OVERLAP FOR_OCR "The bars do not overlap, but are only 1 SE");
    if(!o && sci_opt('W') == 3) sci_line(FOR_OCR "The difference could still be due to chance");
    sci_line("Only a statistical test (a t-test) can show whether it is significant");
    sci_ans_text("The bars", o ? "overlap" : "do not overlap");
    snprintf(t, sizeof t, "%s to %s", sci_n(a0, 0), sci_n(a1, 0));
    sci_ans_text("A", t);
    snprintf(t, sizeof t, "%s to %s", sci_n(b0, 0), sci_n(b1, 0));
    sci_ans_text("B", t);
    return true;
}

//=== Energy transfers (3.5) ==============================================================================

static void prod_sync(void)
{
    static char const *const u[] = { "kJ m" S_2 " year" S_1, "kJ ha" S_1 " year" S_1, "g m" S_2 " year" S_1, "kg ha" S_1 " year" S_1, MU "mol m" S_2 " s" S_1, "" };
    UN(0, "%s", u[sci_opt('U')]);
}
#define PROD "kJ m" S_2 " year" S_1 "|kJ ha" S_1 " year" S_1 "|g m" S_2 " year" S_1 "|kg ha" S_1 " year" S_1 "|" MU "mol m" S_2 " s" S_1 "|(other)"
static sci_field_t const npp_f[] = {
    { 'U', "All in", NULL, NULL, 0, .opts = PROD },
    { 'G', "Gross production, GPP", "GPP", uA, SF_GE0 },
    { 'R', "Respiration, R", "R", uA, SF_GE0 },
    { 'N', "Net production, NPP", "NPP", uA },
    { 'P', "NPP as % of GPP", "%", U_GEN },
};
static char const *const npp_e[] = { "N=G-R", "P=100*N/G", "G=R/(1-P/100)", 0 };
static bool production(void)                /* GPP or food; a net production under 0 is said */
{
    if(!sci_solve_eqs()) return false;
    if(sci_v('N') < 0) sci_check("Check the values: more is lost than there is");
    return true;
}
static sci_field_t const cons_f[] = {
    { 'U', "All in", NULL, NULL, 0, .opts = PROD },
    { 'I', "Ingested food, I", "I", uA, SF_POS },
    { 'F', "Faeces and urine, F", "F", uA, SF_GE0 },
    { 'R', "Respiration, R", "R", uA, SF_GE0 },
    { 'N', "Net production, N", "N", uA },
    { 'P', "Efficiency, N of I", "%", U_GEN },
};
static char const *const cons_e[] = { "N=I-(F+R)", "P=100*N/I", "I=(F+R)/(1-P/100)", 0 };

static sci_unit_t const U_BIOM[] = { { "g", 1, 0 }, { "kg", 1e3, 0 }, { "tonnes", 1e6, 0 }, { 0 } };
static sci_field_t const eff_f[] = {
    { 'X', FOR_NEW "Values are", NULL, NULL, 0, .opts = "energy|biomass" },
    { 'a', "Energy available", "available", U_EN, SF_POS, .ph = "(level below)", .when = 'X', .on = 1 },
    { 'b', "Energy transferred", "transferred", U_EN, SF_GE0, .ph = "(level above)", .when = 'X', .on = 1 },
    { 'l', "Energy lost", "lost", U_EN, SF_GE0, .when = 'X', .on = 1 },
    { 'A', FOR_NEW "Biomass intake", "biomass intake", U_BIOM, SF_POS, .ph = "(below)", .when = 'X', .on = 2 },
    { 'B', FOR_NEW "Biomass transferred", "biomass transferred", U_BIOM, SF_GE0, .ph = "(above)", .when = 'X', .on = 2 },
    { 'L', FOR_NEW "Biomass lost", "biomass lost", U_BIOM, SF_GE0, .when = 'X', .on = 2 },
    { 'E', "Efficiency", "% efficiency", U_GEN, SF_PCT },
};
static char const *const eff_e[] = { "b=a-l", "E=100*b/a", FOR_NEW "B=A-L", FOR_NEW "E=100*B/A", FOR_NEW "l=a*(1-E/100)", FOR_NEW "L=A*(1-E/100)", 0 };

/* a percentage of a percentage of ... (an energy flow diagram, deaths from one kind of a disease) */
static sci_field_t const chain_f[] = {
    { 'S', "Starting amount", "start", NULL, SF_POS, .ph = "(empty: 100 %)" },
    { 'a', "First %", "a", U_GEN, SF_GE0 | SF_EXACT },
    { 'A', "Of the start, keep", NULL, NULL, 0, .opts = "that %|the rest" },
    { 'b', "then this % of it", "b", U_GEN, SF_GE0 | SF_EXACT, .ph = "(none)" },
    { 'B', "Of that, keep", NULL, NULL, 0, .opts = "that %|the rest" },
    { 'c', "then this % of that", "c", U_GEN, SF_GE0 | SF_EXACT, .ph = "(none)" },
    { 'd', "then divide by", "d", NULL, SF_POS | SF_EXACT, .ph = "(1)" },
    { 'W', "The answer is", NULL, NULL, 0, .opts = "a measurement|a number of things" },
};
static bool chain(void)
{
    if(!sci_has('a')) return sci_fail("Not enough values", "Fill in the first percentage");
    double v = sci_has('S') ? sci_v('S') : 100;
    char const *u = sci_has('S') ? "" : " %";
    if(!sci_has('S')) sci_line("Start from 100 %%");
    for(char const *p = "abc"; *p; p++) if(sci_has(*p)) {
        bool rest = *p != 'c' && sci_opt(*p == 'a' ? 'A' : 'B');
        double pc = sci_v(*p);
        if(rest) {
            if(pc > 100) return sci_fail("Check the values:", "Nothing is left over from more than 100 %");
            sci_line("The rest: 100-%s=%s %%", sci_n(pc, 0), sci_n(100 - pc, 0));
            pc = 100 - pc;
        }
        sci_line("%s" S_X SFRAC("%s", "100") "=%s%s", sci_n(v, -7), sci_n(pc, 0), sci_n(v * pc / 100, -7), u);
        v = v * pc / 100;
    }
    if(!sci_has('b') && sci_opt('B')) return sci_fail("Not enough values", "Fill in the second percentage");
    if((sci_has('b') || sci_has('c')) && !sci_opt('A')) sci_check("The second %% is of the first part, not of the rest");
    if(sci_has('d')) { sci_line(SFRAC("%s", "%s") "=%s%s", sci_n(v, -7), sci_n(sci_v('d'), 0), sci_n(v / sci_v('d'), -7), u); v /= sci_v('d'); }
    if(sci_opt('W') && !sci_has('S')) return sci_fail("Not enough values", "Fill in the starting amount");
    int d = 1;
    for(double w = floor(v + 0.5); w >= 10; w /= 10) d++;
    if(sci_opt('W') && v < 1e7) sci_ans("Answer", v < 0.5 ? 0 : v, "", d);
    else sci_ans("Answer", v, sci_has('S') ? "" : "%", 3);
    return true;
}

static sci_field_t const rq_f[] = {
    { 'C', "CO\xe5\xd2 given out" FOR_NEW "CO\xe5\xd2 produced", "CO\xe5\xd2 given out" FOR_NEW "CO\xe5\xd2 produced", NULL, SF_GE0, .ph = "(volume or moles)" },
    { 'O', "O\xe5\xd2 taken in" FOR_NEW "O\xe5\xd2 consumed", "O\xe5\xd2 taken in" FOR_NEW "O\xe5\xd2 consumed", NULL, SF_POS, .ph = "(the same unit)" },
    { 'R', "RQ", "RQ", NULL, SF_GE0 },
};
static char const *const rq_e[] = { "R=C/O", 0 };
static bool rq(void)
{
    if(!sci_solve_eqs()) return false;
    double r = sci_v('R');
    sci_line("Carbohydrate 1.0, protein about 0.9, lipid about 0.7");
    if(r > 1.05) sci_line("Over 1: some respiration is anaerobic");
    return true;
}

static sci_field_t const cal_f[] = {
    { 'V', "Volume of water", "V", U_VOLC, SF_POS | SF_EXACT, .ph = "(=its mass, g)" },
    { 'S', "Temperature at start", "T(start)", U_DEG },
    { 'E', "Temperature at end", "T(end)", U_DEG },
    { 'D', "Temperature rise", "rise", U_DEG, SF_POS },
    { 'c', "J for 1 cm" S3 " and 1 " DEG, "c", U_HEATC, SF_DEF | SF_EXACT | SF_POS, .k = K_SHC },
    { 'Q', "Heat released", "heat", SU_ENERGY, SF_POS, 1 },
    { 'm', "Mass burned", "mass burned", SU_MASS, SF_POS | SF_EXACT },
    { 'H', "Energy in 1 g", "energy in 1 g", U_PERG, SF_POS, 1 },
};
static char const *const cal_e[] = { "D=E-S", "Q=V*c*D", "H=Q/m", 0 };

static sci_field_t const light_f[] = {
    { 'I', "Intensity, first", "I(1)", NULL, SF_POS, .ph = "(1 to compare)" },
    { 'd', "Distance, first", "d(1)", U_MM, SF_POS, 1 },
    { 'J', "Intensity, second", "I(2)", NULL, SF_POS },
    { 'e', "Distance, second", "d(2)", U_MM, SF_POS, 1 },
};
static char const *const light_e[] = { "J=I*(d/e)^2", 0 };

/* rate x area x time */
static void total_sync(void)
{
    static char const *const n[] = { MU "mol", "mmol", "mg", "g", "kJ", "cm" S3, "" };
    char const *a = n[sci_opt('U')], *t = per_time(sci_opt('W'));
    UN(0, "%s", a);
    UN(1, "%s%s%s %s", a, a[0] ? " " : "", per_size[sci_opt('X') + 1] + 1, t);
    UN(2, "%s", size_of[sci_opt('X') + 1]);
}
static sci_field_t const total_f[] = {
    { 'U', "Amount in", NULL, NULL, 0, .opts = MU "mol|mmol|mg|g|kJ|cm" S3 "|(units)" },
    { 'X', "Rate for each", NULL, NULL, 0, .opts = "g|kg|cm" S2 "|m" S2, .def = 3 },
    { 'W', "and per", NULL, NULL, 0, .opts = RATE_PER, .def = 1 },
    { 'r', "Rate", "rate", uB, SF_POS },
    { 'm', "Mass or area", "mass or area", uC, SF_POS },
    { 't', "Time", "t", uT, SF_POS, 1 },
    { 'T', "Total", "total", uA, SF_POS },
};
static char const *const total_e[] = { "T=r*m*t", 0 };

//=== Responses (3.6) =====================================================================================

static sci_field_t const speed_f[] = {
    { 'd', "Distance", "distance", SU_LEN, SF_POS },
    { 't', "Time", "time", U_SEC, SF_POS },
    { 'v', "Speed", "speed", U_SPD, SF_POS },
};
static char const *const speed_e[] = { "v=d/t", 0 };
static sci_field_t const refr_f[] = {
    { 'T', "Refractory period", "refractory period", U_SEC, SF_POS, 1, .lo = 1e-4, .hi = 1 },
    { 'f', "Maximum frequency", "frequency", U_IMP, SF_POS },
};
static char const *const refr_e[] = { "f=1/T", 0 };
static sci_unit_t uM[] = { { un[0], 1, 0 }, { un[1], 1e-3, 0 }, { 0 } };
static void dose_sync(void)
{
    bool g = sci_opt('U') == 2;
    UN(0, g ? "g" : "kg");
    UN(1, g ? "kg" : "g");
    uM[0].k = g ? 1e-3 : 1;
    uM[1].k = g ? 1 : 1e-3;
}
static sci_field_t const dose_f[] = {
    { 'd', "Dose", "dose", U_DPK, SF_POS },
    { 'U', "Body mass in", NULL, NULL, SF_ASK, .opts = "(choose)|kg|g" },
    { 'm', "Body mass", "body mass", uM, SF_POS },
    { 'D', "Mass of drug", "mass of drug", U_DOSE, SF_POS, 1 },
    { 'c', "Conc. of solution", "c", U_CMASS, SF_POS | SF_IN, 1, .ph = "(if asked)" },
    { 'V', "Volume to inject", "V", U_VOLD, SF_POS },
};
static char const *const dose_e[] = { "D=d*m", "V=D/(1000*c)", 0 };
/* the ATP there is and the rate it is used at: one per g, the other per kg */
static sci_unit_t const U_AMTM[] = { { "mmol g" S_1, 1e3, 0 }, { "mmol kg" S_1, 1, 0 }, { MU "mol g" S_1, 1, 0 }, { "mol kg" S_1, 1e3, 0 }, { 0 } };
static sci_unit_t const U_USED[] = { { "mmol kg" S_1 " s" S_1, 1, 0 }, { "mmol g" S_1 " s" S_1, 1e3, 0 }, { MU "mol g" S_1 " s" S_1, 1, 0 }, { "mmol kg" S_1 " min" S_1, 1 / 60.0, 0 }, { 0 } };
static sci_field_t const last_f[] = {
    { 'a', "Amount there is", "amount", U_AMTM, SF_POS },
    { 'r', "Rate it is used at", "rate", U_USED, SF_POS },
    { 't', "Time it lasts", "t", U_SEC, SF_POS },
};
static char const *const last_e[] = { "t=a/r", 0 };

//=== Genetics and populations (3.7) ========================================================================

static sci_field_t const hw_f[] = {
    { 'Q', "Recessive feature, aa", "q" S2, U_GEN, SF_PCT, .say = "!%s taken as: recessive feature, aa" },
    { 'D', "Dominant feature", "dominant", U_GEN, SF_PCT, .say = "!%s taken as: dominant feature, AA or Aa" },
    { 'H', "Aa, carriers: 2pq", "2pq", U_GEN, SF_PCT },
    { 'P', "AA, homozygous: p" S2, "p" S2, U_GEN, SF_PCT },
    { 'q', "Allele a (recessive), q", "q", U_ALL, SF_GE0 },
    { 'p', "Allele A (dominant), p", "p", U_ALL, SF_GE0 },
    { 'N', "Number in population", "N", NULL, SF_POS | SF_EXACT | SF_CNT, .ph = "(if given)" },
    { 'r', "Number with aa", "number of aa", NULL, SF_GE0 | SF_EXACT | SF_CNT, .say = "!%s taken as: recessive feature, aa" },
    { 'd', "Number dominant", "number dominant", NULL, SF_GE0 | SF_EXACT | SF_CNT },
    { 'h', "Number with Aa", "number of Aa", NULL, SF_GE0 | SF_EXACT | SF_CNT },
    { 'g', "Number with AA", "number of AA", NULL, SF_GE0 | SF_EXACT | SF_CNT },
};
static char const *const hw_e[] = { "N=r+d", "Q=100*r/N", "D=100*d/N", "H=100*h/N", "P=100*g/N", "Q=100-D", "Q=100*q^2", "P=100*p^2", "p=1-q", "H=100*2*p*q", 0 };
static bool alleles(void);
static bool hardy(void)
{
    if(sci_has('g') && sci_has('h') && sci_has('r')) {      /* all three were counted: nothing is taken from Hardy-Weinberg */
        double n = sci_v('g') + sci_v('h') + sci_v('r');
        for(char const *s = "QDHPqpd"; *s; s++) if(sci_has(*s)) return sci_fail("All three were counted", "Clear the other rows");
        if(sci_has('N') && sci_v('N') != n) return sci_fail("The values don't agree", "Check the population");
        return alleles();
    }
    double H = sci_has('H') ? sci_v('H') : sci_has('h') && sci_has('N') ? 100 * sci_v('h') / sci_v('N') : NAN;
    bool other = false;
    for(char const *s = "QDPqprdg"; *s; s++) other |= sci_has(*s);
    if(isnan(H) || other) return sci_solve_eqs();
    /* the carriers alone: 2p(1-p) has two answers, and nothing says which allele is the commoner */
    if(H > 50) return sci_fail("Check the values:", "2pq is never more than 50 %");
    double r = sqrt(1 - 2 * H / 100);
    sci_line("2pq=%s and p+q=1, so 2p(1-p)=%s", sci_n(H / 100, 0), sci_n(H / 100, 0));
    sci_line("p=" SFRAC("1" PM "\3" "1-2" S_X "%s\2", "2") "=%s or %s", sci_n(H / 100, 0), sci_n((1 + r) / 2, 0), sci_n((1 - r) / 2, 0));
    sci_line("The question must say which allele is the more common");
    sci_ans("One allele", (1 + r) / 2, "", 0);
    sci_ans("The other allele", (1 - r) / 2, "", 0);
    return true;
}

static sci_field_t const allele_f[] = {
    { 'g', "Number with AA", "AA", NULL, SF_GE0 | SF_WHOLE },
    { 'h', "Number with Aa", "Aa", NULL, SF_GE0 | SF_WHOLE },
    { 'r', "Number with aa", "aa", NULL, SF_GE0 | SF_WHOLE },
};
static bool alleles(void)
{
    if(!sci_has('g') || !sci_has('h') || !sci_has('r')) return sci_fail("Not enough values", "All three numbers (0 if there are none)");
    double g = sci_v('g'), h = sci_v('h'), r = sci_v('r'), n = g + h + r;
    if(!(n > 0)) return sci_fail("Check the values:", "They are all 0");
    double p = (2 * g + h) / (2 * n), q = 1 - p;
    sci_line("Each has 2 alleles: 2" S_X "%s=%s alleles", sci_n(n, -7), sci_n(2 * n, -7));
    sci_line("p=" SFRAC("2" S_X "%s+%s", "%s") "=%s", sci_n(g, -7), sci_n(h, -7), sci_n(2 * n, -7), sci_n(p, 0));
    sci_line("q=" SFRAC("2" S_X "%s+%s", "%s") "=%s", sci_n(r, -7), sci_n(h, -7), sci_n(2 * n, -7), sci_n(q, 0));
    sci_line("Expected by Hardy-Weinberg (N=%s):", sci_n(n, -7));
    double chi = p > 0 && q > 0 ? pow(h - 2 * p * q * n, 2) / (n * pow(2 * p * q, 2)) : 0;    /* (all three terms together) */
    if(chi > 3.84) sci_check("!The counts don't fit Hardy-Weinberg (chi" S2 " %s, over 3.84)", sci_n(chi, 3));
    else sci_check("The numbers counted fit those expected (chi" S2 " is under 3.84)");
    sci_line("AA: p" S2 "N=%s, Aa: 2pqN=%s, aa: q" S2 "N=%s", sci_n(p * p * n, 4), sci_n(2 * p * q * n, 4), sci_n(q * q * n, 4));
    sci_ans("Allele A, p", p, "", 3);
    sci_ans("Allele a, q", q, "", 3);
    sci_ans("Expected AA", p * p * n, "", 4);
    sci_ans("Expected Aa", 2 * p * q * n, "", 4);
    sci_ans("Expected aa", q * q * n, "", 4);
    return true;
}

static sci_field_t const abo_f[] = {
    { 'p', "Allele I(A), p", "p", U_ALL, SF_GE0 },
    { 'q', "Allele I(B), q", "q", U_ALL, SF_GE0 },
    { 'r', "Allele I(O), r", "r", U_ALL, SF_GE0 },
    { 'A', "Group A", "A", U_GEN, SF_PCT },
    { 'B', "Group B", "B", U_GEN, SF_PCT },
    { 'C', "Group AB", "AB", U_GEN, SF_PCT },
    { 'O', "Group O", "O", U_GEN, SF_PCT },
};
static char const *const abo_e[] = { "r=1-p-q", "O=100*r^2", "p=sqrt((A+O)/100)-r", "q=sqrt((B+O)/100)-r", "A=100*(p^2+2*p*r)", "B=100*(q^2+2*q*r)", "C=100*2*p*q", 0 };

/* Crosses. A gene's genotypes: 0 AA, 1 Aa, 2 aa; cnt[g] out of 4 */
static void gene_cross(int a, int b, int *cnt)
{
    int pa = 2 - a, pb = 2 - b;             /* how many of a parent's 2 alleles are the dominant one */
    cnt[0] = pa * pb;
    cnt[2] = (2 - pa) * (2 - pb);
    cnt[1] = 4 - cnt[0] - cnt[2];
}
static int gcd(int a, int b) { return b ? gcd(b, a % b) : a; }
static void ratio_text(char *t, int size, char const *const *nm, int const *c, int n, bool names)
{
    int g = 0;
    t[0] = 0;
    for(int i = 0; i < n; i++) g = gcd(g, c[i]);
    for(int i = 0; i < n; i++) if(c[i]) {
        int o = (int)strlen(t);
        if(names) snprintf(t + o, size - o, "%s%d %s", o ? " : " : "", c[i] / g, nm[i]);
        else snprintf(t + o, size - o, "%s%d", o ? " : " : "", c[i] / g);
    }
}
#define GA "AA|Aa|aa"
#define GB "BB|Bb|bb"
static sci_field_t const cross_f[] = {
    { 'a', "Parent 1, gene A", NULL, NULL, 0, .opts = GA, .def = 1 },
    { 'b', "Parent 2, gene A", NULL, NULL, 0, .opts = GA, .def = 1 },
    { 'X', "Second gene", NULL, NULL, 0, .opts = "none|yes, not linked" },
    { 'c', "Parent 1, gene B", NULL, NULL, 0, .opts = GB, .def = 1, .when = 'X', .on = 2 },
    { 'd', "Parent 2, gene B", NULL, NULL, 0, .opts = GB, .def = 1, .when = 'X', .on = 2 },
    { 'E', "One gene hides other", NULL, NULL, 0, .opts = "no|bb hides A and a|B hides A and a|aa hides B and b|A hides B and b|A and B both needed", .when = 'X', .on = 2 },
    { 'W', "Alleles", NULL, NULL, 0, .opts = "one is dominant|codominant" FOR_EDX "one is dominant|neither is dominant" },
    { 'L', "Offspring that live", NULL, NULL, 0, .opts = "all of them|not AA|not aa" },
    { 'N', "Number that live", NULL, NULL, SF_GE0 | SF_WHOLE | SF_EXACT, .ph = "(if given)" },
};
static bool cross(void)
{
    static char const *const na[] = { "AA", "Aa", "aa" }, *const nb[] = { "BB", "Bb", "bb" }, *const pa[] = { "A-", "aa" }, *const pb[] = { "B-", "bb" };
    static char const *const ga[] = { "all A", "half A, half a", "all a" }, *const gb[] = { "all B", "half B, half b", "all b" };
    int A[3], B[3], two = sci_opt('X'), co = sci_opt('W'), a = sci_opt('a'), b = sci_opt('b'), die = sci_opt('L'), n = 0, c[9], whole = 0;
    char t[120], name[9][12];
    char const *nm[9];
    gene_cross(a, b, A);
    gene_cross(sci_opt('c'), sci_opt('d'), B);
    sci_line("Gametes for gene A: parent 1 %s; parent 2 %s", ga[a], ga[b]);
    ratio_text(t, sizeof t, na, A, 3, true);
    sci_line("Offspring: %s", t);
    if(die) {
        int d = die == 1 ? 0 : 2;
        if(a == d || b == d) return sci_fail(d ? "aa does not live" : "AA does not live", "so no parent can be it");
        A[d] = 0;
        ratio_text(t, sizeof t, na, A, 3, true);
        sci_line("%s does not live. Left: %s", na[d], t);
    }
    if(!two) sci_ans_text("Genotypes", t);
    if(two) {
        sci_line("Gametes for gene B: parent 1 %s; parent 2 %s", gb[sci_opt('c')], gb[sci_opt('d')]);
        ratio_text(t, sizeof t, nb, B, 3, true);
        sci_line("Offspring: %s", t);
        sci_line("The genes are not linked: multiply the two");
        int G[9];
        char gn[9][8];
        char const *gp[9];
        for(int i = 0; i < 9; i++) { G[i] = A[i / 3] * B[i % 3]; snprintf(gn[i], sizeof gn[i], "%s%s", na[i / 3], nb[i % 3]); gp[i] = gn[i]; }
        ratio_text(t, sizeof t, gp, G, 9, true);
        sci_line("Genotypes: %s", t);
        if(strlen(t) < 34) sci_ans_text("Genotypes", t);
    }
    int const ka = co ? 3 : 2, kb = two ? ka : 1;
    if(!co) { A[0] += A[1]; A[1] = A[2]; B[0] += B[1]; B[1] = B[2]; }
    for(int i = 0; i < ka; i++) for(int j = 0; j < kb; j++) {
        c[n] = two ? A[i] * B[j] : A[i];
        snprintf(name[n], sizeof name[n], "%s%s", co ? na[i] : pa[i], two ? co ? nb[j] : pb[j] : "");
        nm[n] = name[n];
        n++;
    }
    if(two && !co) {
        /* c: AB Ab aB ab. The ones that look the same are added up */
        static char const *const same[6][4] = { { 0 }, { "A-B-", "bb", "aaB-", 0 }, { "B-", "A-bb", 0, "aabb" }, { "A-B-", "A-bb", "aa", 0 }, { "A-", 0, "aaB-", "aabb" }, { "A-B-", "all others", 0, 0 } };
        static uint8_t const to[6][4] = { { 0, 1, 2, 3 }, { 0, 1, 2, 1 }, { 0, 1, 0, 3 }, { 0, 1, 2, 2 }, { 0, 0, 2, 3 }, { 0, 1, 1, 1 } };
        int hide = sci_opt('E'), s[4] = { 0 };
        for(int i = 0; i < 4; i++) s[to[hide][i]] += c[i];
        for(int i = 0; i < 4; i++) { c[i] = s[i]; if(hide && same[hide][i]) nm[i] = same[hide][i]; }
        sci_check(hide ? "Those that look the same are added together" : "!Taken: neither gene hides the other");
    }
    else if(two && sci_opt('E')) return sci_fail("One gene hides the other:", "only with dominant alleles");
    for(int i = 0; i < n; i++) whole += c[i];
    ratio_text(t, sizeof t, nm, c, n, false);
    if(co) sci_line("Codominant: each genotype is a phenotype of its own");
    else sci_line(two ? "A- is AA or Aa, B- is BB or Bb: they show the dominant phenotype" : "A- is AA or Aa: they show the dominant phenotype");
    sci_ans_text("Phenotype ratio", t);
    for(int i = 0; i < n; i++) if(c[i]) {
        char l[34], v[34];
        int g = gcd(c[i], whole);
        snprintf(l, sizeof l, "Phenotype %s", nm[i]);
        if(g == whole) snprintf(v, sizeof v, "all of them");
        else snprintf(v, sizeof v, "%d/%d, %s %%", c[i] / g, whole / g, sci_n(100.0 * c[i] / whole, 0));
        sci_ans_text(l, v);
        if(sci_has('N')) sci_line("Expected %s: %d/%d" S_X "%s=%s", nm[i], c[i] / g, whole / g, sci_n(sci_v('N'), -7), sci_n(sci_v('N') * c[i] / whole, -7));
    }
    return true;
}

/* two genes on one chromosome (OCR 6.1.2b, Edexcel B 8.2, A 3.8). A parent's two chromosomes: bit 0 of each is b, bit 1 is a */
#define PAIRS "AB and ab|Ab and aB|ab and ab|AB and AB|AB and Ab|AB and aB|Ab and Ab|Ab and ab|aB and aB|aB and ab"
static sci_field_t const link_f[] = {
    { 'a', FOR_NEW "Parent 1", NULL, NULL, 0, .opts = PAIRS },
    { 'b', "Parent 2", NULL, NULL, 0, .opts = PAIRS, .def = 2 },
    { 'R', "Recombinants counted", "recombinants", NULL, SF_GE0 | SF_WHOLE | SF_EXACT | SF_IN, .ph = "(if given)" },
    { 'T', "All the offspring", "offspring", NULL, SF_POS | SF_WHOLE | SF_EXACT | SF_IN, .ph = "(if given)" },
    { 'r', "Recombinants, %", "%", U_GEN, SF_PCT, .ph = "(empty: none)" },
};
static char const *const link_e[] = { "r=100*R/T", 0 };
static bool linked(void)
{
    static uint8_t const h[10][2] = { { 0, 3 }, { 1, 2 }, { 3, 3 }, { 0, 0 }, { 0, 1 }, { 0, 2 }, { 1, 1 }, { 1, 3 }, { 2, 2 }, { 2, 3 } };
    static char const *const gn[] = { "AB", "Ab", "aB", "ab" }, *const ph[] = { "A-B-", "A-bb", "aaB-", "aabb" };
    double g[2][4] = { { 0 } }, P[4] = { 0 };
    if(sci_has('R') != sci_has('T') && !sci_has('r')) return sci_fail("Not enough values", "Fill in the recombinants and all the offspring");
    if(sci_has('R') && sci_has('T') && !sci_solve_eqs()) return false;
    double const r = sci_has('r') || sci_has('R') ? sci_v('r') / 100 : 0;
    int const p1 = sci_opt('a'), p2 = sci_opt('b');
    if(sci_has('R') && !(p1 == 2 && p2 < 2) && !(p2 == 2 && p1 < 2)) sci_check("!%s", "Recombinants/all needs a test cross");
    if(r > 0.5) return sci_fail("Check the values:", "Recombinants are 50 % at most: the parental types are the common ones");
    for(int i = 0; i < 2; i++) {
        uint8_t const *c = h[sci_opt(i ? 'b' : 'a')];
        char t[80] = "";
        g[i][c[0]] += (1 - r) / 2; g[i][c[1]] += (1 - r) / 2;                       /* a chromosome as it is, */
        g[i][(c[0] & 2) | (c[1] & 1)] += r / 2; g[i][(c[1] & 2) | (c[0] & 1)] += r / 2;     /* or a from one and b from the other */
        for(int k = 0; k < 4; k++) if(g[i][k] > 0) snprintf(t + strlen(t), sizeof t - strlen(t), "%s%s %% %s", t[0] ? ", " : "", sci_n(100 * g[i][k], 0), gn[k]);
        sci_line("Gametes of parent %d: %s", i + 1, t);
    }
    for(int i = 0; i < 4; i++) for(int j = 0; j < 4; j++) P[i & j] += g[0][i] * g[1][j];    /* (a dominant allele from either) */
    if(r == 0) {
        int c[4];
        char t[60];
        for(int i = 0; i < 4; i++) c[i] = (int)(4 * P[i] + 0.5);
        ratio_text(t, sizeof t, ph, c, 4, false);
        sci_line("No crossing over: the two genes stay together");
        sci_ans_text("Phenotype ratio", t);
    }
    else sci_line("Crossing over between the genes makes the recombinants");
    sci_line("A- is AA or Aa, B- is BB or Bb: they show the dominant phenotype");
    for(int i = 0; i < 4; i++) if(P[i] > 0) {
        char l[34];
        snprintf(l, sizeof l, "Phenotype %s", ph[i]);
        sci_ans(l, 100 * P[i], "%", 3);
        if(sci_has('T')) sci_line("Expected %s: %s %%" S_X "%s=%s", ph[i], sci_n(100 * P[i], 0), sci_n(sci_v('T'), -7), sci_n(P[i] * sci_v('T'), 4));
    }
    return true;
}

static sci_field_t const sex_f[] = {
    { 'm', "Mother", NULL, NULL, 0, .opts = "X(A)X(A)|X(A)X(a)|X(a)X(a)", .def = 1 },
    { 'f', "Father", NULL, NULL, 0, .opts = "X(A)Y|X(a)Y" },
    { 'W', "The condition is", NULL, NULL, 0, .opts = "recessive, a|dominant, A|codominant, both show" },
    { 'E', "Second gene, F", NULL, NULL, 0, .opts = "none|F- hides the first|ff hides the first" },
    { 'g', "Mother, gene F", NULL, NULL, 0, .opts = "FF|Ff|ff", .def = 1, .when = 'E', .on = 6 },
    { 'h', "Father, gene F", NULL, NULL, 0, .opts = "FF|Ff|ff", .def = 1, .when = 'E', .on = 6 },
};
/* codominant, or with a second gene (not sex-linked) that hides the first: every egg with every sperm, of 16 */
static bool sexlink2(int m, int f, int W, int E)
{
    static char const *const x[] = { "X(A)X(A)", "X(A)X(a)", "X(a)X(a)", "X(A)Y", "X(a)Y" }, *const gf[] = { "FF", "Ff", "ff" };
    static char const *const eg[] = { "all X(A)", "half X(A), half X(a)", "all X(a)" }, *const ef[] = { "all F", "half F, half f", "all f" };
    static char const *const see[3][3] = { { "without it", "without it", "with it" }, { "with it", "with it", "without it" }, { "A shows", "A and a show", "a shows" } };
    int X[5] = { 0 }, F2[3] = { 4, 0, 0 }, c[8] = { 0 }, n = 0, tot = 16;
    char name[8][28], t[60], v[34];
    char const *nm[8];
    for(int e = 0; e < 2; e++) { int al = m == 0 ? 0 : m == 2 ? 1 : e; X[al + f]++; X[3 + al]++; }       /* (al: 1 is a) */
    if(E) gene_cross(sci_opt('g'), sci_opt('h'), F2);
    sci_line("Eggs: %s. Sperm: half %s, half Y", eg[m], f ? "X(a)" : "X(A)");
    if(E) sci_line("Gene F is not linked. Mother: %s; father: %s", ef[sci_opt('g')], ef[sci_opt('h')]);
    for(int i = 0; i < 5; i++) for(int j = 0; j < 3; j++) if(X[i] && F2[j]) {
        bool hid = E == 1 ? j < 2 : E == 2 ? j == 2 : false, son = i > 2;
        char const *s = hid ? "hidden" : see[W][son ? 2 * (i - 3) : i];
        int g = gcd(X[i] * F2[j], tot), k = 0;
        sci_line("%s%s: %d/%d, a %s, %s", x[i], E ? gf[j] : "", X[i] * F2[j] / g, tot / g, son ? "son" : "daughter", s);
        snprintf(t, sizeof t, "%s, %s", son ? "Son" : "Daughter", s);
        while(k < n && strcmp(name[k], t)) k++;
        if(k == n) { snprintf(name[n], sizeof name[n], "%.27s", t); nm[n] = name[n]; n++; }
        c[k] += X[i] * F2[j];
    }
    ratio_text(t, sizeof t, nm, c, n, false);
    sci_ans_text("Phenotype ratio", t);
    for(int k = 0; k < n; k++) {
        int g = gcd(c[k], tot);
        snprintf(v, sizeof v, "%d/%d, %s %%", c[k] / g, tot / g, sci_n(100.0 * c[k] / tot, 0));
        sci_ans_text(name[k], v);
    }
    return true;
}
static bool sexlink(void)
{
    int m = sci_opt('m'), f = sci_opt('f'), dom = sci_opt('W');
    if(dom == 2 || sci_opt('E')) return sexlink2(m, f, dom, sci_opt('E'));
    static char const *const eg[] = { "all X(A)", "half X(A), half X(a)", "all X(a)" };
    /* a son has the mother's X only; a daughter one from each */
    int aa = f ? m : 0, het = f ? 2 - m : m, AA = 2 - aa - het, sa = m, sA = 2 - m;     /* out of 2 */
    int son = dom ? sA : sa, dau = dom ? AA + het : aa;
    char t[60];
    sci_line("Eggs: %s. Sperm: half %s, half Y", eg[m], f ? "X(a)" : "X(A)");
    static char const *const nd[] = { "X(A)X(A)", "X(A)X(a)", "X(a)X(a)" }, *const ns[] = { "X(A)Y", "X(a)Y" };
    ratio_text(t, sizeof t, nd, (int[]){ AA, het, aa }, 3, true);
    sci_line("Daughters: %s", t);
    ratio_text(t, sizeof t, ns, (int[]){ sA, sa }, 2, true);
    sci_line("Sons: %s (Y has no allele of this gene)", t);
    static char const *const q[] = { "none", "1/2, 50 %", "all of them" };
    sci_ans_text("Sons with it", q[son]);
    sci_ans_text("Daughters with it", q[dau]);
    if(!dom) sci_ans_text("Daughters who carry it", q[het]);
    static char const *const all[] = { "none", "1/4, 25 %", "1/2, 50 %", "3/4, 75 %", "all of them" };
    sci_ans_text("Of all children", all[son + dau]);
    sci_ans_text("A son who has it", all[son]);
    return true;
}

/* blood groups: ABO genotypes as their two alleles, 0 A, 1 B, 2 O */
#define ABO "I(A)I(A)|I(A)I(O)|I(B)I(B)|I(B)I(O)|I(A)I(B)|I(O)I(O)"
static sci_field_t const blood_f[] = {
    { 'a', "Parent 1", NULL, NULL, 0, .opts = ABO, .def = 1 },
    { 'b', "Parent 2", NULL, NULL, 0, .opts = ABO, .def = 1 },
    { 'X', "Rhesus as well", NULL, NULL, 0, .opts = "no|yes" },
    { 'c', "Parent 1, Rhesus", NULL, NULL, 0, .opts = "RR|Rr|rr", .def = 1, .when = 'X', .on = 2 },
    { 'd', "Parent 2, Rhesus", NULL, NULL, 0, .opts = "RR|Rr|rr", .def = 1, .when = 'X', .on = 2 },
    { 'S', "The child is", NULL, NULL, 0, .opts = "a child|a son|a daughter" },
};
static bool blood(void)
{
    static uint8_t const al[6][2] = { { 0, 0 }, { 0, 2 }, { 1, 1 }, { 1, 2 }, { 0, 1 }, { 2, 2 } };
    static char const *const nm[] = { "A", "B", "AB", "O" };
    int c[4] = { 0 }, R[3], rh = sci_opt('X'), sex = sci_opt('S');
    for(int i = 0; i < 2; i++) for(int j = 0; j < 2; j++) {
        int x = al[sci_opt('a')][i], y = al[sci_opt('b')][j], lo = x < y ? x : y, hi = x < y ? y : x;
        c[lo == 2 ? 3 : lo == 0 && hi == 1 ? 2 : lo]++;
    }
    gene_cross(sci_opt('c'), sci_opt('d'), R);
    int pos = R[0] + R[1];
    char t[60];
    ratio_text(t, sizeof t, nm, c, 4, true);
    sci_line("I(A) and I(B) are codominant, I(O) is recessive");
    sci_line("Groups of the children: %s", t);
    if(rh) sci_line("Rhesus positive (RR or Rr): %d/4, negative (rr): %d/4", pos, 4 - pos);
    if(sex) sci_line("%s: 1/2", sex == 1 ? "A son" : "A daughter");
    if(rh || sex) sci_line("Multiply the probabilities");
    for(int i = 0; i < 4; i++) for(int k = 0; k < (rh ? 2 : 1); k++) {
        int up = c[i] * (rh ? k ? 4 - pos : pos : 4), dn = 16 * (sex ? 2 : 1), g = gcd(up, dn);
        if(!up) continue;
        char l[34], v[34];
        snprintf(l, sizeof l, "Group %s%s%s", nm[i], rh ? k ? " negative" : " positive" : "", sex == 1 ? ", son" : sex ? ", daughter" : "");
        if(g == dn) snprintf(v, sizeof v, "1 (certain)"); else snprintf(v, sizeof v, "%d/%d=%s", up / g, dn / g, sci_n((double)up / dn, 0));
        sci_ans_text(l, v);
    }
    return true;
}

static sci_field_t const prob_f[] = {
    { 'a', "Probability of one", "P", NULL, SF_GE0 | SF_EXACT, .ph = "(1/2 or 0.5)" },
    { 'b', "and of another", "P", NULL, SF_GE0 | SF_EXACT },
    { 'c', "and of another", "P", NULL, SF_GE0 | SF_EXACT, .ph = "(none)" },
    { 'd', "and of another", "P", NULL, SF_GE0 | SF_EXACT, .ph = "(none)" },
    { 'N', "Number in all", NULL, NULL, SF_GE0 | SF_EXACT, .ph = "(for a number)" },
};
static bool probability(void)
{
    double p = 1;
    char t[120] = "";
    int n = 0;
    for(char const *s = "abcd"; *s; s++) if(sci_has(*s)) {
        double v = sci_v(*s);
        if(v > 1) return sci_fail("A probability", "is from 0 to 1 (50 % is 0.5)");
        p *= v;
        snprintf(t + strlen(t), sizeof t - strlen(t), "%s%s", n++ ? S_X : "", sci_n(v, 0));
    }
    if(n < 2) return sci_fail("Not enough values", "Fill in 2 probabilities or more");
    sci_line("Independent events that all happen: multiply");
    sci_line("P=%s=%s", t, sci_n(p, -6));
    sci_ans("Probability", p, "", 3);
    sci_ans("as a percentage", 100 * p, "%", 3);
    if(p > 0) sci_ans("which is 1 in", 1 / p, "", 3);
    if(sci_has('N')) { sci_line("%s" S_X "%s=%s", sci_n(sci_v('N'), -7), sci_n(p, -6), sci_n(sci_v('N') * p, -6)); sci_ans("Number expected", sci_v('N') * p, "", 4); }
    return true;
}

static sci_field_t const mrr_f[] = {
    { 'M', "Marked, first sample" FOR_EDX "First sample, S\xe5\xd1", "marked first" FOR_EDX "S\xe5\xd1", NULL, SF_POS | SF_WHOLE | SF_EXACT | SF_CNT },
    { 'C', "Caught, second sample" FOR_EDX "Second sample, S\xe5\xd2", "caught second" FOR_EDX "S\xe5\xd2", NULL, SF_POS | SF_WHOLE | SF_EXACT | SF_CNT },
    { 'R', "Marked in the second" FOR_EDX "Marked in it, R", "marked in second" FOR_EDX "R", NULL, SF_POS | SF_WHOLE | SF_EXACT | SF_CNT },
    { 'N', "Population size", "N", NULL, SF_POS | SF_EXACT | SF_CNT },
};
static char const *const mrr_e[] = { "N=M*C/R", 0 };
static bool recapture(void)
{
    if(sci_has('R') && ((sci_has('M') && sci_v('R') > sci_v('M')) || (sci_has('C') && sci_v('R') > sci_v('C'))))
        return sci_fail("Check the values:", "More marked in the second than there can be");
    if(!sci_solve_eqs()) return false;
    double r = sci_v('R');
    if(r > sci_v('M') * 1.000001 || r > sci_v('C') * 1.000001) return sci_fail("Check the values:", "The population is smaller than a sample");
    return true;
}

static void dens_sync(void)
{
    static double const l[] = { 1, 1e-3, 1e-2, 100 };       /* m in the side of 1 m2, 1 mm2, 1 cm2, 1 ha */
    static double const s[] = { 1, 1e4, 1e6, 1e-4, 1e-6 }, m[] = { 1, 1e-2, 1e-3, 1e-6 };
    static char const *const n[] = { "per m" S2, "per mm" S2, "per cm" S2, "per ha" };
    int o = sci_opt('U');
    for(int i = 0; i < 4; i++) uL[i].k = o == 1 ? m[i] * 1e3 : o == 2 ? m[i] * 100 : m[i] / l[o];
    for(int i = 0; i < 5; i++) uS[i].k = o == 1 ? s[i] * 1e6 : o == 2 ? s[i] * 1e4 : s[i] / (l[o] * l[o]);
    if(o == 1) { uL[2].k = 1; uL[3].k = 1e-3; uS[4].k = 1; }
    if(o == 2) { uL[1].k = 1; uS[3].k = 1; }
    if(o == 3) uS[1].k = 1;
    UN(0, "%s", n[o]);
}
static sci_field_t const dens_f[] = {
    { 'T', "Total counted", "total", NULL, SF_GE0 | SF_EXACT | SF_CNT },
    { 'n', "Quadrats or fields", "n", NULL, SF_DEF | SF_EXACT | SF_POS | SF_WHOLE, .def = 1, .say = "Quadrats counted: %s" },
    { 'M', "Mean in each", "mean", NULL, SF_GE0 },
    { 'U', "Density wanted", NULL, NULL, 0, .opts = "per m" S2 "|per mm" S2 "|per cm" S2 "|per hectare" },
    { 'X', "Each one is", NULL, NULL, 0, .opts = "a square|a circle|of known area" },
    { 's', "Side of the square", "side", uL, SF_POS, .when = 'X', .on = 1 },
    { 'd', "Diameter", "d", uL, SF_POS, .when = 'X', .on = 2 },
    PIFIELD(.when = 'X', .on = 2),
    { 'a', "Area of each", "area of each", uS, SF_POS | SF_STEP },
    { 'D', "Density", "density", uA, SF_GE0 },
    { 'A', "Area of the habitat", "whole area", uS, SF_POS, .ph = "(for a total)" },
    { 'P', "Number in all of it", "population", NULL, SF_GE0 | SF_CNT },
};
static char const *const dens_e[] = { "M=T/n", "X0:a=s^2", "X1:a=p*(d/2)^2", "D=M/a", "P=D*A", 0 };

static sci_field_t const grow_f[] = {
    { 'A', "Number at the start", "N(start)" FOR_NEW "N\xe5\xd0", NULL, SF_POS | SF_CNT },
    { 'g', "Time for 1 division", "division time", U_MIN, SF_POS | SF_EXACT },
    { 'f', "1st division takes", "1st division", U_MIN, SF_POS | SF_EXACT | SF_IN, .ph = "(if not the same)" },
    { 't', "Time", "t", U_MIN, SF_POS | SF_EXACT, 1 },
    { 'n', "Number of divisions", "n", NULL, SF_POS | SF_EXACT },
    { 'N', "Number at the end", "N" FOR_EDX "Nt", NULL, SF_POS | SF_CNT },
    { 'W', "Volume of them all", "total volume", U_VOLC, SF_POS | SF_IN, 2, .ph = "(if given)" },
    { 'w', "Mean volume of one", "volume of one", U_VOLC, SF_POS, 2 },
};
static char const *const grow_e[] = { "n=(t-f)/g+1", "?f:n=t/g", "N=A*2^n", "w=W/N", 0 };
static bool doubling(void)                  /* divisions or cycles worked out from the numbers: whole ones, for "at least" */
{
    bool asked = !sci_has('n') && !(sci_has('t') && sci_has('g'));
    if(sci_has('n') && sci_v('n') != floor(sci_v('n'))) return sci_fail("The number of times", "must be a whole number");
    if(sci_has('f') && sci_has('t') && sci_v('t') < sci_v('f')) return sci_fail("Check the times:", "It ends before the first division");
    if(!sci_solve_eqs()) return false;
    double n = sci_v('n');
    if(sci_has('t') && sci_has('g') && !sci_has('f')) sci_check("Every division is taken to last as long, the first too");
    if(asked && n > 0 && fabs(n - floor(n + 0.5)) > 0.02) {
        sci_line("%s is not enough, so %s whole ones are needed", sci_n(floor(n), -7), sci_n(ceil(n), -7));
        sci_ans_text("Whole ones, at least", sci_n(ceil(n), -7));
    }
    return true;
}
static sci_field_t const pcr_f[] = {
    { 'A', "Molecules at start", "start", NULL, SF_DEF | SF_EXACT | SF_POS, .def = 1, .say = "Molecules at the start: %s" },
    { 'n', "Number of cycles", "n", NULL, SF_POS | SF_EXACT },
    { 'N', "Copies at the end", "copies", NULL, SF_POS | SF_CNT },
    { 'b', "Base pairs in each", "base pairs in each", NULL, SF_POS | SF_CNT | SF_IN, .ph = "(if asked)" },
    { 'T', "Base pairs in all", "base pairs in all", NULL, SF_POS | SF_CNT },
};
static char const *const pcr_e[] = { "N=A*2^n", "T=N*b", 0 };
static sci_field_t const cut_f[] = {
    { 'X', "The DNA is", NULL, NULL, SF_ASK, .opts = "(choose)|circular (a plasmid)|linear" },
    { 'n', "Times it is cut", "cuts", NULL, SF_POS | SF_EXACT | SF_CNT | SF_WHOLE },
    { 'F', "Fragments", "fragments", NULL, SF_POS | SF_EXACT | SF_CNT | SF_WHOLE },
};
static char const *const cut_e[] = { "X1:F=n", "X2:F=n+1", 0 };
/* times the same number in every generation: the first generation is the start */
static sci_field_t const gen_f[] = {
    { 'A', "Number in the first", "N(1)", NULL, SF_POS | SF_CNT },
    { 'k', "Each one produces", "each produces", NULL, SF_POS | SF_EXACT, .ph = "(offspring)" },
    { 'h', "Fraction that breed", "fraction", NULL, SF_SOFT | SF_EXACT | SF_POS, .def = 1, .ph = "(1/2: females)" },
    { 'g', "Which generation", "generation", NULL, SF_POS | SF_EXACT, .ph = "(the first is 1)" },
    { 'N', "Number in it", "N", NULL, SF_POS | SF_CNT },
};
static char const *const gen_e[] = { "N=A*(k*h)^(g-1)", 0 };
static bool generations(void)
{
    if(sci_has('g') && (sci_v('g') < 1 || sci_v('g') != floor(sci_v('g')))) return sci_fail("Which generation", "is a whole number: the first is 1");
    if(sci_has('h') && sci_v('h') > 1) return sci_fail("Fraction that breed", "is from 0 to 1 (half: 1/2)");
    bool all = !sci_has('h');
    if(!sci_solve_eqs()) return false;
    sci_check("The first generation is the start: multiplied %s times", sci_n(sci_v('g') - 1, 0));
    if(all) sci_check("All the offspring were counted, not only the females");
    return true;
}

static sci_unit_t uG[] = { { un[0], 1, 0 }, { un[2], 1, 0 }, { 0 } };
static sci_field_t const kgrow_f[] = {
    { 'V', FOR_EDX "Values are", NULL, NULL, 0, .opts = "numbers, absorbance|already log\xe5\xd1\xe5\xd0" },
    { 'A', "Number at the start", "N(0)" FOR_EDX "N\xe5\xd0", NULL, SF_POS, .when = 'V', .on = 1 },
    { 'N', "Number at the end", "N(t)" FOR_EDX "Nt", NULL, SF_POS, .when = 'V', .on = 1 },
    { 'a', FOR_EDX "log\xe5\xd1\xe5\xd0 at the start", "log\xe5\xd1\xe5\xd0N\xe5\xd0", NULL, .when = 'V', .on = 2 },
    { 'b', FOR_EDX "log\xe5\xd1\xe5\xd0 at the end", "log\xe5\xd1\xe5\xd0Nt", NULL, .when = 'V', .on = 2 },
    { 'U', "Time counted in", NULL, NULL, 0, .opts = "hours|minutes|days|weeks|years" },
    { 't', "Time between", "t", uA, SF_POS },
    { 'k', "Growth rate constant", "k", uB },
    { 'T', FOR_EDX "Generation time", "T", uG, SF_POS },
    { 's', FOR_EDX "log\xe5\xd1\xe5\xd0 of 2", "0.301", NULL, SF_DEF | SF_EXACT | SF_HIDE, .k = K_LOG2 },
};
static void kgrow_sync(void)                /* one choice for both, so that they can't differ */
{
    static char const *const n[] = { "h", "min", "days", "weeks", "years" }, *const p[] = { "h" S_1, "min" S_1, "day" S_1, "week" S_1, "year" S_1 };
    UN(0, "%s", n[sci_opt('U')]);
    UN(1, "%s", p[sci_opt('U')]);
    static char const *const g[] = { "min", "h", "h", "days", "days" };
    static double const s[] = { 1 / 60.0, 60, 1 / 24.0, 1 / 7.0, 1 / 365.0 };
    UN(2, "%s", g[sci_opt('U')]);
    uG[1].k = s[sci_opt('U')];
}
static char const *const kgrow_e[] = { "k=(ln(N)-ln(A))/t" FOR_EDX "k=(log(N)-log(A))/(s*t)", FOR_EDX "k=(b-a)/(s*t)", 0 };
static bool kgrow(void)                     /* AQA: natural logs (June 2021 paper 3, question 4) */
{
    double T = sci_v('T');
    if(sci_has('T') && !sci_has('k')) { sci_line("k=" SFRAC("1", "T") "=" SFRAC("1", "%s") "=%s %s", sci_n(T, 0), sci_n(1 / T, 0), un[1]); sci_set('k', 1 / T); sci_ans_in('k', "Growth rate constant", 1 / T); }
    sci_check(FOR_AQA "!k=(ln N-ln N0)/t. With log\xe5\xd1\xe5\xd0 and 0.301 instead k is 1.44 times this");
    bool alone = *sci_own(FOR_EDX "T") && sci_has('k') && !sci_has('A') && !sci_has('N') && !sci_has('a') && !sci_has('b') && !sci_has('t');     /* k from T, T from k */
    if(!alone && !sci_solve_eqs()) return false;
    double k = sci_v('k');
    if(!sci_has('T')) {
        if(k > 0) { sci_line(FOR_EDX "Generation time T=" SFRAC("1", "k") "=" SFRAC("1", "%s") "=%s %s", sci_n(k, 0), sci_n(1 / k, 0), un[0]); sci_ans_in('T', FOR_EDX "Generation time", 1 / k); }
        else sci_check(FOR_EDX "The number doesn't grow: there is no generation time");
    }
    return true;
}

static sci_field_t const logs_f[] = {
    { 'x', "Number", "N(1)", NULL, SF_POS },
    { 'L', "log\xe5\xd1\xe5\xd0 of it", "log\xe5\xd1\xe5\xd0(1)", NULL, SF_EXACT },
    { 'y', "Another number", "N(2)", NULL, SF_POS },
    { 'M', "log\xe5\xd1\xe5\xd0 of that", "log\xe5\xd1\xe5\xd0(2)", NULL, SF_EXACT },
    { 'R', "First/second", "ratio", NULL, SF_POS },
    { 'P', "First, % of second", "%", U_GEN, SF_POS },
};
static char const *const logs_e[] = { "x=10^L", "y=10^M", "R=x/y", "P=100*x/y", 0 };

//=== Statistical tests ===================================================================================

static sci_field_t const which_f[] = {
    { 'D', "The data are", NULL, NULL, SF_ASK, .opts = "(choose)|numbers in categories|measurements, 2 means|2 measured variables" },
    { 'C', FOR_AQA "Compared with", NULL, NULL, SF_ASK, .opts = "(choose)|expected numbers|another category", .when = 'D', .on = 2 },
    { 'P', "The two groups are" FOR_NEW "The groups are", NULL, NULL, SF_ASK, .opts = "(choose)|different ones|the same ones, twice", .when = 'D', .on = 4 },
    { 'R', FOR_AQA "The link looks", NULL, NULL, SF_ASK, .opts = "(choose)|a straight line|only up or down", .when = 'D', .on = 8 },
    { 'k', "Categories or n", NULL, NULL, SF_POS | SF_WHOLE, .ph = "(for df)", .when = 'D', .on = 2 },
    { 'n', "Values in all", NULL, NULL, SF_POS | SF_WHOLE, .ph = "(for df)", .when = 'P', .on = 2 },
    { 'p', "Number of pairs", NULL, NULL, SF_POS | SF_WHOLE, .ph = "(for df)", .when = 'P', .on = 4 },
    { 'q', "Number of pairs", NULL, NULL, SF_POS | SF_WHOLE, .ph = "(for df)", .when = 'D', .on = 8 },
};
static bool which(void)
{
    int d = sci_opt('D') - 1, k = (d == 0 ? sci_opt('C') : d == 1 ? 2 + sci_opt('P') : 4 + sci_opt('R')) - 1;
    static char const *const test[] = { "Chi-squared", "Chi-squared", "Student's t-test (unpaired)", "Student's t-test (paired)", "Correlation coefficient (r)", "Correlation coefficient (rs)" };
    static char const *const why[] = {
        "The data are frequencies (numbers in categories), compared with expected numbers",
        "The data are frequencies: is one category associated with the other?",
        "It compares the means of two sets of measurements from different individuals",
        "It compares two means, and each value in one set has its partner in the other",
        "It looks for a relationship between two measured variables",
        "It looks for a relationship between two variables; ranks are used (Spearman)" };
    static char const *const nul[] = {
        "There is no significant difference between the observed and the expected numbers" FOR_NEW "There is no difference between the observed and the expected numbers",
        "There is no association between the two categories",
        "There is no significant difference between the two means" FOR_NEW "There is no difference between the two means",
        "There is no significant difference between the two means" FOR_EDX "The mean of the differences is zero" FOR_OCR "There is no difference between the two means",
        "There is no correlation between the two variables",
        "There is no correlation between the two variables" };
    static char const *const form[] = { "Chi" S2 ": Ratio" FOR_NEW "Chi-Squared Test", "Chi" S2 ": Table", "t-Test, Unpaired", "t-Test, Paired", "Correlation, r", "Spearman's Rank" };
    char v[34];
    sci_line("%s", why[k]);
    sci_line("Null hypothesis: %s", sci_own(nul[k]));
    sci_line("Use the form: %s", sci_own(form[k]));
    sci_ans_text("Statistical test", test[k]);
    double const n = sci_v(d == 0 ? 'k' : d == 2 ? 'q' : k == 3 ? 'p' : 'n');
    if(!isnan(n)) {
        if(k == 1) { sci_line("Degrees of freedom=(rows-1)" S_X "(columns-1)"); return true; }
        double df = k == 0 || k == 3 ? n - 1 : k == 2 || k == 4 ? n - 2 : 0;
        if(k == 3) sci_line("n is the number of pairs");
        if(k == 5) { sci_line("Look up n=%s pairs", sci_n(n, 0)); return true; }
        if(df < 1) return sci_fail("Check the values:", "Too few for this test");
        sci_line("Degrees of freedom=%s-%d=%s", sci_n(n, -7), k == 0 || k == 3 ? 1 : 2, sci_n(df, -7));
        snprintf(v, sizeof v, "%s", sci_n(df, -7));
        sci_ans_text("Degrees of freedom", v);
    }
    return true;
}

static void df_line(double df, double c)
{
    sci_line("Degrees of freedom=%s, critical value at %s=%s%s", sci_n(df, -7), lev(), cv(c), sci_has('K') ? " (given)" : "");
}
static void test_answers(char const *stat, double s, double df, double c, double p)
{
    char t[34];
    sci_ans(stat, s, "", 4);
    snprintf(t, sizeof t, "%s", sci_n(df, -7));
    sci_ans_text("Degrees of freedom", t);
    sci_ans("Critical value", c, "", sci_has('K') ? SCI_PLAIN : 4);
    if(!isnan(p) && !clash) { if(p < 0.0001) sci_ans_text("P", "less than 0.0001"); else sci_ans("P", p, "", 3); }
}

static sci_grid_t const chir_g = { 9, 2, { "Observed", "Expected, or ratio" }, "xx" };
static sci_field_t const chir_f[] = {
    { 'X', "Second column", NULL, NULL, 0, .opts = "a ratio (9:3:3:1)|expected numbers|none: all equal" },
    { 'l', LEVEL, NULL, NULL, 0, .opts = LEVELS_CHI }, GIVEN,
};
static bool chi_ratio(void)
{
    double O[SCI_ROWS], E[SCI_ROWS], c2[SCI_ROWS], sum = 0, parts = 0;
    int n = 0, how = sci_opt('X');
    bool small = false;
    for(int r = 0; r < 9; r++) {
        double o = sci_num(r, 0), e = sci_num(r, 1);
        if(isnan(o) && (isnan(e) || how == 2)) continue;
        if(isnan(o) || (isnan(e) && how != 2)) return sci_fail("A value is missing", how == 1 ? "Each row: observed and expected" : "Each row: observed and its ratio");
        if(o < 0 || o != floor(o)) return sci_fail("Observed numbers", "are whole numbers (not % or means)");
        if(how != 2 && !(e > 0)) return sci_fail("An expected number", "must be more than 0");
        O[n] = o; E[n] = how == 2 ? 1 : e;
        sum += o; parts += E[n++];
    }
    if(n < 2) return sci_fail("Not enough values", "2 categories or more, a row each");
    if(!(sum > 0)) return sci_fail("Check the values:", "The observed numbers are all 0");
    if(how == 1 && fabs(sum - parts) > 0.01 * sum) {
        char t[80];
        snprintf(t, sizeof t, "Observed %s, expected %s in all", sci_n(sum, -7), sci_n(parts, -7));
        return sci_fail("The totals must be the same", t);
    }
    char ra[80] = "";
    if(how != 1) for(int i = 0; i < n; i++) snprintf(ra + strlen(ra), sizeof ra - strlen(ra), "%s%s", i ? ":" : " from the ratio ", sci_n(E[i], 0));
    sci_line("Null hypothesis: there is no significant difference between observed and expected" FOR_EDX "Null hypothesis: there is no difference between the observed numbers and those expected%s"
             FOR_OCR "Null hypothesis: there is no difference between observed and expected", ra);
    if(!how && parts >= 20 && fabs(parts - sum) > 1e-9 * sum) sci_check("Column 2 was taken as a ratio and scaled: %s became %s in all", sci_n(parts, -7), sci_n(sum, -7));
    for(int i = 0; i < n; i++) {
        if(how != 1) {
            double e = E[i] * sum / parts;
            sci_line("E=" SFRAC("%s", "%s") S_X "%s=%s" FOR_OCR "fe=" SFRAC("%s", "%s") S_X "%s=%s", sci_n(E[i], 0), sci_n(parts, 0), sci_n(sum, -7), sci_n(e, 0));
            E[i] = e;
        }
        small |= E[i] < 5;
    }
    st_test_t r;
    if(st_gof(n, O, E, n - 1, c2, &r)) return sci_fail("Can't be worked out", "Check the numbers");
    for(int i = 0; i < n; i++) sci_line(SFRAC("(O-E)" S2, "E") "=" SFRAC("(%s-%s)" S2, "%s") "=%s" FOR_OCR SFRAC("(fo-fe)" S2, "fe") "=" SFRAC("(%s-%s)" S2, "%s") "=%s", sci_n(O[i], -7), sci_n(E[i], 0), sci_n(E[i], 0), sci_n(c2[i], 4));
    double c = critical_value(r.stat, st_quantile(SD_CHI2, r.df, 0, 1 - level()));
    sci_line(CHI2 "=" SUM SFRAC("(O-E)" S2, "E") "=%s" FOR_OCR CHI2 "=" SUM SFRAC("(fo-fe)" S2, "fe") "=%s", sci_n(r.stat, 4));
    sci_line("Degrees of freedom=categories-1=%d-1", n);
    df_line(r.df, c);
    if(small) sci_line("Careful: an expected number is under 5, so the test is not reliable");
    test_answers("Chi-squared", r.stat, r.df, c, r.p);
    verdict(CHI2, r.stat, c, "difference", "difference between observed and expected");
    return true;
}

static sci_grid_t const chit_g = { 6, 4, { "Column 1", "2", "3", "4" }, "xxxx" };
static sci_field_t const level_f[] = { { 'l', LEVEL, NULL, NULL, 0, .opts = LEVELS }, GIVEN };
static bool chi_table(void)
{
    double O[24], E[24];
    int R = 0, C = 0;
    for(int r = 0; r < 6; r++) for(int c = 0; c < 4; c++) if(!isnan(sci_num(r, c))) { if(r + 1 > R) R = r + 1; if(c + 1 > C) C = c + 1; }
    if(R < 2 || C < 2) return sci_fail("Not enough values", "2 rows and 2 columns or more, no totals");
    bool small = false;
    for(int r = 0; r < R; r++) for(int c = 0; c < C; c++) {
        double o = sci_num(r, c);
        if(isnan(o)) return sci_fail("A value is missing", "Fill in every cell (0 if there are none)");
        if(o < 0 || o != floor(o)) return sci_fail("Observed numbers", "are whole numbers (not % or means)");
        O[r * C + c] = o;
    }
    st_test_t t;
    if(st_twoway(R, C, O, E, &t)) return sci_fail("Can't be worked out", "A row or a column is all 0");
    sci_line("Null hypothesis: there is no association between the two");
    sci_line("E=" SFRAC("row total" S_X "column total", "total of all"));
    for(int r = 0; r < R; r++) for(int c = 0; c < C; c++) {
        double o = O[r * C + c], e = E[r * C + c];
        small |= e < 5;
        sci_line("Row %d, column %d: E=%s, " SFRAC("(%s-%s)" S2, "%s") "=%s", r + 1, c + 1, sci_n(e, 4), sci_n(o, -7), sci_n(e, 4), sci_n(e, 4), sci_n((o - e) * (o - e) / e, 4));
    }
    double c = critical_value(t.stat, st_quantile(SD_CHI2, t.df, 0, 1 - level()));
    sci_line(CHI2 "=%s", sci_n(t.stat, 4));
    sci_line("Degrees of freedom=(%d-1)" S_X "(%d-1)", R, C);
    df_line(t.df, c);
    if(small) sci_line("Careful: an expected number is under 5, so the test is not reliable");
    test_answers("Chi-squared", t.stat, t.df, c, t.p);
    verdict(CHI2, t.stat, c, "association", "association");
    return true;
}

static sci_grid_t const two_g = { 15, 2, { "Group 1" FOR_OCR "Group A", "Group 2" FOR_OCR "Group B" }, "nn" };
static sci_field_t const tu_f[] = {
    { 'X', "Data", NULL, NULL, 0, .opts = "the table|means and SDs" },
    { 'm', "Mean 1" FOR_OCR "Mean A", NULL, NULL, 0, .when = 'X', .on = 2 },
    { 's', "SD 1" FOR_OCR "SD A", NULL, NULL, SF_GE0, .when = 'X', .on = 2 },
    { 'n', "Number in 1" FOR_OCR "Number in A", NULL, NULL, SF_POS | SF_WHOLE | SF_EXACT, .when = 'X', .on = 2 },
    { 'M', "Mean 2" FOR_OCR "Mean B", NULL, NULL, 0, .when = 'X', .on = 2 },
    { 'S', "SD 2" FOR_OCR "SD B", NULL, NULL, SF_GE0, .when = 'X', .on = 2 },
    { 'N', "Number in 2" FOR_OCR "Number in B", NULL, NULL, SF_POS | SF_WHOLE | SF_EXACT, .when = 'X', .on = 2 },
    { 'l', LEVEL, NULL, NULL, 0, .opts = LEVELS }, GIVEN,
};
static bool summary(double const *v, int n, double *m, double *s)       /* Statistics' mean and sample SD */
{
    sm_one_t *o = malloc(sizeof *o);
    bool ok = o && n > 0 && sm_one(v, NULL, n, o);
    if(ok) { *m = o->mean; *s = o->ssd; }
    free(o);
    return ok;
}
static char const *group(int i) { return sci_own(i ? "2" FOR_OCR "B" : "1" FOR_OCR "A"); }
static bool t_unpaired(void)
{
    st_two_t z = { 0 };
    if(sci_opt('X')) {
        for(char const *p = "msnMSN"; *p; p++) if(!sci_has(*p)) return sci_fail("Not enough values", "Mean, SD and number of both groups");
        z = (st_two_t){ { sci_v('m'), sci_v('M') }, { sci_v('s'), sci_v('S') }, { sci_v('n'), sci_v('N') }, { 0 } };
    }
    else for(int c = 0; c < 2; c++) {
        double v[SCI_ROWS];
        z.n[c] = column(c, v);
        if(z.n[c] >= 2 && !summary(v, (int)z.n[c], &z.mean[c], &z.sx[c])) return sci_fail("Memory ERROR", "");
    }
    if(z.n[0] < 2 || z.n[1] < 2) return sci_fail("Not enough values", "2 values or more in each group");
    st_test_t r;
    if(!(z.sx[0] > 0) || !(z.sx[1] > 0) || st_t2(&z, false, ST_NE, &r)) return sci_fail("Can't be worked out", "A group's values are all the same: SD 0");
    double df = z.n[0] + z.n[1] - 2, c = critical_value(r.stat, -st_quantile(SD_T, df, 0, level() / 2));       /* (biology's degrees of freedom, not Welch's) */
    sci_line("Null hypothesis: there is no significant difference between the means" FOR_NEW "Null hypothesis: there is no difference between the means");
    for(int i = 0; i < 2; i++) sci_line("Group %s: mean=%s, SD=%s, n=%s", group(i), sci_n(z.mean[i], 0), sci_n(z.sx[i], 0), sci_n(z.n[i], -7));
    sci_line("t=" SFRAC("difference of means", "\3" SFRAC("SD1" S2, "n1") "+" SFRAC("SD2" S2, "n2") "\2") "=" SFRAC("%s", "%s") "=%s"
             FOR_OCR "t=" SFRAC("difference of means", "\3" SFRAC("SDA" S2, "nA") "+" SFRAC("SDB" S2, "nB") "\2") "=" SFRAC("%s", "%s") "=%s",
             sci_n(fabs(z.mean[0] - z.mean[1]), 0), sci_n(sqrt(z.sx[0] * z.sx[0] / z.n[0] + z.sx[1] * z.sx[1] / z.n[1]), 0), sci_n(fabs(r.stat), 4));
    sci_line("Degrees of freedom=%s+%s-2" FOR_EDX "Degrees of freedom=(%s-1)+(%s-1)", sci_n(z.n[0], -7), sci_n(z.n[1], -7));
    df_line(df, c);
    test_answers("t", fabs(r.stat), df, c, st_pvalue(SD_T, df, 0, fabs(r.stat), ST_NE));
    if(verdict("t", r.stat, c, "difference", "difference between the means"))
        sci_line(FOR_EDX "Size of the effect: the mean of group %s is %s greater", group(z.mean[1] > z.mean[0]), sci_n(fabs(z.mean[0] - z.mean[1]), 0));
    return true;
}

static sci_grid_t const pair_g = { 15, 2, { "First", "Second" }, "nn" };
static bool t_paired(void)
{
    double x[SCI_ROWS], y[SCI_ROWS], m = 0, s = 0;
    int n = pairs(x, y);
    if(n < 0) return half_row();
    if(n < 2) return sci_fail("Not enough values", "2 pairs or more, a row each");
    char t[2][200] = { "", "" };            /* (15 on a line) */
    for(int i = 0; i < n; i++) {
        x[i] = y[i] - x[i];
        char *const u = t[i / 15];
        int o = (int)strlen(u);
        if(fabs(x[i]) < 1e-12) x[i] = 0;
        snprintf(u + o, sizeof t[0] - o, "%s%s", i % 15 ? ", " : "", sci_n(x[i], 0));
    }
    if(!summary(x, n, &m, &s)) return sci_fail("Memory ERROR", "");
    st_test_t r;
    if(!(s > 1e-12 * fabs(m)) || st_t1(0, m, s, n, ST_NE, &r)) return sci_fail("Can't be worked out", "The differences are all the same: SD 0");
    double c = critical_value(r.stat, -st_quantile(SD_T, r.df, 0, level() / 2));
    sci_line("Null hypothesis: there is no significant difference between the means" FOR_EDX "Null hypothesis: the mean of the differences is zero" FOR_OCR "Null hypothesis: there is no difference between the means");
    sci_line("Differences d: %s", t[0]);
    if(t[1][0]) sci_line("%s", t[1]);
    sci_line("Mean of d=%s, SD of d=%s, n=%d", sci_n(m, 0), sci_n(s, 0), n);
    sci_line("t=" SFRAC("mean of d" S_X "\3n\2", "SD of d") "=" SFRAC("%s" S_X "\3%d\2", "%s") "=%s", sci_n(fabs(m), 0), n, sci_n(s, 0), sci_n(fabs(r.stat), 4));
    sci_line("Degrees of freedom=%d-1", n);
    df_line(r.df, c);
    test_answers("t", fabs(r.stat), r.df, c, r.p);
    if(verdict("t", r.stat, c, "difference", "difference between the means"))
        sci_line(FOR_EDX "Size of the effect: the %s is %s greater on average", m > 0 ? "second" : "first", sci_n(fabs(m), 0));
    return true;
}

static sci_grid_t const cor_g = { 15, 2, { "x", "y" }, "nn" };
static double r_critical(double df, double p) { double t = -st_quantile(SD_T, df, 0, p / 2); return t / sqrt(df + t * t); }
static void direction(double r)
{
    sci_ans_text("Correlation", r > 0 ? "positive" : r < 0 ? "negative" : "none");
}
static bool correlation(void)
{
    double x[SCI_ROWS], y[SCI_ROWS], f[SCI_ROWS], mx, my, sx, sy, r = 0;
    int n = pairs(x, y);
    if(!given_r()) return false;
    if(n < 0) return half_row();
    if(n < 3) return sci_fail("Not enough values", "3 pairs or more, a row each");
    if(!summary(x, n, &mx, &sx) || !summary(y, n, &my, &sy)) return sci_fail("Memory ERROR", "");
    if(!(sx > 0) || !(sy > 0)) return sci_fail("Can't be worked out", "One variable never changes");
    for(int i = 0; i < n; i++) f[i] = 1;
    st_linreg_t g;
    bool line = st_linreg(n, x, y, f, ST_NE, &g) != NULL;          /* (a perfect line: its t is infinite) */
    if(line) { for(int i = 0; i < n; i++) r += (x[i] - mx) * (y[i] - my); r = r > 0 ? 1 : -1; }
    else r = g.r;
    double df = n - 2, c = critical_value(r, r_critical(df, level()));
    sci_line("Null hypothesis: there is no correlation between x and y");
    sci_line("Mean of x=%s, mean of y=%s", sci_n(mx, 0), sci_n(my, 0));
    double k = n - 1;
    sci_line("r=" SFRAC(SUM "(x-" XBAR ")(y-\xc3)", "\3" SUM "(x-" XBAR ")" S2 S_X SUM "(y-\xc3)" S2 "\2") "=" SFRAC("%s", "\3%s" S_X "%s\2") "=%s",
             sci_n(r * k * sx * sy, 0), sci_n(k * sx * sx, 0), sci_n(k * sy * sy, 0), sci_n(r, 4));
    sci_line("Degrees of freedom=%d-2", n);
    df_line(df, c);
    test_answers("r", r, df, c, line ? 0 : g.p);
    direction(r);
    verdict(r < 0 ? "r (without its minus)" : "r", r, c, "correlation", "correlation");
    sci_line("A correlation does not mean that one causes the other");
    return true;
}

/* Spearman's critical values, two-tailed, for n = 4 to 60 pairs at 0.1, 0.05, 0.02 and 0.01, in 1/10000; 0: none. OCR's table (Mathematical Skills Handbook,
   page 66), exact to n = 18 (every order of the ranks counted: tests/v210bio_check.py). One value is ours: for n = 45 at 0.05 it prints 0.2974, next to
   nothing below n = 44 (0.2978), with 0.2913 for n = 46. The tail's series (Best and Roberts, Applied Statistics 24, 1975, AS 89), which gives every other
   value of that column to its 4 figures, has 0.2945 */
static uint16_t const rs_crit[57][4] = {
    { 10000, 0, 0, 0 }, { 9000, 10000, 10000, 0 }, { 8286, 8857, 9429, 10000 }, { 7143, 7857, 8929, 9286 }, { 6429, 7381, 8333, 8810 },
    { 6000, 7000, 7833, 8333 }, { 5636, 6485, 7455, 7939 }, { 5364, 6182, 7091, 7545 }, { 5035, 5874, 6783, 7273 }, { 4835, 5604, 6484, 7033 },
    { 4637, 5385, 6264, 6791 }, { 4464, 5214, 6036, 6536 }, { 4294, 5029, 5824, 6353 }, { 4142, 4877, 5662, 6176 }, { 4014, 4716, 5501, 5996 },
    { 3912, 4596, 5351, 5842 }, { 3805, 4466, 5218, 5699 }, { 3701, 4364, 5091, 5558 }, { 3608, 4252, 4975, 5438 }, { 3528, 4160, 4862, 5316 },
    { 3443, 4070, 4757, 5209 }, { 3369, 3977, 4662, 5108 }, { 3306, 3901, 4571, 5009 }, { 3242, 3828, 4487, 4915 }, { 3180, 3755, 4401, 4828 },
    { 3118, 3685, 4325, 4749 }, { 3063, 3624, 4251, 4670 }, { 3012, 3560, 4185, 4593 }, { 2962, 3504, 4117, 4523 }, { 2914, 3449, 4054, 4455 },
    { 2871, 3396, 3995, 4390 }, { 2829, 3347, 3936, 4328 }, { 2788, 3300, 3882, 4268 }, { 2748, 3253, 3829, 4211 }, { 2710, 3209, 3778, 4155 },
    { 2674, 3168, 3729, 4103 }, { 2640, 3128, 3681, 4051 }, { 2606, 3087, 3636, 4002 }, { 2574, 3051, 3594, 3955 }, { 2543, 3014, 3550, 3908 },
    { 2513, 2978, 3511, 3865 }, { 2484, 2945, 3470, 3822 }, { 2456, 2913, 3433, 3781 }, { 2429, 2880, 3396, 3741 }, { 2403, 2850, 3361, 3702 },
    { 2378, 2820, 3326, 3664 }, { 2353, 2791, 3293, 3628 }, { 2329, 2764, 3260, 3592 }, { 2307, 2736, 3228, 3558 }, { 2284, 2710, 3198, 3524 },
    { 2262, 2685, 3168, 3492 }, { 2242, 2659, 3139, 3460 }, { 2221, 2636, 3111, 3429 }, { 2201, 2612, 3083, 3400 }, { 2181, 2589, 3057, 3370 },
    { 2162, 2567, 3030, 3342 }, { 2144, 2545, 3005, 3314 } };
static uint16_t const rs_001[11] = { 0, 0, 10000, 9762, 9333, 9030, 8727, 8462, 8242, 8022, 7786 };      /* at 0.001, n = 5 to 15 (AQA's) */
static bool rs_critical(int n, double *c)
{
    static double const at[] = { 0.1, 0.05, 0.02, 0.01 };
    double const l = level();
    int i = 0;
    if(n < sci_k(K_RSMIN)) return sci_fail("Too few pairs", "Spearman's rank needs 5 pairs or more" FOR_OCR "Spearman's rank needs 4 pairs or more");
    if(sci_has('K')) { *c = sci_v('K'); return given_r(); }
    if(n > sci_k(K_RSMAX)) return sci_fail("Not in this table", "It goes from 5 to 15 pairs" FOR_EDX "It goes from 5 to 60 pairs" FOR_OCR "It goes from 4 to 60 pairs");
    while(i < 4 && at[i] != l) i++;
    if(i == 4 && l != 0.001) return sci_fail("Not in Spearman's table", "It has 10 %, 5 %, 2 % and 1 %");
    *c = (i < 4 ? rs_crit[n - 4][i] : rs_001[n - 5]) / 1e4;
    return *c > 0 ? true : sci_fail("Too few pairs", "No value is significant at this probability");
}
static bool ranks(double const *v, int n, double *r)       /* the smallest 1 (K_RANK1: the highest); ties share; true: there were ties */
{
    bool tie = false;
    for(int i = 0; i < n; i++) {
        int less = 0, same = 0;
        for(int j = 0; j < n; j++) { less += v[j] < v[i]; same += v[j] == v[i]; }
        r[i] = less + (same + 1) / 2.0;
        if(sci_k(K_RANK1)) r[i] = n + 1 - r[i];
        tie |= same > 1;
    }
    return tie;
}
static bool spearman(void)
{
    double x[SCI_ROWS], y[SCI_ROWS], a[SCI_ROWS], b[SCI_ROWS], s = 0, c;
    int n = pairs(x, y);
    if(n < 0) return half_row();
    if(n < sci_k(K_RSMIN)) return sci_fail("Not enough values", "5 pairs or more, a row each" FOR_OCR "4 pairs or more, a row each");
    bool tx = ranks(x, n, a), ty = ranks(y, n, b);
    if(a[0] == (n + 1) / 2.0 || b[0] == (n + 1) / 2.0) {
        bool fx = true, fy = true;
        for(int i = 1; i < n; i++) { fx &= x[i] == x[0]; fy &= y[i] == y[0]; }
        if(fx || fy) return sci_fail("Can't be worked out", "One variable never changes");
    }
    if(!rs_critical(n, &c)) return false;
    sci_line("Null hypothesis: there is no correlation between x and y");
    sci_line("Rank each variable, the smallest 1%s:" FOR_NEW "Rank each variable, the highest 1%s:", tx || ty ? " (equal values share the mean rank)" : "");
    for(int i = 0; i < n; i++) {
        double d = a[i] - b[i];
        s += d * d;
        sci_line("%s and %s: ranks %s and %s, D=%s, D" S2 "=%s" FOR_OCR "%s and %s: ranks %s and %s, d=%s, d" S2 "=%s", sci_n(x[i], 0), sci_n(y[i], 0), sci_n(a[i], 0), sci_n(b[i], 0), sci_n(d, 0), sci_n(d * d, 0));
    }
    double r = 1 - 6 * s / (n * ((double)n * n - 1));
    sci_line(FOR_AQA "rs=1-" SFRAC("6" SUM "D" S2, "n(n" S2 "-1)") "=1-" SFRAC("6" S_X "%s", "%d" S_X "%d") "=%s"
             FOR_OCR "rs=1-" SFRAC("6" SUM "d" S2, "n(n" S2 "-1)") "=1-" SFRAC("6" S_X "%s", "%d" S_X "%d") "=%s", sci_n(s, 0), n, n * n - 1, sci_n(r, 4));
    sci_line(FOR_EDX "rs=1-" SFRAC("6" SUM "D" S2, "n" S3 "-n") "=1-" SFRAC("6" S_X "%s", "%d-%d") "=%s", sci_n(s, 0), n * n * n, n, sci_n(r, 4));
    sci_line("n=%d pairs, critical value at %s=%s%s", n, lev(), cv(c), sci_has('K') ? " (given)" : "");
    char t[8];
    snprintf(t, sizeof t, "%d", n);
    sci_ans("rs", r, "", 4);
    sci_ans_text("Number of pairs", t);
    sci_ans("Critical value", c, "", sci_has('K') ? SCI_PLAIN : 4);
    direction(r);
    if(sci_k(K_RS4)) r = floor(r * 1e4 + 0.5) / 1e4;
    verdict(r < 0 ? "rs (without its minus)" : "rs", r, c, "correlation", "correlation");
    sci_line("A correlation does not mean that one causes the other");
    return true;
}

static sci_field_t const crit_f[] = {
    { 'T', "Test", NULL, NULL, 0, .opts = "Chi-squared|t-test|Correlation, r|Spearman, rs" FOR_OCR "Chi-squared|t-test|Spearman, rs" },
    { 'd', "Degrees of freedom", NULL, NULL, SF_POS | SF_WHOLE | SF_EXACT, .when = 'T', .on = 3 },
    { 'n', "Number of pairs", NULL, NULL, SF_POS | SF_WHOLE | SF_EXACT, .when = 'T', .on = 12 },
    { 's', "Your value", NULL, NULL, 0, .ph = "(to compare)" },
    { 'l', LEVEL, NULL, NULL, 0, .opts = LEVELS_ANY },
};
static bool critical(void)
{
    int t = sci_opt('T');
    if(t == 2) t += (int)sci_k(K_NO_R);
    static char const *const sym[] = { CHI2, "t", "r", "rs" };
    double c, df = sci_v('d'), s = sci_v('s');
    if(t < 2 ? !sci_has('d') : !sci_has('n')) return sci_fail("Not enough values", t < 2 ? "Fill in the degrees of freedom" : "Fill in the number of pairs");
    if(t < 2 && df > 1000) return sci_fail("Degrees of freedom", "Up to 1000 here");
    if(t == 0 && s < 0) return sci_fail("Your value", "Chi-squared is never negative");
    if(t > 1 && fabs(s) > 1) return sci_fail("Your value", "A correlation coefficient is from -1 to 1");
    if(t == 2) { df = sci_v('n') - 2; if(df < 1) return sci_fail("Too few pairs", "3 pairs or more"); }
    if(t == 3) { if(!rs_critical((int)fmin(sci_v('n'), 99), &c)) return false; }
    else c = t == 0 ? st_quantile(SD_CHI2, df, 0, 1 - level()) : t == 1 ? -st_quantile(SD_T, df, 0, level() / 2) : r_critical(df, level());
    if(t == 2) sci_line("Degrees of freedom=pairs-2=%s", sci_n(df, -7));
    sci_line("Critical value at %s: %s", lev(), sci_n(c, 4));
    sci_ans("Critical value", c, "", 4);
    if(!isnan(s)) verdict(sym[t], s, c, t < 2 ? "difference" : "correlation", t < 2 ? "difference" : "correlation");
    return true;
}

static sci_field_t const pval_f[] = {
    { 'S', "P is", NULL, NULL, 0, .opts = "equal to|less than|more than" },
    { 'P', "this value", "P", NULL, SF_GE0 },
    { 'W', "It is about a", NULL, NULL, 0, .opts = "difference|correlation|association" FOR_NEW "difference|correlation" },
    { 'l', "Compare with", NULL, NULL, 0, .opts = LEVELS_ANY },
};
static bool p_value(void)
{
    static char const *const w[] = { "difference", "correlation", "association" }, *const rel[] = { "=", "<", ">" };
    double p = sci_v('P'), l = level();
    int s = sci_opt('S');
    if(isnan(p)) return sci_fail("Not enough values", "Fill in P");
    if(p > 1) return sci_fail("P", "is from 0 to 1 (5 % is 0.05)");
    char const *n = w[sci_opt('W')];
    if((s == 1 && p > l) || (s == 2 && p < l)) return sci_fail("It can't be told", "P could be on either side of that value");
    bool eq = p == l && s == 0, sig = s == 1 || (s == 0 && (eq ? sci_k(K_PEQ) != 0 : p < l));
    sci_line("P%s%s, which is %s %s", rel[s], sci_n(p, 0), eq ? "equal to" : sig ? "less than" : p == l ? "more than" : "greater than", sci_n(l, 0));
    sci_line("There is %s%s probability (%s %%) that the %s is due to chance", s == 0 ? "a " : s == 1 ? "less than " : "more than ", sci_n(p, 0), sci_n(100 * p, 0), n);
    if(s != 1 || p != l) sci_line("This is %s than a %s probability", sig ? "not more" : eq ? "not less" : "more", sci_n(l, 0));
    sci_line(sig ? "The %s is significant: reject the null hypothesis" : "The %s is not significant: accept the null hypothesis", n);
    sci_ans_text("Result", sig ? "significant" : "not significant");
    sci_ans_text("Null hypothesis", sig ? "reject" : "accept");
    return true;
}

//=== Maths in every topic (6) ==============================================================================

static sci_field_t const pc_f[] = {
    { 'a', "Part", "part", NULL, SF_GE0 | SF_EXACT },
    { 'b', "Whole", "whole", NULL, SF_POS | SF_EXACT },
    { 'P', "Percentage", "%", U_GEN, SF_GE0 },
};
static char const *const pc_e[] = { "P=100*a/b", 0 };
static bool percent(void)
{
    if(!sci_solve_eqs()) return false;
    if(sci_v('a') > 0) sci_ans(FOR_EDX "which is 1 in", sci_v('b') / sci_v('a'), "", 3);
    return true;
}

static sci_field_t const chg_f[] = {
    { 'o', "Original value", "original", NULL, SF_POS },
    { 'n', "New value", "new", NULL, SF_GE0 },
    { 'c', "Change", "change", NULL },
    { 'P', "Percentage change", "% change", U_GEN },
    { 'e', "One more every", "time for one", U_SEC, SF_POS | SF_EXACT | SF_IN, .ph = "(% in a year)" },
    { 't', "Years it took", "years", NULL, SF_POS | SF_EXACT | SF_IN, .ph = "(if asked)" },
    { 'y', "Mean % each year", "% each year", U_GEN },
};
static char const *const chg_e[] = { "c=n-o", "P=100*c/o", "n=o*(1+P/100)", "y=P/t", 0 };
static bool change(void)
{
    if(sci_has('P') && sci_v('P') < -100) return sci_fail("Percentage change", "A fall is 100 % at most");
    if(sci_has('e')) {
        double c = 31536000 / sci_v('e');
        if(sci_has('c') || sci_has('n')) return sci_fail("Too many values", "One more every: leave New value and Change empty");
        sci_line("In a year: " SFRAC("365" S_X "24" S_X "60" S_X "60", "%s") "=%s more", sci_n(sci_v('e'), 0), sci_n(c, -7));
        sci_set('c', c);
    }
    if(!sci_solve_eqs()) return false;
    double p = sci_v('P');
    if(p < 0) sci_line("Negative: a decrease of %s %%", sci_n(-p, 0)); else if(p > 0) sci_line("Positive: an increase");
    return true;
}

static sci_field_t const cmp_f[] = {
    { 'a', "Total of A", NULL, NULL, SF_POS },
    { 'p', "% of it", NULL, U_GEN, SF_PCT },
    { 'b', "Total of B", NULL, NULL, SF_POS },
    { 'q', "% of that", NULL, U_GEN, SF_PCT },
    { 'W', "Totals are in", NULL, NULL, 0, .opts = "ones|thousands|millions" },
};
static bool compare(void)
{
    if(!sci_has('a') || !sci_has('p') || !sci_has('b') || !sci_has('q')) return sci_fail("Not enough values", "Both totals and both percentages");
    static double const k[] = { 1, 1e3, 1e6 };
    double m = k[sci_opt('W')], x = sci_v('a') * sci_v('p') / 100 * m, y = sci_v('b') * sci_v('q') / 100 * m;
    char const *w = sci_opt('W') == 0 ? "" : sci_opt('W') == 1 ? S_X "1000" : S_X "1000000";
    sci_line("A: %s" S_X SFRAC("%s", "100") "%s=%s", sci_n(sci_v('a'), -7), sci_n(sci_v('p'), 0), w, sci_n(x, -7));
    sci_line("B: %s" S_X SFRAC("%s", "100") "%s=%s", sci_n(sci_v('b'), -7), sci_n(sci_v('q'), 0), w, sci_n(y, -7));
    sci_line("Difference=%s", sci_n(fabs(x - y), -7));
    sci_ans("In A", x, "", 4);
    sci_ans("In B", y, "", 4);
    sci_ans("Difference", fabs(x - y), "", 3);
    sci_ans_text("More in", fabs(x - y) < 1e-9 * x ? "neither: the same" : x > y ? "A" : "B");
    return true;
}

static sci_field_t const times_f[] = {
    { 'a', "The greater one", "first", NULL, SF_POS | SF_EXACT, .ph = "(or an expression)" },
    { 'b', "The other one", "second", NULL, SF_POS | SF_EXACT },
    { 'x', "First: a % of", "its whole", NULL, SF_POS | SF_EXACT | SF_IN, .ph = "(if not the same)" },
    { 'y', "Second: a % of", "its whole", NULL, SF_POS | SF_EXACT | SF_IN, .ph = "(if not the same)" },
    { 'R', "Times greater (ratio)", "ratio", U_TO1, SF_POS },
};
static char const *const times_e[] = { "R=a/b", 0 };
static bool times(void)
{
    if(sci_has('x') != sci_has('y')) return sci_fail("A value is missing", "Both wholes (9 and 1), or neither");
    if(sci_has('x')) {
        if(!sci_has('a') || !sci_has('b')) return sci_fail("Not enough values", "Fill in both percentages");
        double a = sci_v('a') * sci_v('x') / 100, b = sci_v('b') * sci_v('y') / 100;
        sci_line("First: " SFRAC("%s", "100") S_X "%s=%s", sci_n(sci_v('a'), 0), sci_n(sci_v('x'), 0), sci_n(a, 0));
        sci_line("Second: " SFRAC("%s", "100") S_X "%s=%s", sci_n(sci_v('b'), 0), sci_n(sci_v('y'), 0), sci_n(b, 0));
        sci_line("ratio=" SFRAC("%s", "%s") "=%s", sci_n(a, 0), sci_n(b, 0), sci_n(a / b, 0));
        sci_ans("Times greater (ratio)", a / b, ": 1", 3);
        return true;
    }
    if(!sci_solve_eqs()) return false;
    int s = sci_sf('a') < sci_sf('b') ? sci_sf('a') : sci_sf('b');
    double r = sci_v('R');
    if(s == 2 && fabs(r - strtod(sci_n(r, 2), NULL)) > 1e-9 * r) sci_ans("to 2 s.f., as the data", r, ": 1", 2);
    sci_check("Are both in the same unit, or %% of the same amount?");
    return true;
}
/* many of one thing: seeds of all the plants, sarcomeres in a row */
static sci_unit_t const U_CL[] = { { MU "m", 1e-3, 0 }, { "mm", 1, 0 }, { "nm", 1e-6, 0 }, { "cm", 10, 0 }, { "m", 1e3, 0 }, { 0 } };
static sci_field_t const many_f[] = {
    { 'Q', "Each has a", NULL, NULL, 0, .opts = "mass|length" },
    { 'n', "Number of them", "number", NULL, SF_POS | SF_EXACT },
    { 'e', "Number from each", "number from each", NULL, SF_SOFT | SF_EXACT | SF_POS, .def = 1, .ph = "(seeds of a plant)" },
    { 'm', "Mass of one", "mass of one", U_CM, SF_POS, 1, .when = 'Q', .on = 1 },
    { 'l', "Length of one", "length of one", U_CL, SF_POS, .when = 'Q', .on = 2 },
    { 'P', "% that count", "% that count", U_GEN, SF_SOFT | SF_PCT | SF_EXACT | SF_POS, .def = 100, .ph = "(empty: all)" },
    { 'c', "Each changes by", "% change", U_GEN, SF_SOFT | SF_EXACT, .def = 0, .ph = "(-20: 20 % less)" },
    { 'M', "Total mass", "total mass", U_CM, SF_POS, .when = 'Q', .on = 1 },
    { 'L', "Total length", "total length", U_CL, SF_POS, 1, .when = 'Q', .on = 2 },
};
static char const *const many_e[] = { "Q0:M=n*e*m*P/100*(1+c/100)", "Q1:L=n*e*l*P/100*(1+c/100)", 0 };
static bool many(void)
{
    if(sci_has('c') && sci_v('c') <= -100) return sci_fail("Each changes by", "A fall is less than 100 %");
    return sci_solve_eqs();
}
/* proportional readings, the control's taken away first */
static sci_field_t const prop_f[] = {
    { 'c', "Control's reading", "control", NULL, SF_SOFT | SF_EXACT, .def = 0, .ph = "(empty: 0)" },
    { 'a', "Reading that is known", "known reading", NULL, 0 },
    { 'p', "Its amount or %", "known amount", NULL, 0 },
    { 'x', "The other reading", "other reading", NULL, 0 },
    { 'y', "Amount or % for it", "amount", NULL, 0 },
};
static char const *const prop_e[] = { "y=p*(x-c)/(a-c)", 0 };
static bool proportion(void)
{
    bool none = !sci_has('c');
    if(sci_has('a') && sci_v('a') == (none ? 0 : sci_v('c'))) return sci_fail("Check the values:", "The known reading is the control's");
    if(!sci_solve_eqs()) return false;
    if(none) sci_check("No control was taken away: is there one?");
    return true;
}

static sci_field_t const share_f[] = {
    { 'T', "Total to share", NULL, NULL, SF_POS },
    { 'a', "Part 1 of the ratio", NULL, NULL, SF_POS | SF_EXACT },
    { 'b', "Part 2", NULL, NULL, SF_POS | SF_EXACT },
    { 'c', "Part 3", NULL, NULL, SF_POS | SF_EXACT, .ph = "(none)" },
    { 'd', "Part 4", NULL, NULL, SF_POS | SF_EXACT, .ph = "(none)" },
};
static bool share(void)
{
    if(!sci_has('T') || !sci_has('a') || !sci_has('b')) return sci_fail("Not enough values", "The total and 2 parts or more");
    double s = 0, T = sci_v('T');
    int i = 1;
    for(char const *p = "abcd"; *p; p++) if(sci_has(*p)) s += sci_v(*p);
    sci_line("Parts in all: %s", sci_n(s, -7));
    for(char const *p = "abcd"; *p; p++, i++) if(sci_has(*p)) {
        char t[20];
        snprintf(t, sizeof t, "Share %d", i);
        sci_line("%s=" SFRAC("%s", "%s") S_X "%s=%s", t, sci_n(sci_v(*p), 0), sci_n(s, 0), sci_n(T, -7), sci_n(T * sci_v(*p) / s, 0));
        sci_ans(t, T * sci_v(*p) / s, "", 3);
    }
    return true;
}

static sci_field_t const line_f[] = {
    { 'a', "x of point 1", "x(1)", NULL, SF_EXACT },
    { 'b', "y of point 1", "y(1)", NULL, SF_EXACT },
    { 'd', "x of point 2", "x(2)", NULL, SF_EXACT },
    { 'e', "y of point 2", "y(2)", NULL, SF_EXACT },
    { 'm', "Gradient m (rate)", "m", NULL, SF_EXACT },
    { 'c', "Intercept c", "c", NULL, SF_EXACT },
    { 'x', "x of another point", "x", NULL },
    { 'y', "y of another point", "y", NULL },
};
static char const *const line_e[] = { "m=(e-b)/(d-a)", "c=b-m*a", "y=m*x+c", 0 };
static bool line_calc(void)
{
    if(sci_has('a') && sci_has('d') && sci_v('a') == sci_v('d')) return sci_fail("Check the values:", "The two points have the same x");
    if(sci_has('m') && sci_v('m') == 0 && sci_has('y') && !sci_has('x')) return sci_fail("Can't be worked out", "The line is flat: every x has this y");
    return sci_solve_eqs();
}

/* a bar of a histogram whose classes aren't equally wide (OCR M1.3, Edexcel A.1.3) */
static sci_field_t const bar1_f[] = {
    { 'a', FOR_NEW "Class: from", "from", NULL, SF_EXACT },
    { 'b', "Class: to", "to", NULL, SF_EXACT },
    { 'w', "Class width", "class width", NULL, SF_POS | SF_EXACT },
    { 'f', "Frequency", "frequency", NULL, SF_GE0 | SF_EXACT },
    { 'd', "Frequency density", "frequency density", NULL, SF_GE0 },
};
static char const *const bar1_e[] = { "w=b-a", "d=f/w", 0 };

/* the uncertainty of one measurement: OCR's handbook (page 37) doesn't add up those of several */
static sci_field_t const err_f[] = {
    { 'u', "Uncertainty each time", "uncertainty", NULL, SF_POS },
    { 'n', "Number of readings", "readings", NULL, SF_DEF | SF_EXACT | SF_POS | SF_WHOLE, .def = 1, .say = "Readings counted: %s (a difference has 2)" },
    { 'x', "Value measured", "value", NULL, SF_POS },
    { 'P', "Percentage error", "%", SU_PC, SF_POS, .hi = 100 },
};
static char const *const err_e[] = { "P=100*n*u/x", 0 };

//--- The lists -----------------------------------------------------------------------------------------------------------------

#define UNC_NOTE "Readings: 2 for a difference (start and end), 1 for one reading.|Both values in the same unit.|A ruler with mm marks: " PM "1 mm for a length, or what the question says."

static sci_form_t const mols[] = {
    SCI_FORM("Dilution, Stock", "dilution dilute diluted stock solution distilled water concentration volume make up ppm parts per million percent dilutions undiluted tablespoons make up solution", dil_f, dil_e, .calc = diluted,
        .note = "c(stock)" S_X "V(stock)=c(wanted)" S_X "V(total).|1 g dm" S_3 " is 1000 ppm (parts per million); 1 % is 10 g dm" S_3 "."),
    SCI_FORM("Serial Dilution", "serial dilution dilutions series dilute tenfold tubes calibration concentration step", series_f, series_e, .calc = series, .sync = series_sync,
        .note = "A 1 in 10 (tenfold) dilution is 10, a half (doubling) dilution is 2.|Volume moved on: from each tube to the next."),
    SCI_FORM("Mass in a Solution", "mass solution concentration volume dissolved added antibody increase mg micrograms g dm3", sol_f, sol_e,
        .note = "mass=concentration" S_X "volume.|A change of concentration: type the greater one, then the one before."),
    SCI_FORM("Rate", "rate kg body mass rate reaction initial enzyme uptake growth transpiration photosynthesis respiration per minute hour gram decrease increase mean change day year loss oxygen product week month per metabolic rate per kg body mass" FOR_NEW "oxygen uptake spirometer trace consumption initial rate tangent", rate_f, rate_e, .sync = rate_sync,
        .note = "Fill in the start and the end, or only the change.|The time is changed into the unit of the rate.|A tangent: its rise is the change, its run the time.|A minus: the amount falls."),
    SCI_FORM("Rate=1/Time", "rate time taken reciprocal enzyme starch disappear colour end point 1000 decolourise", inv_f, inv_e, .note = "Some questions use 1000/t: type 1000 in Divide into."),
    SCI_FORM("Temperature, Q\xe5\xd1\xe5\xd0", "q10 temperature coefficient rate enzyme increase 10 degrees", q10_f, q10_e, .calc = q10, .note = "How many times faster for a rise of 10 " DEG ".|The two rates are in the same unit."
            FOR_EDX "Biology A.|Q\xe5\xd1\xe5\xd0=rate at (t+10) " DEG "/rate at t " DEG ": leave both temperatures empty. Fill them in when they are not 10 " DEG " apart.|The two rates are in the same unit."
            FOR_OCR "Q\xe5\xd1\xe5\xd0=R\xe5\xd2/R\xe5\xd1 for a rise of 10 " DEG ": leave both temperatures empty. Fill them in when they are not 10 " DEG " apart.|The two rates are in the same unit."),
    SCI_FORM("pH of a Solution", "ph hydrogen ion concentration acid log enzyme buffer h", ph_f, ph_e, .note = "pH=-log[H\xe5\xcb], [H\xe5\xcb] in mol dm" S_3 ".|Another: to compare two solutions."),
    SCI_FORM("Rf Value", "rf chromatography pigment amino acid spot origin solvent front distance moved" FOR_NEW "solute", rf_f, sci_rf_e, .calc = sci_rf, .note = "Both distances from the origin, to the middle of the spot."),
    SCI_FORM(FOR_NEW "Calibration Line", "calibration curve line colorimeter absorbance transmission unknown concentration best fit read off beetroot permeability", calib_f, calib_e, .calc = calibration, .sync = calib_sync,
        .note = "Read two points from the line you drew, far apart, not two of the measured points.|Then the reading of the sample gives its concentration, or a concentration its reading.|The best line through many points: Statistics, Regression."),
    SCI_FORM(FOR_EDX "Vitamin C, DCPIP", "vitamin c dcpip titration ascorbic acid fruit juice standard decolourise core practical", vitc_f, vitc_e,
        .note = "Biology A.|The same volume of DCPIP each time: it takes the same mass of vitamin C to decolourise it.|So c(juice)" S_X "V(juice)=c(standard)" S_X "V(standard): the less juice is needed, the more vitamin C is in it."),
    SCI_FORM("DNA: % of Bases", "dna base bases percentage adenine thymine cytosine guanine complementary strand pairing nucleotide percentage bases", bases_f, bases_e,
        .note = "A pairs with T, C with G.|In double-stranded DNA A=T and C=G. In one strand they need not be."),
    SCI_FORM("DNA to Amino Acids", "dna number bases gene base pairs mrna codon codons triplet amino acids polypeptide length kilobases intron introns turn helix nucleotides gene length", gene_f, gene_e, .calc = gene,
        .note = "3 bases code for 1 amino acid.|Introns are cut out of the pre-mRNA.|10 base pairs are one turn of the helix, 3.4 nm."),
};
static sci_form_t const cells[] = {
    SCI_FORM("Magnification", "magnification image actual size real microscope length diameter organelle cell photograph drawing ruler uncertainty micrometres electron micrograph image size real size" FOR_NEW "size of real object" FOR_EDX "true length image length", mag_f, mag_e,
        .note = "Measure the image in mm.|Magnification=size of image/actual size.|Uncertainty: that of the ruler, divided by the magnification."
            FOR_NEW "Measure the image in mm.|Magnification=size of image/size of real object.|Uncertainty: that of the ruler, divided by the magnification."),
    SCI_FORM("Scale Bar", "scale bar magnification actual size image microscope photograph electron micrograph" FOR_NEW "size of real object", bar_f, bar_e, .note = "Measure the bar and the image with the same ruler."),
    SCI_FORM("Eyepiece Graticule", "eyepiece graticule stage micrometer divisions calibrate microscope epu units", eye_f, eye_e,
        .note = FOR_EDX "A quick check: one eyepiece division is about 100 " MU "m divided by the magnification of the objective."),
    SCI_FORM("Mitotic Index", "mitotic index mitosis cells dividing root tip squash cell cycle time stage prophase metaphase anaphase length cell cycle" FOR_NEW NOT_ASKED, mit_f, mit_e, .calc = mitotic,
        .note = "The mitotic index is a decimal: mark schemes reject a percentage.|Time in a stage: the same fraction of the cell cycle."
            FOR_NEW "Mitotic index: the cells in mitosis out of all the cells counted, as a % or from 0 to 1.|Time in a stage: the same fraction of the cell cycle."),
    SCI_FORM("Counting Cells", "haemocytometer number bacteria cells per cm3 colonies colony agar plate yeast count dilution factor culture original depth well undiluted", count_f, count_e, .calc = diluted,
        .note = "Dilution factor: 100 for 1 in 100, 10000 for 10\xe5\xcc\xe5\xc4."
            FOR_NEW "Dilution factor: 100 for 1 in 100, 10000 for 10\xe5\xcc\xe5\xc4.|A haemocytometer: the mean count in one square, its side (1, 0.2 or 0.05 mm) and the depth, 0.1 mm.|Colonies: each one grew from one cell (CFU), each clear spot from one virus (PFU)."),
    SCI_FORM("Water Potential", "water potential solute pressure osmosis turgid plasmolysis kpa mpa which way osmosis direction solute potential" FOR_EDX "turgor pressure osmotic potential plasmolysed", wp_f, wp_e, .calc = water, .note = PSI "=" PSI "s+" PSI "p.|Pure water is 0; every solution is negative."
            FOR_EDX "Biology B.|" PSI "=P+" PI_ ": turgor pressure and osmotic potential. Other books call them pressure potential and solute potential.|Plasmolysed, or in a beaker: P=0. Fully turgid in water: " PSI "=0."),
    SCI_FORM("Osmosis: Mass Change" FOR_NEW "Osmosis: % Change", "osmosis percentage change mass potato tissue sucrose solution water potential no change intercept isotonic" FOR_NEW "length" FOR_EDX "osmotic potential", osm_f, NULL, .calc = osmosis, .grid = &osm_g,
        .note = "A row for each solution, the lowest concentration first.|No change: a straight line between the two points either side of 0. A graph drawn by hand may read a little differently."
            FOR_NEW "A row for each solution, the lowest concentration first. Masses or lengths.|No change: a straight line between the two points either side of 0. A graph drawn by hand may read a little differently.", .list = FOR_AQA "Osmosis: % Change"),
    SCI_FORM(FOR_EDX "Tensile Strength", "tensile strength plant fibre fibres force breaking stress cross sectional area mass newton core practical", fibre_f, fibre_e,
        .note = "Biology A.|Tensile strength=force that breaks it/cross-sectional area.|Force=mass" S_X "g. The area of a round fibre is " PI_ S_X "radius" S2 "."),
};
static sci_form_t const exch[] = {
    SCI_FORM("Surface Area: Volume", "surface area to volume ratio cube sphere cylinder cuboid cell organism size sav spherical surface area volume ratio" FOR_EDX "prism", sav_f, sav_e, .sync = sav_sync,
        .note = "A diameter or a radius, not both.|Areas are given: fill in two of surface area, volume and ratio.|The ratio depends on the unit of the lengths: compare in the same unit.|" PI_ ": type 3.14 if the question says so.", .list = "SA:Volume Ratio"),
    SCI_FORM("Circle: Area", "circle area cross-sectional circular diameter radius circumference field of view clear zone inhibition colony artery vessel channel depth well area circle cross sectional area", circ_f, circ_e,
        .note = PI_ ": type 3.14 if the question says so.|An inside width: type the subtraction, eg 4.0-2.2."),
    SCI_FORM(FOR_EDX "Fick's Law", "fick law rate of diffusion gas exchange surface area concentration difference gradient thickness membrane times faster", fick_f, fick_e, .calc = fick,
        .note = "Biology A.|The rate of diffusion is proportional to surface area" S_X "concentration difference/thickness.|Diffusion constant: 1 if the question gives none.|How many times faster: 2 for twice, 0.5 for half."),
    SCI_FORM(FOR_EDX "BMI, Waist-to-Hip", "bmi body mass index waist to hip ratio obesity indicator height weight", bmi_f, bmi_e,
        .note = "Biology A.|BMI=mass in kg/(height in m)" S2 ".|Waist and hip in the same unit: their ratio has none.|Fill in one of the two, or both."),
    SCI_FORM("Cardiac Output", "cardiac output heart rate stroke volume beats per minute blood leaving beat cycle", co_f, co_e, .note = "Time of one beat: from one peak to the next on the graph."),
    SCI_FORM(FOR_AQA "Ejection Fraction", "ejection fraction ef stroke volume ventricle full heart blood pumped percentage change diseased healthy", ef_f, ef_e,
        .note = "EF=stroke volume/volume of the full ventricle.|To compare: the healthy heart, or the one before, goes in the Compared rows."),
    SCI_FORM("Pulmonary Ventilation" FOR_EDX "Minute Ventilation" FOR_OCR "Ventilation Rate", "pulmonary ventilation rate tidal volume breathing breaths spirometer lungs" FOR_EDX "respiratory minute ventilation" FOR_OCR "vital capacity", pv_f, pv_e,
        .list = FOR_AQA "Ventilation Rate", .note = FOR_EDX "Biology A.|Minute ventilation=tidal volume" S_X "breathing rate. Both can be read from a spirometer trace." FOR_OCR "Ventilation rate=tidal volume" S_X "breathing rate.|From a spirometer trace: the tidal volume is the height of a normal breath, the vital capacity the height of the deepest one."),
    SCI_FORM("Potometer, Bubble", "potometer respirometer bubble capillary tube water uptake oxygen transpiration volume distance moved cylinder", tube_f, tube_e, .sync = tube_sync,
        .note = "Volume in the tube=" PI_ S_X "radius" S2 S_X "distance.|A respirometer with KOH: the oxygen taken in."),
};
static sci_form_t const vari[] = {
    SCI_FORM("Index of Diversity" FOR_OCR "Simpson's Index", "index diversity simpson species richness biodiversity habitat number organisms biomass sum" FOR_OCR "index of diversity species evenness", div_f, NULL, .calc = diversity, .grid = &div_g,
        .note = "One row for each species: how many there were.|Use the formula that the question gives. AQA's own is the first."
            FOR_EDX "One row for each species: how many there were.|Edexcel's formula is the first. Use the one that the question gives.|Species richness: the number of species."
            FOR_OCR "One row for each species: how many there were.|OCR's formula is D=1-" SUM "(n/N)" S2 ". Use the one that the question gives.|Species richness: the number of species. Species evenness: how alike their numbers are.",
        SCI_BY(ROWS_26, { 'X', ON_OCR, BY_DEF, 1 })),
    SCI_FORM(FOR_OCR "Genetic Diversity" FOR_EDX "Heterozygosity Index", FOR_NEW "genetic diversity" FOR_OCR "polymorphic gene loci locus proportion alleles" FOR_EDX "heterozygosity index heterozygotes heterozygous population", gdiv_f, gdiv_e, .calc = gdiv, .list = FOR_EDX "Heterozygosity",
        .note = FOR_OCR "The proportion of polymorphic gene loci: those with more than one allele, out of all the loci." FOR_EDX "Biology A.|H=heterozygotes/all the individuals in the population."),
    SCI_FORM("Meiosis: Combinations", "meiosis chromosome chromosomes combinations independent segregation gametes homologous pairs diploid haploid fertilisation random fertilisation", chrom_f, chrom_e, .calc = chromosomes,
        .note = "Without crossing over: 2\xe5\xde different gametes, n the number of pairs.|After random fertilisation: (2\xe5\xde)" S2 ".", .list = "Meiosis, Gametes"),
    SCI_FORM("Mean and SD", "mean standard deviation sd average median mode range sample variation spread error frequency normal distribution", mean_f, NULL, .calc = mean_sd, .grid = &mean_g,
        .note = "Type each value, then EXE.|A value that comes more than once: type it again, or choose Frequencies.|SD is that of a sample (n-1).", SCI_BY(ROWS_26)),
    SCI_FORM("Do SD Bars Overlap?", "standard deviation error bars overlap significant difference means two sd", over_f, NULL, .calc = overlap,
        .note = "Look at what the table or the graph says: " PM "1 SD or " PM "2 SD.|1 SD is given: " PM "2 SD has over 95 % of the data."
            FOR_EDX "Look at what the table or the graph says: " PM "1 SD or " PM "2 SD.|1 SD each way has about 68 % of the data, 1.96 SD has 95 %.", SCI_BY({ 'W', ON_EDX, BY_DEF, 3 }), .list = "SD Bars Overlap?"),
};
static sci_form_t const enrg[] = {
    SCI_FORM(FOR_AQA FOR_EDX "Production: NPP=GPP-R", "net gross primary production productivity npp gpp respiration respiratory losses plant biomass", npp_f, npp_e, .calc = production, .sync = prod_sync, .list = "NPP = GPP - R"),
    SCI_FORM(FOR_AQA "Consumers: N=I-(F+R)", "net production consumer consumers ingested food faeces urine respiration secondary productivity energy animal", cons_f, cons_e, .calc = production, .sync = prod_sync, .list = "N = I - (F + R)"),
    SCI_FORM("Transfer Efficiency" FOR_EDX "Trophic Efficiency", "efficiency energy transfer trophic level percentage biomass food chain transferred lost" FOR_NEW "biomass intake transfer efficiency" FOR_OCR NOT_ASKED, eff_f, eff_e, .note = "Any unit, the same for all: kJ stands for kJ m" S_2 " year" S_1 " too."
            FOR_NEW "Any unit, the same for all: kJ stands for kJ m" S_2 " year" S_1 " too, g for g m" S_2 " year" S_1 ".|What one trophic level passes on, out of what it had or took in.", SCI_BY({ 'X', ON_OCR, BY_DEF, 1 }), .list = FOR_AQA FOR_OCR "Efficiency"),
    SCI_FORM("% of a % of a %", "percentage of percentage energy sunlight transferred faeces tissue chain population deaths times fewer flow rest left over remaining outside cases malaria surviving light percentage light", chain_f, NULL, .calc = chain,
        .note = "Follow the arrows of the diagram: each % in turn.|Times fewer: divide by it. A month's share of a year: divide by 12."),
    SCI_FORM("Respiratory Quotient", "respiratory quotient rq carbon dioxide oxygen respiration substrate", rq_f, rq_e, .calc = rq, .list = "RQ (Respiration)"),
    SCI_FORM("Calorimeter: Energy", "calorimeter calorimetry energy heat released biomass burned combusted water temperature kj per g joules chemical dry mass", cal_f, cal_e, .list = "Calorimeter"),
    SCI_FORM("Total=RatexAreaxTime", "total uptake carbon dioxide forest area hours rate time photosynthesis per m2 second", total_f, total_e, .sync = total_sync, .note = "Minutes and hours are changed into the time of the rate.", .list = "Total Over a Time"),
    SCI_FORM("Light, Inverse Square", "light intensity distance lamp inverse square law photosynthesis", light_f, light_e, .note = "Light intensity is proportional to 1/distance" S2 ".", .list = "Light Intensity"),
};
static sci_form_t const resp[] = {
    SCI_FORM("Speed (Impulse)", "speed distance time nerve impulse transmission conduction velocity reaction move conductance saltatory", speed_f, speed_e),
    SCI_FORM("Refractory Period", "refractory period maximum frequency impulses action potential per second", refr_f, refr_e),
    SCI_FORM("Dose for Body Mass", "dose drug injected body mass mg kg per kilogram rat patient tablet volume inject injected antibody mouse solution concentration", dose_f, dose_e, .sync = dose_sync, .note = "Accuracy has Standard form, if the question asks for it."),
    SCI_FORM(FOR_AQA "How Long ATP Lasts", "atp last lasts how long time used up exercise resynthesised resynthesized concentration rate muscle mmol phosphocreatine atp used", last_f, last_e,
        .note = "time=amount/rate. Per g and per kg are changed into the same unit."),
};
static sci_form_t const gene_l[] = {
    SCI_FORM("Hardy-Weinberg", "hardy weinberg recessive phenotype allele frequency heterozygous homozygous dominant carriers population percentage genotype p2 2pq q2 proportion", hw_f, hw_e, .calc = hardy,
        .note = "p" S2 "+2pq+q" S2 "=1 and p+q=1.|Start from the recessive phenotype: it is q" S2 ".|Only the dominant phenotype is given: q" S2 " is the rest.|Codominant: A and a are the two alleles."),
    SCI_FORM("Allele Frequencies", "allele frequency count genotypes numbers aa gene pool expected codominant observed", allele_f, NULL, .calc = alleles, .note = "When all three genotypes were counted."),
    SCI_FORM(FOR_AQA "Three Alleles, ABO", "three alleles blood group abo frequency population multiple hardy weinberg", abo_f, abo_e),
    SCI_FORM("Genetic Cross", "genetic cross monohybrid dihybrid punnett ratio phenotype genotype offspring probability codominant heterozygous test diagram lethal survive die embryo expected epistasis square epistatic" FOR_EDX "incomplete dominance", cross_f, NULL, .calc = cross,
        .note = "A and B stand for any dominant alleles, a and b for the recessive ones.|Only genes that are not linked. Linked genes are not worked out here.|One gene hides other (epistasis): read which genotype it is that hides the first gene's colour.|A genotype that dies before birth: Offspring that live."
            FOR_NEW "A and B stand for any dominant alleles, a and b for the recessive ones.|Only genes that are not linked. On the same chromosome: Linked Genes.|Codominant alleles, incomplete dominance: neither is dominant, so Aa has a phenotype of its own.|One gene hides other (epistasis): read which genotype it is that hides the first gene's colour.|A genotype that dies before birth: Offspring that live."),
    SCI_FORM(FOR_NEW "Linked Genes", "autosomal linkage linked genes same chromosome crossing over recombinants recombinant frequency percentage dihybrid test cross ratio parental", link_f, link_e, .calc = linked,
        .note = "Two genes on the same chromosome (not a sex chromosome). Each parent: the alleles on its two chromosomes.|Recombinants: the offspring with a new combination. Their % is recombinants/all offspring, from a test cross.|A and B are dominant."),
    SCI_FORM("Sex-Linked Cross", "sex linked linkage x chromosome cross haemophilia colour blind carrier mother father son daughter codominant epistasis diagram genotype phenotype cat tortoiseshell offspring", sex_f, NULL, .calc = sexlink,
        .note = "X(A) is an X chromosome with the dominant allele, X(a) with the recessive.|Of all children: sons and daughters together.|Two colours: codominant, A one and a the other. A second gene that stops the colour: F."),
    SCI_FORM("Blood Group Cross", "blood group abo rhesus cross probability child son daughter ia ib io codominant", blood_f, NULL, .calc = blood),
    SCI_FORM("Probability: Multiply", "probability chance independent and son daughter genetic multiply both events", prob_f, NULL, .calc = probability, .list = "Probability: Both"),
    SCI_FORM("Mark and Recapture" FOR_EDX "Lincoln Index", "mark release recapture population size estimate marked sample second caught lincoln" FOR_OCR "capture" FOR_EDX "capture index", mrr_f, mrr_e, .calc = recapture,
        .note = FOR_EDX "S\xe5\xd1: all that were caught and marked the first time.|S\xe5\xd2: all that were caught the second time, the marked ones too.|R: the marked ones among those."),
    SCI_FORM("Quadrats, Density", "quadrat quadrats density population estimate area field view stomata stomatal per mm2 m2 mean number random sampling transect percentage cover population density", dens_f, dens_e, .sync = dens_sync,
        .note = "Total counted in all the quadrats, or the mean in each.|Choose the unit of the density first: areas are changed into it."),
    SCI_FORM("Population Growth", "population growth cell divides how many times bacteria divide division doubling generation time cells culture number exponential binary fission amplified cycles least copies doubling time how many times cell divides number divisions", grow_f, grow_e, .calc = doubling,
        .note = "Each division doubles the number: N=N(start)" S_X "2\xe5\xde.|Standard form: Accuracy has it."
            FOR_EDX "Each division doubles the number: Nt=N\xe5\xd0" S_X "2\xe5\xde.|Standard form: Accuracy has it." FOR_OCR "Each division doubles the number: N=N\xe5\xd0" S_X "2\xe5\xde.|Standard form: Accuracy has it."),
    SCI_FORM(FOR_AQA "Generations, x Number", "generation generations each offspring produces female females multiply multiplied factor population flies fifth immigration each generation", gen_f, gen_e, .calc = generations,
        .note = "The first generation is the number at the start.|Half the offspring are female: 1/2 in Fraction that breed.", .list = "Generations"),
    SCI_FORM(FOR_AQA FOR_EDX "Growth Rate Constant", "exponential growth rate constant k ln log bacteria yeast microorganism day week" FOR_EDX "generation time doubling absorbance culture", kgrow_f, kgrow_e, .calc = kgrow, .sync = kgrow_sync, .note = "The constant and the time count in the same unit: 0.097 per day needs days."
            FOR_EDX "Biology B.|k is the number of generations in an hour (or the unit of time you choose): k=(log\xe5\xd1\xe5\xd0Nt-log\xe5\xd1\xe5\xd0N\xe5\xd0)/(0.301" S_X "t).|Generation time: T=1/k.|Take both values from the straight part of the log graph.", .list = "Growth Rate"),
    SCI_FORM("Log Scale", "log scale logarithmic log10 number cells bacteria graph axis tumour percentage maximum antilog 10x logarithmic scale", logs_f, logs_e, .note = "A reading of 9 on a log\xe5\xd1\xe5\xd0 scale is 10\xe5\xc9."),
};
static sci_form_t const gtech[] = {
    SCI_FORM("PCR: Copies of DNA", "pcr polymerase chain reaction amplified amplify amplification cycles cycle copies dna molecules base pairs str doubling", pcr_f, pcr_e, .calc = doubling,
        .note = "Each cycle doubles the DNA: copies=start" S_X "2\xe5\xde.|Choose Standard form in Accuracy if the question asks for it."),
    SCI_FORM("Restriction Fragments", "restriction endonuclease enzyme fragments cut cuts sites recognition plasmid circular linear dna gel vntr probe electrophoresis", cut_f, cut_e,
        .note = "A circle that is cut once is one piece; a line that is cut once is two.", .list = "DNA Fragments"),
};
static sci_form_t const stats[] = {
    SCI_FORM("Which Test?", "which test statistical choose name suitable null hypothesis chi squared student t correlation coefficient degrees freedom", which_f, NULL, .calc = which, SCI_BY({ 'C', NEW, BY_DEF, 1 }, { 'R', NEW, BY_DEF, 2 })),
    SCI_FORM("Chi" S2 ": Ratio" FOR_NEW "Chi-Squared Test", "chi squared chi2 observed expected ratio phenotype 3:1 9:3:3:1 goodness fit significant offspring critical value", chir_f, NULL, .calc = chi_ratio, .grid = &chir_g, .arg = 1,
        .note = "A row for each category.|Observed: the numbers counted, never percentages.|Hardy-Weinberg: work out the expected numbers, then choose expected numbers.", SCI_BY(LEVEL_5)),
    SCI_FORM(FOR_AQA "Chi" S2 ": Table", "chi squared chi2 association contingency table two categories frequencies significant critical value", level_f, NULL, .calc = chi_table, .grid = &chit_g, .arg = 1,
        .note = "Type the counts without the totals."),
    SCI_FORM("t-Test, Unpaired", "t test student unpaired two means difference significant sd critical value groups", tu_f, NULL, .calc = t_unpaired, .grid = &two_g,
        .note = "Two groups of different individuals.|Degrees of freedom: n1+n2-2.|It is two-tailed, as biology's tables are."
            FOR_EDX "Two groups of different individuals.|Degrees of freedom: (n1-1)+(n2-1).|It is two-tailed, as biology's tables are." FOR_OCR "Two groups of different individuals.|Degrees of freedom: nA+nB-2.|It is two-tailed, as biology's tables are.", SCI_BY(LEVEL_5, ROWS_26)),
    SCI_FORM("t-Test, Paired", "t test student paired before after same difference mean significant critical value", level_f, NULL, .calc = t_paired, .grid = &pair_g,
        .note = "Each row: the two values of the same individual.", SCI_BY(LEVEL_5, ROWS_26)),
    SCI_FORM(FOR_AQA FOR_EDX "Correlation, r", "correlation coefficient pearson r relationship variables scatter significant critical value", level_f, NULL, .calc = correlation, .grid = &cor_g,
        .note = "Pearson's r, for a straight-line link between two measurements.", SCI_BY(LEVEL_5, ROWS_26)),
    SCI_FORM("Spearman's Rank", "spearman rank correlation coefficient rs ranked relationship significant critical value", level_f, NULL, .calc = spearman, .grid = &cor_g,
        .note = "5 to 15 pairs.|Equal values share the mean of their ranks." FOR_EDX "5 to 26 pairs.|The highest value is rank 1. Equal values share the mean of their ranks."
            FOR_OCR "4 to 26 pairs.|The highest value is rank 1. Equal values share the mean of their ranks.", SCI_BY(LEVEL_5, ROWS_26)),
    SCI_FORM("Critical Values", "critical value table compare significant degrees freedom chi squared t test correlation spearman", crit_f, NULL, .calc = critical, .arg = 2,
        .note = "When the question gives the value of the test.|t and correlation: two-tailed.", SCI_BY(LEVEL_5)),
    SCI_FORM("What P Means", "p value probability due to chance significant null hypothesis reject accept 0.05", pval_f, NULL, .calc = p_value, .arg = 2, SCI_BY(LEVEL_5)),
};
static sci_form_t const maths[] = {
    SCI_FORM("Percentage", "percentage percent part whole proportion of total frequency cover" FOR_NEW "yield percentage yield actual theoretical" FOR_EDX "risk probability species frequency percentage cover point quadrat acfor germinated", pc_f, pc_e, .calc = percent,
        .note = FOR_OCR "Percentage yield: actual yield/theoretical yield." FOR_EDX "Percentage yield: actual yield/theoretical yield.|Risk: the cases out of all the people.|Species frequency: quadrats with the species out of all the quadrats. Percentage cover: points or squares that hit it out of all."),
    SCI_FORM("Percentage Change", "percentage change difference increase each year per mean decrease original new mass volume growth before after greater surviving mean increase year percentage decrease percentage increase mean increase per year", chg_f, chg_e, .calc = change,
        .note = "The change divided by the original value.|A decrease is a minus: 25 % less is -25.|One new case every 30 s: One more every, for a year of 365 days (31536000 s).|Mean % each year: the whole change shared between the years."),
    SCI_FORM("Compare % of Totals", "compare percentage totals difference number increase between groups herd population proportion surviving", cmp_f, NULL, .calc = compare, .list = "Compare Totals"),
    SCI_FORM("How Many Times", "how many times greater faster bigger larger ratio compare to 1 proportion scale expression times faster times larger", times_f, times_e, .calc = times,
        .note = "Each row takes a whole expression: 63" S_X "23^(-0.27).|Percentages of amounts that are not the same (a control of 9:1): fill in the amounts, 9 and 1."),
    SCI_FORM("Total of Many", "total number each mass seeds plants viable surviving sarcomere sarcomeres myofibril length contraction shortened offspring percentage", many_f, many_e, .calc = many,
        .note = "550 plants, 20000 seeds from each, 0.77 mg a seed, 79 % viable.|34 sarcomeres that each get 20 % shorter: -20 in Each changes by."),
    SCI_FORM("In Proportion", "proportional directly proportion control subtract take away scale reading percentage direct directly proportional", prop_f, prop_e, .calc = proportion,
        .note = "The control's reading is taken away from both, then the amounts are in proportion."),
    SCI_FORM("Share in a Ratio", "ratio share parts volume mixture solvent ethanol water acid", share_f, NULL, .calc = share),
    SCI_FORM("Gradient, y=mx+c", "gradient straight line linear equation intercept calibration curve slope tangent rate read off graph" FOR_NEW "best fit" FOR_EDX "extrapolate predict" FOR_OCR "compensation point", line_f, line_e, .calc = line_calc,
        .note = "Two points give the gradient and the intercept; then an x gives its y, or a y its x.|Is it linear? Work out the gradient of each part and compare."),
    SCI_FORM("Convert a Unit", "convert unit units length area volume mass micrometre nanometre hectare milligram conversion standard form unit conversion", conv_f, conv_e, .note = "Choose the unit you want on the second row with LEFT and RIGHT."),
    SCI_FORM(FOR_NEW "Histogram: Density", "histogram frequency density class width unequal classes bar height", bar1_f, bar1_e,
        .note = "Classes that are not equally wide: the height of a bar is its frequency density, frequency/class width.|The area of a bar is its frequency.|One bar at a time."),
    SCI_FORM(FOR_NEW "Percentage Error", "percentage error uncertainty percentage uncertainty measurement ruler balance reading apparatus burette syringe", err_f, err_e,
        .note = "Uncertainty of one reading: half a division of a scale (a whole one is accepted too), or 1 in the last digit of a display.|A difference (start and end) has 2 readings.|Both values in the same unit."),
    SCI_FORM(FOR_AQA "% Uncertainty", "percentage uncertainty error measurement ruler balance reading apparatus", sci_unc_f, sci_unc_e, .calc = sci_uncertain, .note = UNC_NOTE),
};
static sci_group_t const groups[] = {
    SCI_GROUP("Biological Molecules", mols, .list = "Biomolecules"), SCI_GROUP("Cells", cells), SCI_GROUP("Exchange, Transport", exch, .list = "Exchange"), SCI_GROUP("Variation, Diversity", vari, .list = "Meiosis, Diversity"),
    SCI_GROUP("Energy Transfers", enrg), SCI_GROUP("Nerves and Responses", resp, .list = "Responses, Nerves"), SCI_GROUP("Genetics, Populations", gene_l, .list = "Genes, Populations"), SCI_GROUP("Gene Technology", gtech), SCI_GROUP("Statistical Tests", stats),
    SCI_GROUP("Percentages, Graphs", maths, .list = "Maths Skills"),
};
sci_subject_t const sci_bio = { "Biology", groups, N_(groups), .k = consts };
SCI_KEEP(sci_bio);
