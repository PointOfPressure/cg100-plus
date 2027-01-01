/* V210FORMALL: a tool's rows in the forms' one view (formview.h). What a row is called and what an empty one means is here, by the
   tool's title and the row's label; the rest comes from the tool's own table. The key loop and what is typed stay cs.c's: a value is a
   line of text, typed in its row */
typedef struct { char const *title, *lab, *name, *sym, *says, *none; } csw_t;
static csw_t const cs_words[] = {
    { "Convert a Number", "Bits", "How many bits", "" },
    { "Binary Arithmetic", "A", "First number", "A" }, { "Binary Arithmetic", "B", "Second number", "B" },
    { "Binary Arithmetic", "Do", "Work out", "" }, { "Binary Arithmetic", "Numbers", "Numbers are", "" },
    { "Binary Arithmetic", "Bits", "Bits in the answer", "", "Only if the question says how many: more are lost then", "not given" },
    { "Floating Point", "Do", "Work out", "" }, { "Floating Point", "Number", "Exact value", "" }, { "Floating Point", "Stored As", "Value stored", "" },
    { "Floating Point", "Mantissa Bits", "Bits in the mantissa", "" }, { "Floating Point", "Exponent Bits", "Bits in the exponent", "" },
    { "Fixed Point", "Bits", "Bits in all", "" }, { "Fixed Point", "After Point", "Bits after the point", "" }, { "Fixed Point", "Do", "Work out", "" },
    { "Shifts and Masks", "Places", "How many places", "" },
    { "File Size and Units", "Sample Rate", "Samples in a second", "" }, { "File Size and Units", "Resolution", "Bits for a sample", "" }, { "File Size and Units", "Seconds", "Length in seconds", "" },
    { "File Size and Units", "Width", "Width in pixels", "" }, { "File Size and Units", "Height", "Height in pixels", "" }, { "File Size and Units", "Colour Depth", "Bits for a pixel", "" }, { "File Size and Units", "Colours", "How many colours", "" },
    { "Error Checking", "Received", "Checksum received", "", "To see whether the data arrived as it was sent", "not given" },
    { "Bits, Buses, Opcodes", "Bits", "How many bits", "n" },
    { "Simplify", "Q", "Expression", "Q" }, { "Truth Table", "Q", "Expression", "Q" },
    { "Are They Equal?", "1", "First expression", "" }, { "Are They Equal?", "2", "Second expression", "" },
    { "From a Truth Table", "Q Column", "Column of Q", "", "From the top row to the bottom row: 0110" },
    { "Assembly Language", "Memory", "Memory at the start", "", "100=6,101=7", "none" }, { "Assembly Language", "Registers", "Registers at the start", "", "R0=5,R1=3", "none" }, { "Assembly Language", "Show", "Show values in", "" }, { "Assembly Language", "Numbers", "Numbers are", "" },
    { "Pseudocode", "Inputs", "What the user types", "", "In order, with commas: 5,12,3", "none" },
    { "Recursive Function", "Called With", "Called with", "" }, { "Recursive Function", "Stops at N", "Stops at", "N" },
    { "Recursive Function", "F([ ])", "Value for an empty list", "F([ ])" }, { "Recursive Function", "F(X:XS)", "Value for any other", "F(X:XS)", "X is the first item, XS the rest of the list" },
    { "Recursive Function", "There F", "Value where it stops", "F" }, { "Recursive Function", "F(N)", "Value for any other", "F(N)" },
    { "Search a List", "Find", "Item to find", "" }, { "Search a List", "First Position", "First place is number", "" },
    { "Graphs", "Edges", "Edges", "", "Two nodes and the length: AB4,AC2" }, { "Graphs", "More", "More edges", "", NULL, "none" }, { "Graphs", "Do", "Work out", "" }, { "Graphs", "Start", "Start node", "" }, { "Graphs", "End", "End node", "", NULL, "all of them" },
    { "Trees", "Tree", "Tree is given as", "" }, { "Trees", "Find", "Item to find", "", NULL, "none" },
    { "Reverse Polish", "Do", "Work out", "" }, { "Reverse Polish", "RPN", "In reverse Polish", "", "A comma between the parts: 3,4,+" }, { "Reverse Polish", "Infix", "As it is written", "", "(3+4)*2-5" },
    { "Big-O", "n", "Size of the problem", "n" }, { "Big-O", "Compare with n", "Compared with", "n" },
    { "Hash Table", "Table Size", "Places in the table", "" }, { "Hash Table", "Hash", "Hash function", "" }, { "Hash Table", "Collision", "After a collision", "" }, { "Hash Table", "Find", "Key to find", "", NULL, "none" },
    { "Vectors", "u", "First vector", "u", "Its parts with commas: 3,-1,2" }, { "Vectors", "v", "Second vector", "v", "Its parts with commas: 3,-1,2" },
    { "Vectors", "Scalar", "Number to multiply u by", "", NULL, "none" }, { "Vectors", "Combine: a", "Combined: a in au + bv", "a", NULL, "none" }, { "Vectors", "b", "Combined: b in au + bv", "b", NULL, "none" },
    { "Sets", "A", "First set", "A", "Its members with commas: 1,2,3" }, { "Sets", "B", "Second set", "B", "Its members with commas: 1,2,3" },
    { "State Machine", "Input", "Input to try", "", NULL, "none" }, { "State Machine", "Start State", "Start state", "" }, { "State Machine", "Accepting", "Accepting states", "", "With commas: S1,S2", "none" },
    { "Turing Machine", "Tape", "Symbols on the tape", "" }, { "Turing Machine", "Start State", "Start state", "" }, { "Turing Machine", "Head At", "Head starts at symbol", "" }, { "Turing Machine", "Halts In", "Halting states", "" },
    { "Regular Expression", "Pattern", "Regular expression", "" }, { "Regular Expression", "Strings", "Strings to test", "", "With commas: AD,ABD" },
    { "BNF", "Text", "Text to check", "" }, { "BNF", "Is It a", "Is it a", "" },
    { "IP and Subnet Mask", "Mask/Bits", "Subnet mask, or its bits", "" }, { "IP and Subnet Mask", "Other IP", "Another computer's IP", "", "To see whether both are in the same subnet", "not given" },
    { "Bit Rate", "Baud Rate", "Baud rate", "" }, { "Bit Rate", "Different Signals", "Different signals", "" }, { "Bit Rate", "File Size", "File size", "" }, { "Bit Rate", "Bit Rate", "Bit rate", "" },
    { "Vernam Cipher", "Text Is", "Text is", "" }, { "Vernam Cipher", "Key Is", "Key is", "" }, { "Caesar Cipher", "Do", "Work out", "" }, { "Caesar Cipher", "Key", "Key: places to move", "" },
    { "Compression", "More", "More of the data", "", NULL, "none" }, { "Compression", "Bits for a Value", "Bits for a value", "" }, { "Compression", "Bits for a Run", "Bits for a run's length", "" },
    /* Discrete */
    { "Maximum Flow", "Source", "Source, where it starts", "S", NULL, "finds it" }, { "Maximum Flow", "Sink", "Sink, where it ends", "T", NULL, "finds it" }, { "Maximum Flow", "Node limits", "Most through a node", "", "B=8,C=12", "none" }, { "Maximum Flow", "Pipe shut", "Pipe that is shut", "", "Its two ends: AB", "none" },
    { "Value of a Cut", "Source's side", "Nodes on the source's side", "", "S,A,B" },
    { "Zero-Sum Game", "Opponent plays", "Opponent's strategy", "", "Only if it is known: a column's name", "not given" },
    { "Game as Linear Prog.", "Player of", "Player of", "" },
    { "Expected Pay-off", "Rows' chances", "Rows' probabilities", "", "In order, with commas: 2/7,5/7", "not given" }, { "Expected Pay-off", "Columns'", "Columns' probabilities", "", "In order, with commas: 2/7,5/7", "not given" },
    { "Euler's Formula", "Vertices v", "Vertices", "v", "Two of the three: a number, or with x and y", "finds it" }, { "Euler's Formula", "Edges e", "Edges", "e", "Two of the three: a number, or with x and y", "finds it" }, { "Euler's Formula", "Faces f", "Faces", "f", "The outside is one too", "finds it" },
    { "Kn, Trees, Degrees", "Graph", "What is known", "" }, { "Kn, Trees, Degrees", "Degrees", "Degrees of the vertices", "" }, { "Kn, Trees, Degrees", "n", "Vertices", "n" }, { "Kn, Trees, Degrees", "m", "Vertices on the first side", "m" }, { "Kn, Trees, Degrees", "Edges e", "Edges", "e" },
    { NULL, "P and rules", "Objective, constraints", "" }, { NULL, "With \x12 or ", "Rules with \x12 or = by", "" }, { NULL, "x, y are", "x and y are", "" }, { "Read a Tableau", "Variables", "Variables", "" },
    { "Bin Packing", "Sizes", "Sizes to pack", "" }, { "Bin Packing", "More", "More sizes", "", NULL, "none" }, { "Bin Packing", "Bin holds", "Size of a bin", "" },
    { "Transportation", "Supply (rows)", "Supply of each row", "" }, { "Transportation", "Demand", "Demand of each column", "" },
    { "Dynamic Programming", "Start", "Start node", "", NULL, "finds it" }, { "Dynamic Programming", "End", "End node", "", NULL, "finds it" }, { "Dynamic Programming", "Route", "Route wanted", "" },
    { "Decision Tree", "Best is the", "Best is the", "" },
    { "Spanning Tree", "Must use", "Arcs that must be used", "", "AB,CD", "none" }, { "Spanning Tree", "Not allowed", "Arcs that can't be used", "", "AB,CD", "none" },
    { "Route Inspection", "Ends", "Starts and ends", "" },
    { "Travelling Salesperson", "Delete", "Vertex to delete", "", "For the lower bound" }, { "Travelling Salesperson", "Lower bounds", "Lower bounds found", "", "Only to pick the best of those the question gives", "not given" }, { "Travelling Salesperson", "Upper bounds", "Upper bounds found", "", "Only to pick the best of those the question gives", "not given" },
    { "Dijkstra, Floyd", "Do", "Work out", "" }, { "Dijkstra, Floyd", "End", "End node", "", NULL, "all of them" }, { "Dijkstra, Floyd", "Arcs go", "Arcs go", "" },
    { "Critical Path", "Change activity", "Activity that changes", "", NULL, "none" }, { "Critical Path", "Its new duration", "Its new duration", "" }, { "Critical Path", "Shorten one by", "Shorten one activity by", "", "Says which one, to end soonest", "none" },
    { "Workers, Histogram", "Workers available", "Workers there are", "", NULL, "the fewest" },
    { NULL, "Start", "Start node", "" }, { NULL, "End", "End node", "" }, { NULL, "Finish", "End node", "" }, { NULL, "Typed In", "Typed in", "" }, { NULL, "Binary Is", "Binary is", "" },
};
/* what stands over a tool's lines */
static char const *const cs_heads[][2] = {
    { "Assembly Language", "Instructions" }, { "Pseudocode", "The algorithm, line by line" }, { "State Machine", "From state, input, to state" },
    { "Turing Machine", "State, reads, next state, writes, L or R" }, { "BNF", "Rules" }, { "Map, Filter, Fold", "What is done, in order" },
};
static struct { fv_look_t look; fv_row_t row[CS_NF]; char name[CS_NF][40]; } *cv;
static int cv_col;

/* the text of row r with its signs and bars in the view's letters, its end at r1 and what comes before x0 cut off; its width. x0 < 0: only that */
static int cv_text(char const *s, int x0, int r1, int y, uint16_t c)
{
    int w = 0;
    for(int pass = 0; pass < 2; pass++) {
        int const deep = bars_deep(s, (int)strlen(s));
        int x = pass ? r1 - w : 0, from[8], d = 0;
        if(pass) { m2_clip_x(x0, r1 + 2); if(deep > 1) y += 2 * (deep < 3 ? deep - 1 : 2) - 1; }       /* (capitals: there is room under them) */
        for(char const *p = s; *p; ) {
            unsigned char u = (unsigned char)*p;
            if(u == 1) { if(d < 8) from[d] = x; d++; p++; continue; }
            if(u == 2) {
                p++;
                if(--d < 0) d = 0;
                else if(pass && d < 8) { int const by = y + 1 - 2 * (deep - d); int const a = from[d] < x0 ? x0 : from[d]; if(x > a) eq_bar(a, by, x - 2, by, c); }
                continue;
            }
            char t[CS_VLEN * 2 + 4];
            int k = 0;
            while(*p && (unsigned char)*p > 2 && k < (int)sizeof t - 3) {
                u = (unsigned char)*p++;
                if((u >= 3 && u <= 5) || u == 7) { t[k++] = u == 7 ? '\x7f' : '\xe6'; t[k++] = u == 3 ? '\xd1' : u == 4 ? '\xaa' : u == 5 ? '\xa5' : '\x53'; continue; }
                t[k++] = (char)u;
                if((u >= 0xe5 || u == 0x7f) && *p) t[k++] = *p++;
            }
            t[k] = 0;
            if(pass) wd_raw(x, y, WD_ROW, c, t);
            x += wd_raw_width(WD_ROW, t) + 1;
        }
        if(!pass) w = x;
        else m2_clip_x(-1000, 1000);
        if(x0 < 0) break;
    }
    return w;
}
/* (rows[]: a program's lines are 100 +) */
static int cv_line(int i, int x0, int r1, int y, uint16_t c)
{
    char shown[2 * CS_VLEN + 40];
    char const *v = value(i);
    bool const typing = i == rows[line] && !fresh;
    if(kind_of(i) == CF_BOOL) { cs_bool_show(v, shown, sizeof shown); v = shown; }
    int const w = v[0] ? cv_text(v, x0, r1 - 3 * typing, y, c) : 0;
    if(typing && x0 >= 0) eq_bar(r1 - 1, y - 1, r1, y + 16, c);
    return w + 3 * typing;
}
static int cv_options(int i) { return T->f[i].kind == CF_CHOICE ? opt_count(T->f[i].opts) : T->f[i].kind == CF_SHEET; }
static void cv_option(int i, int k, char *t, int size) { if(T->f[i].kind == CF_SHEET) cs_sheet_text(T->f[i].sheet, t, size); else opt_text(T->f[i].opts, k, t, size); }
static int cv_picked(int i) { return T->f[i].kind == CF_SHEET ? 0 : *choice(i); }
static int cv_usual(int i) { return T->f[i].kind == CF_SHEET ? 0 : atoi(T->f[i].def); }
static char const *cv_none(int i) { (void)i; return NULL; }
static bool cv_idle(int i) { return !visible(i); }
static bool cv_no(int i) { (void)i; return false; }
static int cv_solve(char const *const *put, uint32_t *found, char *why, int size, int *field) { (void)put; (void)why; (void)size; *found = 0; *field = -1; return FV_OK; }
static void cv_page(bool result) { (void)result; status(); }
static bool cv_answer(int i, fio_answer_t *a) { (void)i; (void)a; return false; }
static uint32_t cv_key(void)
{
    uint32_t h = (uint32_t)(line + 1) * 31 + fresh;
    for(uint8_t const *p = (uint8_t const *)S, *e = p + sizeof *S + (has_prog() ? CS_LINES * CS_LLEN : 0); p < e; p++) h = (h ^ *p) * 16777619u;
    return h;
}
static char const *cv_hint(void)
{
    int const r = rows[line];
    if(r < 0 || !T->hint) return NULL;
    int const k = kind_of(r);
    return k == CF_BOOL || k == CF_PROG || (k == CF_WORD && T->words && !has_prog() && !fv_row(&cv->look, r)->says) ? T->hint : NULL;
}
static int cv_lines(void) { return S->np < CS_LINES ? S->np + 1 : CS_LINES; }
static int cv_one(void) { return 1; }
static char const *cv_head(int c)
{
    (void)c;
    for(unsigned i = 0; i < sizeof cs_heads / sizeof *cs_heads; i++) if(!strcmp(cs_heads[i][0], T->title)) return cs_heads[i][1];
    return "";
}
static char const *cv_number(int r) { static char t[8]; snprintf(t, sizeof t, "%d", r + 1); return t; }
static void cv_cell(int r, int c, char *t, int size) { (void)c; snprintf(t, size, "%s", S->p[r]); }
static bool cv_filled(void) { return S->np > 0; }
static void cv_draw_line(int r, int x0, int x1, int y, uint16_t c)
{
    char const *const v = S->p[r];
    bool const typing = rows[line] == 100 + r && !fresh;
    int const w = cv_text(v, -1, 0, 0, 0), end = x0 + w + 3 < x1 ? x0 + w : x1 - 3;
    if(v[0]) cv_text(v, x0, end, y, c);
    if(typing) eq_bar(end + 1, y - 1, end + 2, y + 16, c);
}
static fv_grid_t cv_grid = { .rows = cv_lines, .cols = cv_one, .head = cv_head, .name = cv_number, .cell = cv_cell, .col = &cv_col, .filled = cv_filled, .draw = cv_draw_line };
static fv_form_t cvf = { .options = cv_options, .option = cv_option, .picked = cv_picked, .usual = cv_usual, .unit = cv_none, .given = cv_none, .idle = cv_idle, .carried = cv_no, .solve = cv_solve,
    .page = cv_page, .answer = cv_answer, .key = cv_key, .hint = cv_hint, .line = cv_line };

/* what the rows are called now: some names go with a choice */
static void cv_names(void)
{
    int n = 0;
    for(int i = 0; i < T->nf; i++) {
        if(PROG(T->f[i].kind)) continue;
        fv_row_t *const r = &cv->row[n++];
        char *const t = cv->name[i];
        snprintf(t, sizeof cv->name[i], "%s", label_of(i));
        int l = (int)strlen(t);
        if(l && (t[l - 1] == '=' || t[l - 1] == ':')) t[l - 1] = 0;
        *r = (fv_row_t){ .field = (uint8_t)i, .name = t, .sym = "" };
        for(unsigned k = 0; k < sizeof cs_words / sizeof *cs_words && !fv_engine_rows(); k++) {
            csw_t const *const w = &cs_words[k];
            if((w->title && strcmp(w->title, T->title)) || strcmp(w->lab, t)) continue;
            r->name = w->name; r->sym = w->sym; r->says = w->says; r->none = w->none;
            break;
        }
    }
    cv->look = (fv_look_t){ .row = cv->row, .n = (uint8_t)n };
    cv_grid.after = n;
}
static bool cv_open(void)
{
    if(!PART_READY(fview, status)) return false;
    free(cv);
    if(!(cv = calloc(1, sizeof *cv))) return false;
    cvf.look = &cv->look;
    cvf.title = T->title;
    cvf.note = notes_lead(false, T->name, &(note_hit_t){ 0 });
    cvf.nf = T->nf - has_prog();
    static expr_t *none[CS_NF];                 /* (nothing is an expression here) */
    cvf.v = none;
    cvf.grid = has_prog() ? &cv_grid : NULL;
    cv_names();
    fv_open(&cvf);
    return true;
}
static void cv_close(void) { if(cv) fv_close(); free(cv); cv = NULL; }
static int cv_at(int r) { return r < 0 ? FV_EXEC : LINE(r) ? FV_TAB + r - 100 : r; }
static void draw_form(void)
{
    FONT_PLACE(FP_FORM);
    list_rows();
    if(!cv) { status(); return; }
    cv_names();
    fv_draw(&cvf, cv_at(rows[line]), NULL, NULL);
}
