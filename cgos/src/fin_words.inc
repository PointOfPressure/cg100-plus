/* CG100+ (V210UNCARD): what Financial has with the + on, in its own (CASIO's) screens: plain words beside the rows, "you pay" and "you get", and in TOOLS
   what they mean, the answer in words and the money year by year. Part of fin.c. With the + off none of it is reached. */

enum { T_YEARS = 4 };                   /* tab, after the OS's four */

/* what a row of the list is about, where CASIO's name doesn't say it and there is room */
static char const *const w_list[FM_MODES] = { [FM_CASH] = "Is it worth it?", [FM_AMT] = "Loan payments", [FM_CNVT] = "Real yearly rate", [FM_COST] = "Profit", [FM_DEPR] = "Losing value" };
/* each calculation's rows in plain words, in the order of its frow_t */
static char const *const w_row[FM_MODES][14] = {
    { "Number of days", "Interest per year", "Start amount", "Interest", "Total amount" },
    { "Number of payments", "Interest per year", "Start amount", "Regular payment", "End amount", "Payments a year", "Interest times a year" },
    { "Interest per year", "Amounts are in", "Value today", "Rate of return", "Time to pay back", "Value at the end" },
    { "From payment", "To payment", "Number of payments", "Interest per year", "Loan amount", "Regular payment", "End amount",
      "Payments a year", "Interest times a year", "Still to pay", "Interest in it", "Loan paid off by it", "Total interest", "Total paid off" },
    { "Times a year", "Real yearly rate", "Advertised rate" },
    { "Cost price", "Selling price", "Profit margin" },
    { "First date", "Second date", "Days to count", "Days between", "Date after", "Date before" },
    { "Years it lasts", "Rate (FP and DB)", "Price when new", "Value at the end", "Which year", "Months in year 1", "Fixed percent",
      "Sum of the digits", "Falling balance", "Loses each year", "That year", "Year after the last" },
    { "Date you buy", "Date it ends", "Paid at the end", "Coupon per year", "Price", "Yearly yield", "Interest so far", "Price with interest" } };
/* ... and what is said of them (TOOLS > Input Descriptions); NULL: the name says it */
static char const *const w_says[FM_MODES][14] = {
    { "How many days the interest is for", "The rate for one year, in %", "The amount the interest is on" },
    { "The years times P/Y. With P/Y=1, the years", "The rate for one year, in %. A minus when something loses value", "What is there at the start. A minus: you pay it, a plus: you get it. [LEFT] changes it",
      "What is paid each time, 0 if nothing is. A minus: you pay it, a plus: you get it. [LEFT] changes it", "What is there at the end, 0 for a loan that is paid off. A minus: you pay it, a plus: you get it. [LEFT] changes it",
      "Payments in a year: 12 if monthly. 1 if there are none and interest is added once a year", "Times a year interest is added. It follows P/Y until you change it" },
    { "The rate to compare with, in %", "The list with the amounts, one for each year. The first is what you pay at the start: a minus", "What it is all worth now. Above 0 it is worth doing",
      "The rate at which it only just pays", "The years until the money is back" },
    { "The first payment to count", "The last payment to count. The balance is what is left after it", "Payments for the whole loan: the years times P/Y", "The rate for one year, in %",
      "What is borrowed. A minus: you pay it, a plus: you get it. [LEFT] changes it", "What is paid each time. A minus: you pay it, a plus: you get it. [LEFT] changes it", "What is still owed when all is paid, 0 if nothing",
      "Payments in a year: 12 if monthly. 1 if there are none and interest is added once a year", "Times a year interest is added. It follows P/Y until you change it" },
    { "Times a year interest is added", "What a year comes to with interest on interest: AER, effective rate", "The rate for one year as it is advertised: APR, nominal rate" },
    { "What it cost to buy or make", "What it is sold for", "The profit as a % of the selling price, not of the cost" },
    { "The month first, then the day", "The month first, then the day", "How many days after or before the first date" },
    { "The years until it is written off", "The % it loses each year. Only FP and DB use it", "What it cost", "What it is still worth when it is written off", "The year the question asks about",
      "Months it is used in the first year: 12 for all of it" },
    { "The month first, then the day", "The month first, then the day", "What is paid back at the end for every 100", "The interest each year for every 100",
      "The price for every 100: a minus, you pay it", "What it earns a year if you keep it to the end, in %" } };
static struct { char const *what, *when, *like; } const w_what[FM_MODES] = {
    { "Interest on the start amount only", "When the question says simple interest.", "1500 at 4.25% for 90 days: n=90, I%=4.25, PV=1500. SI is 15.72" },
    { "Savings or loans, interest on interest", "When the question says compound interest, or something grows or loses the same % every year.", "2000 at 3% a year for 4 years: n=4, I%=3, PV=-2000, P/Y=1. FV is 2251.02" },
    { "Is it worth it? Money in and out", "When the question gives what you pay now and what comes back later, or says NPV or IRR.", "Pay 100, get 60 after a year and 60 after two: -100, 60, 60 in List 1. IRR is 13.07%" },
    { "What each payment of a loan pays off", "When the question asks what is left of a loan, or how much of the payments is interest.", "20000 at 7%, 400 a month: PM2=12 finds what is left after 12 payments" },
    { "Compare rates added at different times", "When the question gives one of APR and AER and asks for the other.", "6.5% added every month: n=12, APR=6.5. EFF is 6.70" },
    { "Cost price, selling price and margin", "When the question gives two of these and asks for the third.", "Bought for 30, sold for 45: Mrg is 33.3" },
    { "Days between dates, or a date later", "When the question gives two dates, or a date and a number of days.", "1 January 2024 to 25 December 2024: 359 days" },
    { "What a thing is worth as it gets old", "When the question asks what a car or a machine is worth after some years.", "12000 new, 2000 after 5 years: SL says it loses 2000 a year" },
    { "What a bond costs and what it earns", "When the question gives a coupon, a price and the day it ends.", "RDV=100, CPN=5, PRC=-96: YLD is what it earns a year" } };

static bool solve(void);
static bool scale(void);
static uint32_t w_typed;                /* the rows typed since the calculation was opened: a 0 there is meant */

/* money that is paid (below 0) or got */
static bool w_signed(int v)
{
    return (v == FV_PV && mode != FM_DEPR && mode != FM_CASH) || v == FV_PMT || (v == FV_FV && mode != FM_DEPR) || v == FV_SI
        || (v >= FV_INT && v <= FV_SPRN) || v == FV_PRC || v == FV_BINT || v == FV_BCST;
}
static bool w_percent(int v) { return v == FV_I || v == FV_IRR || v == FV_EFF || v == FV_APR || v == FV_MRG || v == FV_YLD || v == FV_CPN; }
/* LEFT on an amount: paid or got */
static bool w_turn(void)
{
    frow_t const *r = &modes[mode].row[srow];
    if(!os_extras || r->kind != R_NUM || !w_signed(r->v) || !fin_v[r->v]) return false;
    fin_v[r->v] = -fin_v[r->v];
    done = -1;
    return true;
}

/* grey words at a row's right end, before x1, where they have the room after x0 */
static bool w_grey(int x0, int x1, int y, bool lit, char const *s)
{
    int const w = os_text_raw_width(OSF_NARROW, s);
    if(x1 - w < x0 + 10) return false;
    os_text_raw(FR_X + x1 - w, FR_Y + y + 4, OSF_NARROW, lit ? OS_WHITE : 0x8410, s);
    return true;
}
/* where the row's value ends, drawn from x */
static int w_end(frow_t const *r, int x)
{
    char t[48];
    if(r->kind == R_LIST) return x + 18 * cells(TR(LANG_ID(2590, "List"))) + 36;
    if(r->kind == R_DATE || r->kind == R_DRES) return fin_d[r->v].y ? FR_W : x + 18;        /* (a date fills its row) */
    if(!amount(fin_v[r->v], false, t)) return x + 18 * (int)strlen(t);
    expr_t *e = m2_new(NULL, 0, false);
    if(!e) return FR_W;
    cursor_t c = { e, 0 };
    int w = 0, up, down;
    m2_insert_string(&c, t);
    m2_measure(e, &w, &up, &down);
    m2_free(e);
    return x + w;
}
static void w_beside(int i, int x, int y, bool on)
{
    frow_t const *r = &modes[mode].row[i];
    char const *name = TR(w_row[mode][i]), *way = !w_signed(r->v) || r->kind > R_RES || !fin_v[r->v] ? NULL : TR(fin_v[r->v] < 0 ? "you pay" : "you get");
    int const x0 = w_end(r, x), x1 = on ? at_right(354) : at_right(370);
    bool const turn = on && way && r->kind == R_NUM && i != modes[mode].item[item[mode]].row;                /* (LEFT changes it: the OS's own sign for that) */
    char t[96];
    if(way) {
        snprintf(t, sizeof t, turn ? "%s      %s" : "%s, %s", name, way);
        int const w = os_text_raw_width(OSF_NARROW, way), gap = turn ? 14 : 0;
        bool const all = w_grey(x0, x1, y, on, t);
        if(!all && !(on && w_grey(x0 + gap, x1, y, on, way))) { w_grey(x0, x1, y, on, name); return; }
        if(turn) for(int k = 0; k < 9; k++) { int const c = k < 5 ? k : 8 - k; box(x1 - w - 7 - c, y + 8 + k, x1 - w - 6 - c, y + 8 + k, OS_WHITE); }
        return;
    }
    w_grey(x0, x1, y, on, name);
}

//--- a row that was forgotten -------------------------------------------------------------------------

/* the first row the answer needs that is still 0 and wasn't typed as 0; -1: none */
static int w_missing(void)
{
    frow_t const *r = modes[mode].row;
    int const it = item[mode], want = modes[mode].item[it].row;
#define EMPTY(i) ((i) != want && !fin_v[r[i].v] && !(w_typed >> (i) & 1))
    if(mode == FM_CMPD) {
        if(EMPTY(0)) return 0;
        if(EMPTY(1)) return 1;
        /* money in and money out: finding n or I% takes two of the three */
        int have = 0, first = -1;
        for(int i = 2; i <= 4; i++) {
            if(i == want) continue;
            if(!EMPTY(i)) have++;
            else if(first < 0 || first == 3) first = i;     /* (a regular payment is asked for last) */
        }
        return have >= (want < 2 ? 2 : 1) ? -1 : first;
    }
    static uint16_t const need[FM_MODES] = { [FM_SI] = 7, [FM_CASH] = 0, [FM_AMT] = 0x3b, [FM_CNVT] = 7, [FM_COST] = 7, [FM_DEPR] = 5, [FM_BOND] = 0x38 };
    unsigned m = need[mode];
    if(mode == FM_DEPR && (it == 1 || it == 3)) m |= 2;     /* fixed percent, declining balance: the rate */
    if(mode == FM_DEPR && it == 4) m |= 8;
    if(mode == FM_BOND && it != 1) m &= it == 2 ? 8 : ~0x10u;       /* (the interest so far: the coupon alone) */
    if(mode == FM_DAYS && it) m |= 4;
    for(int i = 0; i < modes[mode].nrow; i++) if((m >> i & 1) && EMPTY(i)) return i;
#undef EMPTY
    return -1;
}
/* Solve and the next tab: a forgotten row is named, once: the same key again takes it as 0. True: go on */
static bool w_ready(void)
{
    int const i = os_extras ? w_missing() : -1;
    if(i < 0) return true;
    char t[80];
    snprintf(t, sizeof t, "%s  %s", modes[mode].row[i].label, TR(w_row[mode][i]));
    popup_message("Fill in this row first:", t, draw_setup);
    w_typed |= 1u << i;
    srow = i;
    return false;
}

//--- TOOLS -----------------------------------------------------------------------------------------------

static void w_describe(void)
{
    fv_row_t row[14];
    memset(row, 0, sizeof row);
    fv_look_t look = { .row = row };
    fv_form_t form = { .look = &look, .nf = 14 };
    for(int i = 0; i < modes[mode].nrow && i < 14; i++) {
        if(!w_says[mode][i]) continue;
        row[look.n].field = (uint8_t)i;
        row[look.n].name = w_row[mode][i];
        row[look.n].sym = modes[mode].row[i].label;
        row[look.n++].says = w_says[mode][i];
    }
    fv_descriptions(&form, srow, draw_setup);
}
static bool w_about(int m, void (*behind)(void))
{
    fv_look_t const look = { .what = w_what[m].what, .when = w_what[m].when, .like = w_what[m].like };
    return fv_what(modes[m].title, &look, behind);
}

/* two places, as money is written; a very large or small one as it is */
static void w_number(double v, int sig, char *t, int size) { if(v) ev_num_text(v, sig, (char)0x87, t, size); else strcpy(t, "0"); }
static void w_money(double v, char *t, int size)
{
    if(fabs(v) >= 1e9 || (v && fabs(v) < 0.005)) { w_number(v, 8, t, size); return; }
    snprintf(t, size, "%s%.2f", v < 0 ? "\x87" : "", fin_round(fabs(v), 2));
    char *p = strstr(t, ".00");
    if(p) *p = 0;
}
static void w_date(fdate_t d, char *t, int size)
{
    char a[8], b[8];
    if(!d.y) { strcpy(t, "0"); return; }
    lang_nth(a, sizeof a, "Wed Thu Fri Sat Sun Mon Tue", (int)(fin_day(d) % 7));
    lang_nth(b, sizeof b, "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec", d.m - 1);
    snprintf(t, size, "%s %d %s %d", a, d.d, b, d.y);
}
/* "End amount: 2251.02, you get" */
static void w_line(int i, char *t, int size)
{
    frow_t const *r = &modes[mode].row[i];
    char v[48];
    bool const date = r->kind == R_DATE || r->kind == R_DRES, sign = !date && w_signed(r->v) && fin_v[r->v] && !(mode == FM_AMT && item[mode] == 0);
    if(date) w_date(fin_d[r->v], v, sizeof v);
    else if(w_percent(r->v) || r->v == FV_n || r->v == FV_DD || r->v == FV_D || r->v == FV_PBP || r->v == FV_J) w_number(fin_v[r->v], 6, v, sizeof v);
    else w_money(w_signed(r->v) ? fabs(fin_v[r->v]) : fin_v[r->v], v, sizeof v);
    snprintf(t, size, "%s: %s%s%s%s", TR(w_row[mode][i]), v, !date && w_percent(r->v) ? "%" : "", sign ? ", " : "", sign ? TR(fin_v[r->v] < 0 ? "you pay" : "you get") : "");
}
static void w_answer(void)
{
    char l[3][120] = { "", "", "" }, a[24], b[24];
    int const it = item[mode];
    w_line(modes[mode].item[it].row, l[0], sizeof l[0]);
    if(mode == FM_CMPD) {
        /* what is left when all that is paid is taken from all that is got */
        double const n = fin_v[FV_n], net = fin_v[FV_PV] + n * fin_v[FV_PMT] + fin_v[FV_FV], py = fin_v[FV_PY];
        w_number(fin_v[FV_I], 6, a, sizeof a);
        w_number(py ? n / py : 0, 4, b, sizeof b);
        snprintf(l[1], sizeof l[1], "At %s%% a year for %s year%s", a, b, !strcmp(b, "1") ? "" : "s");
        w_money(fabs(net), a, sizeof a);
        snprintf(l[2], sizeof l[2], "%s%s%s", TR(net < 0 ? "you pay " : "you get "), a, TR(net < 0 ? " more than you get" : " more than you pay"));
    }
    else if(mode == FM_DAYS) { w_line(0, l[1], sizeof l[1]); w_line(it ? 2 : 1, l[2], sizeof l[2]); }
    else if(mode == FM_DEPR && it < 4) {        /* straight line: year 1, the year asked, what is left over; the others: the year asked */
        int const j = (int)fin_v[FV_J];
        for(int i = 0; i < (it || j < 2 ? 1 : 2); i++) {
            w_money(fin_v[it ? modes[mode].row[modes[mode].item[it].row].v : i ? FV_SLJ : FV_SL1], a, sizeof a);
            snprintf(l[i], sizeof l[i], "Loses in year %d: %s", it || i ? j : 1, a);
        }
        if(it == 0 && fin_v[FV_SLK]) w_line(11, l[2], sizeof l[2]);
    }
    else if(mode == FM_AMT) {
        int const p = (int)fin_v[FV_PM1], z = (int)fin_v[FV_PM2];
        if(it == 0) snprintf(l[1], sizeof l[1], "After payment %d", z);
        else if(it < 3) snprintf(l[1], sizeof l[1], "In payment %d", p);
        else snprintf(l[1], sizeof l[1], "From payment %d to payment %d", p, z);
    }
    popup_tip = true;
    popup_message3(l[0], l[1][0] ? l[1] : NULL, l[2][0] ? l[2] : NULL, draw_setup);
}

//--- the money, year by year ------------------------------------------------------------------------------

static int w_bar;                       /* the bar looked at */
static double w_rate(void) { return pow(1 + fin_v[FV_I] / 100 / fin_v[FV_CY], fin_v[FV_CY] / fin_v[FV_PY]) - 1; }
/* savings: money goes in at the start or at each payment, and none comes out before the end */
static bool w_savings(void)
{
    return mode == FM_CMPD && fin_v[FV_n] >= 1 && fin_v[FV_PV] <= 0 && fin_v[FV_PMT] <= 0 && fin_v[FV_FV] > 0 && w_rate() >= 0;
}
/* after k payments: what there is; what was put in */
static double w_after(double k, double *in)
{
    double i = w_rate(), g = pow(1 + i, k), pv = -fin_v[FV_PV], pmt = -fin_v[FV_PMT];
    *in = pv + k * pmt;
    return pv * g + (i ? pmt * (g - 1) / i * (fin_begin ? 1 + i : 1) : k * pmt);
}
static void w_years_draw(void)
{
    /* a bar a year, or as many as fit with the last at the end */
    double n = fin_v[FV_n], py = fin_v[FV_PY], in, top, years = n / py;
    bool const yearly = years >= 2;
    double const units = yearly ? years : n;
    int const nb = units > 10 ? 10 : (int)ceil(units);
    if(w_bar > nb) w_bar = nb;
    top = w_after(n, &in);
    if(in > top) top = in;
    int const x0 = 10, x1 = at_right(373), y0 = 64, y1 = at_bottom(172), w = (x1 - x0) / (nb + 1);
    char t[64], a[24], b[24];
    os_clear();
    status();
    double const at = units * w_bar / nb, v = w_after(yearly ? at * py : at, &in);
    w_number(at, 4, a, sizeof a);
    w_money(v, b, sizeof b);
    snprintf(t, sizeof t, "After %s %s%s: %s", a, yearly ? "year" : "payment", !strcmp(a, "1") ? "" : "s", b);
    gt_status_prompt(t);
    w_money(in, a, sizeof a);
    w_money(v - in, b, sizeof b);
    box(14, 31, 23, 40, 0x8410);
    int x = 28 + os_text_width(OSF_MENU, "Paid in ");
    put(28, 27, OSF_MENU, OS_BLACK, "Paid in ");
    put(x, 27, OSF_MENU, OS_BLACK, a);
    x += os_text_width(OSF_MENU, a) + 16;
    box(x, 31, x + 9, 40, BLUE);
    put(x + 14, 27, OSF_MENU, OS_BLACK, "Interest ");
    put(x + 14 + os_text_width(OSF_MENU, "Interest "), 27, OSF_MENU, BLUE, b);
    for(int i = 0; i <= nb; i++) {
        double const u = units * i / nb, V = w_after(yearly ? u * py : u, &in);
        int const h = (int)((y1 - y0) * V / top + .5), p = (int)((y1 - y0) * in / top + .5), X = x0 + i * w + 3, E = X + w - 7, M = (X + E) / 2 + 1;
        if(p > 0) box(X, y1 - p, E, y1 - 1, 0x8410);
        if(h > p) box(X, y1 - h, E, y1 - p - 1, BLUE);
        w_number(u, 3, t, sizeof t);
        if(i == w_bar) box(X, y1 + 2, E, y1 + 15, OS_BLACK);        /* (as a cell of Table is lit) */
        put(M - os_text_width(OSF_SMALL, t) / 2, y1 + 4, OSF_SMALL, i == w_bar ? OS_WHITE : OS_BLACK, t);
        snprintf(t, sizeof t, "%.0f", fin_round(V, 0));
        if(V < 1e6 && (nb <= 6 || i == w_bar) && os_text_width(OSF_SMALL, t) <= w) put(M - os_text_width(OSF_SMALL, t) / 2, y1 - h - 13, OSF_SMALL, OS_BLACK, t);
    }
    box(x0, y1, x1, y1, OS_BLACK);
    tabs3("Setup", "Year by Year");
}
static void w_years_tab(void)
{
    while(!go_home && tab == T_YEARS) {
        w_years_draw();
        dupdate();
        int const k = key_wait();
        if(k == K_SHIFT || k == K_ALPHA) { keypad_type(&(cursor_t){ NULL, 0 }, k); continue; }
        keypad_mod_clear();
        if(k == K_HOME) go_home = true;
        else if(k == K_LEFT) { if(w_bar) w_bar--; }
        else if(k == K_RIGHT) w_bar++;                  /* (cut to the last when drawn) */
        else if(k == K_BACK || k == K_PREVTAB) tab = 1;
    }
}
