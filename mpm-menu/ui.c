#include "ui.h"

bool ui_dark;

struct theme const *th(void)
{
    static struct theme const dark = { 0x0000, 0xffff, 0xad55, 0x2a7f, 0xf8a2 };
    static struct theme const light = { 0xffff, 0x0000, 0x738e, 0x2e40, 0xc800 };
    return ui_dark ? &dark : &light;
}

/* Not in the loader's table. OS 02.00: MessageBoxPush, GetKeyWait_OS and the battery
   voltage reader; 02.20: the same machine code, found in its image. */
#define MSGBOX      (OS_0220 ? 0x802fe9e0 : 0x8029a33c)
#define GETKEYWAIT  (OS_0220 ? 0x8029bfba : 0x802382fe)
#define VOLTAGE     (OS_0220 ? 0x8029381a : 0x8022fb9e)

void str_num(char *dst, int cap, int n, int digits)
{
    char rev[12], out[13];
    unsigned u = n < 0 ? 0u - (unsigned)n : (unsigned)n;
    int k = 0, j = 0;
    while(k < 11 && (u || k < digits || k == 0)) {
        rev[k++] = '0' + u % 10;
        u /= 10;
    }
    if(n < 0) out[j++] = '-';
    while(k) out[j++] = rev[--k];
    out[j] = 0;
    str_cat(dst, out, cap);
}

uint16_t *vram(void) { return GetVRAMAddress(); }

/* mode 0x42: transparent background. measure: only move x */
static int put(bool mini, int x, int y, char const *s, int colour, bool measure)
{
    if(mini) PrintMini(&x, &y, s, 0x42, -1, 0, 0, colour, -1, 1, measure);
    else MMPrintRef(&x, &y, s, 0x42, -1, 0, 0, colour, -1, 1, measure);
    return x;
}
int text_mini(int x, int y, char const *s, int colour) { return put(true, x, y, s, colour, false); }
int text_mini_width(char const *s) { return put(true, 0, 0, s, 0, true); }
void text_mini_right(int x, int y, char const *s, int colour)
{
    text_mini(x - text_mini_width(s), y, s, colour);
}

void fill_rect(int x, int y, int w, int h, int colour)
{
    if(x < 0) { w += x; x = 0; }
    if(y < 0) { h += y; y = 0; }
    if(x + w > SCREEN_W) w = SCREEN_W - x;
    if(y + h > SCREEN_H) h = SCREEN_H - y;
    uint16_t *v = vram();
    for(int r = y; r < y + h; r++)
        for(int c = x; c < x + w; c++)
            v[r * SCREEN_W + c] = colour;
}

void select_bar(int text_y, int x, int w) { fill_rect(x, text_y - 1, w, 17, th()->lit); }

/* left: the OS's battery icon and the voltage; centre: the title; right: a page number
   (it stops before x = 344, where the OS draws its own signs) */
void header(char const *title, char const *right)
{
    Bdisp_AllClr_VRAM();
    fill_rect(0, BAR_H, SCREEN_W, SCREEN_H - BAR_H, th()->page);
    fill_rect(0, 0, SCREEN_W, BAR_H, 0x0000);
    BatteryIcon(UpdateBatteryState());

    int mv = os_call(VOLTAGE, int, (int), 1);   /* hundredths of a volt */
    if(mv > 0) {
        char volts[12] = "";
        str_num(volts, sizeof volts, mv / 100, 1);
        str_cat(volts, ".", sizeof volts);
        str_num(volts, sizeof volts, mv % 100, 2);
        str_cat(volts, "V", sizeof volts);
        text_mini(25, 5, volts, GREY);
    }
    text_mini((SCREEN_W - text_mini_width(title)) / 2, 5, title, WHITE);
    if(right) text_mini_right(336, 5, right, GREY);
}

void footer(char const *left)
{
    fill_rect(0, 196, SCREEN_W, 1, th()->lit);
    text_mini(8, 201, left, th()->ink);
}

void box(int lines) { os_call(MSGBOX, void, (int), lines); }
void show(void) { Bdisp_PutDisp_DD(); }

int getkey(void)
{
    int key = 0;
    GetKey(&key);
    return key;
}

/* EXE may still be held when an add-in ends, and would start it again: throw keys
   away until none came for 100 ms. Not a wait with the OS's timeout: after an add-in
   that timeout may never come (seen in the emulator), and the next key was lost. */
void keys_drain(void)
{
    for(int i = 0, quiet = 0; i < 300 && quiet < 10; i++) {
        int col = 0, row = 0;
        uint16_t code = 0;
        int r = os_call(GETKEYWAIT, int, (int *, int *, int, int, int, uint16_t *),
            &col, &row, 1 /* don't wait */, 0, 0, &code);
        quiet = r == 1 && code ? 0 : quiet + 1;
        OS_InnerWait_ms(10);
    }
}

/* The add-in's own 92 x 64 picture (the selected one when selected), kept in the
   storage as 4 KiB pieces, and its name under it: on a band of the theme's colour
   when selected, so it reads on any picture. */
void icon(struct addin const *a, int x, int y, bool selected)
{
    uint8_t const *const *piece = a->icon + (selected ? 3 : 0);
    uint16_t *v = vram();
    for(int p = 0; p < 92 * 64; p++) {
        uint16_t const *src = (uint16_t const *)piece[p / 2048];
        v[(y + p / 92) * SCREEN_W + x + p % 92] = src[p % 2048];
    }
    char name[20] = "";
    str_cat(name, display_name(a), sizeof name);
    int w = put(false, 0, 0, name, 0, true);
    for(int n = str_len(name); w > 88 && n > 1; ) {     /* cut to fit the cell */
        name[--n] = 0;
        w = put(false, 0, 0, name, 0, true);
    }
    int tx = x + (92 - w) / 2;
    if(selected) {
        fill_rect(tx - 2, y + 45, w + 4, 17, th()->lit);
        put(false, tx, y + 45, name, WHITE, false);
    }
    else put(false, tx, y + 45, name, 0x4208, false);
}

/* DrawFrameC3 paints the panel's edge around the OS's 384 x 216: what an add-in left
   there goes away */
void frame(void) { DrawFrameC3(ui_dark ? 0 : 7); }
