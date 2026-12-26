/* The fx-CG50 OS's functions by number, as far as add-ins use them: the fx-CG100's own where it has the
 * same one, written here where it hasn't. Numbers and arguments: WikiPrizm and libfxcg's headers. */
#include "layer.h"

#define VRAM ((u16 *)0xAC000000u)
u8 call_index[0x2000];
void *call_table[256];
void (*quit_handler)(void);

static const u16 colors[8] = { 0, 0x001F, 0x07E0, 0x07FF, 0xF800, 0xF81F, 0xFFE0, 0xFFFF };

static int ret0(void) { return 0; }
static int ret1(void) { return 1; }

/* ---- the screen ---- */

static void vfill(int x0, int y0, int x1, int y1, u16 c)
{
    int x, y;
    if(x0 < 0) x0 = 0;
    if(y0 < 0) y0 = 0;
    if(x1 > 383) x1 = 383;
    if(y1 > 215) y1 = 215;
    for(y = y0; y <= y1; y++)
        for(x = x0; x <= x1; x++) VRAM[y * 384 + x] = c;
}

static void shown(void)                         /* what lcd_repaint shows again after a dialog */
{
    last_src = (u32)VRAM;
    last_x = 6; last_y = 0; last_w = 384; last_h = 216;
}

static void sys_putdisp(void) { os.putdisp(); shown(); look_home(); }
static void sys_wait_ms(int ms) { look_home(); os.wait_ms(ms); }
static u32 sys_ticks(void) { look_home(); return ticks(); }
static void sys_putdisp_stripe(int a, int b) { (void)a; (void)b; sys_putdisp(); }
static void sys_allclr(void) { vfill(0, 0, 383, 215, 0xFFFF); }
static void sys_fill(int color, int mode)
{
    vfill(0, mode == 2 || mode == 3 ? 24 : 0, 383, mode == 2 ? 191 : 215, color);
}
static void sys_setpoint(int x, int y, int c) { vfill(x, y, x, y, c); }
static int sys_getpoint(int x, int y) { return x >= 0 && x < 384 && y >= 0 && y < 216 ? VRAM[y * 384 + x] : 0; }

int border = 0xFFFF;
void sys_drawframe(int c)
{
    u32 sr = get_sr();
    set_sr(sr | 0xF0);
    lcd_fill(0, 5, 0, 223, c);
    lcd_fill(390, 395, 0, 223, c);
    lcd_fill(6, 389, 216, 223, c);
    set_sr(sr);
}
static int sys_framecolor(int mode, int c)
{
    if(mode == 1) border = c;
    return border;
}

struct area { int left, top, right, bottom; };
static void sys_areaclr(struct area *a, int where, int c)
{
    (void)where;
    vfill(a->left, a->top, a->right, a->bottom, c);
}
static void outline(int x0, int y0, int x1, int y1, u16 c)
{
    vfill(x0, y0, x1, y0, c);
    vfill(x0, y1, x1, y1, c);
    vfill(x0, y0, x0, y1, c);
    vfill(x1, y0, x1, y1, c);
}
static void sys_rectangle(int x0, int y0, int x1, int y1, int c)
{
    outline(x0, y0 + 24, x1, y1 + 24, colors[c & 7]);
}
static void sys_fullrect(int x0, int y0, int x1, int y1, int c) { vfill(x0, y0 + 24, x1, y1 + 24, c); }

static void sys_setpoint_dd(int x, int y, int c)
{
    u32 sr = get_sr();
    set_sr(sr | 0xF0);
    if(x >= 0 && x < 384 && y >= 0 && y < 216) lcd_fill(x + 6, x + 6, y, y, c);
    set_sr(sr);
}
static void sys_fill_dd(int x0, int y0, int x1, int y1, int c)
{
    u32 sr = get_sr();
    if(x0 < 0 || y0 < 0 || x1 > 383 || y1 > 215) return;
    set_sr(sr | 0xF0);
    lcd_fill(x0 + 6, x1 + 6, y0, y1, c);
    set_sr(sr);
}
static void sys_headerline(void) { vfill(0, 23, 383, 23, 0); }
static int sys_no_icon(const u8 *name, u16 *folder, u32 *msg, u16 *icon)
{
    (void)name; (void)folder;
    if(msg) *msg = 0;
    if(icon) memset(icon, 0xFF, 64 * 24 * 2);
    return 0;
}

static void sys_savevram(void) { memcpy((void *)VRAM3, VRAM, VRAM_SIZE); }
static void sys_loadvram(void) { memcpy(VRAM, (void *)VRAM3, VRAM_SIZE); }
static void *sys_vram2(void) { return (void *)VRAM2; }

static void sys_dma_range(int x0, int x1, int y0, int y1)
{
    lcd_reg_write(0x210, 395 - x1);
    lcd_reg_write(0x211, 395 - x0);
    lcd_reg_write(0x212, y0);
    lcd_reg_write(0x213, y1);
}

/* ---- text ---- */

static int cur_x = 1, cur_y = 1;

static void cells(int x, int y, const char *s, int mode, u16 fg, u16 bg, int max)
{
    int inv = mode & 1, clear = mode & 0x20;
    cell_text(VRAM, 384, 216, x, y, s, inv ? bg : fg, clear ? -1 : inv ? fg : bg, max);
}

static void sys_printxy(int x, int y, const char *s, int mode, int color)
{
    cells(18 * (x - 1), 24 * y, s + 2, mode, colors[color & 7], 0xFFFF, 22 - x);
}

static void sys_printcxy(int x, int y, const char *s, int mode, int p5, int fg, int bg, int write, int p9)
{
    (void)p5; (void)p9;
    if(write) cells(x, mode & 0x40 ? y : y + 24, s, mode & 0x21, fg, bg, 64);
}

static void sys_locate(int x, int y) { cur_x = x; cur_y = y; }
static int mb_count(const char *s)
{
    int n = 0;
    for(; *s; s++, n++)
        if(((u8)*s == 0x7F || (u8)*s >= 0xE5) && s[1]) s++;
    return n;
}
static void sys_print(const char *s, int mode, int zero)
{
    (void)zero;
    cells(18 * (cur_x - 1), 24 * cur_y, s, mode & 0x21, 0, 0xFFFF, 22 - cur_x);
    cur_x += mb_count(s);
}
static void sys_printline(const char *s, int max)
{
    cells(18 * (cur_x - 1), 24 * cur_y, s, 0, 0, 0xFFFF, max);
}

static void sys_printminimini(int *x, int *y, const char *s, int mode, int color, int measure)
{
    int w = font_text(0, 0, 0, 0, 0, F_SMALL, s, 0, 0), yy = mode & 0x40 ? *y : *y + 24;
    if(!measure) {
        if(!(mode & 0x20)) vfill(*x, yy, *x + w - 1, yy + 10, mode & 1 ? colors[color & 7] : 0xFFFF);
        font_text(VRAM, 384, 216, *x, yy, F_SMALL, s, mode & 1 ? 0xFFFF : colors[color & 7], 1);
    }
    *x += w;
}

static void *sys_miniglyph(int code, u16 *info)
{
    const u8 *e = (const u8 *)os_font(0x804B6040) + 4 * (code & 0xFF);
    info[0] = e[2] << 8 | e[3];
    return (void *)(os_font(0x804B4E1C) + (e[0] << 8 | e[1]));
}

static void sys_printglyph(int x, int y, const u8 *g, int mode, int w, int p6, int p7, int p8, int p9, int fg, int bg, int p12)
{
    int r, i;
    (void)p6; (void)p7; (void)p8; (void)p9; (void)p12;
    if(!(mode & 0x40)) y += 24;
    for(r = 0; r < 18; r++) {
        u32 bits = w > 8 ? g[0] << 24 | g[1] << 16 : g[0] << 24;
        g += w > 8 ? 2 : 1;
        for(i = 0; i < w; i++, bits <<= 1)
            if(bits >> 31) vfill(x + i, y + r, x + i, y + r, fg);
            else if(!(mode & 0x20)) vfill(x + i, y + r, x + i, y + r, bg);
    }
}

/* ---- the status bar ---- */

static char status[64];
static int status_color, status_off;

static void sys_status_enable(int mode) { status_off = mode == 3; }
static int sys_status_flags(int action, int flags, void *a, void *b) { (void)action; (void)flags; (void)a; (void)b; return 0; }
static void sys_status_message(const char *s, int p2, int color, int p4)
{
    (void)p2; (void)p4;
    status[0] = 0;
    str_add(status, s, sizeof status);
    status_color = color;
}
static void sys_status_show(void)
{
    if(status_off) return;
    vfill(0, 0, 383, 22, 0xFFFF);
    vfill(0, 23, 383, 23, 0);
    font_text(VRAM, 384, 216, 40, 3, F_MENU, status, colors[status_color & 7], 1);
    if(key_mod) font_text(VRAM, 384, 216, 4, 3, F_BOLD, key_mod == 1 ? "S" : key_mod & 8 ? "a" : "A", 0xF800, 1);
}

/* ---- boxes ---- */

static struct { u16 *px; int y0, y1; } boxes[6];
static int n_boxes;
#define BX0 20
#define BX1 363

static void sys_box_push(int lines)
{
    int y0, y1, y;
    if(lines > 6) lines = 6;
    y0 = 24 * (lines >= 5 ? 2 : lines == 4 ? 2 : 3) - 7;
    y1 = y0 + 24 * lines + 13;
    if(y1 > 215) y1 = 215;
    if(n_boxes < N(boxes)) {
        u16 *p = heap_alloc((BX1 - BX0 + 1) * (y1 - y0 + 1) * 2);
        boxes[n_boxes].px = p;
        boxes[n_boxes].y0 = y0;
        boxes[n_boxes].y1 = y1;
        if(p) for(y = y0; y <= y1; y++) memcpy(p + (y - y0) * (BX1 - BX0 + 1), VRAM + y * 384 + BX0, (BX1 - BX0 + 1) * 2);
    }
    n_boxes++;
    vfill(BX0, y0, BX1, y1, 0xFFFF);
    outline(BX0, y0, BX1, y1, 0);
    outline(BX0 + 2, y0 + 2, BX1 - 2, y1 - 2, 0);
}

static void sys_box_pop(void)
{
    int y;
    if(!n_boxes) return;
    if(--n_boxes < N(boxes) && boxes[n_boxes].px) {
        u16 *p = boxes[n_boxes].px;
        for(y = boxes[n_boxes].y0; y <= boxes[n_boxes].y1; y++)
            memcpy(VRAM + y * 384 + BX0, p + (y - boxes[n_boxes].y0) * (BX1 - BX0 + 1), (BX1 - BX0 + 1) * 2);
        heap_free(p);
    }
}

static void centred(int y, const char *s)
{
    int w = font_text(0, 0, 0, 0, 0, F_MENU, s, 0, 0);
    font_text(VRAM, 384, 216, 192 - w / 2, y, F_MENU, s, 0, 1);
}

static void sys_message_box(const char *s)
{
    int k;
    sys_box_push(3);
    centred(80, s);
    centred(114, "Press:[EXIT]");
    do sys_getkey(&k); while(k != 30002 && k != 30004 && k != 30015);
    sys_box_pop();
}

static const struct { u16 n; const char *s; } words[] = {       /* the OS's texts that add-ins ask for by number */
    { 1, "English" }, { 2, "Press:[EXIT]" }, { 3, "Yes:[F1]" }, { 4, "No :[F6]" }, { 0x13, "Mismatch" },
    { 0x14, "Not found" }, { 0x15, "Not found" }, { 0x2B, "Data ERROR" }, { 0x2E, "Memory ERROR" }, { 0x32, "Invalid data size" },
    { 0x3E, "Complete!" }, { 0x43, "Syntax ERROR" }, { 0x4B, "Too much data" }, { 340, "bytes free" },
};
static const char *word(int n)
{
    int i;
    for(i = 0; i < N(words); i++)
        if(words[i].n == n) return words[i].s;
    return 0;
}

static void sys_error_message(int n)
{
    const char *s = word(n);
    char b[16] = "Message ";
    if(!s) { str_num(b, n, 10, 1, sizeof b); s = b; }
    sys_message_box(s);
}

static int sys_localize(int n, char *out)
{
    const char *s = word(n);
    out[0] = 0;
    str_add(out, s ? s : "", 32);
    return 0;
}

static void sys_printxy2(int mode, int x, int y, int n, int color)
{
    const char *s = word(n);
    if(s) cells(18 * (x - 1), 24 * y, s, mode, colors[color & 7], 0xFFFF, 22 - x);
}

static void sys_progress(const char *head, int at, int max)
{
    static u8 open;
    if(!open) { sys_box_push(4); open = 1; }
    vfill(40, 70, 343, 110, 0xFFFF);
    if(head) centred(70, head);
    outline(40, 100, 343, 115, 0);
    if(max > 0) vfill(41, 101, 41 + 301 * (at > max ? max : at) / max, 114, 0x001F);
    if(at >= max) { sys_box_pop(); open = 0; }
    sys_putdisp();
}

struct bar { int i1, max, height, pos, i5; u16 left, top, h, w; };
static void sys_scrollbar(struct bar *b)
{
    int y0 = b->top + 24, h = b->h, max = b->max > 0 ? b->max : 1, t, n;
    vfill(b->left, y0, b->left + b->w - 1, y0 + h - 1, 0xC618);
    n = h * b->height / max;
    if(n < 6) n = 6;
    if(n > h) n = h;
    t = h * b->pos / max;
    if(t > h - n) t = h - n;
    vfill(b->left, y0 + t, b->left + b->w - 1, y0 + t + n - 1, 0x001F);
}

/* The labels over F1-F6: pictures of 64 x 24 in the fx-CG50's OS, by number; here the word, if it is known */
static const struct { u16 n; const char *s; } labels[] = {
    { 0x0006, "FILE" }, { 0x0034, "COPY" }, { 0x0037, "SELECT" }, { 0x0038, "DELETE" }, { 0x005F, "INITIAL" },
    { 0x0069, "CUT" }, { 0x0102, "SAVE AS" }, { 0x0104, "DEL-ALL" }, { 0x011C, "VARS" }, { 0x012A, "MATH" },
    { 0x0149, "CLEAR" }, { 0x015F, "EDIT" }, { 0x0165, "PASTE" }, { 0x0185, "RENAME" }, { 0x0186, "NEW" },
    { 0x0187, "SAVE" }, { 0x0188, "OPEN" }, { 0x018C, "MENU" }, { 0x01FC, "JUMP" }, { 0x02A1, "CHAR" },
    { 0x0307, "A\xE5\xA0" "a" }, { 0x036F, "<" }, { 0x0370, ">" }, { 0x038E, "LOAD" }, { 0x03B1, "OPEN" }, { 0x03B4, "NEW" },
    { 0x03B7, "SORT" }, { 0x03DF, "VERSION" }, { 0x03E4, "SET UP" }, { 0x03E7, "OPTION" }, { 0x03FD, "HELP" },
    { 0x040A, "RUN" }, { 0x049D, "INFO" }, { 0x049F, "VIEW" }, { 0x04A3, "NEXT" }, { 0x04A4, "FINISH" },
};
static u32 fkeys[8][1 + 48];                    /* the number, then a 64 x 24 picture of dots */
static int fkey_next;

static void sys_fkey(int n, u32 **out)
{
    u32 *p;
    int i, r, w;
    char f[8] = "";
    const char *s = 0;
    static u16 line[64 * 24];

    for(i = 0; i < N(fkeys); i++)
        if(fkeys[i][0] == (u32)n + 1) { *out = fkeys[i] + 1; return; }
    p = fkeys[fkey_next];
    fkey_next = (fkey_next + 1) % N(fkeys);
    p[0] = n + 1;
    memset(p + 1, 0, 48 * 4);
    *out = p + 1;
    if(n <= 0) return;
    for(i = 0; i < N(labels); i++)
        if(labels[i].n == n) s = labels[i].s;
    if(!s) { str_num(f, n, 10, 1, sizeof f); s = f; }
    memset(line, 0, sizeof line);
    for(r = 4; r < 23; r++) for(i = 1; i < 63; i++) line[r * 64 + i] = 1;
    w = font_text(0, 0, 0, 0, 0, F_NARROW, s, 0, 0);
    font_text(line, 64, 24, (64 - w) / 2, 6, F_NARROW, s, 0, 1);
    for(r = 0; r < 24; r++)
        for(i = 0; i < 64; i++)
            if(line[r * 64 + i]) p[1 + r * 2 + (i >> 5)] |= 0x80000000u >> (i & 31);
}

static void sys_fkey_show(int pos, const u8 *px)
{
    int r, i;
    if(pos < 0 || pos > 5) return;
    for(r = 0; r < 24; r++)
        for(i = 0; i < 64; i++)
            VRAM[(192 + r) * 384 + 64 * pos + i] = px[r * 8 + (i >> 3)] >> (7 - (i & 7)) & 1 ? 0 : 0xFFFF;
}

/* ---- a line of text being typed ---- */

static void sys_mb_show(const char *s, int start, int pos, int x, int y)
{
    int i, n = 0;
    for(i = 0; i < start && s[i]; i++) {}
    vfill(18 * (x - 1), 24 * y, 383, 24 * y + 23, 0xFFFF);
    cells(18 * (x - 1), 24 * y, s + i, 0, 0, 0xFFFF, 22 - x);
    for(; i < pos && s[i]; i++, n++)
        if(((u8)s[i] == 0x7F || (u8)s[i] >= 0xE5) && s[i + 1]) i++;
    i = 18 * (x - 1 + n);
    vfill(i, 24 * y + 1, i + 1, 24 * y + 22, key_mod == 1 ? 0xF81F : key_mod ? 0xF800 : 0);
}

static int sys_mb_char(char *s, int max, int pos, int c)
{
    int n = str_len(s), w = c > 0xFF ? 2 : 1, i;
    if(n + w >= max || c <= 0) return pos;
    for(i = n; i >= pos; i--) s[i + w] = s[i];
    if(w == 2) s[pos] = c >> 8;
    s[pos + w - 1] = c;
    return pos + w;
}

static void sys_mb_ctrl(char *s, int max, int *start, int *pos, int *key, int x, int y)
{
    int n = str_len(s), i;
    (void)max;
    if(*key == 30020 && *pos > 0) (*pos)--;
    else if(*key == 30021 && *pos < n) (*pos)++;
    else if(*key == 30025 && *pos > 0) {
        for(i = --*pos; i < n; i++) s[i] = s[i + 1];
    }
    else if(*key == 30015) { s[0] = 0; *pos = *start = 0; }
    else return;
    if(*pos < *start) *start = *pos;
    if(*pos - *start > 21 - x) *start = *pos - (21 - x);
    *key = 0;
    sys_mb_show(s, *start, *pos, x, y);
}

/* ---- time, settings, the rest ---- */

static int sys_elapsed(int t0, int ms)
{
    int d = (int)ticks() - t0;
    if(d < 0) d += 86400 * 128;
    return (u32)d * 1000 / 128 >= (u32)ms;
}
static void sys_time(u32 *h, u32 *m, u32 *s, u32 *ms)   /* as the clock holds them: 0x59 is 59 */
{
    *h = R8(0xA413FEC6u);
    *m = R8(0xA413FEC4u);
    *s = R8(0xA413FEC2u);
    *ms = (R8(0xA413FEC0u) & 0x7F) * 1000 / 128;
}
static void sys_wait_us(int us)
{
    u32 t0 = ticks(), n = (u32)us * 128 / 1000000 + 1;
    while(((ticks() - t0) & 0xFFFFFF) < n) {}
}
static void sys_wait_100us(int n) { sys_wait_us(n * 100); }

static u8 setup[256];
static int sys_getsetup(int n) { return n == 0x14 ? key_mod : setup[n & 0xFF]; }
static void sys_setsetup(int n, int v)
{
    if(n == 0x14) key_mod = v;
    else setup[n & 0xFF] = v;
}

static int sys_osversion(u8 *major, u8 *minor, u16 *release, u16 *build)
{
    *major = 3; *minor = 60; *release = 0; *build = 0;
    return 1;
}
static void sys_quit_handler(void (*f)(void)) { quit_handler = f; }
static void sys_restart(void) { leave(-1); }
static void sys_poweroff(int logo) { (void)logo; os.poweroff(1); keys_reset(); }
static int sys_timer_install(int id, void (*fn)(void), int ms) { return os.timer_install(id, fn, ms); }
static void sys_itoa(int n, char *s)
{
    s[0] = 0;
    if(n < 0) { str_add(s, "\x99", 3); n = -n; }
    str_num(s, n, 10, 1, 13);
}

static int sys_strlen(const char *s) { return str_len(s); }
static void sys_strtoname(u16 *d, const u8 *s, int n)
{
    while(n-- > 0 && (*d++ = *s++)) {}
}
static void sys_nametostr(char *d, const u16 *s, int n)
{
    while(n-- > 0 && (*d++ = (char)*s++)) {}
}
static int up(int c) { return c >= 'a' && c <= 'z' ? c - 32 : c; }
static int sys_strcmpi(const char *a, const char *b)
{
    while(*a && up(*a) == up(*b)) a++, b++;
    return up(*a) - up(*b);
}
static int sys_matchmask(const u16 *mask, const u16 *name)
{
    for(; *mask; mask++, name++) {
        if(*mask == '*') {
            for(;; name++) {
                if(sys_matchmask(mask + 1, name)) return 1;
                if(!*name) return 0;
            }
        }
        if(!*name || (*mask != '?' && up(*mask) != up(*name))) return 0;
    }
    return !*name;
}
static int sys_mediafree(u16 *media, int *out) { (void)media; out[0] = 0; out[1] = 4 << 20; return 0; }
static int sys_mcsfree(int *a) { *a = 32768; return 0; }
static int sys_mcsstate(int *a, int *b, int *c) { *a = 32768; *b = 0; *c = 32768; return 0; }

/* The cable: nobody at the other end */
static u8 serial_open;
static int sys_serial_open(u8 *mode) { (void)mode; if(serial_open) return 3; serial_open = 1; return 0; }
static int sys_serial_close(int mode) { (void)mode; serial_open = 0; return 0; }
static int sys_serial_isopen(void) { return serial_open ? 1 : 3; }
static int sys_serial_read(u8 *out, int n, s16 *got) { (void)out; (void)n; if(got) *got = 0; return 1; }
static int sys_serial_free(void) { return 256; }

/* ---- the table ---- */

static const struct { u16 n; void *fn; } list[] = {
    { 0x000C, call_tlb }, { 0x0029, ret1 }, { 0x0031, sys_getsetup }, { 0x0032, sys_setsetup },
    { 0x002B, sys_osversion }, { 0x0129, ret0 }, { 0x012B, ret0 }, { 0x026B, sys_setpoint_dd }, { 0x02AA, sys_fill_dd },
    { 0x02BB, sys_headerline }, { 0x02BF, ret0 }, { 0x0C2C, sys_no_icon }, { 0x1300, ret0 }, { 0x1515, ret0 }, { 0x1516, ret0 },
    { 0x17FC, ret0 }, { 0x08CA, ret0 }, { 0x091E, ret0 }, { 0x1B0B, ret0 }, { 0x12D4, ret0 }, { 0x12D5, ret1 }, { 0x1533, ret0 }, { 0x1D85, ret0 }, { 0x1D86, ret0 }, { 0x1D87, ret0 },
    { 0x0111, ret0 }, { 0x0EA0, ret0 }, { 0x0EA1, ret0 },
    { 0x0131, sys_fkey_show }, { 0x12F3, sys_fkey },
    { 0x0199, ret0 }, { 0x01A2, lcd_reg }, { 0x01A3, sys_dma_range }, { 0x01A6, ret0 },
    { 0x01E9, sys_miniglyph }, { 0x01F9, sys_print }, { 0x021B, sys_printminimini },
    { 0x0239, sys_printcxy }, { 0x023B, sys_printglyph }, { 0x025F, sys_putdisp }, { 0x0260, sys_putdisp_stripe },
    { 0x0263, sys_setpoint }, { 0x0267, sys_getpoint }, { 0x0272, sys_allclr }, { 0x0275, sys_fill },
    { 0x02A3, sys_framecolor }, { 0x02A8, sys_drawframe }, { 0x02B2, sys_areaclr },
    { 0x02B7, sys_status_enable }, { 0x02B8, sys_status_flags }, { 0x1D77, sys_status_message },
    { 0x1D7F, ret0 }, { 0x1D81, sys_status_show },
    { 0x02C0, sys_time }, { 0x02C1, sys_ticks }, { 0x02C2, sys_elapsed }, { 0x02C7, ret0 }, { 0x11DE, ret0 },
    { 0x08C7, ret0 }, { 0x08C8, ret0 }, { 0x08D9, sys_timer_install },
    { 0x0921, ret0 }, { 0x0924, sys_rectangle }, { 0x0926, sys_fullrect },
    { 0x0C01, sys_error_message }, { 0x12FC, sys_localize }, { 0x18EC, sys_printxy2 }, { 0x1E4B, sys_message_box },
    { 0x0D39, sys_prgm_getkey }, { 0x0EAB, sys_getkey }, { 0x12BF, sys_getkeywait }, { 0x12C6, sys_putkeycode },
    { 0x12C7, sys_clearkeys }, { 0x1E60, ret0 }, { 0x1E99, ret0 }, { 0x1EA6, ret0 }, { 0x1EA7, ret0 },
    { 0x1511, memset }, { 0x1DD0, memcpy }, { 0x1DD1, memcmp }, { 0x115E, memcmp }, { 0x1635, sys_strcmpi },
    { 0x1163, mb_count }, { 0x1170, sys_itoa }, { 0x1349, sys_strlen },
    { 0x1187, sys_restart }, { 0x1839, sys_poweroff }, { 0x1E6E, sys_quit_handler },
    { 0x1BB4, sys_wait_ms }, { 0x11D6, sys_wait_us }, { 0x11D7, sys_wait_100us },
    { 0x120E, sys_mb_ctrl }, { 0x121D, sys_mb_show }, { 0x1224, sys_mb_char },
    { 0x151A, mcs_write_item }, { 0x1532, sys_mcsfree }, { 0x1529, sys_mcsstate }, { 0x154B, ret0 },
    { 0x154D, mcs_put }, { 0x1552, mcs_overwrite }, { 0x1558, mcs_delete }, { 0x1562, mcs_get_len },
    { 0x1563, mcs_get_data },
    { 0x17F7, sys_box_push }, { 0x17F9, sys_box_pop }, { 0x1809, sys_progress },
    { 0x1863, sys_locate }, { 0x1883, sys_printline }, { 0x18F9, sys_printxy }, { 0x1A0A, sys_scrollbar },
    { 0x1BB7, sys_serial_open }, { 0x1BB8, sys_serial_close }, { 0x1BB9, ret1 }, { 0x1BBA, sys_serial_read },
    { 0x1BBB, ret1 }, { 0x1BBC, ret0 }, { 0x1BBD, ret0 }, { 0x1BBE, ret0 }, { 0x1BBF, ret0 },
    { 0x1BC0, sys_serial_free }, { 0x1BC1, ret0 }, { 0x1BC2, ret0 }, { 0x1BC6, sys_serial_isopen },
    { 0x12D9, ret1 }, { 0x1186, ret1 }, { 0x1E8F, ret0 }, { 0x1E91, ret1 },
    { 0x1DA3, sys_open }, { 0x1DA5, sys_mediafree }, { 0x1DAE, sys_create }, { 0x1DB3, sys_rename }, { 0x1DB4, sys_remove },
    { 0x1DDA, sys_matchmask }, { 0x1DDB, sys_nametostr }, { 0x1DDC, sys_strtoname },
    { 0x1E50, sys_vram2 }, { 0x1E62, sys_savevram }, { 0x1E63, sys_loadvram }, { 0x1EF8, ret0 },
    { 0x1F42, heap_free }, { 0x1F44, heap_alloc }, { 0x1F46, heap_realloc },
};
static const struct { u16 n; u8 at; } direct[] = {      /* the OS's own, by their place in struct os */
#define AT(f) (u8)(__builtin_offsetof(struct os, f) / 4)
    { 0x01E6, AT(vram) }, { 0x023C, AT(printmini) }, { 0x0D09, 0 },
    { 0x1DA4, AT(close) }, { 0x1DA6, AT(size) }, { 0x1DA9, AT(seek) }, { 0x1DAA, AT(block) }, { 0x1DAB, AT(tell) },
    { 0x1DAC, AT(read) }, { 0x1DAF, AT(write) },
    { 0x1DB6, AT(findfirst) }, { 0x1DB7, AT(findfirst) }, { 0x1DB8, AT(findnext) }, { 0x1DB9, AT(findnext) },
    { 0x1DBA, AT(findclose) }, { 0x08DA, AT(timer_remove) }, { 0x08DB, AT(timer_start) }, { 0x08DC, AT(timer_stop) },
};

static void sys_mmprint(int x, int y, const char *s, int mode, int xl, int p6, int p7, int fg, int bg, int wr, int p11)
{
    os.printmini(&x, &y, s, mode, xl, p6, p7, fg, bg, wr, p11);
}

void calls_init(void)
{
    int i, k = 1;
    for(i = 0; i < N(list); i++) { call_table[k] = list[i].fn; call_index[list[i].n] = k++; }
    for(i = 0; i < N(direct); i++) {
        call_table[k] = direct[i].at || direct[i].n != 0x0D09 ? ((void **)&os)[direct[i].at] : (void *)sys_mmprint;
        call_index[direct[i].n] = k++;
    }
}

static u16 passed[16];
static int n_passed;

void calls_reset(void)
{
    quit_handler = 0;
    n_passed = n_boxes = serial_open = 0;
    status_off = 1;
    status[0] = 0;
    cur_x = cur_y = 1;
    fkey_next = 0;
    border = 0xFFFF;
    memset(fkeys, 0, sizeof fkeys);
    memset(setup, 0, sizeof setup);
}

int call_unknown(u32 n)
{
    char a[64] = "", b[48] = "this calculator hasn't got (call ";
    int i;
    for(i = 0; i < n_passed; i++)
        if(passed[i] == (u16)n) return 0;
    str_add(a, cur.name, sizeof a);
    str_add(a, " needs something that", sizeof a);
    str_num(b, n, 16, 4, sizeof b);
    str_add(b, ").", sizeof b);
    if(!ui_ask(a, b, "Go on without", "Exit")) leave(-3);
    if(n_passed < N(passed)) passed[n_passed++] = n;
    return 0;
}
