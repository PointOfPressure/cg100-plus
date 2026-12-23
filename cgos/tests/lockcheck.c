/* LOCK: lock.c and exam.h on the host, without the screens (locktest.py builds and runs it).
   Prints "name result" lines; locktest.py compares the hashes with the published values. */
#include "../src/lock.h"
#include "../src/exam.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint32_t ms;
uint32_t cg_ms(void) { return ms++; }
uint32_t os_rtc_s(void) { return 850118400; }
void website_id(char id[9]) { strcpy(id, "ABCD1234"); }
bool cg_remote_connected(void) { return false; }
void cg_remote_stop(void) {}
void cg_remote_hold(void) {}
void cg_remote_release(void) {}
bool cg_remote_start(void) { return true; }

static struct { char name[16]; uint8_t d[300]; int n; } files[4];
static int writes_ok = -1;              /* writes left before they fail; -1: they never do */
static int find(char const *n)
{
    for(int i = 0; i < 4; i++) if(!strcmp(files[i].name, n)) return i;
    return -1;
}
int file_read(char const *name, void *buf, int max)
{
    int i = find(name);
    if(i < 0) return -1;
    int n = files[i].n < max ? files[i].n : max;
    memcpy(buf, files[i].d, n);
    return n;
}
int file_write(char const *name, void const *data, int size)
{
    int i = find(name);
    if(i < 0) i = find("");
    if(!writes_ok) { files[i].name[0] = 0; return -1; }     /* (the old file is gone: remove, create, write) */
    if(writes_ok > 0) writes_ok--;
    strcpy(files[i].name, name);
    memcpy(files[i].d, data, size);
    return files[i].n = size;
}
int file_delete(char const *name) { int i = find(name); if(i >= 0) files[i].name[0] = 0; return i < 0 ? -1 : 0; }

static void hex(char const *name, uint8_t const *h)
{
    printf("%s ", name);
    for(int i = 0; i < 32; i++) printf("%02x", h[i]);
    printf("\n");
}
#define SAY(name, x) printf("%s %d\n", name, (int)(x))

int main(void)
{
    uint8_t h[32], key[LOCK_KEY], key2[LOCK_KEY];
    char const *m = "abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq";
    lock_sha256((uint8_t const *)"", 0, h); hex("sha-empty", h);
    lock_sha256((uint8_t const *)"abc", 3, h); hex("sha-abc", h);
    lock_sha256((uint8_t const *)m, 56, h); hex("sha-448", h);
    static uint8_t a[1000000];
    memset(a, 'a', sizeof a);
    lock_sha256(a, sizeof a, h); hex("sha-million", h);
    lock_pbkdf2("password", 8, (uint8_t const *)"salt", 4, 1, h); hex("pbkdf2-1", h);
    lock_pbkdf2("password", 8, (uint8_t const *)"salt", 4, 4096, h); hex("pbkdf2-4096", h);
    lock_pbkdf2("passwordPASSWORDpassword", 24, (uint8_t const *)"saltSALTsaltSALTsaltSALTsaltSALTsalt", 36, 4096, h);
    hex("pbkdf2-long", h);

    char n1[2][LOCK_NAME + 1] = { "Sam", "Maths" }, n2[2][LOCK_NAME + 1] = { "Other", "" }, code[13], code2[13];
    SAY("none", lock_exists());
    SAY("create", lock_create("123456", 6, n1, code));
    SAY("exists", lock_exists() && lock_kind() == 6 && !strcmp(lock_name(0), "Sam") && !strcmp(lock_name(1), "Maths"));
    SAY("wrong", lock_try("123457", false, key) == LOCK_BAD && lock_fails() == 1 && !lock_wait_ms());
    SAY("right", lock_try("123456", false, key) == LOCK_OK && !lock_fails());
    SAY("code-same-key", lock_try(code, true, key2) == LOCK_OK && !memcmp(key, key2, 32));
    SAY("code-not-password", lock_try(code, false, key2) == LOCK_BAD);
    bool seen = false;
    for(int f = 0; f < 4; f++)
        for(int i = 0; i + 6 <= files[f].n; i++)
            seen |= !memcmp(files[f].d + i, "123456", 6) || !memcmp(files[f].d + i, code, 6) || !memcmp(files[f].d + i, key, 6);
    SAY("not-in-the-files", !seen);
    SAY("two-copies", !memcmp(files[0].d, files[1].d, 256) && files[0].n == 256 && files[1].n == 256);
    SAY("change", lock_set_password(key, "abcD", 0) && lock_try("123456", false, key2) == LOCK_BAD
        && lock_try("abcd", false, key2) == LOCK_BAD && lock_try("abcD", false, key2) == LOCK_OK && lock_kind() == 0);
    SAY("old-code-kept", lock_try(code, true, key2) == LOCK_OK);
    SAY("new-code", lock_new_code(key, code2) && strcmp(code, code2) && lock_try(code, true, key2) == LOCK_BAD
        && lock_try(code2, true, key2) == LOCK_OK);
    SAY("names", lock_set_names(key, n2) && !strcmp(lock_name(0), "Other") && lock_try("abcD", false, key2) == LOCK_OK);
    printf("waits");
    for(int i = 0; i < 10; i++) { lock_try("x", false, key2); printf(" %d", lock_wait_ms() / 1000); }
    printf("\n");
    lock_try("abcD", false, key2);
    writes_ok = 0;
    SAY("failed-write", !lock_set_names(key, n1) && !strcmp(lock_name(0), "Other"));
    writes_ok = -1;
    SAY("after-failed", lock_set_names(key, n1) && lock_try("abcD", false, key2) == LOCK_OK);
    SAY("remove", lock_remove() && !lock_exists() && find(LOCK_FILE) < 0 && find(LOCK_FILE2) < 0);

    lock_passed();
    SAY("pass-none", !lock_passed());
    lock_pass();
    SAY("pass-once", lock_passed() && !lock_passed());
    lock_pass();
    extern uint32_t lock_mark[3];
    lock_mark[2] ^= 1;
    SAY("pass-damaged", !lock_passed() && !lock_mark[0]);

    /* the Exam Mode record */
    uint8_t *log = malloc(EXAM_SLOTS * EXAM_SLOT);
    memset(log, 0xff, EXAM_SLOTS * EXAM_SLOT);
    bool ok = !exam_log_on(NULL) && !exam_log_on(log);
    static uint8_t const st[][5] = { { 0x0f, 0xff, 0x95, 0xff, 1 }, { 0x0f, 0xff, 0x95, 0x05, 0 }, { 0x0f, 0xff, 0x95, 0xff, 1 },
        { 0x00, 0xff, 0x95, 0x05, 1 }, { 0x0f, 0xff, 0, 0, 0 }, { 0x0f, 0xff, 0x12, 0x34, 1 } };
    for(int i = 0; i < 6; i++) {
        memcpy(log + i * EXAM_SLOT, st[i], 4);
        ok &= exam_log_on(log) == st[i][4];
    }
    memset(log, 0, EXAM_SLOTS * EXAM_SLOT);
    SAY("exam-record", ok && exam_log_on(log));
    free(log);
    return 0;
}
