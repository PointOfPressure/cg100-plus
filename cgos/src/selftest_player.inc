/* The files a check of the self-test and a lesson see, in memory, and the reader of their keys: the same text in both parts (selftest.c,
   showme.c), so that neither needs the other and the core has none of it */
//--- the files a check sees: in memory ------------------------------------------------------------------------------------

#define NFILES 48
typedef struct { char *name; uint8_t *d; int size, room; bool folder; } vfile_t;
static vfile_t vf[NFILES];
enum { NONE = -1, FULL = -14 };         /* the OS's "no such file", "no room" */

static int up(int c) { return c >= 'a' && c <= 'z' ? c - 32 : c; }
static bool same(char const *a, char const *b, int n)      /* the first n of a, and all of b */
{
    int i = 0;
    for(; i < n && a[i] && b[i]; i++) if(up((uint8_t)a[i]) != up((uint8_t)b[i])) return false;
    return (i == n || !a[i]) && !b[i];
}
static vfile_t *find(char const *name)
{
    for(int i = 0; i < NFILES; i++) if(vf[i].name && same(vf[i].name, name, 1 << 20)) return &vf[i];
    return NULL;
}
static bool grow(vfile_t *f, int size)
{
    if(size <= f->room) return true;
    int room = (size + 511) & ~511;
    uint8_t *d = realloc(f->d, (size_t)room);
    if(!d) return false;
    memset(d + f->room, 0, (size_t)(room - f->room));
    f->d = d;
    f->room = room;
    return true;
}
static vfile_t *make(char const *name, bool folder)
{
    char const *sep = strrchr(name, '\\');
    if(sep) {                           /* (its folder has to be there) */
        int i = 0;
        while(i < NFILES && !(vf[i].name && vf[i].folder && same(name, vf[i].name, (int)(sep - name)))) i++;
        if(i == NFILES) return NULL;
    }
    for(int i = 0; i < NFILES; i++) if(!vf[i].name) {
        if(!(vf[i].name = malloc(strlen(name) + 1))) return NULL;
        strcpy(vf[i].name, name);
        vf[i].folder = folder;
        return &vf[i];
    }
    return NULL;
}
static void drop(vfile_t *f)
{
    free(f->name);
    free(f->d);
    memset(f, 0, sizeof *f);
}
static int put(vfile_t *f, int at, void const *d, int size)
{
    if(!f) return NONE;
    if(!grow(f, at + size)) return FULL;
    memcpy(f->d + at, d, (size_t)size);
    if(at + size > f->size) f->size = at + size;
    return 0;
}
static int list(cg_file_call_t const *c)
{
    char const *sep = strrchr(c->name, '\\'), *pat = sep ? sep + 1 : c->name;
    int in = sep ? (int)(sep - c->name) + 1 : 0, n = 0;
    for(int i = 0; i < NFILES && n < c->size; i++) {
        char const *s = vf[i].name;
        if(!s) continue;
        int k = 0;
        while(k < in && s[k] && up((uint8_t)s[k]) == up((uint8_t)c->name[k])) k++;
        if(k < in || strchr(s + in, '\\')) continue;
        char const *dot = strrchr(s + in, '.');
        if(pat[0] == '*' && pat[1] ? !dot || !same(dot, pat + 1, 1 << 20) : pat[0] != '*' && !same(s + in, pat, 1 << 20)) continue;
#ifndef M2_HOST                         /* (the simulator has no list of add-ins) */
        if(c->op == CG_OP_FIND) {
            if(vf[i].folder || vf[i].size < 0x7002) continue;
            file_entry_t *e = (file_entry_t *)c->buf + n++;
            memset(e, 0, sizeof *e);
            for(k = 0; k < 15 && s[in + k]; k++) e->name[k] = s[in + k];
            e->size = (uint32_t)vf[i].size;
            continue;
        }
#endif
        file_find_t *e = (file_find_t *)c->buf + n++;
        memset(e, 0, sizeof *e);
        for(k = 0; k < FILE_NAME_MAX && s[in + k]; k++) e->name[k] = s[in + k];
        e->folder = vf[i].folder;
        e->size = (uint32_t)vf[i].size;
    }
    return n;
}

/* CG100+'s own parts are read where they are; giac's (it is not on every calculator, and the simulator has none) counts as not there */
int PLAYER_FILE(void const *call)       /* cg_file_fake: st_file, show_file */
{
    cg_file_call_t const *c = call;
    bool reads = c->op == CG_OP_READ || c->op == CG_OP_READ_PART || c->op == CG_OP_SIZE || c->op == CG_OP_PAGES;
    int len = (int)strlen(c->name);
    if(reads && len > 6 && !strncmp(c->name + (c->name[0] == '.'), "CG", 2) && !strcmp(c->name + len - 4, ".CGP") && strcmp(c->name + (c->name[0] == '.'), "CGGIAC.CGP")) return CG_FILE_REAL;
    if(c->op == CG_OP_FINDALL && !strcmp(c->name, "*.CGP")) {           /* (parts.c looks for them) */
        file_find_t *e = c->buf;
        int n = st_find_real(c->name, e, c->size), k = 0;
        for(int i = 0; i < n; i++) if(strcmp(e[i].name + (e[i].name[0] == '.'), "CGGIAC.CGP")) e[k++] = e[i];
        return n < 0 ? n : k;
    }
#ifdef READ_REAL
    if(reads && !strcmp(c->name, READ_REAL)) return CG_FILE_REAL;
#endif
    vfile_t *f = c->op == CG_OP_FIND || c->op == CG_OP_FINDALL ? NULL : find(c->name);
    int n;
    switch(c->op) {
    case CG_OP_SIZE: return f ? f->size : NONE;
    case CG_OP_READ:
    case CG_OP_READ_PART:
        if(!f) return NONE;
        n = f->size - (c->op == CG_OP_READ ? 0 : c->offset);
        if(n > c->size) n = c->size;
        if(n > 0) memcpy(c->buf, f->d + (c->op == CG_OP_READ ? 0 : c->offset), (size_t)n);
        return n > 0 ? n : 0;
    case CG_OP_FIND:
    case CG_OP_FINDALL: return list(c);
    case CG_OP_DELETE: if(f) drop(f); return 0;
    case CG_OP_MKDIR: return f || make(c->name, true) ? 0 : NONE;
    case CG_OP_WRITE:
        if(!f) f = make(c->name, false);
        if(f) f->size = 0;
        return put(f, 0, c->buf, c->size);
    case CG_OP_CREATE:
        if(!f) f = make(c->name, false);
        if(f) f->size = 0;
        return f ? 0 : NONE;
    case CG_OP_WRITE_PART:
        if(c->offset == 0) {
            if(!f) f = make(c->name, false);
            if(!f) return NONE;
            f->size = 0;
            if(!grow(f, c->total)) return FULL;
            f->size = c->total;
        }
        return put(f, c->offset, c->buf, c->size);
    case CG_OP_WRITE_AT: return put(f, c->offset, c->buf, c->size);
    case CG_OP_RENAME: {
        if(!f || find(c->to)) return NONE;
        int was = (int)strlen(f->name);
        for(int i = 0; i < NFILES; i++) {           /* (a folder: what is in it too) */
            char *s = vf[i].name;
            if(!s || (&vf[i] != f && !(f->folder && (int)strlen(s) > was && s[was] == '\\' && !strncmp(s, c->name, (size_t)was)))) continue;
            char *t = malloc(strlen(s) - (size_t)was + strlen(c->to) + 1);
            if(!t) return FULL;
            strcpy(t, c->to);
            strcat(t, s + was);
            if(&vf[i] != f) { free(s); vf[i].name = t; continue; }
            vf[i].name = t;                         /* (its old name last: c->name may be it) */
        }
        return 0;
    }
    }
    return NONE;
}
static struct { char name[9]; uint8_t code; } const keys[] = {
    { "ON", K_ON }, { "HOME", K_HOME }, { "PREVTAB", K_PREVTAB }, { "UP", K_UP }, { "NEXTTAB", K_NEXTTAB }, { "PGUP", K_PGUP },
    { "SETTINGS", K_SETTINGS }, { "BACK", K_BACK }, { "LEFT", K_LEFT }, { "OK", K_OK }, { "RIGHT", K_RIGHT }, { "PGDOWN", K_PGDOWN },
    { "SHIFT", K_SHIFT }, { "ALPHA", K_ALPHA }, { "VARIABLE", K_VARIABLE }, { "DOWN", K_DOWN }, { "CATALOG", K_CATALOG }, { "TOOLS", K_TOOLS },
    { "DEL", K_DEL }, { "DIV", K_DIV }, { "COMMA", K_COMMA }, { "EXP10", K_EXP10 }, { "FORMAT", K_FORMAT }, { "EXE", K_EXE }, { "AC", K_AC },
    { "XTT", K_XTT }, { "FRAC", K_FRAC }, { "SQRT", K_SQRT }, { "POW", K_POW }, { "SQUARE", K_SQUARE }, { "EXP", K_EXP }, { "SIN", K_SIN },
    { "COS", K_COS }, { "TAN", K_TAN }, { "LPAR", K_LPAR }, { "RPAR", K_RPAR }, { "MUL", K_MUL }, { "PLUS", K_PLUS }, { "MINUS", K_MINUS },
};
/* A to Z, then 0 to 9 */
static uint8_t const legend[36] = { K_XTT, K_FRAC, K_SQRT, K_POW, K_SQUARE, K_EXP, K_COMMA, K_SIN, K_COS, K_TAN, K_LPAR, K_RPAR, K_7, K_8, K_9,
    K_4, K_5, K_6, K_MUL, K_DIV, K_1, K_2, K_3, K_PLUS, K_MINUS, K_0,  K_0, K_1, K_2, K_3, K_4, K_5, K_6, K_7, K_8, K_9 };
static int key_of(char c)
{
    c = (char)up(c);
    return c >= 'A' && c <= 'Z' ? legend[c - 'A'] : c >= '0' && c <= '9' ? legend[26 + c - '0'] : c == '.' ? K_DOT : c == '-' ? K_MINUS : -1;
}

enum { END = -10, LOOK = -11, LATE = -12 };
static char const *at;                  /* the next of the check's keys */
static bool typed, alpha_next;          /* in a word: its letters */
static char alpha;                      /* ... ' : ALPHA before each */
static int again, again_key;

static int next(void)
{
    if(again > 0) { again--; return again_key; }
    while(1) {
        if(typed) {
            if(*at && *at != ' ') {
                if(alpha == '\'' && !alpha_next) { alpha_next = true; return K_ALPHA; }
                alpha_next = false;
                return key_of(*at++);
            }
            typed = false;
        }
        while(*at == ' ') at++;
        if(!*at) return END;
        if(*at == '@') { at++; return LOOK; }
        if(*at == '~') { at++; return LATE; }
        if(*at == '"' || *at == '\'') { alpha = *at++; typed = true; continue; }
        if((*at >= '0' && *at <= '9') || *at == '.') { alpha = 0; typed = true; continue; }
        for(unsigned i = 0; i < sizeof keys / sizeof *keys; i++) {
            int n = (int)strlen(keys[i].name);
            if(strncmp(at, keys[i].name, (size_t)n) || (at[n] && at[n] != ' ' && at[n] != '*')) continue;
            at += n;
            if(*at == '*') {
                for(at++; *at >= '0' && *at <= '9'; at++) again = again * 10 + *at - '0';
                again--;
                again_key = keys[i].code;
            }
            return keys[i].code;
        }
        return END;                     /* (no such key: tests/v200selftest.py) */
    }
}
