/* V200CATBACK: lib/keys.c on the host (as v200holdkeys.c): a key that types, held; two keys rolled. The program types what it is given
   and says so (key_type_on). Prints NAME t:key ... ms from the first press; the key as its place among those pressed, from 1 */
#include <stdio.h>
#include <string.h>
#include "cg.h"

uint16_t keys_host_sc[6];
uint8_t cg_remote_rows[12];
static uint32_t now_ms;
uint32_t cg_ms(void) { return now_ms; }
void cg_sleep_ms(int ms) { now_ms += ms; }
void cg_idle(void) { now_ms += 16; }

struct iv { int code; uint32_t from, to; };
static struct iv const *ivs;
static int niv;
void cg_remote_poll(void)
{
    uint8_t rows[12] = { 0 };
    for(int i = 0; i < niv; i++)
        if(now_ms >= ivs[i].from && now_ms < ivs[i].to)
            rows[ivs[i].code >> 4] |= 1 << (7 - (ivs[i].code & 15));
    for(int i = 0; i < 6; i++) keys_host_sc[i] = rows[2 * i] | rows[2 * i + 1] << 8;
}

static void run(char const *name, struct iv const *v, int n, int work, bool ask)
{
    ivs = v; niv = n; now_ms = 0;
    key_wait_release();
    printf("%s", name);
    while(now_ms < 5000) {
        int k = key_wait_timeout(5000 - now_ms), at = 0;
        if(k < 0) break;
        while(at < n && v[at].code != k) at++;
        printf(" %d:%d", (int)now_ms - 100, at + 1);
        now_ms += work;
        if(ask) key_type_on(k);
    }
    printf("\n");
}
#define RUN(name, work, ask, ...) do { static struct iv const v[] = { __VA_ARGS__ }; \
    run(name, v, sizeof v / sizeof *v, work, ask); } while(0)
#define ROLL(gap) RUN("roll" #gap, 2, true, { K_1, 100, 200 }, { K_2, 100 + gap, 200 + gap }, { K_3, 100 + 2 * gap, 200 + 2 * gap })

int main(void)
{
    key_accel = key_del_repeats = true;
    RUN("default", 2, true, { K_1, 100, 3100 });
    key_type_repeats = true;
    RUN("notasked", 2, false, { K_1, 100, 3100 });
    RUN("held200", 2, true, { K_1, 100, 300 });
    RUN("held300", 2, true, { K_1, 100, 400 });
    RUN("held400", 2, true, { K_1, 100, 500 });
    RUN("held480", 2, true, { K_1, 100, 580 });
    RUN("held1000", 2, true, { K_1, 100, 1100 });
    RUN("held3000", 2, true, { K_1, 100, 3100 });
    RUN("slow", 120, true, { K_1, 100, 2100 });         /* each one takes 120 ms to show: one at a time, none left over */
    ROLL(20);
    ROLL(60);
    ROLL(200);
    RUN("both", 2, true, { K_1, 100, 200 }, { K_2, 100, 200 });
    RUN("held_other", 2, true, { K_1, 100, 3100 }, { K_2, 900, 1000 });         /* another key ends the run */
    return 0;
}
