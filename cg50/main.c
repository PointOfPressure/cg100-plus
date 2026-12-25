/* fx-CG50 add-ins: started by the loader for one add-in (tag 0x30: its path), or by itself: a list. */
#include "layer.h"

int layer_main(u32 *info)
{
    const u16 *path = 0;
    int i;

    if(!os_find()) return 0;
    for(i = 2; i < 24 && info[i]; i += 2)
        if(info[i] == 0x30) path = (const u16 *)info[i + 1];
    calls_init();
    if(path) addin_run(path);
    else ui_list();
    return 0;
}
