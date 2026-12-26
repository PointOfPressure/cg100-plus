/* fx-CG50 add-ins on the fx-CG100: what the files of this folder share. */
#ifndef LAYER_H
#define LAYER_H

typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef signed char s8;
typedef short s16;

#define R8(a)  (*(volatile u8 *)(a))
#define R16(a) (*(volatile u16 *)(a))
#define R32(a) (*(volatile u32 *)(a))
#define N(a)   ((int)(sizeof(a) / sizeof((a)[0])))

/* Memory, from the top: the loader 0x8C7F0000, this code 0x8C7E0000, its variables 0x8C7C0000, then: */
#define UI_FB      0x8C790000u      /* 396 x 224, our own screens */
/* Under that two ways. An add-in made with gint has its own screen memory and heap, and may use 0x8C200000 to
 * 0x8C4E0000, free on an fx-CG50: its code goes as high as it can. The others get what the fx-CG50's OS has. */
#define VRAM2      0x8C767000u      /* 384 x 216: the second screen memory */
#define VRAM3      0x8C73E000u      /* SaveVRAM_1's */
#define LOW_TOP    0x8C670000u      /* the code ends in the 64 KiB under this; then 512 KiB of stack; */
#define LOW_HEAP   0x8C6F0000u      /* the add-in's malloc, up to VRAM3: 312 KiB, an fx-CG50's OS has 128 */
#define GINT_TOP   0x8C6F0000u
#define GINT_HEAP  0x8C770000u      /* up to UI_FB: 128 KiB */
#define STACK_SIZE 0x80000u         /* the stack, and gint's RAM under it */
#define CODE_MAX   0x200000u
#define ADDIN      0x00300000u
#define URAM       0x08100000u
#define URAM_P1    0x8C160000u
#define VRAM_SIZE  (384 * 216 * 2)

/* The OS's own functions (os.c); called as they are, with the MMU on, as gint does */
struct os {
    void (*putdisp)(void);
    u16 *(*vram)(void);
    void (*printmini)(int *x, int *y, const char *s, int mode, int xl, int p6, int p7, int fg, int bg, int wr, int p11);
    int (*open)(const u16 *path, int mode);
    int (*close)(int fd);
    int (*size)(int fd);
    int (*read)(int fd, void *buf, int size, int pos);
    int (*write)(int fd, const void *buf, int size);
    int (*seek)(int fd, int pos);
    int (*tell)(int fd);
    int (*create)(const u16 *path, int mode, int *size);
    int (*remove)(const u16 *path);
    int (*rename)(const u16 *from, const u16 *to);
    int (*block)(int fd, int off, void **p);
    int (*findfirst)(const u16 *pat, int *h, u16 *found, void *info);
    int (*findnext)(int h, u16 *found, void *info);
    int (*findclose)(int h);
    int (*timer_install)(int id, void (*fn)(void), int ms);
    int (*timer_remove)(int id);
    int (*timer_start)(int id);
    int (*timer_stop)(int id);
    void (*wait_ms)(int ms);
    void (*poweroff)(int logo);
};
extern struct os os;
int os_find(void);                  /* 0: an OS this isn't for */
u32 os_font(u32 a);                 /* a font's address in 02.20, on this OS */

/* start.S */
struct frame { u32 r[16], pr, gbr, mach, macl, spc, ssr; };
extern struct frame exc_frame;
int enter(u32 entry, u32 sp);
void leave(int code) __attribute__((noreturn));
void resume(struct frame *f) __attribute__((noreturn));
void gate(void);
void call_tlb(void);
extern char layer_vbr[], layer_exc[];
u32 get_vbr(void), get_sr(void);
void set_vbr(u32), set_sr(u32);
void utlb_set(int entry, u32 addr, u32 data);

/* util.c */
void *memcpy(void *d, const void *s, unsigned long n);
void *memset(void *d, int c, unsigned long n);
void *memmove(void *d, const void *s, unsigned long n);
int memcmp(const void *a, const void *b, unsigned long n);
int str_len(const char *s);
void str_add(char *d, const char *s, int size);
void str_num(char *d, u32 v, int base, int digits, int size);
void sync_code(u32 a, u32 len);     /* written code: to memory, and out of the instruction cache */

/* heap.c */
void heap_reset(u32 from, u32 to);
void *heap_alloc(int n);
void heap_free(void *p);
void *heap_realloc(void *p, int n);

/* addin.c */
struct addin {
    u16 path[64];
    char name[24];                  /* the file's name without .g3a */
    u32 hash;                       /* of the path: whose settings and files */
    u32 size, code;                 /* bytes, and where they are (P1) */
    u32 stack;                      /* its 512 KiB */
    int gint;                       /* made with gint: its own keyboard, screen and exception code */
};
extern struct addin cur;
extern int running;                 /* an add-in's code has been started */
int addin_is_cg50(const u16 *path);
int addin_run(const u16 *path);     /* 0, or -1 with ui_say done */
void addin_restore(void);
u8 *code_ptr(u32 a);                /* P1 address of the add-in's a, 0 if a isn't its */

/* trap.c */
extern int last_w, last_h, last_x, last_y;
extern u32 last_src;                /* where the last whole picture sent to the screen lies (P1) */
void trap_reset(void);
void lcd_window(int x0, int x1, int y0, int y1);
void lcd_rect(int x0, int x1, int y0, int y1, const u16 *px, int stride);
void lcd_fill(int x0, int x1, int y0, int y1, u16 c);
void lcd_reg(int n);
void lcd_reg_write(int n, int v);
void lcd_repaint(void);             /* the add-in's last picture again, after a dialog */

/* keys.c */
enum { K_ON = 0x7A, K_HOME = 0x6A, K_PREV = 0x5A, K_UP = 0x4A, K_NEXT = 0x3A, K_PGUP = 0x2A,
       K_SETTINGS = 0x79, K_BACK = 0x69, K_LEFT = 0x59, K_OK = 0x49, K_RIGHT = 0x39, K_PGDN = 0x29,
       K_SHIFT = 0x78, K_ALPHA = 0x68, K_VAR = 0x58, K_DOWN = 0x48, K_CATALOG = 0x38, K_TOOLS = 0x28,
       K_XTT = 0x77, K_FRAC = 0x67, K_SQRT = 0x57, K_POW = 0x47, K_SQUARE = 0x37, K_EXP = 0x27,
       K_COMMA = 0x76, K_SIN = 0x66, K_COS = 0x56, K_TAN = 0x46, K_LPAR = 0x36, K_RPAR = 0x26,
       K_7 = 0x75, K_8 = 0x65, K_9 = 0x55, K_DEL = 0x45, K_AC = 0x11, K_4 = 0x74, K_5 = 0x64, K_6 = 0x54,
       K_MUL = 0x44, K_DIV = 0x34, K_1 = 0x73, K_2 = 0x63, K_3 = 0x53, K_PLUS = 0x43, K_MINUS = 0x33,
       K_0 = 0x72, K_DOT = 0x62, K_EXP10 = 0x52, K_FORMAT = 0x42, K_EXE = 0x32 };
int key_down(int k);                /* now, on the real keyboard */
int home_down(void);
void keys_as_cg50(u16 *six);        /* the six key words an fx-CG50 would show */
int cg50_key(int k, int held);      /* the fx-CG50 key (gint's number) a key of this calculator is, 0 none */
int ui_key(void);                   /* waits for a new key press, for our own screens */
void ui_release(void);
void keys_reset(void);
int sys_getkey(int *key);
int sys_getkeywait(int *col, int *row, int type, int timeout, int menu, u16 *code);
void sys_prgm_getkey(u8 *p);
int sys_putkeycode(int x, int y, int code);
int sys_clearkeys(void);
extern int key_mod;                 /* setup setting 0x14: 1 SHIFT, 4 ALPHA, 0x84 ALPHA locked */
extern u8 home_wanted;              /* HOME was down in an interrupt inside a call: the next one opens our menu */
void look_home(void);
void wait_a_bit(void);              /* until the next interrupt, HOME looked at */
u32 ticks(void);                    /* 128 a second */

/* ui.c */
enum { F_MENU, F_BOLD, F_SMALL, F_NARROW };
int font_text(u16 *fb, int w, int h, int x, int y, int font, const char *s, u16 c, int draw);
int cell_text(u16 *fb, int w, int h, int x, int y, const char *s, u16 fg, int bg, int max);
void ui_say(const char *l1, const char *l2, const char *l3);        /* a message; any of EXE, OK, BACK ends it */
int ui_ask(const char *l1, const char *l2, const char *yes, const char *no);
void ui_menu(void);                 /* HOME: may not come back */
void ui_keys(void);                 /* the key sheet */
int ui_list(void);
void ui_home_entry(void);
void ui_crash_entry(void);
void ui_lost_entry(void);
extern struct frame held;
extern u32 crash_tea, crash_code;
extern int in_dialog;

/* store.c: CG50.CFG: each add-in's key set, and the files it may change */
void store_load(void);
void store_save(void);
int store_keyset(void);
void store_set_keyset(int v);
int store_owns(const u16 *path);
void store_own(const u16 *path);
int store_seen(void);
u32 path_hash(const u16 *p);

/* files.c, calls.c */
int sys_open(const u16 *path, int mode);
int sys_create(const u16 *path, int mode, int *size);
int sys_remove(const u16 *path);
int sys_rename(const u16 *a, const u16 *b);
extern int border;                  /* the colour round the OS's 384 x 216 */
void sys_drawframe(int c);
extern u8 call_index[0x2000];
extern void *call_table[256];
void calls_init(void);
void calls_reset(void);
int call_unknown(u32 n);
extern void (*quit_handler)(void);
int mcs_get_len(const char *dir, const char *item, int *len);
int mcs_get_data(int off, int len, void *buf);
int mcs_put(const char *dir, const char *item, int len, const void *buf);
int mcs_write_item(const char *dir, const char *item, int type, int len, const void *buf);
int mcs_overwrite(const char *dir, const char *item, int len, const void *buf, int off);
int mcs_delete(const char *dir, const char *item);
void mcs_load(void);
void mcs_save(void);
#endif
