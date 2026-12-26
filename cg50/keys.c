/* Keys: the fx-CG50's from the fx-CG100's.
 *
 * The fx-CG50 has six keys under its screen, F1-F6, that nearly every add-in uses. The fx-CG100 has none; the
 * row XTT, fraction, root, power, square, exp lies where a hand looks for them and is F1-F6 here. What those
 * keys do on an fx-CG50 is on the same keys with CATALOG held down; key set 2 is the other way round. */
#include "layer.h"

int key_mod;

static const u8 map[][2] = {                    /* a key here, the fx-CG50's in gint's numbers (row, column) */
    { K_UP, 0x86 }, { K_DOWN, 0x75 }, { K_LEFT, 0x85 }, { K_RIGHT, 0x76 }, { K_OK, 0x15 }, { K_EXE, 0x15 },
    { K_SHIFT, 0x81 }, { K_ALPHA, 0x71 }, { K_TOOLS, 0x82 }, { K_VAR, 0x83 }, { K_BACK, 0x74 },
    { K_AC, 0x07 }, { K_DEL, 0x44 }, { K_FORMAT, 0x52 },
    { K_PREV, 0x62 }, { K_NEXT, 0x63 }, { K_PGUP, 0x56 }, { K_PGDN, 0x14 },
    { K_COMMA, 0x55 }, { K_SIN, 0x64 }, { K_COS, 0x65 }, { K_TAN, 0x66 }, { K_LPAR, 0x53 }, { K_RPAR, 0x54 },
    { K_7, 0x41 }, { K_8, 0x42 }, { K_9, 0x43 }, { K_4, 0x31 }, { K_5, 0x32 }, { K_6, 0x33 },
    { K_1, 0x21 }, { K_2, 0x22 }, { K_3, 0x23 }, { K_0, 0x11 }, { K_DOT, 0x12 }, { K_EXP10, 0x13 },
    { K_MUL, 0x34 }, { K_DIV, 0x35 }, { K_PLUS, 0x24 }, { K_MINUS, 0x25 },
};
static const u8 row[6] = { K_XTT, K_FRAC, K_SQRT, K_POW, K_SQUARE, K_EXP };
static const u8 row_own[6] = { 0x61, 0x51, 0x52, 0x73, 0x72, 0x63 };      /* X,T  a b/c  F-D  ^  x2  ln */

int key_down(int k)
{
    int r = (k & 15) - 1, c = (k >> 4) - 1;
    return (R16(0xA44B0000u + (r & ~1)) >> (c + (r & 1 ? 8 : 0))) & 1;
}

int home_down(void) { return key_down(K_HOME); }

int cg50_key(int k, int other)
{
    int i;
    for(i = 0; i < 6; i++)
        if(row[i] == k) return (store_keyset() == 1) == !other ? row_own[i] : 0x91 + i;
    for(i = 0; i < N(map); i++)
        if(map[i][0] == k) return map[i][1];
    return 0;
}

static void six_add(u16 *six, int g)
{
    int r = g >> 4;
    if(g) six[r >> 1] |= 1 << (7 - (g & 7) + (r & 1 ? 8 : 0));
}

void keys_as_cg50(u16 *six)
{
    int i, other = key_down(K_CATALOG);

    memset(six, 0, 12);
    for(i = 0; i < N(map); i++)
        if(key_down(map[i][0])) six_add(six, map[i][1]);
    for(i = 0; i < 6; i++)
        if(key_down(row[i])) six_add(six, cg50_key(row[i], other));
}

/* ---- time and waiting ---- */

static int bcd(u32 v) { return (v >> 4 & 15) * 10 + (v & 15); }

u32 ticks(void)
{
    u32 a, b, t;
    do {
        a = R8(0xA413FEC0u) & 0x7F;
        t = (bcd(R8(0xA413FEC6u) & 0x3F) * 60 + bcd(R8(0xA413FEC4u) & 0x7F)) * 60 + bcd(R8(0xA413FEC2u) & 0x7F);
        b = R8(0xA413FEC0u) & 0x7F;
    } while(b < a);
    return t * 128 + b;
}

static u32 since(u32 t0)
{
    u32 t = ticks();
    return t >= t0 ? t - t0 : t + 86400u * 128 - t0;
}

/* From the call gate (start.S), when an interrupt found HOME down while a call was at work: an add-in that spends
 * its time in calls is seldom interrupted in its own code, where trap.c opens the menu itself. (Asked for in the gate
 * and not in the calls: a call that needs more stack leaves other bytes there, and Minesweeper 2.0 reads them.) */
u8 home_wanted;
void look_home(void)
{
    home_wanted = 0;
    if(in_dialog || (get_sr() & 0x100000F0)) return;
    in_dialog = 1;
    ui_menu();
    in_dialog = 0;
}

void wait_a_bit(void)
{
    if(home_down()) look_home();
    if(!(get_sr() & 0x100000F0)) __asm__ volatile("sleep");
}

/* ---- key presses, one at a time ---- */

static const u8 all[] = {
    K_UP, K_DOWN, K_LEFT, K_RIGHT, K_OK, K_EXE, K_SHIFT, K_ALPHA, K_TOOLS, K_VAR, K_BACK, K_AC, K_DEL, K_FORMAT,
    K_PREV, K_NEXT, K_PGUP, K_PGDN, K_SETTINGS, K_COMMA, K_SIN, K_COS, K_TAN, K_LPAR, K_RPAR,
    K_7, K_8, K_9, K_4, K_5, K_6, K_1, K_2, K_3, K_0, K_DOT, K_EXP10, K_MUL, K_DIV, K_PLUS, K_MINUS,
    K_XTT, K_FRAC, K_SQRT, K_POW, K_SQUARE, K_EXP
};
static u8 was[N(all)];                          /* looks in a row the key was up: 0 down, 2 really up */
static u8 home_held;                            /* the press that opened a dialog doesn't close it */
static int rep_key;
static u32 rep_at;
static int waiting[8], n_waiting;               /* Keyboard_PutKeycode's */

void keys_reset(void)
{
    int i;
    for(i = 0; i < N(all); i++) was[i] = key_down(all[i]) ? 0 : 2;
    rep_key = 0;
    home_held = 1;
}

static int new_key(int repeat)
{
    int i, k = 0;
    for(i = 0; i < N(all); i++) {
        if(!key_down(all[i])) { if(was[i] < 2) was[i]++; }
        else {
            if(was[i] == 2 && !k) { k = all[i]; was[i] = 0; }
            else if(was[i] != 2) was[i] = 0;
        }
    }
    if(k) {
        rep_key = k == K_UP || k == K_DOWN || k == K_LEFT || k == K_RIGHT || k == K_DEL ? k : 0;
        rep_at = ticks() + 60;
    }
    else if(rep_key && !key_down(rep_key)) rep_key = 0;
    else if(rep_key && repeat && since(rep_at) < 0x10000) {
        rep_at = ticks() + 8;
        k = rep_key;
    }
    return k;
}

int ui_key(void)
{
    int k;
    while(!(k = new_key(1))) {
        u32 t = ticks();
        if(!(get_sr() & 0x100000F0)) __asm__ volatile("sleep");
        else while(ticks() == t) {}
        if(!home_down()) home_held = 0;
        else if(!home_held) { home_held = 1; return K_HOME; }
    }
    return k;
}

void ui_release(void)                           /* everything up, twice, before the add-in looks again */
{
    int i, up = 0;
    while(up < 4) {
        u32 t = ticks();
        while(ticks() == t) {}
        for(i = 0; i < N(all) && !key_down(all[i]); i++) {}
        up = i == N(all) && !home_down() ? up + 1 : 0;
    }
    keys_reset();
}

/* ---- GetKey ---- */

static const struct { u8 g; u16 plain, shift, alpha; } codes[] = {
    { 0x91, 30009, 30009, 30009 }, { 0x92, 30010, 30010, 30010 }, { 0x93, 30011, 30011, 30011 },
    { 0x94, 30012, 30012, 30012 }, { 0x95, 30013, 30013, 30013 }, { 0x96, 30014, 30014, 30014 },
    { 0x82, 30008, 30059, 30008 }, { 0x83, 30016, 30028, 30016 }, { 0x74, 30002, 30029, 30002 },
    { 0x86, 30018, 30052, 30018 }, { 0x75, 30023, 30053, 30023 }, { 0x85, 30020, 30062, 30020 },
    { 0x76, 30021, 30063, 30021 }, { 0x15, 30004, 13, 30004 }, { 0x07, 30015, 30015, 30015 },
    { 0x44, 30025, 30033, 30025 }, { 0x61, 30001, 0x7F54, 'A' }, { 0x62, 0x95, 0xB5, 'B' },
    { 0x63, 0x85, 0xA5, 'C' }, { 0x64, 0x81, 0x91, 'D' }, { 0x65, 0x82, 0x92, 'E' }, { 0x66, 0x83, 0x93, 'F' },
    { 0x51, 0xBB, 30054, 'G' }, { 0x52, 30046, 30026, 'H' }, { 0x53, '(', 0x96, 'I' }, { 0x54, ')', 0x9B, 'J' },
    { 0x55, ',', 0x7F54, 'K' }, { 0x56, 0x0E, 0x0E, 'L' }, { 0x72, 0x8B, 0x86, 0xCD }, { 0x73, 0xA8, 0xB8, 0xCE },
    { 0x41, '7', 30055, 'M' }, { 0x42, '8', 30050, 'N' }, { 0x43, '9', 30036, 'O' },
    { 0x31, '4', 30100, 'P' }, { 0x32, '5', 30101, 'Q' }, { 0x33, '6', '6', 'R' },
    { 0x34, 0xA9, '{', 'S' }, { 0x35, 0xB9, '}', 'T' }, { 0x21, '1', 0x7F51, 'U' }, { 0x22, '2', 0x7F40, 'V' },
    { 0x23, '3', '3', 'W' }, { 0x24, 0x89, '[', 'X' }, { 0x25, 0x99, ']', 'Y' }, { 0x11, '0', 0x7F50, 'Z' },
    { 0x12, '.', '=', ' ' }, { 0x13, 0x0F, 0xD0, '"' }, { 0x14, 0x87, 0xC0, 0xC0 },
};
/* The letters as they are printed on this calculator */
static const u8 letters[][2] = {
    { K_XTT, 'A' }, { K_FRAC, 'B' }, { K_SQRT, 'C' }, { K_POW, 'D' }, { K_SQUARE, 'E' }, { K_EXP, 'F' },
    { K_COMMA, 'G' }, { K_SIN, 'H' }, { K_COS, 'I' }, { K_TAN, 'J' }, { K_LPAR, 'K' }, { K_RPAR, 'L' },
};

static int code_of(int k)
{
    int g = cg50_key(k, key_down(K_CATALOG)), i, m = key_mod, alpha = m & 0x0C;

    if(alpha)
        for(i = 0; i < N(letters); i++)
            if(letters[i][0] == k) {
                if(!(m & 0x80)) key_mod = 0;
                return letters[i][1] | (m & 8 ? 0x20 : 0);
            }
    if(k == K_SETTINGS) return 30037;           /* SHIFT MENU on an fx-CG50: SET UP */
    for(i = 0; i < N(codes); i++) {
        int c;
        if(codes[i].g != g) continue;
        c = m == 1 ? codes[i].shift : alpha ? codes[i].alpha : codes[i].plain;
        if(c >= 'A' && c <= 'Z' && (m & 8)) c |= 0x20;
        if(!(m & 0x80)) key_mod = 0;
        return c;
    }
    return 0;
}

static int modifier(int k)                      /* SHIFT, ALPHA: GetKey gives them too, and keeps the state */
{
    if(k == K_SHIFT) {
        key_mod = key_mod == 1 ? 0 : 1;
        return 30006;
    }
    if(k == K_ALPHA) {
        key_mod = key_mod == 1 ? 0x84 : key_mod ? 0 : 4;
        return 30007;
    }
    return 0;
}

static int taken(void)
{
    int c, i;
    if(!n_waiting) return 0;
    c = waiting[0];
    for(i = 1; i < n_waiting; i++) waiting[i - 1] = waiting[i];
    n_waiting--;
    return c;
}

int sys_getkey(int *key)
{
    int c, k;

    os.putdisp();                               /* the OS's shows the screen memory first */
    for(;;) {
        if((c = taken())) break;
        if((k = new_key(1))) {
            if((c = modifier(k))) break;
            if(k == K_AC && key_mod == 1) {
                key_mod = 0;
                os.poweroff(1);
                keys_reset();
                os.putdisp();
                continue;
            }
            if((c = code_of(k))) break;
            continue;
        }
        wait_a_bit();
    }
    *key = c;
    return c < 0x100 ? 1 : 0;
}

int sys_getkeywait(int *col, int *row_, int type, int timeout, int menu, u16 *code)
{
    u32 t0 = ticks();
    int k, g;

    (void)menu;
    for(;;) {
        if(n_waiting) {
            *code = taken();
            *col = *row_ = 0;
            return 1;
        }
        while((k = new_key(0))) {
            g = cg50_key(k, key_down(K_CATALOG));
            if(!g) continue;
            *col = 8 - (g & 15);
            *row_ = (g >> 4) + 1;
            *code = 0;
            return 1;
        }
        if(type == 1) return 0;
        if(type == 2 && since(t0) >= (u32)timeout * 128) return 2;
        wait_a_bit();
    }
}

void sys_prgm_getkey(u8 *p)                     /* p[1] = column, p[2] = row in the high half */
{
    static const u8 order[] = { 0x86, 0x75, 0x85, 0x76, 0x15 };
    u16 six[6];
    int i, r, c, g = 0;

    if(home_down()) wait_a_bit();
    keys_as_cg50(six);
    for(i = 0; i < N(order) && !g; i++) {
        r = order[i] >> 4;
        if(six[r >> 1] >> (7 - (order[i] & 7) + (r & 1 ? 8 : 0)) & 1) g = order[i];
    }
    for(r = 0; r < 10 && !g; r++)
        for(c = 0; c < 8 && !g; c++)
            if(six[r >> 1] >> (7 - c + (r & 1 ? 8 : 0)) & 1) g = r << 4 | c;
    memset(p, 0, 4);
    if(g) {
        p[1] = 8 - (g & 15);
        p[2] = (g >> 4) << 4;
    }
}

int sys_putkeycode(int x, int y, int code)
{
    (void)x; (void)y;
    if(code && n_waiting < N(waiting)) waiting[n_waiting++] = code;
    return 1;
}

int sys_clearkeys(void)
{
    n_waiting = 0;
    return 0;
}
