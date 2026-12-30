/* What the stub's files share (README.md) */
#include <stdint.h>
typedef uint32_t u32;
#define P(a) ((void *)(uintptr_t)(a))
#define REG(a) (*(volatile u32 *)P(a))
#define ALWAYS static inline __attribute__((always_inline))
#define sync() __asm__ volatile("synco" ::: "memory")

struct picture { uint16_t w, h; uint8_t bits[]; };     /* a bit a pixel, w a multiple of 8 */
extern struct picture const damaged, needs;             /* packcore.py: message.h */
void message(struct picture const *p, int any);
