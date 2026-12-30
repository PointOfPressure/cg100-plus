#pragma once
#include "ui.h"

/* mpm.cfg, in the format the external mpm writes */
extern bool cfg_list;       /* rows instead of icons */
extern int cfg_shortcut;    /* what CATALOG starts, counted in shown add-ins; 255: none */

/* the add-ins the menu shows: all of the loader's list but SYSTEM.g3a. The loader's
   own list keeps its order, exit codes 0x40 + n count in it. */
int shown(void);
struct addin *shown_get(int i);
void rescan(void);
/* true: the loader wants to go back to the OS */
bool run(int i);
/* runs SYSTEM.g3a; false if it isn't on the calculator */
bool run_helper(void);

void cfg_load(void);
void show_info(int i);
void show_settings(void);
