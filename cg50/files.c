/* Files. An add-in reads what it likes; it makes new files and changes the ones it made. To change or
 * delete anyone else's it has to ask; add-ins, CG100+'s own files and the loader's are never touched. */
#include "layer.h"

static int up(int c) { return c >= 'a' && c <= 'z' ? c - 32 : c; }

static int same(const u16 *p, const char *s, int whole)
{
    for(; *s; p++, s++)
        if(up(*p) != *s) return 0;
    return !whole || !*p;
}

static const u16 *leaf(const u16 *p)
{
    const u16 *l = p;
    for(; *p; p++)
        if(*p == '\\' || *p == '/') l = p + 1;
    return l;
}

static int guarded(const u16 *path)
{
    static const char *const ends[] = { ".G3A", ".G3L", ".CGP", ".G1A" };
    static const char *const starts[] = { "CU.BIN", "MPM.BIN", "CUSTART", "CG100P", "CG50.", "CG50MCS" };
    const u16 *l = leaf(path);
    int i, n = 0;

    while(l[n]) n++;
    for(i = 0; i < N(ends); i++)
        if(n >= 4 && same(l + n - 4, ends[i], 1)) return 1;
    for(i = 0; i < N(starts); i++)
        if(same(l, starts[i], 0)) return 1;
    return 0;
}

static void say_name(char *d, int size, const char *before, const u16 *path, const char *after)
{
    const u16 *l = leaf(path);
    char c[2] = "";
    d[0] = 0;
    str_add(d, before, size);
    for(; *l; l++) { c[0] = *l < 127 ? *l : '?'; str_add(d, c, size); }
    str_add(d, after, size);
}

/* May the add-in change this file? how: "change", "delete", "rename" */
static int may(const u16 *path, const char *how)
{
    static u32 no;                              /* the file last refused: not asked in a loop */
    char a[48] = "", b[64];

    if(store_owns(path)) return 1;
    str_add(a, cur.name, sizeof a);
    if(guarded(path)) {
        if(no != path_hash(path)) {
            say_name(b, sizeof b, "", path, ", which is kept as it is.");
            str_add(a, " wants to ", sizeof a);
            str_add(a, how, sizeof a);
            ui_say(a, b, 0);
            no = path_hash(path);
        }
        return 0;
    }
    if(no == path_hash(path)) return 0;
    str_add(a, " wants to ", sizeof a);
    str_add(a, how, sizeof a);
    say_name(b, sizeof b, "", path, ", a file it didn't make.");
    if(ui_ask(a, b, "Let it", "Don't")) {
        store_own(path);
        return 1;
    }
    no = path_hash(path);
    return 0;
}

int sys_open(const u16 *path, int mode)
{
    if((mode & 0x7F) >= 2) {
        if(guarded(path)) return os.open(path, 1);  /* to read: some add-ins look into their own file like this */
        int fd = os.open(path, 1);              /* not there: the OS's own error, no question */
        if(fd < 0) return os.open(path, mode);
        os.close(fd);
        if(!may(path, "change")) return -13;    /* access denied */
    }
    return os.open(path, mode);
}

int sys_create(const u16 *path, int mode, int *size)
{
    int rc, n;
    if(guarded(path) && !may(path, "make")) return -13;
    if((u32)size < ADDIN) {                     /* the size itself where its address belongs */
        n = (int)size;
        size = &n;
    }
    rc = os.create(path, mode, size);
    if(rc >= 0) store_own(path);
    return rc;
}

int sys_remove(const u16 *path)
{
    int fd = os.open(path, 1);
    if(fd >= 0) {
        os.close(fd);
        if(!may(path, "delete")) return -13;
    }
    return os.remove(path);
}

int sys_rename(const u16 *a, const u16 *b)
{
    int rc;
    if(!may(a, "rename") || (guarded(b) && !may(b, "make"))) return -13;
    rc = os.rename(a, b);
    if(rc >= 0) store_own(b);
    return rc;
}

/* ---- the fx-CG50's main memory: small named records, kept here and in CG50MCS.BIN ---- */

#define MCS_SIZE 32768
struct rec { char dir[10], item[10]; u16 type; u32 len; };              /* the data follows, to a multiple of 4 */
static struct { u32 magic, used; u32 mem[MCS_SIZE / 4]; } mcs;
static struct rec *opened;
static u8 mcs_changed;
static const u16 mcs_name[] = { '\\', '\\', 'f', 'l', 's', '0', '\\', 'C', 'G', '5', '0', 'M', 'C', 'S', '.', 'B', 'I', 'N', 0 };
#define STEP(r) (sizeof(struct rec) + (((r)->len + 3) & ~3u))

void mcs_load(void)
{
    int fd = os.open(mcs_name, 1), n = 0;
    if(fd >= 0) {
        n = os.read(fd, &mcs, sizeof mcs, 0);
        os.close(fd);
    }
    if(n < 8 || mcs.magic != 0x4D435331 || mcs.used > MCS_SIZE || (u32)n < mcs.used + 8) {
        mcs.magic = 0x4D435331;
        mcs.used = 0;
    }
    opened = 0;
    mcs_changed = 0;
}

void mcs_save(void)
{
    int fd, size = (mcs.used + 8 + 1) & ~1;
    if(!mcs_changed) return;
    os.remove(mcs_name);
    if(os.create(mcs_name, 1, &size) < 0) return;
    fd = os.open(mcs_name, 3);
    if(fd < 0) return;
    os.write(fd, &mcs, size);
    os.close(fd);
    mcs_changed = 0;
}

static int eq(const char *a, const char *b)     /* up to 8 letters */
{
    int i;
    for(i = 0; i < 8; i++) {
        if(a[i] != b[i]) return 0;
        if(!a[i]) break;
    }
    return 1;
}

static struct rec *rec_find(const char *dir, const char *item)
{
    u32 at;
    struct rec *r;
    for(at = 0; at < mcs.used; at += STEP(r)) {
        r = (struct rec *)((u8 *)mcs.mem + at);
        if(eq(r->dir, dir) && eq(r->item, item)) return r;
    }
    return 0;
}

int mcs_get_len(const char *dir, const char *item, int *len)
{
    opened = rec_find(dir, item);
    if(!opened) return 0x40;
    *len = opened->len;
    return 0;
}

int mcs_get_data(int off, int len, void *buf)
{
    if(!opened) return 0x40;
    if(off < 0 || len < 0 || (u32)(off + len) > opened->len) return 0x10;
    memcpy(buf, (u8 *)(opened + 1) + off, len);
    return 0;
}

int mcs_delete(const char *dir, const char *item)
{
    struct rec *r = rec_find(dir, item);
    u32 n;
    if(!r) return 0x40;
    n = STEP(r);
    memmove(r, (u8 *)r + n, (u8 *)mcs.mem + mcs.used - ((u8 *)r + n));
    mcs.used -= n;
    opened = 0;
    mcs_changed = 1;
    return 0;
}

int mcs_write_item(const char *dir, const char *item, int type, int len, const void *buf)
{
    struct rec *r;
    int i;
    if(len < 0) return 0x10;
    mcs_delete(dir, item);
    if(len > MCS_SIZE || mcs.used + sizeof *r + ((len + 3) & ~3) > MCS_SIZE) return 0x23;     /* full */
    r = (struct rec *)((u8 *)mcs.mem + mcs.used);
    memset(r, 0, sizeof *r);
    for(i = 0; i < 8 && dir[i]; i++) r->dir[i] = dir[i];
    for(i = 0; i < 8 && item[i]; i++) r->item[i] = item[i];
    r->type = type;
    r->len = len;
    memcpy(r + 1, buf, len);
    mcs.used += STEP(r);
    mcs_changed = 1;
    return 0;
}

int mcs_put(const char *dir, const char *item, int len, const void *buf)
{
    return mcs_write_item(dir, item, 0, len, buf);
}

int mcs_overwrite(const char *dir, const char *item, int len, const void *buf, int off)
{
    struct rec *r = rec_find(dir, item);
    if(!r) return 0x40;
    if(off < 0 || len < 0 || (u32)(off + len) > r->len) return 0x10;
    memcpy((u8 *)(r + 1) + off, buf, len);
    mcs_changed = 1;
    return 0;
}
