/* LOCK: hook/offhook.c's restart at ON, on the host with a real OS image as its ROM
   (locktest.py; argv: the image, its version 0x0220 or 0x0200, exam 0/1, the mode).
   Prints hook_main's answer, the restart byte and the open app's word. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include "../src/exam.h"
#define APP_OPEN 0xFD801A34u
typedef struct { uint32_t size; uint16_t abi, id; uint32_t flags, os, r4, area0, area1, payload; } hook_ctx_t;
int hook_main(hook_ctx_t const *ctx);       /* ../hook/offhook.c, built with -DHOOK_HOST */
extern uint32_t host_us;
uint32_t hook_mode;
uint8_t __bss_start[1], __bss_end[1];
static uint8_t rom[0xC00000], exam[EXAM_SLOTS * EXAM_SLOT], byte[1], app[4] = { 0, 0, 0, 1 };
static uint32_t where;
uint8_t const *host_rom_at(uint32_t a)
{
    if(a == EXAM_LOG) return exam;
    return a - 0x80000000u < sizeof rom - 0x1000 ? rom + (a - 0x80000000u) : NULL;
}
uint8_t *host_ram_at(uint32_t a)
{
    if(a == APP_OPEN) return app;
    where = a;
    return byte;
}
uint32_t host_ms(void) { return host_us += 1000; }
void host_frame(int t) { (void)t; }
int main(int argc, char **argv)
{
    if(argc < 5) return 2;
    FILE *f = fopen(argv[1], "rb");
    if(!f || !fread(rom, 1, sizeof rom, f)) return 2;
    for(size_t i = 0; i < sizeof exam; i++) exam[i] = 0xff;
    if(atoi(argv[3])) { exam[0] = 0x0f; exam[2] = 0x95; }
    if(argc > 5) rom[strtoul(argv[5], NULL, 0)] ^= 1;       /* (an OS that is not the one it knows) */
    hook_ctx_t c = { 32, 1, 1, 0, strtoul(argv[2], NULL, 0), 1, 0, 0, 0 };
    hook_mode = strtoul(argv[4], NULL, 0);
    int r = hook_main(&c);
    printf("%d %d %02x%02x%02x%02x %08x\n", r, byte[0], app[0], app[1], app[2], app[3], where);
    return 0;
}
