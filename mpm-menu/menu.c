/* CG100+'s mpm: the menu of the Casio Unlocked loader, in the style of the external mpm
   (an external project). Finding, loading and starting add-ins is all the loader's
   (cu.h); this only draws and reads keys. */
#include "menu.h"

static uint8_t view[256];
static int view_n, helper;

static bool is_helper(char const *s)
{
    char const *h = "SYSTEM.G3A";
    for(; *s && *h; s++, h++)
        if((*s >= 'a' && *s <= 'z' ? *s - 32 : *s) != *h) return false;
    return !*s && !*h;
}

void rescan(void)
{
    scan_addins();
    view_n = 0;
    helper = -1;
    for(int i = 0; i < addin_count && i < 256; i++) {
        if(is_helper(addins[i]->fname)) helper = i;
        else view[view_n++] = i;
    }
}
int shown(void) { return view_n; }
struct addin *shown_get(int i) { return i >= 0 && i < view_n ? addins[view[i]] : 0; }

static void after_run(void)
{
    keys_drain();
    frame();
    rescan();
}

bool run(int i)
{
    launch(view[i]);
    if(osapp_pos >= 0) return true;
    after_run();
    return false;
}

bool run_helper(void)
{
    if(helper < 0) return false;
    launch(helper);
    fail_set = 0;      /* the caller looks at the answer */
    after_run();
    return true;
}

static int per_page(void) { return cfg_list ? 10 : 12; }

static void draw(int cursor)
{
    int page = cursor / per_page(), pages = (view_n + per_page() - 1) / per_page();
    char b[24] = "";
    if(pages > 1) {
        str_num(b, sizeof b, page + 1, 1);
        str_cat(b, "/", sizeof b);
        str_num(b, sizeof b, pages, 1);
    }
    header("ADD-INS", b);

    if(scan_rc < 0) {
        char e[40] = "Error enumerating add-ins: ";
        str_num(e, sizeof e, scan_rc, 1);
        text_mini(8, 30, e, th()->ink);
    }
    else if(view_n == 0) text_mini(8, 30, "No add-ins!", th()->ink);

    for(int n = 0; n < per_page() && page * per_page() + n < view_n; n++) {
        int i = page * per_page() + n;
        struct addin const *a = shown_get(i);
        int x = cfg_list ? 8 : 92 * (n % 4);
        int y = BAR_H + (cfg_list ? 18 * n : 64 * (n / 4));
        if(cfg_list && i == cursor) select_bar(y, 0, SCREEN_W);
        if(a->err) {
            char e[24] = "Err ";
            str_num(e, sizeof e, a->err, 1);
            if(!cfg_list && i == cursor) select_bar(y + 24, x, 92);
            text_mini(x, cfg_list ? y : y + 24, e, th()->bad);
            if(!cfg_list) text_mini(x, y + 42, a->fname, th()->soft);
            else text_mini(96, y, a->fname, th()->ink);
        }
        else if(cfg_list) text_mini(x, y, display_name(a), th()->ink);
        else icon(a, x, y, i == cursor);
    }
}

static int move(int cursor, int key)
{
    int row = cfg_list ? 1 : 4, col = cfg_list ? 10 : 1;
    if(key == KEY_UP) cursor -= row;
    if(key == KEY_DOWN) cursor += row;
    if(key == KEY_LEFT) cursor -= col;
    if(key == KEY_RIGHT) cursor += col;
    return cursor < 0 ? view_n - 1 : cursor >= view_n ? 0 : cursor;
}

void menu_run(void)
{
    int cursor = 0;

    cfg_load();
    rescan();
    fail_set = 0;
    int i = return_pick();
    if(i >= 0) {
        launch(i);
        if(osapp_pos >= 0) return;
        after_run();
        while(cursor < view_n - 1 && view[cursor] < i) cursor++;
    }

    while(1) {
        if(cursor >= view_n) cursor = view_n - 1;
        if(cursor < 0) cursor = 0;
        draw(cursor);
        if(fail_set) {
            show_failure();
            fail_set = 0;
            getkey();           /* this key only closes the box */
            continue;
        }
        int key = getkey();
        if(key == KEY_EXIT || key == KEY_MENU || key == KEY_TOOLS) return;
        if(view_n > 0) cursor = move(cursor, key);
        if(key == KEY_EXE && view_n > 0 && run(cursor)) return;
        if(key == KEY_CATALOG && cfg_shortcut < view_n && run(cfg_shortcut)) return;
        if(key == KEY_VARS) show_info(cursor);
        if(key == KEY_SETTINGS) {
            show_settings();
            rescan();
        }
    }
}
