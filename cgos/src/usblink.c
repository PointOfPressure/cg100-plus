/* V200KINFIX: Link, the USB cable's app: the cable's state, USB Flash (the calculator's storage as a drive on the
   computer) and OS Update. Both are Casio's own code (lib/usbflash.c). HOME asks by itself which of them when the cable
   goes in (link_watch), as Casio's HOME does.
   V200CABLE: the question is CG100+'s box, over the screen it belongs to; then an empty page goes up where Casio draws,
   and its screens go on from that. A computer sees nothing before the choice. CG100+'s own link (lib/remote.c: cg100-remote,
   the rig) is one of When plugged in's three answers (docs/ARCHITECTURE.md, "The USB cable: one owner").

   V200CASIOLINK: Screen Receiver, the third of Casio's three: the computer shows this screen, whatever app is used, until Stop here, the
   cable goes or the calculator goes off (lib/cable.c). The picture is Casio's size, 384 x 216, the one size their program is known to
   take, so Full Screen waits as long as it is on (set_full_waits): the computer gets all of the screen, not its middle.

   The app was Kin1009's idea (PR #149, "USB1"); the pictures are tools/mklink.py's. */
#include "os.h"
#include "osfont.h"
#include "theme.h"
#include "settings.h"
#include "usblink.h"
#include "menuanim.h"
#include "cg.h"
#ifndef M2_HOST
#include "usbflash.h"
#include "cable.h"
#endif
#include "elog.h"
#include "parts.h"
#include "giac_run.h"

extern bopti_image_t img_sys_status, img_link_pics;
void os_save_now(void);         /* keywait.c */

/* When plugged in, in SI_OSSAVE's second and third bit (CG100P.CFG's 80 values are all taken) */
enum { PLUG_ASK, PLUG_NOTHING, PLUG_REMOTE };
#define PLUG_BITS 6
static int plug_mode(void) { return set_v[SI_OSSAVE] & 4 ? PLUG_REMOTE : set_v[SI_OSSAVE] & 2 ? PLUG_NOTHING : PLUG_ASK; }

#ifndef M2_HOST
/* lib/cable.c, lib/usbflash.c */
bool cg_link_wanted(void) { return plug_mode() == PLUG_REMOTE; }
void __real_dupdate(void);
void cg_panel_plain(void) { __real_dupdate(); }     /* Casio's colours, not the theme's */
#endif

/* Full Screen, while Screen Receiver is on: off, and back when it has ended, before HOME, an app or Link is drawn anew: never under a
   screen that is up */
void link_full_back(void)
{
    if(!set_full_waits || cg_screen_on()) return;
    set_full_waits = false;
    os_full_screen = true;
}
void link_full_toggle(void)
{
    if(set_full_waits) set_full_waits = false;
    else if(!os_full_screen && cg_screen_on()) set_full_waits = true;
    else os_full_screen = !os_full_screen;
}

/* What was typed is in storage first. The first call of the OS with the calculator on the bus comes at once, while there is nothing to
   lose: on a real calculator that is the step to be sure of (docs/reports/REPORT-v200casiolink.md) */
static bool screen_start(void (*behind)(void))
{
    os_save_now();
    if(!cg_usb_session(CG_USB_RECEIVER)) {
        popup_message(cg_usb_cable() < 0 ? "Not on this OS version" : cg_usb_cable() ? "Not enough memory" : "Plug in the USB cable",
                      cg_usb_cable() < 0 ? "(02.00 and 02.20 only)" : NULL, behind);
        return false;
    }
    if(os_full_screen) { set_full_waits = true; os_full_screen = false; }
    file_size("CG100P.CFG");
    return true;
}

/* The cable, in or out, once it has stayed so: a plug bounces as it goes in or out */
#define STEADY_MS 120
static int8_t steady = -1, moved;
static uint32_t moved_at;
static int8_t known = -1;       /* the cable as HOME, Link or a session last saw it: put in since, in an app, HOME asks (link_watch) */
static int cable_look(bool start)
{
    int c = cg_usb_cable();
    if(start || c < 0) steady = moved = (int8_t)c;
    else if(c != moved) { moved = (int8_t)c; moved_at = cg_ms(); }
    else if(c != steady && cg_ms() - moved_at >= STEADY_MS) steady = moved;
    return known = steady;
}
static bool cable_gone(void) { return cable_look(false) == 0; }

/* Casio's screens are 384 x 216 with its status bar: ours of the screen it opens from, and nothing under it. Not shown
   from here: lib/usbflash.c puts it where Casio's is */
static void casio_page(void (*behind)(void))
{
    bool full = os_full_screen;
    os_full_screen = false;
    behind();
    drect(OS_X, OS_Y + 24, OS_X + OS_W - 1, OS_Y + OS_H - 1, OS_WHITE);
    os_full_screen = full;
}

/* Saved first: the storage is the computer's meanwhile, and an add-in that runs from flash starts again when its own
   file was changed (lib/usbguard.S) */
static void casio_session(cg_usb_kind_t kind, void (*behind)(void))
{
    ELOG(elog_flush);           /* V101CRASH: the error log is in storage before the computer reads it */
    os_save_now();
    casio_page(behind);
    bool ok = cg_usb_session(kind);
    theme_dirty(0, DHEIGHT - 1);
    anim_forget();              /* (Casio's last page is on the panel, no screen of ours) */
    parts_look_again();         /* (V200CORE: the computer may have brought a part, or taken one) */
    giac_new_files();           /* (V200GIAC: and giac's) */
    /* Casio's last box closes on a key's press: lib's own wait, all keys up, or
       that key (still held) comes back here as a fresh press and EXIT
       would leave My files too (cgemu) */
    (key_wait_release)();
    key_wait_release();
    os_keys_taken();            /* V200CATBACK: the keys were Casio's: none is kept for us */
    cable_look(true);           /* the cable still in: no second box by itself */
    if(!ok) popup_message(cg_usb_cable() < 0 ? "Not on this OS version" : "Not enough memory",
                          cg_usb_cable() < 0 ? "(02.00 and 02.20 only)" : NULL, behind);
}

static void (*flash_draw)(int cable);
static void flash_behind(void) { flash_draw(cable_look(false)); }

int link_flash(void (*draw)(int cable))
{
    key_wait_release();
    int cable = cable_look(true);
    bool again = true;
    while(1) {
        if(again) { draw(cable); dupdate(); }
        int k = os_key_wait_watch(100), was = cable;
        if(k == K_HOME) return LINK_HOME;
        if(k == K_BACK || k == K_AC) return LINK_BACK;
        if((k == K_EXE || k == K_OK) && cable == 1) break;
        cable = cable_look(false);
        if(was == 0 && cable == 1) break;           /* it went in: that is the answer */
        again = k >= 0 || cable != was;             /* (a key may have put something over it) */
    }
    flash_draw = draw;
    casio_session(CG_USB_FLASH, flash_behind);
    return LINK_DONE;
}

//--- HOME ----------------------------------------------------------------------------

bool link_watched(void) { return os_extras && plug_mode() == PLUG_ASK && cg_usb_cable() >= 0; }

/* HOME comes back with a cable in that nobody was asked about: as if it went in now, so the box opens once it has stayed in. One that
   was in when CG100+ started isn't asked about */
bool link_watch(bool start)
{
    if(start && known == 0 && cg_usb_cable() == 1) {
        steady = 0;
        moved = 1;
        moved_at = cg_ms();
        return false;
    }
    int was = steady;
    return cable_look(start) == 1 && !start && was == 0;
}

/* BAT1, V200POWER: once a second; quicker only while the plug is going in */
int link_look(void) { return moved != steady ? 40 : 1000; }

static char const *const modes[] = { "USB Flash", "OS Update", "Screen Receiver" };
void link_box(void (*behind)(void))
{
    popup_ask_off = cable_gone;
    int m = popup_ask("Select Connection Mode", modes, 3, behind);
    popup_ask_off = NULL;
    if(m == 2) { if(screen_start(behind)) popup_message("Screen Receiver is on", "Stop it in Link", behind); }
    else if(m >= 0) casio_session(m ? CG_USB_UPDATE : CG_USB_FLASH, behind);
}

void link_update(void (*behind)(void))
{
    if(cg_usb_cable() < 0) popup_message("Not on this OS version", "(02.00 and 02.20 only)", behind);
    else casio_session(CG_USB_UPDATE, behind);
}

//--- The screen ----------------------------------------------------------------------

enum { ROW_FLASH, ROW_UPDATE, ROW_SCREEN, ROW_PLUG, NROWS };
static char const *const row_name[NROWS] = { "USB Flash", "OS Update", "Screen Receiver (Beta)", "When plugged in" };
#define ROW_H 36
static char const *const plug_name[] = { "Ask", "Nothing", "Remote" };
static int lsel;
static bool waiting;            /* the lit row was picked with no cable: it starts when the cable goes in */

/* What the screen says, once two looks agree (no flicker while a computer asks who this is) */
enum { SAY_OUT, SAY_IN, SAY_WAIT, SAY_LINKED, SAY_SCREEN, SAY_SHOWN };
static int say, say_next;
static void state_look(bool start)
{
    if(say >= SAY_SCREEN && !cg_screen_on()) start = true;          /* (ended: lib/cable.c has looked at the plug) */
    int s = SAY_OUT, cable = cable_look(start), who = cg_cable_state();
    if(who == CG_CABLE_SCREEN || who == CG_CABLE_SHOWN) s = who == CG_CABLE_SHOWN ? SAY_SHOWN : SAY_SCREEN;
    else if(cable == 1) s = plug_mode() != PLUG_REMOTE ? SAY_IN : who == CG_CABLE_LINKED ? SAY_LINKED : SAY_WAIT;
    if(start || s == say_next || s == SAY_OUT || say == SAY_OUT) say = s;
    say_next = s;
}

/* as Equation's Type list, its rows a little lower for four of them: the title, then rows of 36 px with a picture at the right; the
   cable's state has the line between them */
static void link_draw(void)
{
    static char const *const state_name[] = { "Not connected", "Plugged in", "Remote: not connected yet", "Remote: connected",
        "Screen Receiver: waiting", "Screen Receiver: connected" };
    static uint8_t const state_pic[] = { 0, 1, 1, 2, 1, 2 };
    assets_unpack_img(&img_link_pics);
    os_clear();
    os_status(&img_sys_status);
    os_text(FR_X, FR_Y + 24, OSF_MATH, 0x001f, "Link");
    bool ask = waiting && say == SAY_OUT;
    os_text(FR_X + 18, FR_Y + 51, OSF_MENU, ask ? 0x001f : OS_BLACK, ask ? "Plug in the USB cable" : state_name[say]);
    dsubimage(FR_X + at_right(295), FR_Y + 47, &img_link_pics, 0, 288 + 24 * state_pic[say], 84, 24, DIMAGE_NONE);
    for(int r = 0; r < NROWS; r++) {
        int y = FR_Y + 72 + ROW_H * r;
        bool s = r == lsel;
        if(s) {
            drect(FR_X, y, FR_X + list_end(false), y + ROW_H - 1, OS_BLACK);
            theme_sel_rect(FR_X, y, FR_X + list_end(false), y + ROW_H - 1);
        }
        os_text(FR_X + 18, y + 9, OSF_MENU, s ? OS_WHITE : OS_BLACK, r == ROW_SCREEN && say >= SAY_SCREEN ? "Stop Screen Receiver" : row_name[r]);
        char const *v = plug_name[plug_mode()];
        if(r == ROW_PLUG) os_text(FR_X + at_right(368) - os_text_width(OSF_MENU, v), y + 9, OSF_MENU, s ? OS_WHITE : OS_BLACK, v);
        else dsubimage(FR_X + at_right(295), y, &img_link_pics, 0, 96 * r + (s ? 48 : 0) + 6, 84, ROW_H, DIMAGE_NONE);
    }
}

static void link_plug(void)
{
    static char const *const what[] = { "Ask", "Nothing", "Remote (cg100-remote)" };
    int m = popup_choose_at("When plugged in", what, 3, plug_mode(), link_draw);
    if(m < 0 || m == plug_mode()) return;
    set_v[SI_OSSAVE] = (set_v[SI_OSSAVE] & ~PLUG_BITS) | (m == PLUG_REMOTE ? 4 : m == PLUG_NOTHING ? 2 : 0);
    calc_save_settings();
}

bool link_run(int go)
{
    waiting = go >= 0 && go < LINK_LIT;
    if(go >= 0) lsel = go % LINK_LIT;
    key_wait_release();
    int shown = -1;
    state_look(true);
    while(1) {
        if(set_full_waits && !cg_screen_on()) { link_full_back(); shown = -1; }
        if(waiting && say != SAY_OUT) {
            waiting = false;
            if(lsel == ROW_SCREEN) screen_start(link_draw);
            else casio_session(CG_USB_FLASH, link_draw);
            state_look(true);
            shown = -1;
            continue;
        }
        if(say != shown) { link_draw(); dupdate(); shown = say; }
        int k = os_key_wait_watch(moved != steady ? 40 : 250);
        state_look(false);
        if(k < 0) continue;
        shown = -1;
        if(waiting && (k == K_BACK || k == K_AC)) { waiting = false; continue; }
        if(k == K_HOME || k == K_BACK) return k == K_HOME;
        int n = k == K_1 ? 0 : k == K_2 ? 1 : k == K_3 ? 2 : k == K_4 ? 3 : -1;
        if(k == K_UP || k == K_DOWN) lsel = list_step(k, lsel, NROWS);
        else if(n >= 0) lsel = n;
        if(k == K_UP || k == K_DOWN) waiting = false;
        if(k != K_OK && k != K_EXE && n < 0) continue;
        waiting = false;
        if(lsel == ROW_PLUG) link_plug();
        else if(lsel == ROW_UPDATE) link_update(link_draw);     /* (it waits for the cable itself) */
        else if(lsel == ROW_SCREEN && cg_screen_on()) cg_screen_stop("Screen Receiver ended: Stop");
        else if(cg_usb_cable() < 0) popup_message("Not on this OS version", "(02.00 and 02.20 only)", link_draw);
        else waiting = true;                                    /* (at once with the cable in: above) */
        state_look(true);
    }
}
