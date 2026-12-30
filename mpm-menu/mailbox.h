/* The note the menu leaves for SYSTEM.g3a, at a fixed address the loader, the OS
   and add-ins leave alone. The loader starts add-ins with a list of its own, so
   the order can't travel in there. */
#pragma once
#include <stdint.h>

#define MAILBOX         ((struct mailbox volatile *)0x8c7ffe00)
#define MAILBOX_SAVE    0x4d504d57u     /* 'MPMW': write mpm.cfg */
#define MAILBOX_DONE    0x4d504d44u     /* 'MPMD' */
#define CFG_SIZE        8

struct mailbox {
    uint32_t order;
    uint32_t check;         /* ~order, so leftover memory is not an order */
    int32_t rc;
    uint8_t cfg[CFG_SIZE];
};
