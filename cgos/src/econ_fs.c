/* E-CON5's sensor files (econ_fs.h): in the core, as Casio's file calls can't see a part's memory when it runs from flash */
#include "econ_fs.h"
int econ_find(char const *pattern, file_find_t *out, int max) { return file_find(pattern, out, max); }
int econ_read(char const *path, void *buf, int size) { return file_read(path, buf, size); }
int econ_write(char const *path, void const *data, int size) { return file_write_exact(path, data, size); }
int econ_size(char const *path) { return file_size(path); }
void econ_remove(char const *path) { file_delete(path); }
