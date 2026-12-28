/* V1PWR (v1pwrtest.py): the OS hook's payload (hook/offhook.c) on the host:
   the panel a 396 x 224 buffer with the same window, the clock a counter
   that moves STEP us a read and ROW us a row sent. Writes each frame as it is on the panel
   (int t, then 396 x 224 RGB565; t = 0 the still, -1 the black of mode 0).
     v1pwrhook MODE STEP ROW OUT [STILL [SCREEN]]    STILL: the packed picture of mode 3 (V200ANIM), SCREEN: the panel before
   it, 396 x 224 RGB565; prints "ret need crt window_calls rows" */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define HOOK_HOST
#include "../hook/offhook.c"

#include "v110owner.h"

uint32_t hook_mode;
static uint32_t step;
uint32_t host_ms(void) { host_us += step; return host_us / 1000; }
static FILE *out;
void host_frame(int t)
{
    fwrite(&t, 4, 1, out);
    fwrite(host_panel, 2, W * H, out);
}

int main(int argc, char **argv)
{
    if(argc < 5) { printf("CRT_STILL %d\n", (int)CRT_STILL); return 2; }
    test_owner(&hook_owner);
    hook_mode = (uint32_t)strtoul(argv[1], NULL, 0);
    step = atoi(argv[2]);
    host_row_us = atoi(argv[3]);
    out = fopen(argv[4], "wb");
    if(!out) return 2;
    for(int i = 0; i < W * H; i++) host_panel[i] = 0x5555;    /* the OS's screen */
    static uint8_t still[65536];
    FILE *f = argc > 5 && *argv[5] ? fopen(argv[5], "rb") : NULL;
    if(f) { if(!fread(still, 1, sizeof still, f)) return 2; fclose(f); host_still = still; }
    if((f = argc > 6 ? fopen(argv[6], "rb") : NULL)) { if(!fread(host_panel, 2, W * H, f)) return 2; fclose(f); }
    char const *look = getenv("HOOK_LOOK");      /* V210OFF: what CG100+ wrote into the payload: its bytes in hex */
    for(unsigned i = 0; look && i < sizeof hook_look && look[2 * i]; i++) {
        unsigned v = 0;
        sscanf(look + 2 * i, "%2x", &v);
        ((uint8_t *)&hook_look)[i] = (uint8_t)v;
    }
    hook_ctx_t ctx = { 32, 1, 1, 0, 0x0220, 1, 0x8C000000, 0x8C028800, 0 };
    int r = hook_main(&ctx);
    fclose(out);
    printf("%d %d %d %d\n", r, (int)(CRT_STILL + 16384 * 4), host_window_calls, host_rows);
    return 0;
}
