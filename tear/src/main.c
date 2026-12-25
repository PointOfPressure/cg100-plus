/* Tear: what the panel says about its refresh (lib/panel.c), and pictures sent in step with it or not, to compare by eye.
   LEFT / RIGHT: the pages. OK: in step or not. BACK leaves. */
#include "cg.h"

#include <gint/dma.h>

#define PAGES 3
static bool in_step = true;

static void numbers(void)
{
    cg_panel_info_t p = cg_panel_info();
    ui_frame("The panel");
    int y = 36;
    text(12, y, CG_FG, &font_m, "Panel ID %d", p.id);
    y += 22;
    text(12, y, CG_FG, &font_m, "Says its line: %s", p.state > 0 ? "yes" : "no");
    y += 22;
    if(p.state > 0) {
        int hz = (int)(10000000 / p.us);
        text(12, y, CG_FG, &font_m, "%d.%d refreshes a second, %d lines", hz / 10, hz % 10, p.lines);
        y += 22;
        text(12, y, CG_FG, &font_m, "One line: %d.%d us", p.ns / 1000, p.ns / 100 % 10);
        y += 22;
    }
    int f = p.row_ns / 100 * DHEIGHT / 1000;    /* tenths of a ms */
    text(12, y, CG_FG, &font_m, "A picture is sent in %d.%d ms", f / 10, f % 10);
    y += 22;
    if(p.waits) text(12, y, CG_FG, &font_m, "Waited %d us before one", (int)(p.waited / p.waits));
    ui_hint("LEFT, RIGHT: page     BACK: quit");
    dupdate();
}

/* a frame of the two moving pages: n counts them */
static void bars(int n)
{
    dclear(CG_BG);
    for(int i = -1; i < 4; i++) drect(i * 132 + n * 6 % 132, 0, i * 132 + n * 6 % 132 + 65, DHEIGHT - 23, CG_FG);
}
static void rows(int n)
{
    dclear(CG_BG);
    for(int i = 0; i < 9; i++) {
        int k = n / 2 + i, y = i * 22;
        if(i == 4) drect(0, y, DWIDTH - 1, y + 21, CG_FG);
        text(12 + k % 5 * 40, y + 3, i == 4 ? CG_BG : CG_FG, &font_m, "Row %d", k % 100);
        text(300, y + 3, i == 4 ? CG_BG : CG_FG, &font_m, "%d", k % 100 * 17);
    }
}

int main(void)
{
    if(!cg_init()) return 1;
    cg_panel_learn();
    for(int i = 0; i < 3; i++) dupdate();
    int page = 0;
    uint32_t next = cg_ms();
    numbers();
    for(int n = 0; ; n++) {
        int k;
        if(!page) k = key_wait();
        else {
            /* the same pictures at the same pace both ways: only the moment they are sent at differs */
            page == 1 ? bars(n) : rows(n);
            drect(0, DHEIGHT - 22, DWIDTH - 1, DHEIGHT - 1, CG_BG);
            text(8, DHEIGHT - 17, CG_FG, &font_s, in_step ? "IN STEP     OK: not in step" : "NOT IN STEP     OK: in step");
            int left = (int)(next - cg_ms());
            if(left > 0) cg_sleep_ms(left);
            else next = cg_ms();
            next += 33;
            dupdate();
            keys_update();
            k = key_pressed(K_BACK) ? K_BACK : key_pressed(K_OK) || key_pressed(K_EXE) ? K_OK : key_pressed(K_RIGHT) ? K_RIGHT : key_pressed(K_LEFT) ? K_LEFT : 0;
        }
        if(k == K_BACK) break;
        if(k == K_OK || k == K_EXE) cg_panel_step(in_step = !in_step);
        if(k == K_RIGHT || k == K_LEFT) {
            page = (page + (k == K_RIGHT ? 1 : PAGES - 1)) % PAGES;
            next = cg_ms();
            if(!page) numbers();
        }
    }
    cg_quit();
    return 0;
}
