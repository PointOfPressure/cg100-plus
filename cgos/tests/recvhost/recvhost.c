/* Screen Receiver (Receive)'s messages (src/recvproto.c) on the PC: a cable that is stdin and stdout, for v210recvtest.py.
   recvhost PANEL [us a chunk]: PANEL is a file with what the panel shows, written after every message */
#include "../../src/recvproto.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static uint16_t *pic, *panel;
static int slow, dma_y = -1, dma_rows, shows, early;

static int all(void *p, size_t n)
{
    for(size_t at = 0; at < n; ) {
        ssize_t r = read(0, (char *)p + at, n - at);
        if(r <= 0) return -1;
        at += (size_t)r;
    }
    return 0;
}
int recv_read(void *p, uint32_t n) { return all(p, n); }
uint32_t recv_us(void)
{
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (uint32_t)(t.tv_sec * 1000000 + t.tv_nsec / 1000);
}
static void le32(uint8_t *p, uint32_t v) { for(int i = 0; i < 4; i++) p[i] = (uint8_t)(v >> 8 * i); }
void recv_send(char const *type, void const *p, int n)
{
    uint8_t h[44] = { 0 };
    le32(h, 0x100);
    le32(h + 4, (uint32_t)n);
    strcpy((char *)h + 12, "cg");
    strcpy((char *)h + 28, type);
    fwrite(h, 1, sizeof h, stdout);
    if(n) fwrite(p, 1, (size_t)n, stdout);
    fflush(stdout);
}
/* The panel gets the rows only when somebody waits for them, as with the DMA: a picture written too soon shows */
void recv_shown(void)
{
    if(dma_y >= 0) memcpy(panel + dma_y * RECV_W, pic + dma_y * RECV_W, (size_t)dma_rows * RECV_W * 2);
    dma_y = -1;
}
void recv_show(uint16_t const *p, int y, int rows)
{
    if(p != pic || (y & 3) || (rows & 3) || rows < 4 || y + rows > RECV_H) early++;
    recv_shown();
    dma_y = y;
    dma_rows = rows;
    shows++;
}
void recv_tick(void) { if(slow) usleep((useconds_t)slow); }

int main(int argc, char **argv)
{
    if(argc < 2) return 2;
    slow = argc > 2 ? atoi(argv[2]) : 0;
    pic = calloc(RECV_PIXELS, 2);           /* (their own blocks: the sanitizer sees every step over the end) */
    panel = calloc(RECV_PIXELS, 2);
    uint8_t *buf = malloc(RECV_CHUNK), h[44];
    int looking = 0, end = 0;               /* the first picture finds the waiting page, as on the calculator */
    while(!end && !all(h, sizeof h)) {
        char app[17] = "", type[17] = "";
        memcpy(app, h + 12, 16);
        memcpy(type, h + 28, 16);
        uint32_t size = h[4] | h[5] << 8 | h[6] << 16 | (uint32_t)h[7] << 24;
        int what = recv_message(app, type, size, looking ? pic : NULL, buf);
        if(what == RECV_HELLO) recv_hello();
        if(what == RECV_LOST || what == RECV_BYE) end = 1;
        if(what == RECV_NOT_OURS) for(uint32_t i = 0; i < size; i++) if(all(buf, 1)) end = 1;
        if(what == RECV_PICTURE && !looking) { looking = 1; recv_again(); }
        if(slow < 0) { recv_send("srecv_stop", NULL, 0); end = 1; }
        recv_shown();
        char part[600];                     /* whole or not at all: the test may be reading it */
        snprintf(part, sizeof part, "%s.part", argv[1]);
        FILE *f = fopen(part, "wb");
        fwrite(panel, 2, RECV_PIXELS, f);
        fclose(f);
        rename(part, argv[1]);
    }
    fprintf(stderr, "shows %d wrong %d\n", shows, early);
    free(pic); free(panel); free(buf);
    return early ? 1 : 0;
}
