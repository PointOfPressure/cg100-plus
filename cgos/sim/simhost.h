/* The simulator on macOS (build.sh): prototypes of what sim.c stands in for (clang takes no implicit
   ones), and math.h's DOMAIN, which recur.c uses as a name of its own. */
#pragma once
#include <math.h>
#include <stdbool.h>
#undef DOMAIN
int file_mkdir(char const *name);
bool cg_power_on_start(void);
