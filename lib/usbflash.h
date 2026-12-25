/* V101FILES: USB Flash from inside an add-in (lib/usbflash.c). */
#ifndef CG_USBFLASH_H
#define CG_USBFLASH_H

#include <stdbool.h>

/* 1: the USB cable is in, 0: it is not, -1: unknown on this OS (02.20.0000 and
   02.00.0000 with the stock bytes are known). Reads the port the OS itself reads for it
   (02.20 0x8029434C: 0xA4050162 bit 1); no OS call, so it can be polled. */
int cg_usb_cable(void);

/* V200CABLE: one of the OS's own sessions, inside one call of the OS (cable.h has who owns the cable):
     CG_USB_FLASH   the calculator as a drive: what 02.20 0x800E9310, "Select Connection Mode", does once USB Flash is chosen
                    ("Preparing USB", the session, "Updating Main Memory"), without that pop-up: ask before, in the add-in's own way
     CG_USB_UPDATE  0x800E9674, what System > OS Update runs: its screens, its wait for the computer
     CG_USB_RECEIVER  Screen Receiver: not Casio's code, which can only show Casio's own screens (docs/ARCHITECTURE.md), but ours that
                    speaks the same to the computer. Returns at once, and goes on until cg_screen_stop() or the cable goes (cable.h)
   Before it, draw what its screens go over (the middle 384 x 216 of the screen, an empty page in Casio's colours) without
   showing it: it is put on the panel exactly where the OS draws. Returns when the session has ended or was left; the add-in
   then draws again and rereads its files. False at once, nothing done: another OS, or the rig replays keys (cg_files_sandbox).
   An add-in that runs from flash comes back only if its file is as it was (usbguard.S); else the calculator restarts: save
   what is unsaved before calling. */
typedef enum { CG_USB_FLASH, CG_USB_UPDATE, CG_USB_RECEIVER } cg_usb_kind_t;
bool cg_usb_session(cg_usb_kind_t kind);
/* Weak: dupdate(). An add-in that changes the colours on the way to the panel shows gint's screen as it is here */
void cg_panel_plain(void);

/* V101GEOM3: forget a key the OS recorded during an earlier OS call (nothing on an unknown OS): call it with every key
   up, after the last file call, before the OS's own screens (or the loader's list) read keys again. */
void cg_os_keys_drop(void);

#endif
