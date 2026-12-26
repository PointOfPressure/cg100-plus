/* A small fx-CG50 add-in for tests/v210cg50test.py: it calls that calculator's OS by number and uses its hardware
 * directly, as real ones do, one thing for each key. What it found is text at the start of its variables. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define R16(a) (*(volatile u16 *)(a))
#define R32(a) (*(volatile u32 *)(a))

__asm__(".section .text.start\n.global _start\n_start: mov.l 1f, r0\n jmp @r0\n nop\n.align 2\n1: .long _main\n.text\n");
#define CALL(name, n) __asm__(".align 2\n.global _" #name "\n_" #name ": mov.l 1f, r2\n mov.l 2f, r0\n jmp @r2\n nop\n" \
                              ".align 2\n1: .long 0x80020070\n2: .long " #n "\n")
CALL(GetKey, 0x0EAB); CALL(PutDisp, 0x025F); CALL(AllClr, 0x0272); CALL(PrintXY, 0x18F9);
CALL(malloc, 0x1F44); CALL(free, 0x1F42); CALL(realloc, 0x1F46); CALL(Ticks, 0x02C1); CALL(Wait_ms, 0x1BB4);
CALL(Open, 0x1DA3); CALL(Close, 0x1DA4); CALL(Size, 0x1DA6); CALL(Read, 0x1DAC); CALL(Write, 0x1DAF);
CALL(Create, 0x1DAE); CALL(Remove, 0x1DB4); CALL(McsPut, 0x154D); CALL(McsLen, 0x1562); CALL(McsGet, 0x1563);
CALL(McsDel, 0x1558); CALL(SetPoint, 0x0263); CALL(Nothing, 0x1FFE);
int GetKey(int *), PrintXY(int, int, const char *, int, int), Ticks(void), Nothing(void);
void SetPoint(int, int, int), PutDisp(void), AllClr(void), free(void *), Wait_ms(int);
void *malloc(int), *realloc(void *, int);
int Open(const u16 *, int), Close(int), Size(int), Read(int, void *, int, int), Write(int, const void *, int);
int Create(const u16 *, int, int *), Remove(const u16 *);
int McsPut(const char *, const char *, int, const void *), McsLen(const char *, const char *, int *);
int McsGet(int, int, void *), McsDel(const char *, const char *);

static char log[512] __attribute__((section(".bss.log")));
static int at;

static void say(const char *s, int v)
{
    int i;
    while(*s) log[at++] = *s++;
    log[at++] = '=';
    for(i = 28; i >= 0; i -= 4) {
        int d = v >> i & 15;
        if(!(v >> i) && i) continue;
        log[at++] = d < 10 ? '0' + d : 'A' - 10 + d;
    }
    log[at++] = ' ';
    log[at] = 0;
}

static void screen(void)
{
    static const u16 bar[4] = { 0xF800, 0x07E0, 0x001F, 0x0000 };
    int x, y;
    AllClr();
    PrintXY(1, 1, "  T50", 0, 0);
    for(y = 100; y < 140; y++)
        for(x = 0; x < 384; x++) ((volatile u16 *)0xA8000000)[y * 384 + x] = bar[x / 96];
    PutDisp();
}

static void heap(void)
{
    u8 *a = malloc(1000), *b = malloc(5000), *c;
    int i, bad = !a || !b;
    for(i = 0; i < 1000 && !bad; i++) a[i] = i;
    for(i = 0; i < 5000 && !bad; i++) b[i] = 7;
    c = realloc(a, 20000);
    for(i = 0; c && i < 1000; i++) bad |= c[i] != (u8)i;
    say("heap", bad || !c);
    say("huge", (int)malloc(0x700000));
    free(b);
    free(c);
}

static void own_file(void)
{
    static const u16 name[] = u"\\\\fls0\\T50.DAT";
    char buf[8] = "";
    int n = 6, fd;
    say("create", Create(name, 1, &n));
    fd = Open(name, 3);
    say("write", Write(fd, "hello", 6));
    Close(fd);
    fd = Open(name, 1);
    say("size", Size(fd));
    say("read", Read(fd, buf, 6, 0));
    Close(fd);
    say("same", buf[0] == 'h' && buf[4] == 'o' && !buf[5]);
    say("remove", Remove(name));
    say("gone", Open(name, 1) < 0);
}

static void other_file(void)
{
    static const u16 name[] = u"\\\\fls0\\OTHER.TXT";
    int fd = Open(name, 3);
    say("other", fd < 0 ? fd : 1);
    if(fd < 0) return;
    say("wrote", Write(fd, "ME", 2));
    Close(fd);
}

static void mcs(void)
{
    char b[8] = "";
    int n = 0;
    say("put", McsPut("main", "T50", 5, "abcd"));
    say("len", McsLen("main", "T50", &n));
    say("n", n);
    McsGet(0, 5, b);
    say("same", b[0] == 'a' && b[3] == 'd');
    say("del", McsDel("main", "T50"));
    say("then", McsLen("main", "T50", &n));
}

static void keyboard(void)                      /* F1 held: row 9, column 6 on an fx-CG50 */
{
    int t = Ticks(), w;
    do w = R16(0xA44B0008) >> 8;
    while(!w && Ticks() - t < 600);
    say("kiu", w);
    say("six", R16(0xA44B0000) | R16(0xA44B0002) | R16(0xA44B0004) | R16(0xA44B0006));
}

/* The DMA, as gint and libfxcg use it: over its own memory, then over the layer's code */
static int dma_to(u32 to)
{
    int t = Ticks();
    R32(0xA4150030) &= ~(1 << 21);
    R16(0xFE008060) = 1;
    R32(0xFE00802C) = 0;
    R32(0xFE008020) = 0x0C000000 + 100 * 768;
    R32(0xFE008024) = to;
    R32(0xFE008028) = 24;                       /* a row: 24 times 32 bytes */
    R32(0xFE00802C) = 0x00105401;
    while(!(R32(0xFE00802C) & 2) && Ticks() - t < 30) {}
    t = R32(0xFE00802C) & 2;
    R32(0xFE00802C) = 0;
    return t;
}

static void dma(void)
{
    u32 half = 0x54000010;                      /* a compiler's way to 0xA8000020: doubled where it is used */
    __asm__("" : "+r"(half));
    say("half", half);
    say("own", dma_to(0x0C170000));
    say("red", R16(0xAC170000));
    say("not", dma_to(0x0C7E2000));
}

int main(void)
{
    extern char _end[];
    char *p;
    int key, t;

    for(p = log; p < _end; p++) *p = 0;
    say("start", 1);
    for(;;) {
        screen();
        GetKey(&key);
        switch(key) {
        case '1': heap(); break;
        case '2': own_file(); break;
        case '3': other_file(); break;
        case '4': say("guard", Remove(u"\\\\fls0\\CGOS.g3a")); break;
        case '5': say("unknown", Nothing()); break;
        case '6': say("before", 1); say("bad", R32(0x20000000)); break;
        case '7': say("loop", 1); for(;;) __asm__ volatile("");
        case 0x89: say("busy", 1); for(;;) SetPoint(5, 5, 0);      /* + */
        case 0x99: dma(); break;                          /* - */
        case '8': keyboard(); break;
        case '9': t = Ticks(); Wait_ms(500); say("ticks", Ticks() - t); break;
        case '0': mcs(); break;
        case '.': say("flash", 1); R16(0xA0000AAA) = 0xAA; say("written", 1); break;
        case 30002: say("exit", 1); return 0;
        default: say("key", key);
        }
        if(at > 400) at = 0;
    }
}
