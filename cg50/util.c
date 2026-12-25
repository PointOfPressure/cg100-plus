/* No C library is linked: the few functions gcc and the layer need. */
#include "layer.h"

void *memcpy(void *d, const void *s, unsigned long n)
{
    u8 *a = d;
    const u8 *b = s;
    if(!(((u32)a | (u32)b) & 3))
        for(; n >= 4; n -= 4, a += 4, b += 4) *(u32 *)a = *(const u32 *)b;
    while(n--) *a++ = *b++;
    return d;
}

void *memmove(void *d, const void *s, unsigned long n)
{
    u8 *a = d;
    const u8 *b = s;
    if(a <= b || a >= b + n) return memcpy(d, s, n);
    while(n && ((n & 3) || (((u32)a | (u32)b) & 3))) n--, a[n] = b[n];
    for(; n; n -= 4) *(u32 *)(a + n - 4) = *(const u32 *)(b + n - 4);
    return d;
}

void *memset(void *d, int c, unsigned long n)
{
    u8 *a = d;
    u32 w = (u8)c * 0x01010101u;
    if(!((u32)a & 3))
        for(; n >= 4; n -= 4, a += 4) *(u32 *)a = w;
    while(n--) *a++ = c;
    return d;
}

int memcmp(const void *a, const void *b, unsigned long n)
{
    const u8 *p = a, *q = b;
    for(; n--; p++, q++)
        if(*p != *q) return *p - *q;
    return 0;
}

int str_len(const char *s)
{
    int n = 0;
    while(s[n]) n++;
    return n;
}

void str_add(char *d, const char *s, int size)
{
    int n = str_len(d);
    while(*s && n < size - 1) d[n++] = *s++;
    d[n] = 0;
}

void str_num(char *d, u32 v, int base, int digits, int size)
{
    char b[12];
    int i = 11;
    b[i] = 0;
    do {
        b[--i] = "0123456789ABCDEF"[v % base];
        v /= base;
        digits--;
    } while(i && (v || digits > 0));
    str_add(d, b + i, size);
}

void sync_code(u32 a, u32 len)
{
    u32 e = a + len;
    for(a &= ~31u; a < e; a += 32) {
        __asm__ volatile("ocbwb @%0" : : "r"(a) : "memory");
        __asm__ volatile("icbi @%0" : : "r"(a) : "memory");
    }
    __asm__ volatile("synco" : : : "memory");
}
