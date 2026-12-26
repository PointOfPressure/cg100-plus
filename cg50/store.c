/* CG50.CFG: the key set of each add-in, and which files each one made (it may change those without asking). */
#include "layer.h"

enum { KEYSET = 1, OWNS = 2 };
#define MAGIC 0x43473531                        /* "CG51" */
static struct { u32 magic; u32 n; struct { u32 addin, what, value; } e[340]; } db;
static u8 changed, was_new;
static const u16 name[] = { '\\', '\\', 'f', 'l', 's', '0', '\\', 'C', 'G', '5', '0', '.', 'C', 'F', 'G', 0 };

u32 path_hash(const u16 *p)
{
    u32 h = 0x811C9DC5u;
    for(; *p; p++) {
        int c = *p;
        if(c >= 'a' && c <= 'z') c -= 32;
        h = (h ^ c) * 0x01000193u;
    }
    return h;
}

void store_load(void)
{
    int fd = os.open(name, 1), n = 0;
    if(fd >= 0) {
        n = os.read(fd, &db, sizeof db, 0);
        os.close(fd);
    }
    if(n != sizeof db || db.magic != MAGIC || db.n > (u32)N(db.e)) {
        memset(&db, 0, sizeof db);
        db.magic = MAGIC;
        was_new = 1;
    }
    changed = 0;
}

void store_save(void)
{
    int fd, size = sizeof db;
    if(!changed) return;
    fd = os.open(name, 3);
    if(fd < 0) {
        os.create(name, 1, &size);
        fd = os.open(name, 3);
    }
    if(fd < 0) return;                          /* no room: asked again next time */
    os.seek(fd, 0);
    os.write(fd, &db, sizeof db);
    os.close(fd);
    changed = 0;
}

static int find(u32 what, u32 value, int any)
{
    u32 i;
    for(i = 0; i < db.n; i++)
        if(db.e[i].addin == cur.hash && db.e[i].what == what && (any || db.e[i].value == value)) return i;
    return -1;
}

static void add(u32 what, u32 value)
{
    if(db.n == (u32)N(db.e)) {                  /* full: the oldest goes */
        memmove(&db.e[0], &db.e[1], sizeof db.e - sizeof db.e[0]);
        db.n--;
    }
    db.e[db.n].addin = cur.hash;
    db.e[db.n].what = what;
    db.e[db.n++].value = value;
    changed = 1;
}

int store_keyset(void)
{
    int i = find(KEYSET, 0, 1);
    return i < 0 ? 0 : (int)db.e[i].value;
}

void store_set_keyset(int v)
{
    int i = find(KEYSET, 0, 1);
    if(i < 0) add(KEYSET, v);
    else db.e[i].value = v;
    changed = 1;
}

int store_owns(const u16 *path) { return find(OWNS, path_hash(path), 0) >= 0; }
void store_own(const u16 *path) { if(!store_owns(path)) add(OWNS, path_hash(path)); }

int store_seen(void)                            /* 0 once: the first add-in ever */
{
    int s = !was_new;
    was_new = 0;
    changed |= !s;
    return s;
}
