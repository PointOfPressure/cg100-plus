/* E-CON5's end of the sensor box's line (econ_esp32/econ_core.h says what is said): the 3-pin 2.5 mm port (econ_link.c),
   or the simulator's pretend box (sim/econfake.c). Open it around one exchange and close it: nothing is left set. */
#pragma once
#include <stdbool.h>

bool link_begin(void);
void link_end(void);
void link_send(char const *text);                       /* what had come and was not read is thrown away first */
int link_recv(char *line, int size, int ms);           /* a line, its sum checked and cut: its length; 0 nothing in ms; -1 damaged */
