/* V110SEARCH: HOME's search, the rows only HOME lists (homesearch.h) and how each opens. The scores
   and the order are catalog.c's (search_fill); this file is the data and the doors. */
#include "os.h"
#include "homesearch.h"
#include "apps.h"
#include "distmath.h"
#include "stattests.h"
#include "statmath.h"
#include "x_eqx.h"
#include "x_formula.h"
#include "x_freebody.h"
#include "help.h"
#include "catalog.h"
#include "cudb.h"
#include "usblink.h"
#include <stdlib.h>
#include <stdio.h>
#include <string.h>

/* Statistics' own numbers (stat.c): ST_CALC, ST_TEST; C_1VAR, C_REG0 */
#define ST_CALC 0
#define ST_TEST 2
#define C_1VAR 0
#define C_REG0 2

/* Each row: "Name  Where" (the part after two spaces says where it is; a row too wide shows its name
   alone), the words that find it besides its name (whole words, their stems, or the start of a word of
   5 letters or more: catalog.c find_in), and its door. The apps that are not built yet are found by
   their name only: their page says they are coming, and no topic word should lead there. Words are
   AQA's (7357 A-level, 8300 GCSE) as the questions print them. */
hs_row_t const hs_rows[] = {
    /* every HOME app (Exam Mode is not CG100+'s to open) */
    { "Calculate", "calculator arithmetic compute fraction percentage index indices surd standard form", HS_APP, 0, 0, 0 },
    { "Equation", "simultaneous polynomial quadratic cubic quartic roots unknowns", HS_APP, 0, 1, 0 },
    { "Distribution", "probability binomial normal", HS_APP, 0, 2, 0 },
    { "Statistics", "stats data list regression scatter correlation mean median mode average quartile "
      "frequency histogram boxplot cumulative sample", HS_APP, 0, 3, 0 },
    { "Graph&Table", "plot plotting sketch draw function curve trace asymptote", HS_APP, 0, 4, 0 },
    { "Num Ineq", "inequality inequalities", HS_APP, 0, 5, 0 },
    { "Recursion", "recurrence sequence nth term", HS_APP, 0, 6, 0 },
    { "Conic Graphs", "conic conics parabola hyperbola ellipse focus foci directrix eccentricity", HS_APP, 0, 7, 0 },
    { "3D Graph", "3d three dimensional dimensions surface", HS_APP, 0, 8, 0 },
    { "Dyna Graph", "dynamic vary varying family coefficient", HS_APP, 0, 9, 0 },
    { "Spreadsheet", "cell sheet excel", HS_APP, 0, 10, 0 },
    { "Periodic Table", "periodic element elements chemistry atomic atom database", HS_APP, 0, 11, 0 },
    { "Python", "program programs programming code coding script", HS_APP, 0, 12, 0 },
    { "Base-N", "base binary hexadecimal hex octal denary bits twos complement", HS_APP, 0, 13, 0 },
    { "Financial", "finance", HS_APP, 0, 14, 0 },
    { "Geometry", "construct construction constructions compass ruler bisector perpendicular midpoint locus polygon "
      "transformation transformations reflection rotation enlargement translation", HS_APP, 0, 15, 0 },
    { "Prob Sim", "probability simulation dice die coin spinner card marble", HS_APP, 0, 16, 0 },
    { "Memory", "storage backup", HS_APP, 0, 17, 0 },
    { "System", "settings setup version", HS_APP, 0, 18, 0 },
    { "E-CON5", "econ", HS_APP, 0, 20, 0 },

    /* HOME's cells that are not Casio's apps, and the constants' own page */
    { "Physical Constants  CATALOG", "constant physics", HS_DB, 0, 1, 0 },
    { "My files  eActivity", "note document picture photo pdf own revision", HS_DB, 0, 2, 0 },
    { "eActivity", "notes page pages", HS_DB, 0, 2, 0 },
    { "Link", "usb cable flash drive computer", HS_LINK, 0, 0, 0 },

    /* Equation's types: Casio's three, then CG100+'s that no topic row below opens */
    { "Simultaneous  Equation", "linear unknowns", HS_EQN, 0, 0, 0 },
    { "Polynomial  Equation", "quadratic cubic quartic roots", HS_EQN, 0, 1, 0 },
    { "Solver  Equation", "rearrange subject", HS_EQN, 0, 2, 0 },
    { "Simultaneous (Curves)  Equation", "intersection curve meet", HS_XEQ, 0, 1, 0 },
    { "Differential Equation  Equation", "separable separate variables", HS_XEQ, 0, 6, 0 },

    /* Statistics: the tests AQA asks for, and the regression line y = a + bx */
    { "Binomial Test  Statistics", "hypothesis significance critical region", HS_STAT, 0, ST_TEST, SK_BINOM },
    { "1-Sample Z Test  Statistics", "normal mean hypothesis significance", HS_STAT, 0, ST_TEST, SK_Z1 },
    { "Regression  Statistics", "line best fit least squares linear", HS_STAT, 0, ST_CALC, C_REG0 + REG_ABX },

    /* the Formula Solver (Equation > TOOLS): its menu, and the forms no Solve a Question type does (rule 2: the
       SUVAT, projectile, friction, moments, triangle and sector forms are Solve a Question's types, which
       give the working too, so search lists those) */
    { "Formula Solver  Equation TOOLS", "formulas", HS_FMENU, 0, 0, 0 },
    { "Free Body  Formula Solver", "diagram force resolve resolving resultant", HS_FREEBODY, 0, 0, 0 },
    { "Normal: Find x, P, \xe6\x4b or \xe6\x51  Formula Solver", "unknown inverse mean standard deviation",
      HS_FORM, 0, XF_NORMAL1, 0 },
    { "Normal: Find \xe6\x4b and \xe6\x51  Formula Solver", "unknown mean standard deviation", HS_FORM, 0, XF_NORMAL2, 0 },

    /* Calculate > TOOLS forms the topic rows do not open */
    { "R Form  Calculate TOOLS", "rsin rcos harmonic express", HS_CALCF, 0, 2, -1 },
    { "Identity Check  Show That", "identities", HS_CALCF, 0, 2, 1 },
    { "Help  Calculate", "command manual", HS_HELP, 0, 0, 0 },

    /* V110FIN: Financial's calculations (GCSE's compound interest and depreciation too), after every other row */
    { "Compound Interest  Financial", "savings investment invest invested loan mortgage repayment annuity growth decay", HS_FIN, 0, 1, 0 },
    { "Simple Interest  Financial", "savings investment invest invested loan", HS_FIN, 0, 0, 0 },
    { "Amortization  Financial", "amortisation loan mortgage repayment balance", HS_FIN, 0, 3, 0 },
    { "Conversion  Financial", "apr aer effective rate interest", HS_FIN, 0, 4, 0 },
    { "Cost/Sell/Margin  Financial", "cost price sell selling profit margin", HS_FIN, 0, 5, 0 },
    { "Depreciation  Financial", "depreciate depreciates", HS_FIN, 0, 7, 0 },
    { "Days Calculation  Financial", "days between dates date calendar", HS_FIN, 0, 6, 0 },
    { "Cash Flow  Financial", "npv irr net present value payback investment", HS_FIN, 0, 2, 0 },
    { "Bond Calculation  Financial", "bonds yield coupon", HS_FIN, 0, 8, 0 },

    /* catalog.c's topic rows that open their screen from HOME (they say where it is from Calculate) */
    { "Normal  Distribution", "", HS_DIST, HSF_OVERRIDE, D_NORMAL, 0 },
    { "Binomial  Distribution", "", HS_DIST, HSF_OVERRIDE, D_BINOMIAL, 0 },
    { "Discrete  Distribution", "", HS_XDIST, HSF_OVERRIDE, 0, 0 },
    { "Hypothesis Test", "", HS_STAT, HSF_OVERRIDE, ST_TEST, -1 },
    { "Mean, SD, quartiles  1-Variable", "", HS_STAT, HSF_OVERRIDE, ST_CALC, C_1VAR },
    { "1-Variable: frequencies in List 2", "", HS_STAT, HSF_OVERRIDE, ST_CALC, C_1VAR },

    /* V110G3D: 3D Graph's templates (last: a topic's own rows come before them) */
    { "3D Line  3D Graph", "vector", HS_G3D, 0, 0, 0 },
    { "3D Plane  3D Graph", "vector", HS_G3D, 0, 1, 0 },
    { "3D Sphere  3D Graph", "", HS_G3D, 0, 2, 0 },
    { "3D Cylinder  3D Graph", "", HS_G3D, 0, 3, 0 },
    { "3D Cone  3D Graph", "", HS_G3D, 0, 4, 0 },
};
int const hs_nrows = (int)(sizeof hs_rows / sizeof *hs_rows);

int hs_override(char const *label)
{
    for(int i = 0; i < hs_nrows; i++)
        if((hs_rows[i].flags & HSF_OVERRIDE) && !strcmp(hs_rows[i].label, label)) return i;
    return -1;
}

//--- The physical constants (dbconst.c, OS 02.20's order: CODATA 2022) -------------

/* each: its name, then the words that find it besides its name (one string: no table of pointers) */
static char const cdata[] =
    "Speed of light\0c light velocity vacuum\0"
    "Magnetic constant\0mu0 permeability vacuum\0"
    "Electric constant\0epsilon0 permittivity vacuum\0"
    "Impedance of vacuum\0z0\0"
    "Gravitational constant\0g newton\0"
    "Planck constant\0h\0"
    "Reduced Planck constant\0hbar\0"
    "Planck mass\0\0"
    "Planck length\0\0"
    "Planck time\0\0"
    "Elementary charge\0e charge electron proton\0"
    "Magnetic flux quantum\0flux\0"
    "Conductance quantum\0\0"
    "Josephson constant\0\0"
    "Von Klitzing constant\0\0"
    "Bohr magneton\0\0"
    "Nuclear magneton\0\0"
    "Fine-structure constant\0alpha\0"
    "Rydberg constant\0\0"
    "Bohr radius\0\0"
    "Electron mass\0\0"
    "Electron magnetic moment\0\0"
    "Muon mass\0\0"
    "Muon magnetic moment\0\0"
    "Tau mass\0\0"
    "Proton mass\0\0"
    "Proton magnetic moment\0\0"
    "Neutron mass\0\0"
    "Neutron magnetic moment\0\0"
    "Avogadro constant\0na mole\0"
    "Atomic mass constant\0u amu unified\0"
    "Faraday constant\0\0"
    "Molar gas constant\0r gas ideal\0"
    "Boltzmann constant\0k\0"
    "Molar volume of ideal gas\0volume molar\0"
    "Stefan-Boltzmann constant\0sigma radiation\0"
    "Josephson constant (1990)\0\0"
    "Von Klitzing constant (1990)\0\0"
    "Standard gravity\0g gravity acceleration free fall\0";
static char const *cstr(int k) { char const *s = cdata; while(k--) s += strlen(s) + 1; return s; }
char const *hs_const_name(int i) { return i >= 0 && i < HS_NCONST ? cstr(2 * i) : ""; }
char const *hs_const_keys(int i) { return i >= 0 && i < HS_NCONST ? cstr(2 * i + 1) : ""; }

//--- My files: the titles, read once while the search is open --------------------------------------------

static char **ftitle;
static int nfile = -1;
int hs_files(void)
{
    if(nfile < 0) nfile = cudb_search_titles(&ftitle);
    return nfile;
}
char const *hs_file_title(int i) { return i >= 0 && i < nfile && ftitle ? ftitle[i] : ""; }
void hs_files_forget(void)
{
    free(ftitle);                           /* (one block: cudb_search_titles) */
    ftitle = NULL;
    nfile = -1;
}

//--- Words ----------------------------------------------------------------------------------------------

/* AQA's and students' short forms, where the index has the long one (a word is replaced, then searched) */
static struct { char const *w, *to; } const syn[] = {
    { "sd", "standard deviation" }, { "stdev", "standard deviation" }, { "stddev", "standard deviation" },
    { "hcf", "gcd" }, { "gcf", "gcd" }, { "tp", "turning point" }, { "sohcahtoa", "trigonometry" },
    { "pmf", "discrete" }, { "pdf", "pdf" }, { "nth", "nth" },
};
char const *hs_synonym(char const *w)
{
    for(unsigned i = 0; i < sizeof syn / sizeof *syn; i++) if(!strcmp(w, syn[i].w)) return syn[i].to;
    return NULL;
}

//--- Doors ----------------------------------------------------------------------------------------------

static int home_of(bool home) { return home ? HS_HOME : HS_BACK; }

/* A Topic row HOME opens as a screen: its facts, as Calculate's search shows them, over that screen as it
   opens (the app's loop asks hs_card_key before its first key) */
static char const *card[3];
void hs_card_set(char const *l1, char const *l2, char const *l3) { card[0] = l1; card[1] = l2; card[2] = l3; }
int hs_card_key(void)
{
    if(!card[0]) return -1;
    char const *l1 = card[0];
    card[0] = NULL;
    popup_message3(l1, card[1], card[2], NULL);
    return os_key_last;
}

int hs_key(void)
{
    int k = hs_card_key();
    return k < 0 ? key_wait() : k == K_BACK || k == K_HOME ? k : -1;
}

static int hs_open1(int r, void (*behind)(void));
int hs_open(int r, void (*behind)(void))
{
    int v = hs_open1(r, behind);
    card[0] = NULL;
    return v;
}
static int hs_open1(int r, void (*behind)(void))
{
    if(r < 0 || r >= hs_nrows) return HS_BACK;
    hs_row_t const *h = &hs_rows[r];
    switch(h->kind) {
    case HS_APP: return home_open_app(h->a);
    case HS_DIST: dist_preset(h->a); return home_open_app(2);
    case HS_XDIST: return home_of(xq_dist(h->a, behind));
    case HS_STAT: stat_preset(h->a, h->b); return home_open_app(3);
    case HS_EQN: eq_preset(h->a); return home_open_app(1);
    case HS_XEQ: return home_of(xq_run(h->a, behind));
    case HS_FORM: return home_of(x_formula_form(h->a));
    case HS_FMENU: return home_of(x_formula_menu(behind));
    case HS_FREEBODY: {
        void xfb_load(void), xfb_save(void);
        xfb_load();
        bool home = x_freebody();
        xfb_save();
        return home_of(home);
    }
    case HS_DB: {
        if(h->a == 1) return hs_open_const(-1);
        int e = home_eact ? home_eact() : -1;                /* (its add-in, or My files without it) */
        if(e < HOME_ADDIN) return HS_BACK;
        catalog_home_exit = e;              /* (HOME_ADDIN + n: home.c returns it as it is) */
        return HS_HOME;
    }
    case HS_LINK: link_run(); return home_of(os_key_last == K_HOME);
    case HS_G3D: g3_preset(h->a); return home_open_app(8);
    case HS_FIN: fin_preset(h->a); return home_open_app(14);
    case HS_HELP: help_run(); return home_of(os_key_last == K_HOME);
    }
    return HS_BACK;
}

int hs_open_elem(int n) { db_preset(0, n); return home_open_app(11); }
int hs_open_const(int i) { db_preset(1, i); return home_open_app(11); }
int hs_open_file(int i)
{
    if(i < 0 || i >= nfile) return HS_BACK;
    /* (the viewer reads the list again: the title, not the place, names the file) */
    char *t = strdup(hs_file_title(i));
    if(!t) return HS_BACK;
    bool home = cudb_open_title(t);
    free(t);
    hs_files_forget();
    return home_of(home);
}
