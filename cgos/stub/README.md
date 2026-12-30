# The packed core (V210PACK)

`CGOS.g3a` is kept packed in storage. Its first bytes are a small program, the stub, that unpacks the rest into RAM and starts it.

## Where to unpack: the ways that were compared

| | **A: a stub in the file** | B: the loader unpacks | C: pages unpacked when they are first used | D: a small core that opens the rest as a part |
|---|---|---|---|---|
| asks of people | **nothing: copy the file** | a new loader first; with an old one the new core does not start | nothing | nothing |
| what runs | **the same image, byte for byte** | the same image | the same image, but a fault may unpack 64 KB in the middle of a frame or an interrupt | another program: every call across the cut is a stub |
| the first screen | all is unpacked before it | the same | the soonest | sooner than A |
| a damaged file | **the stub sees it and says so** | the loader says so | seen when the page is needed: too late to say anything | as parts now |
| what can go wrong later | **nothing: the stub is gone when the core runs** | nothing | at any key | at any key |

A: nobody has to renew the loader, and the unpacking is over before the core's first instruction. C is the way on if the core ever grows to where A takes too long.

## What the stub does

The loader (every one of Casio Unlocked's since 0.5) copies all of the file behind its 0x7000 bytes of header to RAM, so that it ends below 0x8C7F0000 and begins
on 64 KiB, maps it at 0x00300000 and jumps there with a list of tags. Tag 0x11 is where the copy begins: free RAM ends there.

0. It looks at what started it (`message.c`: `copied()`): the add-in signature, the list, a copy of the file in RAM that begins with these same bytes, and later, in RAM (`main.c`: `mapped()`),
   that all of the copy is mapped 64 KiB by 64 KiB. Anything else could only crash: CASIO's own way of starting an add-in, or another menu that maps the file where it lies. Then it says so, below.
   What is looked at is what the stub needs, never whose loader it is: one that does all this starts CG100+.
1. It copies itself to the start of free RAM (0x8C200000), past the caches, and goes on there, without the page table.
2. It works out where the loader would have put the whole image, and copies the last packed blocks, which the unpacked bytes would run over, behind itself.
3. Block by block (64 KiB unpacked): the sum of its packed bytes, then `unlzw.S`. A block with another sum is never unpacked.
4. The page table's entries and tag 0x11 get the new place: what the loader would have made of an unpacked file. Then it jumps to 0x00300000 as the loader did.

So the core cannot tell, and what is true of the image (its limit, `lib/codemap.c`, the heap) is as it was. The stub's memory is free again.

A file that was cut off or damaged: a message on the screen, drawn by the stub itself (it calls no function of the OS, so it is the same in every version of it), and AC goes
back to where CG100+ was started from.

**Started by something that can't run it:** "CG100+ needs Casio Unlocked", where to get it, and any key goes back. It is drawn where the file lies, before anything is copied or any memory of
somebody else's is written, so `message.c` may name no address of its own (`tools/packcore.py` looks). The OS sees nothing of the key that leaves it.

The marks that programs look for in the file (`CGBUILD:`, `CGSET:`, `CU-MYFILES 1`) are in the stub as plain text. The header, with its icons and name, is as it was; the lengths in it are the packed file's.
`tools/packcore.py` packs (`build.sh` calls it; the add-in as it was linked stays at `cgos/build-cg/CGOS.g3a`), and unpacks for whoever wants to look inside.

## The format

What costs time on the SH-4 is the decision and the byte, not the storage: so the format is made of 16-bit words, and a token says all of one step. Compared on the same
add-in, HOME's first picture against the unpacked file's (emulated calculator, 45 million instructions a second, no caches):

| | packed | HOME later by |
|---|---|---|
| bytes, the parts' format (`lib/host/lzpack.c`) | the smallest of the two | 369 ms: too much |
| **words (`lib/host/lzwords.c`)** | 13 % larger: 1,194,758 bytes for 1,056,021 | **14 ms** |

Where storage is as slow as was measured on a calculator the packed file is 0.1 s *sooner* than the same core unpacked, and 0.5 s sooner than the core as it was before (which had Casio's apps
in it too): there is that much less to read.

A token, from the top bit: 1 bit "far", 2 bits literals (3: a word with more follows), 3 bits match length (7: a word with more; 0: the end), 10 bits distance, all counted in
words. The literals come next, then for a far match a word with the low 16 bits of its distance. A match may reach back over all the blocks before it.

Nothing in the image is deflated by itself any more except pictures and what is opened later: packed twice costs twice.
