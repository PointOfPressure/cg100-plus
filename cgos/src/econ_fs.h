/* E-CON5's sensor files, in the core: a part may not call Casio's file functions itself (tests/latetest.py) */
#pragma once
#include "cg.h"
int econ_find(char const *pattern, file_find_t *out, int max);
int econ_read(char const *path, void *buf, int size);
int econ_write(char const *path, void const *data, int size);
int econ_size(char const *path);
void econ_remove(char const *path);
