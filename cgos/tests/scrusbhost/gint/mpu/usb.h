/* For the PC: the USB module as lib/scrusb.c sees it, a register at a time. Every look and every write is a moment (tick()), in which the
   computer at the other end may do something: that is how a request comes in the middle of the interrupt. Only the default pipe is alive.
   (C++, for the fields: scrusbhost.cc takes scrusb.c in as it is) */
#pragma once
#include <cstdint>
void tick();
uint32_t reg_read(int o);
void reg_write(int o, uint32_t v);

template<int O> struct Word {
    operator uint16_t() const { tick(); return (uint16_t)reg_read(O); }
    uint32_t operator=(uint32_t v) const { tick(); reg_write(O, v); return v; }
};
/* a field is read and written with the whole register round it, as the compiler does it */
template<int O, int S, int N> struct Bits {
    operator int() const { tick(); return (int)(reg_read(O) >> S & ((1u << N) - 1)); }
    void operator=(uint32_t v) const
    {
        uint32_t m = ((1u << N) - 1) << S;
        tick();
        uint32_t w = (reg_read(O) & ~m) | (v << S & m);
        tick();
        reg_write(O, w);
    }
};
template<int O> struct Fifo { void operator=(uint32_t v) const { tick(); reg_write(O, v); } operator uint32_t() const { tick(); return 0; } };
template<int O> struct Ctr { Word<O> word; Bits<O, 13, 1> FRDY; Bits<O, 0, 12> DTLN; };
template<int O> struct Sel { Word<O> word; Bits<O, 5, 1> ISEL; Bits<O, 0, 4> CURPIPE; };
enum { SYSCFG_ = 0x00, DVSTCTR_ = 0x08, CFIFO_ = 0x14, CSEL_ = 0x20, CCTR_ = 0x22, INTENB0_ = 0x30, INTSTS0_ = 0x40, REQ_ = 0x54, VAL_ = 0x56,
       IND_ = 0x58, LEN_ = 0x5A, DCPCTR_ = 0x60, OTHER_ = 0x100, NONE_ = 0x102 };
struct Module {
    struct { Bits<SYSCFG_, 10, 1> SCKE; Bits<SYSCFG_, 7, 1> HSE; Bits<SYSCFG_, 6, 1> DCFM; Bits<SYSCFG_, 5, 1> DRPD; Bits<SYSCFG_, 4, 1> DPRPU;
             Bits<SYSCFG_, 0, 1> USBE; } SYSCFG;
    struct { Word<OTHER_> word; } BUSWAIT, DCPCFG, DCPMAXP, INTENB1, PIPESEL, PIPECFG, PIPEBUF, PIPEMAXP, PIPEPERI;
    Word<OTHER_> REG_C2, BRDYENB, NRDYENB, BEMPENB, BRDYSTS, NRDYSTS, BEMPSTS;
    struct { Bits<OTHER_, 0, 2> LNST; } SYSSTS;
    struct { Bits<OTHER_, 0, 1> enable; } SOFCFG;
    struct { Bits<DVSTCTR_, 0, 3> RHST; } DVSTCTR;
    struct { Word<INTENB0_> word; } INTENB0;
    struct { Word<INTSTS0_> word; Bits<INTSTS0_, 15, 1> VBINT; Bits<INTSTS0_, 12, 1> DVST; Bits<INTSTS0_, 11, 1> CTRT; Bits<INTSTS0_, 10, 1> BEMP;
             Bits<INTSTS0_, 8, 1> BRDY; Bits<INTSTS0_, 4, 3> DVSQ; Bits<INTSTS0_, 3, 1> VALID; Bits<INTSTS0_, 0, 3> CTSQ; } INTSTS0;
    struct { Bits<REQ_, 8, 8> BREQUEST; Bits<REQ_, 0, 8> BMREQUEST; } USBREQ;
    struct { Word<VAL_> word; } USBVAL;
    struct { Word<IND_> word; } USBINDX;
    struct { Word<LEN_> word; } USBLENG;
    struct { Word<DCPCTR_> word; Bits<DCPCTR_, 0, 2> PID; Bits<DCPCTR_, 2, 1> CCPL; } DCPCTR;
    Sel<CSEL_> CFIFOSEL;
    Ctr<CCTR_> CFIFOCTR;
    Sel<OTHER_> D0FIFOSEL, D1FIFOSEL;
    Ctr<OTHER_> D0FIFOCTR, D1FIFOCTR;
    Fifo<CFIFO_> CFIFO;
    Fifo<OTHER_> D0FIFO, D1FIFO;
    struct { Bits<OTHER_, 0, 2> PID; Bits<NONE_, 5, 1> PBUSY; Bits<NONE_, 6, 1> SQMON; Bits<OTHER_, 8, 1> SQCLR; Bits<OTHER_, 9, 1> ACLRM; } PIPECTR[9];
};
extern Module SH7305_USB;
