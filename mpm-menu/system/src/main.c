/* SYSTEM.g3a: the menu starts this add-in to write mpm.cfg, as the helper of the external mpm
   does: a file written from the menu itself was unreliable on a real calculator.
   It draws nothing. Started any other way, it ends at once. */
#include "cg.h"
#include "mailbox.h"

int main(void)
{
    struct mailbox volatile *m = MAILBOX;
    if(m->order != MAILBOX_SAVE || m->check != ~MAILBOX_SAVE)
        return 0;
    m->order = MAILBOX_DONE;

    cg_remote = false;
    if(!cg_init())
        return 0;
    uint8_t cfg[CFG_SIZE];
    for(int i = 0; i < CFG_SIZE; i++)
        cfg[i] = m->cfg[i];
    /* file_write() overwrites a file of the same size in place; in the emulator the
       old bytes stayed. So make it anew; the menu reads it back. */
    file_delete("mpm.cfg");
    m->rc = file_write("mpm.cfg", cfg, CFG_SIZE);
    cg_quit();
    return 0;
}
