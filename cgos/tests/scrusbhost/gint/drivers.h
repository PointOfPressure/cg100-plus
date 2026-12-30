#pragma once
typedef struct { bool (*hpowered)(void); void (*hpoweron)(void); void (*hpoweroff)(void); } gint_driver_t;
enum { GINT_DRV_SHARED = 1, GINT_DRV_FOREIGN_POWERED = 2 };
extern gint_driver_t gint_drivers[1];
extern unsigned char gint_driver_flags[1];

