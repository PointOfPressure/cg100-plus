/* V210FORMWORDS: the words of Solve a Question's statistics types (x_look.h). Data only; how to write one: docs/FORMS.md.
   A row is the engine's field number (x_eqx.c's sforms[]), its words, the exam's letter and one sentence */
#include "x_look.h"
#include "x_solve.h"
#include "showme.h"
#define R(f, n, s, y) { f, 0, n, s, y }
#define P(f, n, s, y) { f, FV_PLAIN, n, s, y }
#define M(f, n, s, y) { f, FV_MORE, n, s, y }
#define E(f, n, s, y, e) { f, 0, n, s, y, e }              /* e: what an empty one means */
#define LK(id, what, when, like, ...) static fv_row_t const id##_r[] = { __VA_ARGS__ }; static fv_look_t const id = { what, when, like, LOOK_ROWS(id##_r) };
#define H1 "Less, more or changed, from the question"
#define LEVEL(f) R(f, "Significance level", "", "In per cent: 5 means 5%")

LK(btest_k, "A test of a proportion from how many in a sample.", "For test at the 5% level with a binomial count.", "p was 0.3. Of 20, 11 have it. Has p increased?",
   R(0, "Number in the sample", "n", "How many were looked at"), R(1, "Proportion before", "p", "The value in H0"), R(2, "Alternative hypothesis", "", H1),
   LEVEL(3), R(4, "Number that have it", "x", "How many in the sample do"))

LK(ntest_k, "A test of a mean from a sample of normal values.", "For test whether the mean has changed.", "Mean was 50, SD 6. 36 average 52. Has it increased?",
   R(0, "Mean before", "\xe6\x4b", "The value in H0"), R(1, "Standard deviation", "\xe6\x51", "Of one value"), R(2, "Alternative hypothesis", "", H1),
   LEVEL(3), R(4, "Sample size", "n", "How many were measured"), R(5, "Sample mean", "", "Or give the total instead"), R(6, "Sample total", "", "If it gives the total, not the mean"))

LK(cond_k, "Two events: and, or, given that, independent.", "For P(A and B), given that and Venn questions.", "P(A)=0.6, P(B)=0.5, P(A and B)=0.2. Find P(A given B).",
   R(0, "Probability of A", "P(A)", "Fill in what the question gives"), R(1, "Probability of B", "P(B)", "Empty: found if it can be"),
   R(2, "A and B both", "", "P(A" "\xe6\xc4" "B)"), R(3, "A or B or both", "", "P(A" "\xe6\xc3" "B)"), R(4, "A given B", "", "Of the times B happens, how often A"),
   R(5, "B given A", "", "Of the times A happens, how often B"), R(6, "Independent", "", "Yes if the question says they are"),
   R(7, "Neither A nor B", "", "P(A'" "\xe6\xc4" "B')"), R(8, "P(B) divided by P(A)", "", "2 when P(B)=2P(A)"))

LK(normal_k, "Probabilities and values for a normal curve.", "For heights, masses or times that are normal.", "Mean 170, SD 8. Find P(X>180).",
   E(0, "Mean", "\xe6\x4b", "Empty: found from a known value", "found"), E(1, "Standard deviation", "\xe6\x51", "The square root of the variance. Empty: found", "found"),
   E(2, "From", "", "Lower end. Empty: no lower end", "no end"), E(3, "To", "", "Upper end. Empty: no upper end", "no end"),
   R(4, "Find a value with", "", "The probability is below it or above it"), E(5, "Its probability", "", "Empty: no value to find", "none"),
   E(6, "Known value", "x", "Used to find an empty mean or SD", "none"), R(7, "Known side", "", "Below or above the known value"),
   E(8, "Known probability", "", "The one that goes with that value", "none"), E(9, "Second known value", "x", "To find both mean and SD", "none"),
   R(10, "Second known side", "", "Below or above that value"), E(11, "Second probability", "", "The one that goes with it", "none"), ROW_ACC(12))

LK(bdist_k, "Probabilities for a number of successes in n goes.", "For X~B(n,p): exactly, at most, at least.", "A fair coin is thrown 10 times. P(at least 7 heads)?",
   E(0, "Number of trials", "n", "Empty: found from mean and variance", "found"), E(1, "Probability of success", "p", "Of one go. Empty: found", "found"),
   R(3, "Exactly", "X=", "P(X equals this)"), R(4, "At most", "X" "\x10", "This or fewer"), R(5, "Fewer than", "X<", "Below this"),
   R(6, "At least", "X" "\x12", "This or more"), R(7, "More than", "X>", "Above this"), R(9, "Between: from", "a", "Includes this one"), R(10, "Between: to", "b", "Includes this one"),
   M(11, "Mean given", "", "To find n or p"), M(12, "Variance given", "", "To find n or p. For SD 1.5 type 1.5" SQ),
   M(13, "Same on each of", "", "The same result on this many days"), ROW_ACC(14))

LK(corr_k, "Tests whether two things are correlated.", "For test the correlation coefficient r.", "r=0.62 for 10 pairs. Is there positive correlation at 5%?",
   R(0, "Correlation coefficient", "r", "PMCC, between -1 and 1"), R(1, "Number of pairs", "n", "Empty: the critical value is given"),
   R(2, "Alternative hypothesis", "", "Negative, positive or any correlation"), LEVEL(3), E(4, "Critical value", "", "Empty: from n", "from n"))

LK(ptab_k, "Chances read from a two-way table.", "For pick one at random from a table.", "Rows 9,24 and 11,6. P(row 1)?",
   P(0, "Row 1", "", "Without the total"), P(1, "Row 2", "", "Without the total"), P(2, "Row 3", "", "Without the total"), P(3, "Row 4", "", "Without the total"),
   E(4, "Letter for the row event", "", "Such as G. Empty: A", "A"), E(5, "Which row it is", "", "Empty: 1", "1"), E(6, "Letter for the column event", "", "Such as H. Empty: B", "B"),
   E(7, "Which columns it is", "", "2,3 for two. Empty: 1", "1"), E(8, "Column totals", "", "Only if one person can be in two rows", "added"))

LK(pick_k, "Chances when two or more are picked.", "For both, one of each or at least one.", "6 red and 4 blue. Pick 2 without replacing.",
   R(0, "How many of each kind", "", "Commas: 6,4. Or percentages: 20,80"), E(1, "Number picked", "", "Empty: 2", "2"), R(2, "Put back", "", "Yes also for a very large number"),
   E(3, "Kind asked about", "", "1 is the first in the list", "1st"))

LK(venn3_k, "Two or three sets, and how many in each part.", "For Venn diagrams with numbers.", "30 like tea, 20 coffee, 8 both, 50 people.",
   E(0, "Letters for the sets", "", "Commas: C,D,T. Empty: A,B,C", "A,B,C"), R(1, "Numbers are for", "", "Whole sets, or each region"),
   P(2, "First set", "A", "Its number"), P(3, "Second set", "B", "Its number"), P(4, "Third set", "C", "Its number"), P(5, "First and second", "", "In both"),
   P(6, "First and third", "", "In both"), P(7, "Second and third", "", "In both"), P(8, "All three", "", "In all of them"),
   E(9, "In none", "", "Give this or the total", "found"), E(10, "Total", "", "Empty: 1, for probabilities", "1"),
   M(11, "Independence: first event", "", "The first of the two events it names"), M(12, "Independence: second event", "", "The other event it names"))

LK(data_k, "Mean, SD and outliers, and comparing two groups.", "For statistics from a list or from sums.", "Data 2,4,4,5,7: find the mean and SD.",
   R(0, "Values", "", "Commas between. Or give sums below"), E(1, "How often each", "f", "In the same order. Empty: once", "once each"),
   R(2, "Number of values", "n", "When there is no list"), R(3, "Sum of x", "\xe5\x51x", "As the question gives it"), R(4, "Sum of x squared", "\xe5\x51x" SQ, "As the question gives it"),
   R(5, "Sum of squared differences", "Sxx", "\xe5\x51(x-\xc2)" SQ), E(6, "Mean", "", "Empty: found", "found"), E(7, "Standard deviation", "", "Empty: found", "found"),
   R(8, "Outlier rule", "", "The one the question gives"), E(9, "Lower quartile", "Q1", "If it is given", "from data"), E(10, "Median", "Q2", "If it is given", "from data"),
   E(11, "Upper quartile", "Q3", "If it is given", "from data"), R(12, "Other group's mean", "", "To compare two groups"), R(13, "Other group's SD", "", "To compare two groups"))

LK(form_k, "A model given as a formula with a letter to find.", "For find k, a value later, or a rate.", "T=20+60e^(-kt), T=50 when t=5. Find k.",
   R(0, "Formula", "", "As printed, with its letter k"), R(1, "Known time", "t", "A time and the value then"), R(2, "Value at that time", "", "To find the letter"),
   E(3, "Second time", "", "Only with two letters to find", "if given"), R(4, "Value then", "", "At the second time"), R(5, "Find value at time", "t", "Empty: not asked"),
   R(6, "Find time for value", "", "Empty: not asked"), R(7, "Time to get within", "", "This close to the limit"), R(8, "Find rate at time", "t", "Empty: not asked"), ROW_ACC(9))

LK(lds_k, "Questions about AQA's large data set of cars.", "For Paper 3 questions on the data set.", "Why might a claim about all cars be wrong?",
   R(0, "Question is about", "", "What the question asks"))

fv_look_t const *lk_stat(int t)
{
    if(show_on) return NULL;    /* a Show Me lesson presses the keys of the form as it was (cgos/lessons/forms/) */
    switch(t) {
    case XS_BTEST: return &btest_k; case XS_NTEST: return &ntest_k; case XS_COND: return &cond_k; case XS_NORMAL: return &normal_k; case XS_BDIST: return &bdist_k;
    case XS_CORR: return &corr_k; case XS_P3TABLE: return &ptab_k; case XS_P3PICK: return &pick_k; case XS_P3VENN: return &venn3_k; case XS_P3DATA: return &data_k;
    case XS_P3MODEL: return &form_k; case XS_P3LDS: return &lds_k;
    }
    return NULL;
}
