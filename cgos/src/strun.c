/* V200SELFTEST: what the self-test needs in the core (selftest.h) */
#include "os.h"
#include "selftest.h"
#include "showme.h"
#include "settings.h"
#include "theme.h"
#include "x_solve.h"
#include "subject.h"
#include "onboard.h"
#include "parts.h"
#include "country.h"
#include "lang.h"
#include "batlog.h"
#include "elog.h"
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

bool st_on, st_due;
bool volatile st_ac;
st_mark_t *st_mark;
bool show_on, show_due;
show_mark_t *show_mark;

/* The settings of a new CG100+, but nothing that moves or fades by the clock, and what the calculator is set to left out */
void st_settings(void)
{
    set_v[SI_SEARCHES] = 3;             /* (HOME's "[CATALOG]: Search" has gone) */
    settings_fresh = false;             /* (lang_start and country_start take the calculator's for a new CG100+) */
    set_v[SI_LANG] = 2 + LANG_EN;
    set_v[SI_REGION] = 2 + CTRY_UK;
    set_v[SI_WELCOME] = ONB_VERSION;
    set_v[SI_HOMEQ] = 1;
    subject_carry(0);
    set_v[SI_SUBJ + SJ_GCSE] = SUBJ_ON(0);
}

/* The self-test's own files. A part leaves file calls to the core (tests/latetest.py): only what it hands over from the heap goes in */
int st_log_read(char *log, int max) { return file_read(ST_LOG, log, max); }
bool st_log_write(char const *log, int size) { return file_write_exact(ST_LOG, log, size) >= 0; }
bool st_log_there(void) { return file_size(ST_LOG) > 0; }
/* during a check, past the answers from RAM: */
int st_find_real(char const *pattern, void *out, int max)
{
    int (*was)(cg_file_call_t const *) = cg_file_fake;
    cg_file_fake = NULL;
    int n = file_find(pattern, out, max);
    cg_file_fake = was;
    return n;
}

/* V210SHOW: the question types that have a lesson, in its order (tools/mklessons.py) */
static uint8_t const show_types[] = {
#include "showme_forms.inc"
    0xff };
int show_form_of(int t)
{
    for(int i = 0; i < (int)sizeof show_types - 1; i++) if(show_types[i] == t) return PART_THERE(show) ? i : -1;
    return -1;
}
int show_form_type(int i) { return show_types[i]; }
_Static_assert(XS_N < 0xff, "show_types");

/* what a lesson has of the student's: how it looks and in which language. Region, angle and the like are a new CG100+'s, or the keys would do
   something else */
static uint8_t const looks[] = { SI_THEME, SI_LANG, SI_LARGETEXT, SI_GRAPHCOL, SI_LINES, SI_SMOOTHTEXT, SI_SMOOTHALL, SI_FONTBAR, SI_FONTFORM, SI_TEXTYPE, SI_TYPESIZE, SI_TEXTSIZE, SI_REGION };
_Static_assert(sizeof looks < sizeof show_mark->look, "look");
void show_look(void)
{
    for(unsigned i = 0; i < sizeof looks; i++) set_v[looks[i]] = show_mark->look[i];
    os_full_screen = show_mark->look[sizeof looks];
    set_v[SI_CARET] = set_v[SI_CARETBLINK] = 0;
    theme_set(set_v[SI_THEME]);
}
static void show_look_keep(void)
{
    for(unsigned i = 0; i < sizeof looks; i++) show_mark->look[i] = set_v[looks[i]];
    show_mark->look[sizeof looks] = os_full_screen;
}
#ifdef M2_HOST
void sim_show_leave(void const *mark, int size);
bool sim_show_mark(void *mark, int size);
void show_leave(int state)
{
    if(!show_on) show_look_keep();
    show_mark->state = (uint8_t)state;
    sim_show_leave(show_mark, sizeof *show_mark);
}
void show_boot(void)
{
    if(!(show_mark = malloc(sizeof *show_mark))) return;
    if(!sim_show_mark(show_mark, sizeof *show_mark)) { free(show_mark); show_mark = NULL; return; }
    if(show_mark->state != SHOW_GO) { show_due = true; return; }
    show_on = true;
    cg_file_fake = (int (*)(cg_file_call_t const *))show_file;
    show_begin();
}
#endif

#ifndef M2_HOST
static void picture_name(char *t, int size, int number) { snprintf(t, (size_t)size, "My files\\Selftest %d.png", number); }
void st_pictures_drop(void)
{
    char name[32];
    for(int i = 1; i <= ST_PICTURES; i++) {
        picture_name(name, sizeof name, i);
        if(file_size(name) >= 0) file_delete(name);
    }
}
bool st_picture_write(int number, void const *png, int size)
{
    int (*was)(cg_file_call_t const *) = cg_file_fake;
    char name[32];
    picture_name(name, sizeof name, number);
    cg_file_fake = NULL;                /* the one file a check really writes */
    file_mkdir("My files");
    bool ok = file_write_exact(name, png, size) >= 0;
    if(!ok) file_delete(name);
    cg_file_fake = was;
    return ok;
}

#include "backlight.h"
#include "memroom.h"
#include <gint/hardware.h>

/* The end of keepscr.c's RAM, 4 KB: past what stall.c puts there, and an off (which fills all of it) does not come in a run. Through
   P2, as there: what is written is in the RAM at once */
#define MARK ((st_mark_t *)0xAC7FD000u)
#define MAGIC 0x43475354u               /* "CGST" */
#define SOON_S 60                       /* the loader starts CG100+ again in about a second */
_Static_assert(sizeof(st_mark_t) <= 4096, "the mark's room");
extern char const cg_build_id[];

#define SHOW_MAGIC 0x43475357u          /* "CGSW": a lesson's (showme.h), in the same place */
_Static_assert(sizeof(show_mark_t) <= 4096, "the mark's room");
/* Both: the magic, the build, ..., the sum of what is before it */
static uint32_t words(void const *m, unsigned size)
{
    uint32_t s = 0;
    uint32_t const *p = m;
    for(unsigned i = 0; i < size / 4 - 1; i++) s = (s << 5 | s >> 27) ^ p[i];
    return s;
}
static uint32_t build_sum(void)
{
    uint32_t s = 0;
    for(char const *p = cg_build_id; *p; p++) s = s * 31 + (uint8_t)*p;
    return s;
}
static void mark_out(uint32_t *m, unsigned size, uint32_t magic)
{
    m[0] = magic;
    m[1] = build_sum();
    m[size / 4 - 1] = words(m, size);
    MARK->magic = 0;
    for(unsigned i = 1; i < size / 4; i++) ((uint32_t volatile *)MARK)[i] = m[i];
    MARK->magic = magic;
}
static void *mark_in(unsigned size, uint32_t magic)      /* once */
{
    uint32_t *m;
    if(!elog_ram() || MARK->magic != magic || !(m = malloc(size))) return NULL;
    memcpy(m, MARK, size);
    MARK->magic = 0;
    if(m[size / 4 - 1] == words(m, size) && m[1] == build_sum()) return m;
    free(m);
    return NULL;
}
static void put_mark(void)
{
    st_mark->when = os_rtc_s();
    mark_out((uint32_t *)st_mark, sizeof *st_mark, MAGIC);
}

bool st_can(void) { return elog_ram(); }

void st_leave(int state)
{
    if(st_on && state == ST_GO) {       /* AC just now: the next start would not hear of it */
        uint8_t rows[12];
        keys_raw(rows);
        if(st_ac || key_in(rows, K_AC)) state = ST_AC;
    }
    st_mark->state = (uint8_t)state;
    put_mark();
    exit(3);                            /* (as lib/remote.c: the loader starts it again) */
}

/* the tick's interrupt, in place of keywait.c's: a short tap of AC in the middle of a check's work counts, and ends the work */
static void tick(void)
{
    uint8_t rows[12];
    keys_raw(rows);
    if(!key_in(rows, K_AC)) return;
    st_ac = true;
    if(work_on) work_halt = WORK_BREAK;
}

/* from here on: files in memory, the keys not the app's, nothing by the clock */
static void apart(late_t const *part, int (*files)(void const *), int bright)
{
    part_uses(part, 1);                 /* it answers the file calls: open to the end */
    cg_keys_off = true;
    cg_tick_hook = tick;
    cg_file_fake = (int (*)(cg_file_call_t const *))files;
    busy_quiet = true;                  /* and no OS hourglass over the page: main.c's busy_start comes later */
    busy_start();
    settings_default_anim = settings_default_start = 0;
    if(backlight_init() && bright > 0) backlight_set(bright);
}

void show_leave(int state)
{
    if(!show_on) show_look_keep();
    show_mark->state = (uint8_t)state;
    show_mark->when = os_rtc_s();
    mark_out((uint32_t *)show_mark, sizeof *show_mark, SHOW_MAGIC);
    exit(3);
}
void show_boot(void)
{
    if(!(show_mark = mark_in(sizeof *show_mark, SHOW_MAGIC))) return;
    int late = (int)(os_rtc_s() - show_mark->when);
    if(show_mark->state != SHOW_GO) { show_due = true; return; }
    if(late < -600 || late >= SOON_S || PART_OPEN(show) != PART_OK) { free(show_mark); show_mark = NULL; return; }
    show_mark->state = SHOW_RUNS;       /* (found so at another start: it ended before its time) */
    mark_out((uint32_t *)show_mark, sizeof *show_mark, SHOW_MAGIC);
    extern late_t const late_show;
    show_on = true;
    apart(&late_show, show_file, show_mark->bright);
    show_begin();
}

void st_boot(void)
{
    if(!(st_mark = mark_in(sizeof *st_mark, MAGIC))) return;
    int late = (int)(os_rtc_s() - st_mark->when);
    if(st_mark->state == ST_GO && late > -600 && late < SOON_S && PART_OPEN(test) == PART_OK) {
        st_mark->state = ST_RUNS;       /* found so at another start: this one ended before its time */
        put_mark();
        extern late_t const late_test;
        st_on = true;
        st_ac = key_in(cg_start_keys, K_AC);    /* held while CG100+ started: cg_init() has waited for its release */
        apart(&late_test, st_file, st_mark->bright);
        st_begin();
        return;
    }
    if(st_mark->state == ST_RUNS && st_mark->at < ST_MAX) st_mark->row[st_mark->at].how = ST_ENDED;
    st_due = true;
}

uint32_t st_free(void)
{
    mem_area_t a;
    uint32_t n = 0;
    while(parts_close_one()) ;
    for(int i = 0; mem_area(i, &a); i++) n += a.free;
    return n;
}
#else
bool st_can(void) { return true; }
uint32_t st_free(void) { return 0; }
void st_boot(void) {}
#endif
