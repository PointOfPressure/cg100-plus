/* CG100+ Help (UX2): one scrolling page that says, in short plain lines, what
   CG100+ adds to each app and how to type each of its commands. The command
   list is read from the Catalog's help table (tools/mkcatalog.py HELP), so a
   new command shows here without a line of its own.

   Reached from Calculate: TOOLS > CG100+ Help, or SHIFT TOOLS.
   Keys: UP / DOWN a row, PGUP / PGDOWN a page, LEFT / RIGHT the part before /
   after, BACK, AC or EXE close. V1ONB: OK opens the welcome tour (onboard.c). */
#include "os.h"
#include "osfont.h"
#include "catalog.h"
#include "help.h"
#include "onboard.h"
#include "board.h"
#include "eval.h"
#include "readtext.h"
#include <stdlib.h>
#include <string.h>
#include <stdio.h>

extern bopti_image_t img_calc_status, img_calc_status_deg, img_calc_status_gra;

enum { H_BODY, H_HEAD, H_MORE };            /* H_MORE: the rest of a wrapped line (indented) */
typedef struct { char t[84]; uint8_t style; uint16_t from; } hline_t;      /* from: which of the page's lines it is a row of */
static hline_t *rows;
static int nrows, cap, from, top;

#define TOP    27
#define PITCH  (rt_smooth() ? rt_high() : 19)
#define LEFT_X 4
#define INDENT 14
#define MAXW   (FR_W - 12)

static void push(char const *t, int style)
{
    if(nrows == cap) {
        int c = cap ? 2 * cap : 128;
        hline_t *p = realloc(rows, c * sizeof *p);
        if(!p) return;
        rows = p;
        cap = c;
    }
    snprintf(rows[nrows].t, sizeof rows[nrows].t, "%s", t);
    rows[nrows].from = (uint16_t)from;
    rows[nrows++].style = (uint8_t)style;
}

/* a line of words, cut where the screen ends; the rest goes on indented rows */
static void add(char const *s, int style)
{
    s = TR(s);
    from++;
    char buf[84] = "";
    int n = 0, first = 1;
    while(*s) {
        int w = 0;
        while(s[w] && s[w] != ' ') w++;
        char try_[84];
        if(n + w + 1 >= (int)sizeof try_) w = sizeof try_ - n - 2;
        memcpy(try_, buf, n);
        if(n) try_[n] = ' ';
        memcpy(try_ + n + (n ? 1 : 0), s, w);
        try_[n + (n ? 1 : 0) + w] = 0;
        int room = MAXW - (style == H_HEAD ? 0 : INDENT) - (first ? 0 : INDENT);
        if(n && rt_width(try_, style == H_HEAD && rt_smooth()) > room) {
            push(buf, first ? style : H_MORE);
            first = 0;
            n = 0;
            buf[0] = 0;
            continue;
        }
        memcpy(buf, try_, sizeof buf);
        n = (int)strlen(buf);
        s += w;
        while(*s == ' ') s++;
    }
    if(n) push(buf, first ? style : H_MORE);
}

/* The page. A line starting with '#' is a part's heading. */
static char const *const help_page[] = {
    "#CG100+ Help",
    "UP and DOWN scroll. LEFT and RIGHT jump to the next part. BACK closes.",
    "OK opens the welcome tour.",          /* V1ONB (onboard.c) */
    "Everything here is extra: Casio's own keys and menus work as they always do.",
    "#Calculate: typing",
    "6 then the fraction key gives 6 over an empty box, as on Casio.",
    "= is SHIFT then the ( key. Letters are ALPHA then a key.",
    "A point or a list is typed in brackets: (3,4).",
    "#Calculate: solving",
    "Type an equation and press EXE: x^2-5x+6=0 gives {2,3}.",
    "It solves for x, or for the one letter in it.",
    "More control: solve( , trigsolve( and simult( in the Catalog.",
    "#Calculate: old lines",
    "UP highlights an old line. LEFT or RIGHT puts the cursor in it.",
    "Change it, press EXE: that line and every line under it are worked out again.",
    "Before EXE, BACK undoes the change. After it, SHIFT BACK does.",
    "UP to a calculation or an answer, then OK or EXE: it is copied into the new line. (SETTINGS, Old Calculations: Copy, or Work Out Again as Casio does.)",
    "SHIFT 0 on it: Copy. SHIFT . pastes it in any app.",
    "AC on an empty line asks before it clears the history.",
    "#Calculate: commands",
    "CATALOG > Algebra and CATALOG > Calculus hold CG100+'s commands.",
    "SHIFT CATALOG searches them all: type part of a name or a word like area.",
    "Inside a command's brackets a bar above the tabs says what to type next.",
    "Under an answer with a method, a grey row says TOOLS: Working. FORMAT turns it exact or decimal.",
    "A wrong argument gives Argument ERROR with what was expected.",
    "#Settings: Calculate's and System's",
    "In Calculate, SETTINGS:",
    "Unlimited Integers: whole numbers up to 2700 digits (1000!).",
    "Exact ln and e: answers like ln(2) and e^2 stay exact.",
    "Error Reasons: a line under Math ERROR that says why.",
    "Lowercase Letters: ALPHA letters show as a, b, c. They are the same memories A, B, C.",
    "In System > Display Settings:",
    "Large Text: bigger letters in the lists TOOLS opens, in lists of choices and in OK or Cancel questions, where every row has room. The search, the Catalog and the pages keep their letters.",
    "Smooth Text: notes, result pages with lines to read and this Help in smooth letters. On those pages + and - make the letters bigger or smaller, and TOOLS has Text Size.",     /* V200FONT */
    "Colour-blind Safe: graph colours that stay apart for colour-blind eyes.",     /* V110FILES */
    "Theme > New Theme: your own colours. TOOLS there edits or copies a theme, or says how to share one as a file.",     /* V110MYTHEME */
    "#Graph&Table",
    "Graph tab, TOOLS > Graph Solve: Root, Maximum, Minimum, Intersection, x-Cal and y-Cal show the exact value in blue above Casio's decimals. TOOLS on a result: Show Working.",
    "Trace stops on roots, turning points, intercepts, crossings and asymptotes as it passes them, and names them.",     /* v110trace */
    "Graph Solve > Key Points labels them all at once, for a sketch.",
    "TOOLS > Modify: a slider for each letter in y= (a, b, c). LEFT/RIGHT move it; the words at the top name the transformation.",     /* v110slider */
    "Any relation in x and y can be typed in a row: x\xe5\xc2+y\xe5\xc2=9, xy=4, y\xe5\xc2=x\xe5\xc3-x. The = is SHIFT (. With < or > from CATALOG (or TOOLS > Change Symbol) its region is shaded. Trace and Graph Solve go along the curve.",     /* v110implicit */
    "@EQ",
    "#Equation",
    "TOOLS > Formula Solver: Mechanics, Normal Distribution and Pure forms. Fill in what you know, Execute finds the rest.",
    "Type a letter in a field to get a formula instead of a number.",
    "Mechanics > Free Body: forces on a slope or a pulley, with the diagram and the Working.",
    "#Database",       /* V110LEARN */
    "@BD",              /* V110EDEXCEL: the exam board's line (board.c) */
    "#Statistics and Distribution",
    "A test's result ends with H0, H1 and the conclusion in words.",
    "Distribution > Normal > TOOLS: find x, P, mu or sigma.",
    /* V110FILES: tables to a computer (in this part: a new part would move every part after it for RIGHT) */
    "Lists, Matrix, Spreadsheet and the Table: TOOLS > CSV > Save As puts the table in My files. The computer's installer copies it to Documents.",
    "Database > My files opens a CSV; TOOLS > CSV > Load reads one into the app.",
    "#Every app",                                                   /* V110DAILY */
    "SHIFT BACK undoes the last change in an editor. SHIFT OK redoes it.",
    "On a result, SHIFT 0 then Copy. Then (SHIFT .) pastes it into any app.",
    "On HOME, HOME again lists the apps used last.",
    "#Python",                                                      /* PY129 */
    "It is MicroPython 1.29, newer than Casio's. Scripts written for Casio's Python run as they did.",
    "open() reads and writes your own files. The os module lists, renames and deletes them. CG100+'s and Casio's files are protected.",
    "More to import: statistics, fractions, datetime, time, itertools, json, re, cmath and others. CATALOG lists what each one has.",
    "print(f\"{x:.2f}\") shows x to two decimals.",
    "AC stops a script. After an error, Editor opens at the line it is in.",
    "#The commands",
    "Each is typed as shown. What comes after \"if you like\" can be left out.",
    "@CMD",
    NULL
};

/* body text: one row group per sentence, without its full stop (the menu font's is a wide cell) */
static void body(char const *s)
{
    char part[200];
    while(*s) {
        int n = 0;
        while(s[n] && !(s[n] == '.' && (s[n + 1] == ' ' || !s[n + 1])) && n < (int)sizeof part - 1) n++;
        memcpy(part, s, n);
        part[n] = 0;
        if(n) add(part, H_BODY);
        s += n;
        if(*s == '.') s++;
        while(*s == ' ') s++;
    }
}

static void build(void)
{
    rt_page();
    nrows = from = 0;
    for(int i = 0; help_page[i]; i++) {
        char const *s = help_page[i];
        if(!strcmp(s, "@EQ")) {
            if(help_gt_equations)
                body("Function tab, header, Setup > Type > Equation: type any equation in x and Y, like x^2+Y^2=9 or cos(x)=sin(x), and it is drawn. TOOLS > Solve gives its exact solutions.");
            continue;
        }
        if(!strcmp(s, "@BD")) s = board()->help;
        if(!strcmp(s, "@CMD")) {
            char sig[80], line[160];
            char const *name;
            for(int k = 0; cat_help_command(k, sig, sizeof sig, &name); k++) {
                snprintf(line, sizeof line, "%s%s%s", sig, name ? "  " : "", name ? name : "");
                add(line, H_BODY);
            }
            continue;
        }
        if(*s == '#') { add(s + 1, H_HEAD); continue; }
        body(s);
    }
}

static int shown(void) { return (FR_H - TOP) / PITCH; }
static void draw(void)
{
    rt_page();
    int const shown_ = shown();
    os_clear();
    os_status(ev_angle == ANGLE_DEG ? &img_calc_status_deg : ev_angle == ANGLE_GRA ? &img_calc_status_gra : &img_calc_status);     /* V110FIXES: it said Rad in Degree */
    for(int k = 0, y = TOP; k < nrows - top && page_row(y, PITCH, TOP, TO_PAGE); k++, y += PITCH, page_row_end()) {
        hline_t const *r = &rows[top + k];
        if(r->style == H_HEAD) {
            rt_text(FR_X + LEFT_X, FR_Y + y - !rt_smooth(), 0x001f, r->t, rt_smooth());
            if(k > 0)                           /* a dotted rule over a heading */
                for(int x = LEFT_X; x < FR_W - 8; x += 2) gint_vram[DWIDTH * (FR_Y + y - 2) + FR_X + x] = OS_BLACK;
        }
        else rt_text(FR_X + LEFT_X + INDENT + (r->style == H_MORE ? INDENT : 0), FR_Y + y - !rt_smooth(), OS_BLACK, r->t, false);
    }
    /* the scrollbar, as Calculate's */
    int y0 = 24, y1 = FR_H - 3, track = y1 - y0 + 1;
    if(nrows > shown_) {
        int len = track * shown_ / nrows, t0 = y0 + track * top / nrows;
        if(t0 + len - 1 > y1) t0 = y1 - len + 1;
        y0 = t0; y1 = t0 + len - 1;
    }
    int x = FR_X + LIST_SB_X;          /* V101FIX: flush on the right edge */
    drect(x, FR_Y + y0, x, FR_Y + y1, OS_BLACK);
    drect(x - 1, FR_Y + y0 + 1, x - 1, FR_Y + y1 - 1, OS_BLACK);
    drect(x + 1, FR_Y + y0 + 1, x + 1, FR_Y + y1 - 1, OS_BLACK);
    rt_sign();
}

bool help_gt_equations = true;

void help_run(void)
{
    top = 0;
    build();
    if(!nrows) return;
    key_wait_release();
    while(1) {
        int const page = shown(), max = nrows > page ? nrows - page : 0;
        if(top > max) top = max;
        if(top < 0) top = 0;
        draw();
        dupdate();
        int k = key_wait();
        int const from = rows[top].from;
        if(rt_tools(k, draw)) {                 /* V200FONT: other letters: the line at the top stays there */
            int const at = rt_hold(top ? from : -1);
            build();
            for(top = 0; top < nrows - 1 && rows[top].from < at; top++) ;
        }
        else if(k == K_UP) top--;
        else if(k == K_DOWN) top++;
        else if(k == K_PGUP || k == K_PGDOWN) { top += k == K_PGUP ? 1 - page : page - 1; page_on(k, top, max + 1); }     /* V200HOLD */
        else if(k == K_RIGHT) {
            for(int i = top + 1; i < nrows; i++) if(rows[i].style == H_HEAD) { top = i; break; }
        }
        else if(k == K_LEFT) {
            for(int i = top - 1; i >= 0; i--) if(rows[i].style == H_HEAD) { top = i; break; }
        }
        else if(k == K_OK) {                    /* V1ONB: the welcome tour, then this page again */
            if(onb_run()) break;
        }
        else if(k == K_BACK || k == K_AC || k == K_EXE || k == K_HOME) break;
    }
    free(rows);
    rows = NULL;
    nrows = cap = 0;
    key_wait_release();
}
