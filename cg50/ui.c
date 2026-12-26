/* The layer's own screens, drawn past the add-in's: HOME's menu, the keys, questions, the list.
 * Casio's own letters from the OS's fonts; no OS function is called, so they come up wherever the add-in is. */
#include "layer.h"

struct frame held;
u32 crash_tea, crash_code;
int in_dialog;
#define FB ((u16 *)UI_FB)
#define BLUE  0x02B5
#define GREY  0x8410
#define PALE  0xE73C

static const struct { u32 data, index; u8 rows; } fonts[] = {
    { 0x804B4E1C, 0x804B6040, 18 }, { 0x804BAAC8, 0x804BB2F0, 18 },
    { 0x804BB718, 0x804BBBB2, 11 }, { 0x804BD75C, 0x804BDE7C, 16 },
};

int font_text(u16 *fb, int w, int h, int x, int y, int font, const char *s, u16 c, int draw)
{
    int x0 = x;
    for(; *s; s++) {
        const u8 *e = (const u8 *)os_font(fonts[font].index) + 4 * (u8)*s, *g;
        int gw = e[2] << 8 | e[3], b = gw <= 8 ? 1 : gw <= 16 ? 2 : 3, r, i;
        if(*s == 2) {                           /* a raised 2 */
            x += font_text(fb, w, h, x, y + 1, F_SMALL, "2", c, draw);
            continue;
        }
        if(!gw) continue;
        g = (const u8 *)os_font(fonts[font].data) + (e[0] << 8 | e[1]);
        if(draw)
            for(r = 0; r < fonts[font].rows; r++) {
                u32 bits = 0;
                for(i = 0; i < b; i++) bits = bits << 8 | *g++;
                bits <<= 32 - 8 * b;
                for(i = 0; bits && i < gw; i++, bits <<= 1)
                    if((bits >> 31) && x + i >= 0 && x + i < w && y + r >= 0 && y + r < h) fb[(y + r) * w + x + i] = c;
            }
        x += gw;
    }
    return x - x0;
}

/* The 24-row letters of Run-Matrix, 18 apart: PrintXY's */
int cell_text(u16 *fb, int w, int h, int x, int y, const char *s, u16 fg, int bg, int max)
{
    static const struct { u8 lead, last; u16 first; } pages[] = {
        { 0xE7, 0xAF, 218 }, { 0xE6, 0xFE, 394 }, { 0xE5, 0xFD, 649 }, { 0x7F, 0xC7, 903 },
    };
    int n = 0, r, i;
    for(; *s && n < max; s++, n++, x += 18) {
        int cell = (u8)*s;
        const u8 *g;
        for(i = 0; i < N(pages); i++)
            if((u8)*s == pages[i].lead && s[1]) {
                s++;
                cell = (u8)*s <= pages[i].last ? pages[i].first + (u8)*s : ' ';
                break;
            }
        if(i == N(pages) && cell > 0xD8) cell = ' ';
        g = (const u8 *)os_font(0x8049B184u + 72 * cell);
        for(r = 0; r < 24; r++, g += 3) {
            u32 bits = g[0] << 24 | g[1] << 16 | g[2] << 8;
            for(i = 0; i < 18; i++, bits <<= 1) {
                if(x + i < 0 || x + i >= w || y + r < 0 || y + r >= h) continue;
                if(bits >> 31) fb[(y + r) * w + x + i] = fg;
                else if(bg >= 0) fb[(y + r) * w + x + i] = bg;
            }
        }
    }
    return n;
}

static void fill(int x, int y, int w, int h, u16 c)
{
    int i, j;
    for(j = y; j < y + h; j++)
        for(i = x; i < x + w; i++) FB[j * 396 + i] = c;
}

static int text(int x, int y, int font, const char *s, u16 c)
{
    return font_text(FB, 396, 224, x, y, font, s, c, 1);
}

static int width(int font, const char *s) { return font_text(0, 0, 0, 0, 0, font, s, 0, 0); }

static void frame(int x, int y, int w, int h)
{
    fill(x, y, w, h, 0);
    fill(x + 1, y + 1, w - 2, h - 2, 0xFFFF);
}

static void show(int x, int y, int w, int h)
{
    u32 sr = get_sr();
    int i;
    set_sr(sr | 0xF0);
    for(i = 0x20; i < 0x90; i += 0x10)          /* a picture on its way to the screen: to its end first */
        if(i != 0x60 && (R32(0xFE008004u + i) >> 24) == 0x14)
            while((R32(0xFE00800Cu + i) & 3) == 1) {}
    lcd_rect(x, x + w - 1, y, y + h - 1, FB + y * 396 + x, 396);
    set_sr(sr);
}

static void line(int *y, const char *s)
{
    if(!s) return;
    text(28, *y, F_MENU, s, 0);
    *y += 22;
}

static int box(const char *l1, const char *l2, const char *l3, const char *foot)
{
    int n = 1 + !!l2 + !!l3, h = 22 * n + 38, y = (216 - h) / 2, t = y + 10;
    frame(16, y, 364, h);
    line(&t, l1);
    line(&t, l2);
    line(&t, l3);
    text(28, y + h - 24, F_MENU, foot, BLUE);
    show(16, y, 364, h);
    return h;
}

/* The dialogs run with the add-in stopped where it is; keys_reset so a held key isn't taken for a new one */
static void begin(void) { in_dialog++; keys_reset(); }
static void end(void)
{
    ui_release();
    lcd_repaint();
    in_dialog--;
}

void ui_say(const char *l1, const char *l2, const char *l3)
{
    int k;
    begin();
    box(l1, l2, l3, "EXE: OK");
    do k = ui_key(); while(k != K_EXE && k != K_OK && k != K_BACK && k != K_HOME);
    end();
}

int ui_ask(const char *l1, const char *l2, const char *yes, const char *no)
{
    char foot[64] = "EXE: ";
    int k;
    str_add(foot, yes, sizeof foot);
    str_add(foot, "     BACK: ", sizeof foot);
    str_add(foot, no, sizeof foot);
    begin();
    box(l1, l2, 0, foot);
    do k = ui_key(); while(k != K_EXE && k != K_OK && k != K_BACK && k != K_HOME);
    end();
    return k == K_EXE || k == K_OK;
}

/* ---- the keys ---- */

static const char *const keysets[2] = { "1: F1 to F6", "2: Their own" };

static void keys_draw(void)
{
    static const char *const top[6] = { "\x90", "a/b", "\x86", "^", "\x90\2", "e^" };
    static const char *const own[6] = { "X,\xCE,T", "a b/c", "F-D", "^", "x\2", "ln" };
    static const char *const other[][2] = {
        { "TOOLS", "OPTN" }, { "BACK", "EXIT" }, { "VARIABLE", "VARS" }, { "OK", "EXE" },
        { "FORMAT", "F-D" }, { "HOME", "This menu" }, { "|<  >|", "log  ln" }, { "Page up", "Store" },
        { "SETTINGS", "SET UP" }, { "Page down", "(-)" },
    };
    int i, set = store_keyset();
    char f[4] = "F1";

    fill(0, 0, 396, 224, 0xFFFF);
    fill(0, 0, 396, 24, BLUE);
    text(8, 3, F_MENU, "Keys in fx-CG50 add-ins", 0xFFFF);
    for(i = 0; i < 6; i++) {
        int x = 9 + i * 64;
        const char *a;
        fill(x, 30, 58, 24, 0x4208);
        text(x + (58 - width(F_MENU, top[i])) / 2, 33, F_MENU, top[i], 0xFFFF);
        f[1] = '1' + i;
        a = set ? own[i] : f;
        text(x + (58 - width(F_MENU, a)) / 2, 56, F_MENU, a, 0);
    }
    text(9, 78, F_MENU, set ? "With CATALOG held down: F1 to F6" : "With CATALOG held down: what they are", GREY);
    fill(9, 98, 378, 1, PALE);
    for(i = 0; i < N(other); i++) {
        int x = i & 1 ? 204 : 9, y = 103 + (i >> 1) * 19;
        text(x, y, F_MENU, other[i][0], 0);
        text(x + 92, y, F_MENU, other[i][1], BLUE);
    }
    fill(0, 200, 396, 24, PALE);
    text(8, 203, F_MENU, "Top row", 0);
    text(82, 203, F_MENU, keysets[0], set ? GREY : BLUE);
    text(188, 203, F_MENU, keysets[1], set ? BLUE : GREY);
    text(330, 203, F_MENU, "EXE: OK", 0);
    show(0, 0, 396, 224);
}

void ui_keys(void)
{
    int k;
    begin();
    keys_draw();
    for(;;) {
        k = ui_key();
        if(k == K_LEFT || k == K_RIGHT) store_set_keyset(!store_keyset());
        else if(k == K_1 || k == K_2) store_set_keyset(k == K_2);
        else if(k == K_BACK || k == K_HOME || k == K_EXE || k == K_OK) break;
        else continue;
        keys_draw();
    }
    end();
}

/* ---- HOME ---- */

static int choose(const char *title, const char *const *rows, int n)
{
    int h = 34 + 24 * n, y = (216 - h) / 2, at = 0, k, i;

    begin();
    for(;;) {
        char num[3] = "1";
        frame(58, y, 280, h);
        fill(59, y + 1, 278, 24, BLUE);
        text(68, y + 4, F_MENU, title, 0xFFFF);
        for(i = 0; i < n; i++) {
            int ry = y + 29 + 24 * i;
            if(i == at) fill(62, ry, 272, 23, 0xB6DF);
            num[0] = '1' + i;
            text(70, ry + 3, F_MENU, num, BLUE);
            text(90, ry + 3, F_MENU, rows[i], 0);
        }
        show(58, y, 280, h);
        k = ui_key();
        if(k == K_UP) at = (at + n - 1) % n;
        else if(k == K_DOWN) at = (at + 1) % n;
        else if(k == K_BACK || k == K_HOME) { at = -1; break; }
        else if(k == K_OK || k == K_EXE) break;
        else if(k == K_1) { at = 0; break; }
        else if(k == K_2 && n > 1) { at = 1; break; }
        else if(k == K_3 && n > 2) { at = 2; break; }
    }
    end();
    return at;
}

static int home(void)                           /* 1: exit */
{
    static const char *const rows[] = { "Go on", "Keys", "Exit the add-in" };
    for(;;) {
        int k = choose(cur.name, rows, N(rows));
        if(k == 2) return 1;
        if(k != 1) return 0;
        ui_keys();
    }
}

void ui_menu(void)                              /* HOME inside one of the add-in's calls */
{
    if(!home()) return;
    if(quit_handler) {                          /* what it asked to have run at an exit; HOME works again in it */
        void (*q)(void) = quit_handler;
        quit_handler = 0;
        in_dialog = 0;
        q();
    }
    leave(-1);
}

void ui_home_entry(void)                        /* HOME while the add-in's own code runs (trap.c) */
{
    if(home()) leave(-1);
    in_dialog = 0;
    resume(&held);
}

void ui_crash_entry(void)
{
    char a[48] = "", b[64] = "Code ";
    str_add(a, cur.name, sizeof a);
    str_add(a, " has stopped.", sizeof a);
    str_num(b, crash_code, 16, 3, sizeof b);
    str_add(b, "  at ", sizeof b);
    str_num(b, held.spc, 16, 8, sizeof b);
    str_add(b, "  for ", sizeof b);
    str_num(b, crash_tea, 16, 8, sizeof b);
    last_src = 0;
    ui_say(a, b, "The calculator itself is all right.");
    leave(-2);
}

void ui_lost_entry(void) { leave(-2); }

/* ---- the list, when the layer is started by itself ---- */

static u16 found[40][32];
static u8 n_found;

static void to_path(u16 *d, const u16 *name)
{
    static const char root[] = "\\\\fls0\\";
    int i, n = 0;
    for(i = 0; root[i]; i++) d[n++] = root[i];
    for(i = 0; name[i] && n < 63; i++) d[n++] = name[i];
    d[n] = 0;
}

static void look(void)
{
    static const u16 all[] = { '*', '.', 'g', '3', 'a', 0 };
    u16 pat[64], name[270], path[64];
    u32 info[8];
    int h, rc, i;

    n_found = 0;
    to_path(pat, all);
    for(rc = os.findfirst(pat, &h, name, info); rc == 0; rc = os.findnext(h, name, info)) {
        for(i = 0; i < 31 && name[i]; i++) {}
        if(name[i] || n_found == N(found) || name[0] == '.') continue;
        memcpy(found[n_found], name, 64);
        n_found++;
    }
    os.findclose(h);
    for(i = 0; i < n_found; i++) {
        to_path(path, found[i]);
        if(addin_is_cg50(path)) continue;
        memmove(found[i], found[i + 1], (n_found - i - 1) * sizeof found[0]);
        n_found--;
        i--;
    }
}

int ui_list(void)
{
    static int at, top;
    int k, i, j;
    u16 path[64];

    fill(0, 0, 396, 224, 0xFFFF);
    text(120, 100, F_MENU, "Looking for add-ins...", 0);
    show(0, 0, 396, 224);
    look();
    for(;;) {
        char name[32];
        if(at >= n_found) at = 0;
        if(at < top) top = at;
        if(at > top + 6) top = at - 6;
        fill(0, 0, 396, 224, 0xFFFF);
        fill(0, 0, 396, 24, BLUE);
        text(8, 3, F_MENU, "fx-CG50 add-ins", 0xFFFF);
        if(!n_found) {
            text(12, 60, F_MENU, "No fx-CG50 add-ins on this calculator yet.", 0);
            text(12, 84, F_MENU, "Copy their .g3a files to it over USB.", 0);
        }
        for(i = 0; i < 7 && top + i < n_found; i++) {
            if(top + i == at) fill(4, 27 + 25 * i, 388, 24, 0xB6DF);
            for(j = 0; j < 31 && found[top + i][j]; j++) name[j] = found[top + i][j];
            name[j > 4 ? j - 4 : j] = 0;
            text(12, 30 + 25 * i, F_MENU, name, 0);
        }
        fill(0, 203, 396, 21, PALE);
        text(8, 205, F_MENU, n_found ? "EXE: Start     TOOLS: Keys     BACK: Exit" : "BACK: Exit", 0);
        show(0, 0, 396, 224);
        keys_reset();
        k = ui_key();
        if(k == K_BACK || k == K_HOME) { ui_release(); return 0; }
        if(!n_found) continue;
        if(k == K_UP) at = (at + n_found - 1) % n_found;
        else if(k == K_DOWN) at = (at + 1) % n_found;
        else if(k == K_TOOLS) ui_keys();
        else if(k == K_OK || k == K_EXE) {
            ui_release();
            to_path(path, found[at]);
            addin_run(path);
        }
    }
}
