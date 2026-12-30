/* The other screens: ADD-IN INFO, SETTINGS and the boxes over them. */
#include "menu.h"
#include "mailbox.h"

bool cfg_list;
int cfg_shortcut = 255;

/* ---- mpm.cfg ----
   'M', 4, dark, list, shortcut, developer mode, checksum, 0. Developer mode has no
   screens here; its byte is kept for the external mpm. */
static uint16_t const CFG_PATH[] = u"\\\\fls0\\mpm.cfg";
static uint8_t cfg_dev;

static bool cfg_read(uint8_t *b)
{
    uint8_t rec[CFG_SIZE] __attribute__((aligned(4)));
    int fd = BFile_Open(CFG_PATH, 1);
    if(fd < 0) return false;
    int n = BFile_Size(fd);
    if(n == CFG_SIZE) n = BFile_Read(fd, rec, CFG_SIZE, 0);
    BFile_Close(fd);
    mem_copy(b, rec, CFG_SIZE);
    return n == CFG_SIZE;
}

static uint8_t cfg_sum(uint8_t const *b)
{
    uint8_t sum = 0xa5;
    for(int i = 0; i < 6; i++) sum = (sum + b[i]) ^ (b[i] << 1);
    return sum;
}

void cfg_load(void)
{
    uint8_t b[CFG_SIZE];
    if(!cfg_read(b) || b[0] != 'M' || b[1] != 4 || b[6] != cfg_sum(b)) return;
    ui_dark = b[2] == 1;
    cfg_list = b[3] == 1;
    cfg_shortcut = b[4];
    cfg_dev = b[5];
}

enum { SAVED, NO_HELPER, NOT_SAVED };
/* SYSTEM.g3a does the writing (mailbox.h); the file is then read back */
static int cfg_save(void)
{
    uint8_t b[CFG_SIZE] = { 'M', 4, ui_dark, cfg_list, cfg_shortcut, cfg_dev }, back[CFG_SIZE];
    b[6] = cfg_sum(b);
    for(int i = 0; i < CFG_SIZE; i++) MAILBOX->cfg[i] = b[i];
    MAILBOX->rc = -1;
    MAILBOX->check = ~MAILBOX_SAVE;
    MAILBOX->order = MAILBOX_SAVE;
    bool ran = run_helper();
    MAILBOX->order = 0;
    if(!ran) return NO_HELPER;
    if(!cfg_read(back)) return NOT_SAVED;
    for(int i = 0; i < CFG_SIZE; i++) if(b[i] != back[i]) return NOT_SAVED;
    return SAVED;
}

/* ---- boxes ---- */

static void message(char const *a, char const *b, char const *c, char const *d)
{
    char const *s[4] = { a, b, c, d };
    box(4);
    for(int i = 0; i < 4; i++) if(s[i]) text_mini(40, 46 + 20 * i, s[i], 0);
    show();
    getkey();
}

/* What the loader's own code draws (launch.c, poweron.c), in this menu's look. Its
   "send the add-in over USB" comes over SETTINGS, so there is no menu to draw. */
void draw_menu(int cursor, int scroll) { (void)cursor; (void)scroll; }
void draw_box(char const *a, char const *b, int sign)
{
    (void)sign;
    box(2);
    text_mini(40, 72, a, 0);
    if(b) text_mini(40, 96, b, 0);
}
void fill(int x0, int y0, int x1, int y1, int c) { fill_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, c); }

static bool ask_restart(void)
{
    bool yes = true;
    while(1) {
        box(4);
        text_mini(40, 52, "Restart?", 0);
        text_mini(40, 84, yes ? "> Yes" : "  Yes", 0);
        text_mini(140, 84, yes ? "  No" : "> No", 0);
        int key = getkey();
        if(key == KEY_LEFT || key == KEY_RIGHT) yes = !yes;
        if(key == KEY_EXE) return yes;
        if(key == KEY_AC || key == KEY_EXIT) return false;
    }
}

/* ---- ADD-IN INFO ---- */

/* the name inside the file ("@MYAPP"), which the loader doesn't keep */
static void internal_name(struct addin const *a, char *s)
{
    char b[12] __attribute__((aligned(4))) = { 0 };
    int fd = BFile_Open(a->path, 1);
    if(fd >= 0) {
        BFile_Read(fd, b, 12, 0x60);
        BFile_Close(fd);
    }
    b[11] = 0;
    for(int i = 0; i < 12; i++) s[i] = b[i];
}

void show_info(int i)
{
    header("ADD-IN INFO", 0);
    struct addin const *a = shown_get(i);
    char s[96];
#define LINE(y, label) (s[0] = 0, str_cat(s, label, sizeof s), y)
    if(!a) text_mini(8, 28, "(no add-in selected)", th()->ink);
    else {
        int y = LINE(28, "Name: ");
        char in[12] = "";
        if(!a->err) internal_name(a, in);
        str_cat(s, display_name(a), sizeof s);
        str_cat(s, " ", sizeof s);
        str_cat(s, in, sizeof s);
        text_mini(8, y, s, th()->ink);

        y = LINE(44, "Path: \\\\fls0\\");
        str_cat(s, a->fname, sizeof s);
        str_cat(s, " (", sizeof s);
        str_num(s, sizeof s, (a->size + 512) >> 10, 1);
        str_cat(s, " kB)", sizeof s);
        text_mini(8, y, s, th()->ink);

        if(a->err) {
            y = LINE(60, "Metadata: error ");
            str_num(s, sizeof s, a->err, 1);
            text_mini(8, y, s, th()->bad);
        }
        else {
            /* yyyy.MMdd.hhmm -> dd/MM/yyyy hh:mm */
            y = LINE(60, "Timestamp: ");
            char const *d = a->date;
            if(str_len(d) == 14 && d[4] == '.' && d[9] == '.') {
                char t[] = { d[7], d[8], '/', d[5], d[6], '/', d[0], d[1], d[2], d[3], ' ',
                             d[10], d[11], ':', d[12], d[13], 0 };
                str_cat(s, t, sizeof s);
            }
            else str_cat(s, d, sizeof s);
            text_mini(8, y, s, th()->ink);
            icon(a, 8, 76, false);
            icon(a, 110, 76, true);
        }
    }
    footer("RETURN back");
    int key;
    do key = getkey(); while(key != KEY_EXIT && key != KEY_VARS);
}

/* ---- SETTINGS ---- */

enum { DARK, SHOW, SHORTCUT, CONNECT, RECEIVE, ABOUT, RESTART, ROWS };

static void row(int i, int sel, char const *label, char const *value)
{
    int y = i < CONNECT ? 46 + 16 * i : 104 + 16 * (i - CONNECT);
    if(i == sel) select_bar(y, 8, SCREEN_W - 16);
    text_mini(16, y, label, i == sel ? WHITE : th()->ink);
    int dim = i == sel ? GREY : th()->soft;
    if(value) text_mini_right(SCREEN_W - 16, y, value, dim);
    else text_mini(SCREEN_W - 24, y, ">", dim);
}

static void change(int sel)
{
    bool dark = ui_dark, list = cfg_list;
    int shortcut = cfg_shortcut;
    if(sel == DARK) ui_dark = !ui_dark;
    if(sel == SHOW) cfg_list = !cfg_list;
    if(sel == SHORTCUT)         /* off, the first, ..., the last, off */
        cfg_shortcut = cfg_shortcut >= shown() ? (shown() ? 0 : 255)
            : cfg_shortcut + 1 < shown() ? cfg_shortcut + 1 : 255;
    int rc = cfg_save();
    if(rc == SAVED) return;
    ui_dark = dark;
    cfg_list = list;
    cfg_shortcut = shortcut;
    frame();
    if(rc == NO_HELPER)
        message("SYSTEM.g3a not found", "The menu saves settings through", "this helper add-in. Copy it to",
            "storage and try again.");
    else message("The setting was not saved", "Is the storage full?", 0, 0);
}

void show_settings(void)
{
    int sel = 0;
    while(1) {
        header("SETTINGS", 0);
        text_mini(8, 26, "CG100+'s mpm (Casio Unlocked loader)", th()->soft);
        struct addin const *a = shown_get(cfg_shortcut);
        row(DARK, sel, "Dark mode", ui_dark ? "ON" : "OFF");
        row(SHOW, sel, "App show", cfg_list ? "List" : "Grid");
        row(SHORTCUT, sel, "Shortcut add-in", a ? display_name(a) : "Off");
        fill_rect(8, 97, SCREEN_W - 16, 1, th()->soft);
        row(CONNECT, sel, "Select Connection Mode", 0);
        row(RECEIVE, sel, "Receive add-in via USB", 0);
        row(ABOUT, sel, "Info", 0);
        row(RESTART, sel, "Restart", 0);
        footer("UP/DOWN move  EXE select  RETURN back");

        int key = getkey();
        if(key == KEY_EXIT || key == KEY_SETTINGS) return;
        if(key == KEY_UP) sel = (sel + ROWS - 1) % ROWS;
        if(key == KEY_DOWN) sel = (sel + 1) % ROWS;
        if(key != KEY_EXE) continue;
        if(sel <= SHORTCUT) change(sel);
        if(sel == CONNECT) {
            USBConnectPopup();
            rescan();
        }
        if(sel == RECEIVE) {
            usb_load(0, 0);
            keys_drain();
            frame();
        }
        if(sel == ABOUT)
            message("CG100+'s mpm", "Style: Kin's mpm",
                "Loader: Casio Unlocked 1.0.2", "Build: " __DATE__);
        if(sel == RESTART && ask_restart()) ((void (*)(void))0xa0000000)();
    }
}
