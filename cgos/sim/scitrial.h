/* The simulator's own subject: SIM_SCITRIAL=1 puts it in Chemistry's place. One of each kind of line that a board can have (src/sci.h, HOW TO ADD A
   BOARD), for tests/sciboardtest.py: what a course sees of it is known there, whatever the real subjects have. Included by sci.c */
enum { TK_G = 1, TK_V, TK_W };
static sci_const_t const trial_k[] = { { TK_G, 0, 10 }, { TK_G, ON_OCR | ON_GOCR, 9.81 }, { TK_V, 0, 24 }, { TK_V, ON_EDX, 24.5 }, { TK_V, ON_GCSE, 25 }, { TK_W, 0, 2 }, { TK_W, ON_EDX, NAN },
    { K_AR(29), ON_OCR, 64 }, { K_AR(17), ON_EDX | ON_OCR, 36 }, { K_LEAST, ON_EDX, 4 }, { K_WHOLE3, ON_OCR, 1 }, { 0 } };

/* a name and its short one, the note, a constant, a unit, a default, a flag, a field's words, a row of one course */
static sci_unit_t const trial_u[] = { { "g", 1, 0 }, { FOR_AQA FOR_OCR "u", 100, 0 }, { FOR_EDX "u" FOR_GCSE "atoms", 200, 0 }, { FOR_EDX "MeV", 300, 0 }, { "lb" FOR_OCR "pound", 450, 0 }, { 0 } };
static sci_field_t const trial_weight_f[] = {
    { 'm', "Mass" FOR_OCR "Mass of the body" FOR_EDX "Mass m", "m" FOR_OCR "M", SU_KG, SF_POS },
    { 'g', "g" FOR_OCR "Field strength", "g", NULL, SF_DEF | SF_EXACT | SF_POS, .k = TK_G, .say = "g used: %s" FOR_EDX "Edexcel's g: %s" },
    { 'W', "Weight", "W", NULL, SF_POS },
    { 'n', FOR_EDX "How many bodies", "n", NULL, SF_DEF | SF_EXACT | SF_POS, .def = 1 },
    { 'T', FOR_EDX "Total weight", "total", NULL, SF_POS },
    { 'k', "Kind", NULL, NULL, 0, .opts = "light|heavy" FOR_OCR "small|large" },
    { 'x', "Extra", "x", NULL, SF_SOFT, .ph = "(empty: 0)" FOR_AQA "(none)" },
};
static char const *const trial_weight_e[] = { "W=m*g", FOR_EDX "T=n*W", 0 };
/* another equation for the same thing, and a line of a calc */
static sci_field_t const trial_gas_f[] = {
    { 'n', "Amount", "n", SU_MOL, SF_POS }, { 'Q', "Molar volume", "molar volume", NULL, SF_DEF | SF_EXACT | SF_POS, .k = TK_V }, { 'V', "Volume", "V", SU_VOL, SF_POS, 1 },
    { 'Z', "Method", .flags = SF_HIDE, .opts = "one|other" },
};
static char const *const trial_gas_e[] = { "V=n*Q" FOR_OCR "V=Q*n", 0 };
static char const *const trial_words[] = { "nobody" FOR_OCR "OCR's cat", FOR_EDX "Edexcel's dog", "a cow" FOR_AQA "AQA's hen" FOR_EDX "a duck" };
static bool trial_gas(void)
{
    sci_line("Words: %s, %s, %s", sci_own(trial_words[0]), sci_own(trial_words[1]), sci_own(trial_words[2]));
    sci_line(FOR_OCR "OCR's line: %s", sci_n(sci_v('n'), 3));
    sci_line("Everybody's line" FOR_EDX FOR_OCR "The line of two");
    sci_check(FOR_AQA "AQA's check");
    if(sci_opt('Z')) sci_line("The other method");
    sci_ans(FOR_OCR "Ar of copper", sci_ar(29), "", 3);
    sci_ans("Ar of chlorine" FOR_EDX "Edexcel's chlorine", sci_ar(17), "", 3);
    sci_ans("g" FOR_OCR "OCR's g", sci_k(TK_G), "", 3);
    if(sci_has('n') && sci_v('n') > 1000) return sci_fail("Too much" FOR_OCR "Too much for OCR", FOR_EDX "Edexcel's reason");
    return sci_solve_eqs();
}
static char const *const trial_page[] = { "#Bonds" FOR_OCR "#OCR's bonds", "C-H\t2900", FOR_AQA "O-H\t3300", FOR_EDX FOR_OCR "C=O\t1700" FOR_OCR "C=O\t1710", 0 };
/* a table: its heads and its rows; units */
static sci_field_t const trial_unit_f[] = { { 'a', "A mass", "a", trial_u, SF_POS }, { 'b', "Another", "b", trial_u, SF_POS, .unit = 1 }, { 'c', "Both", "c", trial_u, SF_POS } };
static char const *const trial_unit_e[] = { "c=a+b", 0 };
/* a value of the row's own, that the calc replaces by one worked out: the working writes that one */
static sci_field_t const trial_set_f[] = { { 'w', "Constant", "w", SU_CONC, SF_DEF | SF_EXACT | SF_POS, .k = TK_W, .say = "w used: %s" }, { 'p', "Its power", "p", NULL, SF_EXACT }, { 'n', "How many", "n", NULL, SF_POS }, { 'z', "Product", "z", NULL, SF_POS } };
static char const *const trial_set_e[] = { "z=n*w", 0 };
static bool trial_set(void) { if(sci_has('p')) sci_set('w', pow(10, sci_v('p'))); return sci_solve_eqs(); }
static sci_field_t const trial_none[] = { { 0 } };
static sci_grid_t const trial_g = { 3, 2, { "x", "y" FOR_OCR "OCR's y" }, "nn", .down = 1 };
static bool trial_table(void)
{
    double t = 0;
    int n = 0;
    for(int r = 0; r < SCI_ROWS; r++) if(!isnan(sci_num(r, 0))) { t += sci_num(r, 0); n++; }
    if(!n) return sci_fail("Fill in a row", NULL);
    sci_ans("Rows" FOR_OCR "Lines", n, "", SCI_PLAIN);
    sci_ans("Sum of x", t, "", SCI_PLAIN);
    return true;
}
static sci_form_t const trial_a[] = {
    SCI_FORM("Trial Weight" FOR_OCR "Weight of a Body, OCR", "zebra mass" FOR_OCR "yellow" FOR_EDX FOR_OCR "walrus", trial_weight_f, trial_weight_e, .list = "Trial W" FOR_OCR "OCR W",
             .note = "Everybody's giraffe.|Second." FOR_OCR "OCR's hippo.", SCI_BY({ 'm', ON_OCR, BY_UNIT, 1 }, { 'k', ON_EDX | ON_OCR, BY_DEF, 1 }, { 'x', ON_EDX, BY_FLIP, SF_WHOLE })),
    SCI_FORM(FOR_AQA "Only AQA", "zebra quokka", trial_gas_f, trial_gas_e, .note = "A lemur of AQA."),
    SCI_FORM("Trial Gas", "zebra gas", trial_gas_f, trial_gas_e, .calc = trial_gas, SCI_BY({ 'Z', ON_OCR, BY_DEF, 1 })),
    SCI_FORM(FOR_EDX FOR_OCR "Not at AQA", "zebra octopus", trial_gas_f, trial_gas_e),
};
static sci_form_t const trial_b[] = { SCI_FORM(FOR_AQA "AQA Alone", "zebra", trial_gas_f, trial_gas_e) };
static sci_form_t const trial_c[] = {
    { .name = "Trial Table" FOR_GCSE "Table at GCSE", .keys = "zebra table", .page = trial_page },
    SCI_FORM("Trial Grid" FOR_GCSE "Grid at GCSE", "zebra grid", trial_none, NULL, .calc = trial_table, .grid = &trial_g, SCI_BY({ '#', ON_EDX, BY_ROWS, 5 }, { '#', ON_OCR, BY_ROWS, 26 })),
    SCI_FORM("Trial Units" FOR_GCSE "Units at GCSE", "zebra units", trial_unit_f, trial_unit_e, SCI_BY({ 'a', ON_EDX, BY_UNIT, 2 })),
    SCI_FORM("Trial Set" FOR_GCSE "Set at GCSE", "zebra set", trial_set_f, trial_set_e, .calc = trial_set),
    SCI_FORM("Trial for Everyone, 1" FOR_GAQA FOR_GEDX FOR_GOCR "GCSE at OCR", "zebra everybody", trial_gas_f, trial_gas_e, .list = "Trial All" FOR_GCSE "All"),
};
static sci_group_t const trial_groups[] = {
    SCI_GROUP("First Topic" FOR_OCR "OCR's Topic", trial_a, .list = "First T." FOR_OCR "OCR's T."), SCI_GROUP("AQA's Topic", trial_b), SCI_GROUP("Last Topic", trial_c) };
static sci_subject_t const sci_trial = { "Chemistry", trial_groups, sizeof trial_groups / sizeof *trial_groups, .k = trial_k };
SCI_KEEP(sci_trial);
