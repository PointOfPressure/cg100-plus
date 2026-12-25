/* cg: Screen Receiver, what is said over the cable (V200CASIOLINK; docs/ARCHITECTURE.md, "Screen Receiver").

   To the computer the calculator is a USB drive without a medium in it (bulk only, SCSI). Three commands of Casio's own carry a
   stream of bytes each way: how many wait, read, write. In the stream the calculator first asks who is there, then sends a
   picture, 384 x 216, whenever it has changed and the one before is gone.

   No hardware here: scrusb.c has the USB module, cgos/tests/scrhost runs this against a model of a computer. */
#ifndef CG_SCRPROTO_H
#define CG_SCRPROTO_H

#include <stdbool.h>
#include <stdint.h>

#define SCR_W 384
#define SCR_H 216
#define SCR_HEAD 26                                     /* what goes before the pixels */
#define SCR_PIXELS (SCR_W * SCR_H * 2)
#define SCR_PACKET (SCR_HEAD + SCR_PIXELS + 2)          /* ... and the check sum after them */
#define SCR_WAITING 4096                                /* never more on offer at once: Casio's buffer */
#define SCR_ASK_MS 5500                                 /* nobody answers "who is there": asked again */
#define SCR_KNOWN_MS 1000                               /* ... but one that has answered before gets its pictures all the same */
#define SCR_QUIET_MS 3000                               /* the computer has stopped asking: it starts from the beginning */
#define SCR_GAP_MS 150                                  /* from one picture's start to the next one's */

typedef enum {
    SCR_OFF,            /* no computer has set the calculator up */
    SCR_CHECK,          /* "who is there" waits to be read, or for its answer */
    SCR_READY,          /* pictures go out */
} scr_state_t;

typedef struct {
    volatile uint8_t state;
    volatile bool pic;                  /* the picture is on its way: pix must not change */
    volatile bool whole;                /* the computer has no picture yet: the next one goes out, changed or not */
    volatile bool missed;               /* it was silent for SCR_QUIET_MS: at its next question, from the beginning */
    uint8_t const *volatile out;        /* what waits for the computer */
    volatile uint32_t out_n;
    volatile bool known;                /* there has been an answer since it was set up */
    volatile uint32_t asked, heard;     /* ms: the check packet was read; the computer's last command */
    uint32_t began;                     /* ms: the last picture's start */
    uint8_t in[8], in_n;
    uint8_t sense;                      /* the last command's failure (SCR_SENSE_) */
    volatile uint32_t pics;             /* pictures the computer has read to the end */
    uint8_t *packet;                    /* SCR_PACKET bytes, the pixels on 4: the picture as the computer has it, or gets it now */
    uint8_t row_sum[SCR_H];
    bool changed;                       /* a row of it is new since it went out */
} scr_t;

/* What a command wants next: n bytes to the computer (from data; NULL: zeros) or from it, of the len it has room for or brings, and then
   the 13 bytes of its status. */
typedef struct {
    uint32_t tag, len, n;
    uint8_t const *data;
    bool in;                            /* to the computer */
    bool vendor;                        /* a piece of the stream: tell scr_taken / scr_given */
    uint8_t status;
    uint8_t small[36];
} scr_cmd_t;

void scr_init(scr_t *s, uint8_t *room);                 /* SCR_PACKET + 2 bytes, on 4 */
/* A computer has set the calculator up (again), or is gone */
void scr_configured(scr_t *s, uint32_t now);
void scr_gone(scr_t *s);
/* 31 bytes from the computer; false: not a command */
bool scr_command(scr_t *s, uint8_t const *cbw, int n, uint32_t now, scr_cmd_t *c);
void scr_taken(scr_t *s, uint32_t n, uint32_t now);                     /* the stream's next n bytes have gone out */
void scr_given(scr_t *s, uint8_t const *p, uint32_t n, uint32_t now);   /* bytes of the computer's */
void scr_status(scr_cmd_t const *c, uint32_t done, uint8_t out[13]);

/* From the key wait, not from the interrupt. tick: the times above. room: a picture may be made now (pix is ours) */
void scr_tick(scr_t *s, uint32_t now);
bool scr_room(scr_t const *s, uint32_t now);
void scr_row(scr_t *s, int y, uint16_t const *px);                      /* SCR_W pixels, RGB565 */
bool scr_send(scr_t *s, uint32_t now);                                  /* false: nothing new in it */

/* The descriptors: type and number as in GET_DESCRIPTOR, fast: a high-speed bus. Its length, 0: there is none */
int scr_descriptor(int type, int num, bool fast, uint8_t out[64]);

#endif
