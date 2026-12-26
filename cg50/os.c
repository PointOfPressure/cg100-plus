/* The OS's functions by address: OS 02.00 and 02.20 (the loader runs on no other). */
#include "layer.h"

struct os os;
static u8 os200;

static const u32 at[][2] = {                    /* 02.00, 02.20; in the order of struct os */
    { 0x8007A2D4, 0x8007B4DE }, { 0x8007569E, 0x80076552 }, { 0x8007718C, 0x80078040 },
    { 0x803338D0, 0x803985FC }, { 0x80333A4E, 0x8039877A }, { 0x80333B04, 0x80398830 },
    { 0x80333DC2, 0x80398AEE }, { 0x80333F9E, 0x80398CCA }, { 0x80333C6C, 0x80398998 },
    { 0x80333D7C, 0x80398AA8 }, { 0x80333EF0, 0x80398C1C }, { 0x80334212, 0x80398F3E },
    { 0x803341C2, 0x80398EEE }, { 0x80333CF2, 0x80398A1E }, { 0x803345C8, 0x803992F4 },
    { 0x80334846, 0x80399572 }, { 0x80334950, 0x8039967C }, { 0x8010DE28, 0x80110100 },
    { 0x8010DEF0, 0x801101C8 }, { 0x8010DF72, 0x8011024A }, { 0x8010DFCE, 0x801102A6 },
    { 0x8030A2DC, 0x8036EFBC }, { 0x802A2428, 0x80306F50 },
};

int os_find(void)
{
    const char *v = (const char *)0x80020020;
    int i;

    if(!memcmp(v, "02.00.0000", 10)) os200 = 1;
    else if(memcmp(v, "02.20.0000", 10)) return 0;
    for(i = 0; i < N(at); i++) ((u32 *)&os)[i] = at[i][os200 ? 0 : 1];
    return 1;
}

u32 os_font(u32 a)
{
    return os200 ? a - 472056u : a;
}
