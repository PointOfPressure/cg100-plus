# v210ccs-private: the Computer Science notes, checked

For 2.1. The 97 notes for A-level Computer Science (AQA 7517) in `cgos/notes/computing/`, read by somebody who did not write them. Only notes were changed, no code. This branch is
not merged by the chain.

**Result.** 55 of the 97 notes had something to mend. Nearly all of it is small: a word, a missing step, a cross beside a true sentence. No worked example, number, table of states or program
was wrong. More than one in ten had a finding, so the whole subject was read a second time, as the job asks.

Pictures: [Big-O graph before and after](../shots/v210ccs-private/big-o-before-after.png), [crosses before and after](../shots/v210ccs-private/crosses-before-after.png),
[a linear queue, new](../shots/v210ccs-private/linear-queue.png), [a search now, and with the patch below](../shots/v210ccs-private/search-now-and-with-the-patch.png).

## A better path

**1. Let the search open the right section (code, not done here).** Typing "halting problem" finds the right note but opens it at its top: a word in the note's own `find:` line counts for more
than the section with that heading. The notes can mend this only in part, because the same line also keeps a note in the list when a question has extra words. The patch
below to `cgos/src/notes.c` keeps every score, so the list's order stays, and only chooses the section differently. I tried it in a throwaway copy of the simulator:

| 1,460 questions made from 334 search words | Before this job | Now | Now, with the patch |
|---|---|---|---|
| the right note is first | 1,212 | 1,225 | 1,225 |
| the note is not in the list | 107 | 107 | 107 |
| the bare word opens its own section | 0 of 325 | 92 of 325 | **292 of 325** |

(Many of the 107 are single common words, or words that another note explains.) It would help every subject. It has not been through any suite, and only these notes were tried with it.

```diff
@@ -341,7 +341,7 @@
     uint32_t const mine = my_boards(s);
     for(int i = 0; i < nl; i++) {
         int const t = (int)be16(list + LISTED * i), a = T_FIRST(topic(x, t)), ns = T_SECTS(topic(x, t));
-        int best[NW] = { 0 }, has = 0, top = -1, at = a, words = 0;
+        int best[NW] = { 0 }, has = 0, top = -1, at = a, words = 0, zt = -1;
         int named = 0;                      /* words of its title: STACK AND QUEUE are two topics */
         if(a + ns > x->ns) continue;
         for(int j = 0; j < nu; j++) {
@@ -354,9 +354,10 @@
         }
         if(has < all && (loose ? has * 5 < all * 3 : !named || has * 5 < all * 2)) continue;
         for(int k = 0; k < ns; k++) if(section(x, a + k)[8] & mine || !k) {
-            int y = 0;
-            for(int j = 0; j < nu; j++) { int const u = v[j * x->ns + a + k]; y += idf[j] * (u ? 2 * u : best[j]); }
-            if(y > top) { top = y; at = a + k; }
+            int y = 0, z = 0;
+            for(int j = 0; j < nu; j++) { int const u = v[j * x->ns + a + k], c = !k && u > 47 && u <= 64 ? 47 : u; y += idf[j] * (u ? 2 * u : best[j]); z += idf[j] * (u ? 2 * c : best[j]); }
+            if(y > top) top = y;
+            if(z > zt) { zt = z; at = a + k; }
         }
         if(words > notes_had) notes_had = words;
         if(named == must) {                 /* its title has them all; STACKS before STACK FRAMES, for "stack" */
```

**2. The viewer's line breaks (code, not done here).** When bold text ends exactly at the edge of the screen, the full stop, the comma or the space after it goes to the start of the next line. I reworded the
places where punctuation was left alone. A leading space is still in 4.7.2.1 and 4.9.4.3. The mend belongs in the viewer: keep punctuation with the word before it, and drop a space at a break.

**3. A check for crosses.** `docs/NOTES.md` says a red cross is for a usual mistake. 50 crosses stood beside a true sentence or a piece of advice. The notes' check can't see this; the other subjects are worth
reading for it.

## Every mistake found

"Mark scheme" is AQA's for that paper. Sources are named, not quoted.

### Wrong

| Note | It said | Right | Source |
|---|---|---|---|
| 4.4.2.3 | a\|b matches a **and** b | a **or** b | specification 4.4.2.3 |
| 4.2.1.4 | a vector is an ordered **set** | an ordered **list**: values may repeat | specification 4.2.8.1; the note 4.2.8.1 had it right |
| 4.2.1.4 | a static structure "can't run out later"; its own table said it can | its memory is fixed and known beforehand | the note itself |
| 4.4.4.1 | the curve of n log n ran out of the graph into the title | ends at the top of the graph | the picture |
| 4.4.4.1 | no loop that depends on n: O(1) | no loop **and no recursion** | a recursive subroutine without a loop can be O(n) |
| 4.2.4.1 | the adjacency list "has a node only where an arrow leads to it" | a row lists the nodes that an arrow **from it** leads to | the drawing |
| 4.3.5.1 | the first picture of the bubble sort showed the list **after** the first swap, and the list it starts with was nowhere | the list is given, and what the pictures show | the algorithm, run |
| 4.7.3.2 | the list has five fetch steps, the drawing counted four | the same numbers in both | the note itself |
| 4.7.3.2 | an arrow through the word "data" in the last picture | moved | the picture |
| 4.9.3.1, 4.9.4.1 | IP addresses stay the same on the way | except where a router does NAT | mark scheme, November 2020 |
| 4.5.5.3 | a check digit finds "most digits changed over" | most swaps of **two neighbouring** digits | the calculation |
| 4.5.5.1 | the link "Strings in programs" opened pseudo-code | opens the strings | the link, followed |
| 4.12.2.1 | `sqr` in a line of Haskell, as if it were built in | said to be a function made for this | Haskell's standard functions |
| 4.2.1.2 | binary files are "smaller, quicker to read" | no converting, **usually** smaller | a small number can take more bytes in binary than as text |
| 4.3.1.1 | text "discovered", drawing "Visited" for the same list | "Discovered" in both | the note itself |
| 4.6.1.1 | a table's last column cut at the edge of the screen | shorter words | the picture |

### True, but a mark could be lost

| Note | What was missing or too loose | Now | Source |
|---|---|---|---|
| 4.7.4.2 | why secondary storage is needed, said outright | to keep programs and data while the computer is off | mark scheme, June 2022 |
| 4.7.4.2 | "faster access", "silent" and "lighter" as reasons for an SSD anywhere | latency, power, heat, knocks; size and silence only for portable devices | mark scheme, June 2024 (a file server) |
| 4.9.2.1 | "cheap, easy to set up" for peer-to-peer | the reasons; a home and a school worked out | mark scheme, June 2022 |
| 4.9.3.1 | DNS turned "names" into addresses | the FQDN, not the URL; the servers are a hierarchy | mark schemes |
| 4.5.6.8 | "the music is a list of event messages" | and not of notes; how a message is built | mark scheme, November 2021 |
| 4.9.4.11 | cheap thin clients, without a reason | slower processor, less memory; storing files on a server is not enough | mark scheme, November 2021 |
| 4.11.1 | how to draw properties and labels in a graph schema | two tips | mark schemes |
| 4.7.3.1 | short names of registers | write the full name when asked to name one | mark scheme, November 2020 |
| 4.4.5.1 | the tape is infinite | in questions often in one direction only | question papers |
| 4.1.1.15 | what a stack frame holds | also register values, if needed | mark scheme, November 2021 |
| 4.5.6.5 | "each object by itself" | what this means for editing | mark schemes |
| 4.9.3.2 | few measures against malware | allow-list, sandbox, USB drives, offline backup | mark schemes |
| 4.9.4.7 | what giving addresses out again is good for | fewer are needed | mark scheme, June 2025 |

I had 4.11.1's velocity ("within milliseconds to seconds") on my list too: it was right already and is unchanged.

### Crosses

50 lines in 35 notes had a red cross beside a true sentence ("0 **is** a natural number in this course", "SMTP sends, POP3 fetches"), so a student in a hurry reads the opposite. They are points now, or say the mistake itself.

### Small things

Punctuation at the start of a line (4.4.5.1, 4.7.1.1, 4.9.1.1, 4.9.3.1, 4.10.1); the same search word twice (4.1.2.3, 4.4.2.3).

## The map: is a point of the specification missing?

The specification on AQA's site on 27 December 2026 is still version 1.6 (31 July 2023), the one the notes were written from. Read point by point, 4.1 to 4.14. Every point has a note. Three were thin and are filled:

- **4.2.1.3, binary files**: explained, but no example of reading and writing one. Now a section of its own; its few lines are one byte a number.
- **4.2.2.1, linear queue**: named, but the steps to add and remove were only there for the circular one (asked in November 2020).
- **4.8.1, laws**: the search words named investigatory powers and the note didn't. Now one line on the Acts of 2000 and 2016.

There is no formula booklet for this subject, and no note says there is one.

## Questions a student would type

Typed into HOME's search in the simulator. "Row" is where the note stands in the list.

| Typed | Note | Row |
|---|---|---|
| how does a circular queue work | 4.2.2.1 | 1 |
| add item to linear queue | 4.2.2.1, at that section | 1 |
| why is an ssd better than hdd | 4.7.4.2 | 1 |
| difference worm and virus | 4.9.3.2 | 1 |
| what is a stack frame | 4.1.1.15 | 3, behind a statistics word and the form Programming, OOP |
| normalise floating point | 4.5.4.8 | 2, behind the calculator's own tool for it |
| what does the mar do | 4.7.3.1 | 1 |
| halting problem | 4.4.4.5 | 1 |
| how does dns work | 4.9.3.1 | 1 |
| djikstra algorithm (misspelt) | 4.3.6.1 | 1 |

Eight of ten are the first row. Six more: MIDI, peer-to-peer and regular expressions first, De Morgan second (behind the tool), investigatory powers third, and **"write to a binary file" only sixth**, behind five rows
about the calculator's own files. HOME puts tools before notes on purpose, so I left that.

154 search words now stand only with their section, where no typed question got worse by it: 92 of them open that section. A first version moved 246; typed as whole questions, many of those lost their
note, so the rest went back.

## What was not certain

The writer left a private list of open points. What I found:

- **Laws**: the Data (Use and Access) Act 2025 amends UK GDPR and the Data Protection Act 2018 and doesn't replace them (one web search, results from gov.uk and the ICO). The note is right as it stands.
- **Paper 1's advised times**: 40, 20, 20 and 70 minutes on the papers of June 2022 to June 2025. The two papers of 2020 and 2021 had 45, 20, 15 and 70. The note says "in recent years".
- **Optical disks** turning more slowly further out: agrees with AQA's subject vocabulary and the June 2025 mark scheme.
- **Commitment ordering**: agrees with AQA's subject vocabulary.
- **Laser printer, client ports**: consistent, and worded carefully enough. No source settles them further.

## How it was checked

- **Read**: all 97 notes twice, line by line, against the specification, AQA's subject vocabulary, and the mark schemes of Paper 2 (November 2020 to June 2025, and the specimen) and of the theory questions of
  Paper 1 (November 2020 to June 2025). The examiners' reports were not read.
- **Worked again**: 1,170 checks in a script written for this, 0 wrong at the end. The six assembly programs run in an interpreter for many inputs; the SQL runs in SQLite; the states in the drawings of the
  searches and traversals, bubble sort, Dijkstra and the Turing machine come out of the algorithms; numbers, errors, sizes, check digits, ciphers and subnets are calculated. Reverse Polish, the hash table's
  drawing, the merge sort and the entity diagrams were followed by hand.
- **Looked at**: every page of every note and every step of the 80 drawings, in the Light theme. Other themes were not looked at.
- **The notes' own check**: 97 notes, nothing wrong. Its warnings about a short answer longer than a screen are left, as the writer left them.
- **One calculator build**: 0 errors, CGOS.g3a 2,029,840 bytes. The compiler's warnings are in code this branch doesn't touch.
- **Packed**: CGNCS.CGP 150 KB (was 148).
- **Not run**: the suites, the emulator, a real calculator. The job asks for content only, and nothing here needs a real calculator to confirm.

## Notes from others

There was no inbox for this job. Other repositories: none touched. For Criftal: nothing.
