/* DIMWAKE: lib/backlight.c on the host (tests/bat1test.py puts these host_ names in place of its addresses in a copy,
   LIGHT_C), with a panel made up here. Each line: NAME duty=<the LEDs' duty now> en2=<0 or 1> */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static uint32_t host_shadow;
static uint8_t host_applied, host_user, host_pr, host_pn;
static char const host_version[] = "02.20.0000";
static int id, reg, duty;
static void host_cmd(int c) { reg = c; }
static void host_data(int v) { if(reg == 0x51 || reg == 0x5A1) duty = v; }
static int host_read(void) { return reg == 0xDA ? id : reg == 0x5B0 ? duty : 0; }
enum { HWCALC, HWCALC_FXCG100 = 7 };
static int gint[1] = { HWCALC_FXCG100 };
#define dma_transfer_wait(c)
#define cpu_atomic_start()
#define cpu_atomic_end()

#include LIGHT_C

/* the light as the OS left it, before CG100+ starts */
static void os_left(int lcd, int d, int applied)
{
    id = lcd; duty = d; host_shadow = d; host_applied = applied; host_user = 3; host_pn = 0;
    ready = false;
}
static void say(char const *name) { printf("%s_%s duty=%d en2=%d\n", id ? "new" : "old", name, duty, host_pn >> 4 & 1); }

int main(void)
{
    for(int lcd = 0; lcd <= 0x32; lcd += 0x32) {
        bool ok;
        int dark = lcd ? 0x0A : 0x14;
        os_left(lcd, 0xD2, 3); backlight_init(); say("start");
        backlight_dim(); say("dim");
        backlight_on(); say("key");
        os_left(lcd, dark, 0); backlight_init(); say("start_dimmed");
        backlight_dim(); backlight_on(); say("start_dimmed_key");
        os_left(lcd, 0, 0); backlight_init(); backlight_dim(); backlight_on(); say("start_dark_key");
        /* CG100+'s own level, and the light read again while it is dimmed (a page, or after ON) */
        os_left(lcd, 0xD2, 3); backlight_init(); backlight_set(25);
        backlight_dim(); backlight_init(); say("again_dimmed");
        backlight_dim(); backlight_on(); say("again_dimmed_key");
        /* ON: the OS's level, then CG100+'s own on top, and a wake that comes after it */
        os_left(lcd, 0xD2, 3); backlight_init(); backlight_set(25); backlight_on(); say("own_after_on");
        /* a level as low as the dimmed one that was picked stays */
        backlight_set(lcd ? 8 : 12); backlight_init(); say("low_again");
        backlight_dim(); backlight_on(); say("low_key");
        backlight_off(); backlight_on(); say("low_off_on");
        /* an off outside CG100+ while the light was dimmed: the OS's user level is 0 */
        os_left(lcd, dark, 0); host_user = 0; ok = backlight_init(); say("user0");
        printf("%s_user0_level ok=%d user=%d\n", id ? "new" : "old", ok, host_user);
        backlight_dim(); backlight_on(); say("user0_key");
        backlight_restore(); say("user0_quit");
        /* ... and as ON left it: the OS's level 1 */
        os_left(lcd, 0x4B, 1); host_user = 0; backlight_init(); say("user0_on");
        /* the darkest level a user can pick is no damage; nor is a byte that is no level at all ours to touch */
        os_left(lcd, 0x4B, 1); host_user = 1; backlight_init(); say("user1");
        os_left(lcd, 0x4B, 1); host_user = 9; ok = backlight_init();
        printf("%s_user9_level ok=%d user=%d\n", id ? "new" : "old", ok, host_user);
    }
    return 0;
}
