/* Host stand-in for lib/cg.h (CG100+ simulator): display + keys only. */
#ifndef CG_H
#define CG_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <gint/display.h>
#include "../../lib/clock.h"     /* CLK1: the real lib/clock.c, built with CG_CLOCK_HOST (build.sh) */
enum {
    K_ON = 0x91, K_HOME = 0x92, K_PREVTAB = 0x93, K_UP = 0x94, K_NEXTTAB = 0x95, K_PGUP = 0x96,
    K_SETTINGS = 0x81, K_BACK = 0x82, K_LEFT = 0x83, K_OK = 0x84, K_RIGHT = 0x85, K_PGDOWN = 0x86,
    K_SHIFT = 0x71, K_ALPHA = 0x72, K_VARIABLE = 0x73, K_DOWN = 0x74, K_CATALOG = 0x75, K_TOOLS = 0x76,
    K_XTT = 0x61, K_FRAC = 0x62, K_SQRT = 0x63, K_POW = 0x64, K_SQUARE = 0x65, K_EXP = 0x66,
    K_COMMA = 0x51, K_SIN = 0x52, K_COS = 0x53, K_TAN = 0x54, K_LPAR = 0x55, K_RPAR = 0x56,
    K_7 = 0x41, K_8 = 0x42, K_9 = 0x43, K_DEL = 0x44,
    K_4 = 0x31, K_5 = 0x32, K_6 = 0x33, K_MUL = 0x34, K_DIV = 0x35,
    K_1 = 0x21, K_2 = 0x22, K_3 = 0x23, K_PLUS = 0x24, K_MINUS = 0x25,
    K_0 = 0x11, K_DOT = 0x12, K_EXP10 = 0x13, K_FORMAT = 0x14, K_EXE = 0x15,
    K_AC = 0x07,
};
int key_wait(void);
int key_wait_timeout(int ms);
/* EZ2: as lib/cg.h (OS 02.20's repeat, ez2test checks they agree); a key
   script's "RIGHT:1500" is RIGHT held 1.5 s, sim.c */
#define KEY_REPEAT_FIRST_MS 500
#define KEY_REPEAT_NEXT_MS  50
/* V110DAILY: CG100+'s extras (key_accel, set by cgos's keywait.c): an arrow held on speeds up evenly,
   every 50 ms until it has been held KEY_ACCEL_FROM_MS, then each gap a little shorter, down to
   KEY_REPEAT_FAST_MS at KEY_ACCEL_TO_MS (20 a second to 33, no jumps). DEL keeps 50 ms. With the
   extras off, OS 02.20's own 500 / 50 ms. */
#define KEY_REPEAT_FAST_MS  30
#define KEY_ACCEL_FROM_MS   1500
#define KEY_ACCEL_TO_MS     2500
extern bool key_accel;
static inline int key_repeat_gap(int held_ms, bool accel)
{
    if(!accel || held_ms <= KEY_ACCEL_FROM_MS) return KEY_REPEAT_NEXT_MS;
    if(held_ms >= KEY_ACCEL_TO_MS) return KEY_REPEAT_FAST_MS;
    return KEY_REPEAT_NEXT_MS - (KEY_REPEAT_NEXT_MS - KEY_REPEAT_FAST_MS) * (held_ms - KEY_ACCEL_FROM_MS)
        / (KEY_ACCEL_TO_MS - KEY_ACCEL_FROM_MS);
}
/* V200HOLD: with key_accel, a key that does not repeat by itself (PAGE UP, PAGE DOWN, + and - as zoom) repeats when the
   program asks for it, each time it was given the key and did something that can go on: the next one comes
   KEY_HOLD_FIRST_MS after the press, then every KEY_HOLD_NEXT_MS, if the key is still down. Not asked (the end of the
   list, a screen where the key is a switch): the key stays one press. */
#define KEY_HOLD_FIRST_MS 400
#define KEY_HOLD_NEXT_MS  150
void key_hold_on(void);
extern bool key_type_repeats;    /* V200CATBACK (lib/cg.h): a key that typed goes on typing */
void key_type_on(int code);
void key_type_off(void);
extern bool key_del_repeats;     /* KEYS1 (lib/keys.c): DEL repeats too */
int key_held_ms(void);
int key_repeat_left(void);      /* V200GLIDE: as lib/cg.h */
extern uint32_t key_last_at;     /* V110FIXES: cg_ms() of the last press (0: none) */
void key_wait_release(void);
bool cg_remote_connected(void);
void cg_kill_chord(bool enabled);
bool cg_remote_open(void);
bool cg_remote_busy(void);
bool cg_remote_start(void);
void cg_remote_stop(void);
void cg_remote_hold(void);      /* V110FIXES (lib/linkplan.h) */
void cg_remote_release(void);
/* V101FILES (lib/usbflash.h): the cable (SIM_USB: 0 by default, 1 in, -1 an
   OS not known) and the OS's USB Flash (the simulator: SIM_USB_FILE=host:name
   puts that file in My files as a drag would, and TEXTLOG says it ran) */
int cg_usb_cable(void);
/* V200CABLE (lib/usbflash.h, lib/cable.h) */
typedef enum { CG_USB_FLASH, CG_USB_UPDATE, CG_USB_RECEIVER, CG_USB_VIEWER } cg_usb_kind_t;
bool cg_usb_session(cg_usb_kind_t kind);
/* V210USBSCREENS: our pages in it. SIM_USB_OWN=<file>: each drawn, one after the other, 396 x 224 x 2 bytes; SIM_USB_SAID: how it ends */
typedef enum { CG_PAGE_START, CG_PAGE_ON, CG_PAGE_SAVING, CG_PAGE_CASIO } cg_usb_page_t;
uint16_t const *cg_usb_page(cg_usb_kind_t kind, cg_usb_page_t page);
int cg_usb_said(void);
typedef enum { CG_CABLE_OUT, CG_CABLE_IN, CG_CABLE_ASKING, CG_CABLE_LINKED, CG_CABLE_CASIO, CG_CABLE_SCREEN, CG_CABLE_SHOWN } cg_cable_t;
cg_cable_t cg_cable_state(void);
bool cg_remote_used(void);
/* V200CASIOLINK: Screen Receiver (SIM_USB=2: a computer sees it) */
bool cg_screen_on(void);
void cg_screen_stop(char const *why);
uint32_t cg_ms(void);
uint32_t cg_us(void);
void cg_sleep_ms(int ms);
void cg_tick_ms(int ms);
void cg_idle(void);
void cg_update_rect(int x0, int y0, int x1, int y1);
int file_read(char const *name, void *buf, int max);
int file_read_part(char const *name, int offset, void *buf, int size);
int file_write(char const *name, void const *data, int size);
int file_write_part(char const *name, int offset, void const *data, int size, int total);
int file_write_part_exact(char const *name, int offset, void const *data, int size, int total);/* V1APPS: as lib/cg.h's */
#define FILE_NAME_MAX 40
typedef struct { char name[FILE_NAME_MAX + 1]; bool folder; uint32_t size; uint8_t cut; } file_find_t;
int file_find(char const *pattern, file_find_t *out, int max);
int file_find_all(char const *pattern, file_find_t *out, int max);     /* V101FILES (lib/cg.h) */
typedef struct { char name[FILE_NAME_MAX + 1]; uint32_t size; } file_entry_t;
int file_list(char const *pattern, file_entry_t *out, int max);
/* V200SELFTEST: as lib/cg.h's */
enum { CG_OP_READ, CG_OP_WRITE, CG_OP_SIZE, CG_OP_DELETE, CG_OP_WRITE_PART, CG_OP_READ_PART, CG_OP_FIND, CG_OP_MKDIR, CG_OP_FINDALL,
    CG_OP_RENAME, CG_OP_CREATE, CG_OP_WRITE_AT, CG_OP_PAGES };
typedef struct { int op; char const *name, *to; void *buf; int size, offset, total; } cg_file_call_t;
#define CG_FILE_REAL (-32768)
extern int (*cg_file_fake)(cg_file_call_t const *c);
extern bool cg_keys_off;
extern volatile uint32_t cg_key_looks;
int file_write_exact(char const *name, void const *data, int size);
int file_create(char const *name);
int file_write_at(char const *name, int offset, void const *data, int size);
bool cg_remote_busy(void);
int file_size(char const *name);
int file_delete(char const *name);
int file_rename(char const *from, char const *to);      /* V1APPS2: as lib/cg.h's */
extern bool (*cg_file_busy)(int what);     /* V110POLISH: lib/cg.h */
#endif
