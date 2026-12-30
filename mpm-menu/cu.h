/* What the menu uses of the Casio Unlocked loader (its src/), and what that lacks. */
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include "loader.h"
#include "os.h"
#include "util.h"

#define KEY_AC      0x753f

/* An OS function the loader has no stub for, through its os_wrap (MMU off around
   the call). Not re-entrant: the arguments must not call the OS themselves. */
extern void *os_target;
extern char os_wrap[];
#define os_call(addr, ret, types, ...) \
    (os_target = (void *)(addr), ((ret (*) types)(void *)os_wrap)(__VA_ARGS__))
/* the loader runs on OS 02.00 and 02.20 only */
#define OS_0220     (((char const *)0xa0020020)[3] == '2')
