/* HwBig (V1HW test add-in): 600 KiB of static data, past the 512 KiB older loaders map.
   It writes a pattern over all of it, reads it back, and says what it found and how much
   user RAM and free RAM (cg_ram_free) it has. EXE: the OS's USB Flash session (tests/v200usbtest.py: HwBigF is an
   add-in that runs from flash, so it must not go on when its file was changed meanwhile). BACK quits. */

#include "cg.h"
#include "usbflash.h"
#include <gint/mmu.h>
#include <gint/kmalloc.h>

static unsigned char big[600 * 1024];
#ifdef HWBIG_FLASH
char const cg_app_file[] = "HwBigF.g3a";     /* lib/usbflash.c looks at it again after a USB session */
/* 3.6 MiB of constant data: the code is past the loader's 3.4 MiB RAM limit, so it runs from flash */
static unsigned char const pad[3600 * 1024] = { 1 };
#endif

int main(void)
{
    if(!cg_init())
        return 1;

    for(unsigned i = 0; i < sizeof big; i++)
        big[i] = (unsigned char)(i * 7 + 3);
    unsigned bad = 0;
    for(unsigned i = 0; i < sizeof big; i++)
        bad += big[i] != (unsigned char)(i * 7 + 3);

#ifdef HWBIG_FLASH
    bad += *(unsigned char const volatile *)&pad[sizeof pad - 1] != 0;
#endif
    unsigned ram = cg_ram_free();       /* (as it was at the start: a USB session keeps some) */
#ifdef HWBIG_FLASH
again:
    ui_frame("HwBigF (flash)");
#else
    ui_frame("HwBig");
#endif
    dprint(8, 40, C_BLACK, "Static %u KiB: %s", (unsigned)(sizeof big / 1024), bad ? "BAD" : "OK");
    dprint(8, 60, C_BLACK, "User RAM %u KiB", (unsigned)(mmu_uram_size() / 1024));
    dprint(8, 80, C_BLACK, "Free RAM %u KiB", ram / 1024);
    /* the stack (a local's address, as P1) must lie outside every area the heap hands out */
    volatile int here = 0;
    uint32_t sp = ((uint32_t)&here & 0x1fffffff) | 0x80000000;
    int y = 100, in = 0;
    dprint(8, y, C_BLACK, "Stack %08X", (unsigned)sp);
    static char const *names[] = { "_uram", "_ld1", "_ld2", "_ld3", "_ld4", "_ostk" };
    for(unsigned i = 0; i < sizeof names / sizeof *names; i++) {
        kmalloc_arena_t *a = kmalloc_get_arena(names[i]);
        if(!a) continue;
        uint32_t lo = ((uint32_t)a->start & 0x1fffffff) | 0x80000000, hi = lo + ((uint32_t)a->end - (uint32_t)a->start);
        in |= sp >= lo && sp < hi;
        y += 18;
        dprint(8, y, C_BLACK, "%s %08X-%08X", names[i], (unsigned)lo, (unsigned)hi);
    }
    dprint(220, 100, C_BLACK, "%s", in ? "IN AN AREA" : "outside");
    dupdate();
    while(1) {
        keys_update();
        if(key_pressed(K_BACK))
            break;
#ifdef HWBIG_FLASH
        if(key_pressed(K_EXE)) {
            dclear(C_WHITE);            /* (what the OS's pages go over) */
            cg_usb_session(CG_USB_FLASH);
            key_wait_release();         /* (EXE, which left the OS's screen, is not ours) */
            goto again;
        }
#endif
        cg_sleep_ms(20);
    }
    cg_quit();
    return 0;
}
