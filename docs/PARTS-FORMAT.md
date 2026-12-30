# CG100+ 2.0.0: the files on the calculator, and the installer's answers

For whoever writes an installer. State: 24 Dec 2026. FIXED: the structure, the header, the marks, the subjects' names, the rules below.
The sizes and the list still move: read them from parts.json, never from this page. Changes are noted at the bottom.

## In short
- CGOS.g3a is the core: HOME, Calculate, search, settings. Casio's other apps are in CGCASIO.CGP, which is always sent with it. The core starts on its own, with any Casio Unlocked loader
  that starts 1.0.x (it is under the loader's 0x370000 bytes, so it is copied to RAM as before). No new loader, no OS write.
- Each subject is a file of its own beside it, in the root of the storage: CG*.CGP (8.3 names). The loader's menu doesn't list them.
- There is one build. People differ only in which .CGP files are on the calculator, and in the subjects and exam boards they take.
- The installer can ask "What do you study?" itself and put the answers beside the parts, as CGSUBJ.TXT. CG100+ then doesn't ask at all:
  its welcome has no such page, now or later. Without the file it asks, once.
- Core and parts fit each other only when they are of the same build: they carry the same set id (8 hex digits).

## Asking "What do you study?"
One list, with these names and in this order. It is the same list as in CG100+ (its welcome, and System > CG100+ > My Subjects).
| subject (parts.json, CGSUBJ.TXT) | show it as | exam boards to choose from | its files |
|---|---|---|---|
| maths | A-level Maths | aqa, edexcel, ocr, mei | CGMATHS.CGP (always sent), CGNMATHS.CGP |
| further | Further Maths | aqa, edexcel, ocr, mei, all | CGFURTH.CGP, CGDISC.CGP, CGNFURTH.CGP |
| biology | Biology | none: "Made for AQA" | CGBIO.CGP, CGNBIO.CGP |
| chemistry | Chemistry | none: "Made for AQA" | CGCHEM.CGP, CGNCHEM.CGP |
| physics | Physics | none: "Made for AQA" | CGPHYS.CGP, CGNPHYS.CGP |
| computing | Computer Science | none: "Made for AQA" | CGCS.CGP, CGNCS.CGP |
| gcse | GCSE Maths | aqa, edexcel | CGGCSE.CGP, CGNGCSE.CGP |
| gcsebio | GCSE Biology | none: "Made for AQA" | CGNGBIO.CGP (notes only, "default": false) |
| gcsechem | GCSE Chemistry | none: "Made for AQA" | CGNGCHEM.CGP (the same) |
| gcsephys | GCSE Physics | none: "Made for AQA" | CGNGPHYS.CGP (the same) |
Boards are shown as AQA, Edexcel, OCR, OCR MEI, All boards.
- Don't write this table into the installer. Build it from parts.json: the parts with a "subject", in the order of the table; a subject's files are all the
  parts with its name in "subject"; its boards are those of the first of them. One board only = no choice, show "Made for AQA".
- Send a ticked subject's files, what they need ("needs", and what those need), and every part that is "required".
- A part with no "subject" (Python; Geometry, Financial; giac) is a tick of its own, as "default" says.
- Nobody has chosen yet: tick maths with aqa, and nothing else. That is what CG100+ itself does when its question is skipped.
- A subject may be ticked without its file: CG100+ lists it and says which file it needs. So "tick now, send later" is fine. (One that has only notes is
  in no list until its file is there; the tick is kept.)

## CGSUBJ.TXT: the installer's answers
A text file in the root of the storage, beside the parts. At most 400 bytes, ASCII, lines ended by LF or CR LF:

    CG100+ subjects 1
    maths=edexcel
    further=all
    physics

- First line exactly that. The 1 is the format's number.
- Then a line for each subject the person takes: its name from the table, and =board where there is a choice. Small or capital letters.
- A subject that is not in the file is not taken: the file is the whole list, not a change to it.
- No board, or one the subject hasn't got: the subject's first (aqa).
- A line CG100+ doesn't know is passed over (a newer installer's). If it knows none of them, nothing changes, and CG100+ asks itself.
- The first line alone (its line end too): the person takes none of them. That is an answer as well. No file means "not asked".
- When: CG100+ reads it once, at the next start. It saves the answers with its settings, and that they were given,
  and then deletes the file. If the calculator loses power between the two, it reads the file again: the answers are the same.
- While CG100+'s extras are switched off (System > CG100+), the file waits.
- Write it after the parts and before CGOS.g3a. Write it only when the person has chosen something in the installer: an update that only brings new files
  leaves it out, and the person's own list on the calculator stays.
- The installer can't read back what somebody ticked on the calculator: their list is in CG100P.CFG, which has no fixed format. For an
  update go by the .CGP files that are there.

By hand, without an installer: copy all the files. CG100+ asks at the first start, and everything works.

## The set id
- In CGOS.g3a: the ASCII text "CGSET:" and 8 lower-case hex digits (search for it, and take the first: since 2.1 the file is packed, and a second copy may follow). Next to it
  as before: "CGBUILD:" and the build's name. No "CGSET:" in the file = CG100+ 1.0.x or older, one file, no parts.
- In a part file: at 0x10.
- Same set id = they belong together. Different = never run together (CG100+ checks that itself, and each part's CRC too).

## A part file (.CGP), big-endian
| at | size | what |
|---|---|---|
| 0x00 | 8 | "CGPARTS" and the byte 1 (the format's number) |
| 0x08 | 4 | size of the file in bytes |
| 0x0C | 4 | size of this header with the table: 96 + 32 * parts |
| 0x10 | 8 | set id, ASCII hex |
| 0x18 | 8 | version, ASCII, padded with 0 ("2.0.0") |
| 0x20 | 32 | title for people, ASCII, padded with 0 ("Python") |
| 0x40 | 2 | number of parts |
| 0x42 | 2 | 0 |
| 0x44 | 4 | CRC-32 (zlib's) of everything behind the header and table |
| 0x48 | 20 | 0 |
| 0x5C | 4 | CRC-32 of the header and table, counted with this field 0 |
| 0x60 | 32 each | the table: name (12, padded with 0), offset in the file, packed size, unpacked size, CRC-32 of the packed bytes, how it is packed: 2 = CG100+'s own packing, `lib/host/lzpack.c` (4 bytes each). An installer needn't unpack anything |

Damaged = wrong magic, size at 0x08 not the file's size, or a wrong CRC.

## parts.json (the build writes it next to CGOS.g3a; it does not go on the calculator)
    { "format": 1, "version": "2.0.0", "build": "...", "set": "1a2b3c4d",
      "core":  { "file": "CGOS.g3a", "size": 0, "sha256": "..." },
      "parts": [ { "file": "CGPHYS.CGP", "title": "Physics", "about": "one line for people", "size": 0, "sha256": "...",
                   "default": true, "required": false, "needs": [],
                   "subject": "physics", "level": "A-level", "boards": ["aqa"] } ] }
- required: always sent, no tick.
- default: ticked for someone who has not chosen yet and whose installer doesn't ask for subjects. The default loses nothing that 1.0.x has.
- needs: file names that must be there too.
- subject, level, boards: whose part it is (the table above); not there for a part that is no subject's. level: "A-level" or "GCSE".
  Two parts may have the same subject.
- A part that is still being made ("listed": false in cgos/parts-info.json; none now but CGPY194.CGP, which is for tests) is built beside the others and is not in this file: don't send it.
- A file name, a subject or a board the installer doesn't know is not an error: show its title and about.

## The list as it stands (2.1, built 28 Dec)
| file | title | about KB | needs | subject | required | default |
|---|---|---|---|---|---|---|
| CGOS.g3a | CG100+ (packed; the build stops at 2097 unpacked) | 1204 | | | yes | |
| CGCASIO.CGP | Casio's apps (all but Calculate, Memory and System) | 550 | | | yes | yes |
| CGMATHS.CGP | A-level Maths (exact maths, Solve a Question, the formula forms; both boards) | 990 | | maths | yes | yes |
| CGFURTH.CGP | Further Maths | 410 | CGMATHS.CGP | further | no | yes |
| CGDISC.CGP | Discrete (Further Maths' option) | 94 | CGCS.CGP | further | no | yes |
| CGFORMS.CGP | Subject Forms (what draws and solves the forms of the next three and of GCSE Maths) | 42 | | | yes | yes |
| CGBIO.CGP | Biology | 45 | CGFORMS.CGP | biology | no | yes |
| CGCHEM.CGP | Chemistry | 68 | CGFORMS.CGP | chemistry | no | yes |
| CGPHYS.CGP | Physics | 74 | CGFORMS.CGP | physics | no | yes |
| CGCS.CGP | Computer Science | 103 | | computing | no | yes |
| CGGCSE.CGP | GCSE Maths | 229 | CGMATHS.CGP, CGFORMS.CGP | gcse | no | yes |
| CGPYTHON.CGP | Python | 137 | | | no | yes |
| CGNUMPY.CGP | numpy for Python scripts | 45 | CGPYTHON.CGP | | no | yes |
| CGAPPS.CGP | Geometry, Financial | 128 | | | no | yes |
| CGDOCS.CGP | Documents (experimental) | 49 | | | no | no |
| CGECON.CGP | E-CON5 sensors | 25 | | | no | yes |
| CGCAS.CGP | CAS (experimental, off by default) | 98 | CGDOCS.CGP, CGMATHS.CGP | | no | no |
| CGDIFF.CGP | Slope Field (Equation > Differential Equation) | 34 | CGMATHS.CGP | | no | yes |
| CGUNITS.CGP | Units | 21 | | | no | yes |
| .CGVN.CGP | Vietnam school (science and maths, grades 9 to 12; only while the language is Tiếng Việt) | 20 | | | no | yes |
| CGTEST.CGP | Self-test (System > Version > TOOLS) | 15 | | | no | yes |
| CGSHOW.CGP | Show Me (lessons that press the keys; HOME's search) | 19 | | | no | yes |
| CGPRACT.CGP | Practise (HOME's search; TOOLS of a form) | 30 | | | no | yes |
| CGNOTES.CGP | Notes (what draws and searches the subjects' notes) | 28 | | | yes | yes |
| CGNMATHS.CGP | A-level Maths: notes, 94 topics | 129 | CGNOTES.CGP | maths | no | yes |
| CGNFURTH.CGP | Further Maths: notes, 180 topics | 240 | CGNOTES.CGP | further | no | yes |
| CGNBIO.CGP | Biology: notes, 102 topics | 186 | CGNOTES.CGP | biology | no | yes |
| CGNCHEM.CGP | Chemistry: notes, 110 topics | 178 | CGNOTES.CGP | chemistry | no | yes |
| CGNPHYS.CGP | Physics: notes, 173 topics | 280 | CGNOTES.CGP | physics | no | yes |
| CGNCS.CGP | Computer Science: notes, 97 topics | 150 | CGNOTES.CGP | computing | no | yes |
| CGNGCSE.CGP | GCSE Maths: notes, 95 topics | 101 | CGNOTES.CGP | gcse | no | yes |
| CGNGBIO.CGP | GCSE Biology: notes, 100 topics | 111 | CGNOTES.CGP | gcsebio | no | no: with its subject |
| CGNGCHEM.CGP | GCSE Chemistry: notes, 127 topics | 113 | CGNOTES.CGP | gcsechem | no | no: with its subject |
| CGNGPHYS.CGP | GCSE Physics: notes, 94 topics | 90 | CGNOTES.CGP | gcsephys | no | no: with its subject |
| CGGIAC.CGP | giac (see its own section) | 3135 | CGMATHS.CGP | | no | no: only for the 15 MB storage |
| CGLANGFR, ES, PT, IT, NL.CGP | CG100+'s words in that language | 501 to 514 each | | | no | the calculator's language only |
| CGLANGVI.CGP | Vietnamese (the OS has none: menus, settings and messages) | 554 | | | no | no |

All of what is "default": yes, core included: 5,775,004 bytes (1,265,656 of them the subjects' notes); giac, the languages, CAS and Documents come on top. A calculator without the 15 MB unlock holds 4,718,592, the
person's own files included: **everything no longer fits there, one person's subjects mostly do.** With everything else that is "default": yes and no subject's (Python, Geometry, Smooth Text ...):

| subjects | bytes | on 4,718,592 |
|---|---|---|
| A-level Maths | 3,615,260 | fits |
| GCSE Maths | 3,816,744 | fits |
| A-level Maths, Biology, Chemistry | 4,092,676 | fits |
| A-level Maths, Physics, Chemistry | 4,215,932 | fits |
| A-level Maths, Further Maths | 4,461,972 | fits, but not with a language |
| A-level Maths, Further Maths, Computer Science | 4,612,064 | fits, 106 KB left for the person's own files |
| A-level Maths, Further Maths, Physics | 4,816,568 | **98 KB too much**: Python with numpy (182 KB) or Geometry, Financial (127 KB) has to go |

So an installer adds up what is ticked and compares it with what is free: "default" says what to tick where there is room, and what is no subject's goes first. CAS and Documents are never
ticked by themselves. A-level Maths is not split by board: Edexcel's code is in the same functions as AQA's.
There is no giac build any more (v200giac): CGOS-giac.g3a and its parts are gone, everyone gets the one core.

## CGLANGxx.CGP: a language
One file per language (FR, ES, PT, IT, NL, VI), the header and one row as above with the mark `CGLANG_2` (2.0.x: `CGLANG_1`, which 2.1 does not read) where a part has its set id: words have no
addresses in them, so a file fits every build and nothing is deleted or refused because its mark is not "CGSET:"'s. What follows byte 128:
`cgos/tools/langpack.py`. Send the one the person's calculator is set to (more do no harm). Without it CG100+'s own words are in English, Casio's
are still in the language, and choosing it in System > Language says which file is missing.

## CGN*.CGP: a subject's notes
One file a subject, the header and one row as above with the mark `CGNOTE_1` where a part has its set id ("mark" in parts.json, as for giac and the languages): there is no code in them, so a
file fits every build of 2.1. Its entry has the subject, level and boards of the subject's tools and stands behind theirs: a subject's files are all the parts with its name, so its
notes come with its tick and are no choice of their own. Send it when its size or sha256 differ, at an update too. Without the file the subject has no notes, and nothing else changes.

## What may be missing
- Any .CGP may be missing: CG100+ starts, hides what needs it or says in one line that it isn't installed.
  Adding the file later is enough, there is nothing to switch on.
- Removing a part = deleting its .CGP. Settings and the person's own files are never in one.
- CG100P.CFG, CG100P.VAR, CG100P.LOG and everything else on the drive belong to the person: never delete them.

## The order of an update
1. Work out the room first: the new files less the old ones of the same names (all of it is 5.8 MB, more than a normal calculator holds; a language is 0.5 more).
2. The .CGP files, one after the other. 3. CGSUBJ.TXT, if there is one. 4. CGOS.g3a last.
- Cable pulled during 2: the old core still starts; parts that are of the other build are not run, it says so.
- Cable pulled during 4: CGOS.g3a is cut off, as with an update of 1.0.x today. The loader and the parts are fine: send CGOS.g3a again.
- From 1.0.x: the same order. The old core doesn't know .CGP files and ignores them.
- .CGP files on the calculator that the person has not ticked, or of another set and not in the new list: delete them after 4.
  (CGSCI.CGP was one in test builds of 2.0.0: it is three files now.)
- On the next plug-in: read "CGSET:" of the core and 0x10 of each .CGP. Any that differ, or a size at 0x08 that isn't the file's
  size: offer one button that sends the missing or wrong files again.
- By hand: copy all the files to the drive, any order; it is right once all are there.
- CG100+ open while it is updated (USB Flash chosen in it): from 2.1 on it sees the new CGOS.g3a when the drive is ejected and starts again by itself. 2.0.x goes on
  running the old one until it is left: [TOOLS] on HOME, Exit CG100+, then open it again. Nothing is lost by it, but parts say "It's from another version" until then.

## Changes
- 23 Dec 23:43: first version.
- 24 Dec 00:45: the parts are packed as LZ4 blocks (the last field of the table is 1), they open three times as fast; nothing else in the
  file changed. The first part, Python, runs from its file in the emulator with the loader of 1.0.0.
- 24 Dec 05:55: CGGCSE.CGP needs CGMATHS.CGP; CGCS.CGP (Computer Science) is new; the core's own limit is 2 MiB.
- 24 Dec 15:20 (v200giac): CGGIAC.CGP is new, and the giac build is gone. The section below; nothing else in the format changed.
- 24 Dec 20:35 (v200subj): the sciences are three files (CGBIO, CGCHEM, CGPHYS; CGSCI.CGP is gone), Further Maths is one of its own (CGFURTH), CGAPPS.CGP is
  Geometry and Financial. parts.json says subject, level and boards. CGSUBJ.TXT, the installer's answers, is new. The part files' format did not change.
- 26 Dec (v200selftest): CGTEST.CGP is new, the self-test. It writes CG100T.LOG, text in the form of CG100P.LOG (first line "CG100T.LOG 1").
- 26 Dec (v210show, for 2.1): CGSHOW.CGP is new: Show Me. It writes no file.
- 24 Dec 22:15: "how it is packed" is 2 since the parts are packed with CG100+'s own method (they were LZ4, 1). The number for giac's part below is not settled:
  the job that brings it wrote 2 for "not packed" before this. An installer doesn't need the number: the CRCs are over the bytes as they are in the file.
- 26 Dec (v210practise, for 2.1): CGPRACT.CGP is new: Practise. It is no use without a subject's part, and needs none of them to be there.
- 26 Dec (v200oneask): with CGSUBJ.TXT there CG100+ doesn't ask "What do you study?" any more (it showed the page, ticked). Its first line alone is an answer: none.
- v210de (for 2.1): CGDIFF.CGP, Slope Field, is new. The format is the same. It writes no file of its own.
- v210units (for 2.1): CGUNITS.CGP, Units in Calculate, is new. The format did not change.

- v210pack (for 2.1): **CGCASIO.CGP is new and required**: Casio's apps, which were in the core. An installer that sends only CGOS.g3a and what is ticked leaves a CG100+ whose Graph&Table says
  "It isn't installed"; so: send every part with "required": true, as above. CGOS.g3a is packed: its size and SHA-256 are the file's as it is, the marks are readable as before, and it is
  0.85 MB smaller. The languages' files are a fifth smaller and have the mark CGLANG_2: send the language with the update. A part file's format did not change.

- For some days Prob Sim had a part of its own, CGPROB.CGP. It is in CGCASIO.CGP now; one left from before is not opened and can be deleted.

## CGGIAC.CGP: giac, a part with a mark of its own
- In parts.json its entry has two more fields: "mark": "GIACRUN1" and "storage": "15 MB", and a "version" of its own.
- "mark": what the file has at 0x10 INSTEAD of the set id. So don't compare it with the core's CGSET. It is right when its 0x10 is the "mark" of the parts.json
  you have. Same mark as the one on the calculator and same size and sha256 as the one you would send = don't send it again (3 MB saved at an update).
- "storage": "15 MB" = offer it only where the storage unlock is on (4.7 MB has no room for it). There: ticked by default for whoever has the giac build today
  (a CGOS.g3a over 4 MB: it is replaced by the normal core, their files and settings stay) and, as CG100+ with giac was what these calculators got until now,
  for a new one too.
- Its row in the table says "not packed" (the number: see Changes): the image begins at 0x1000 of the file and CG100+ runs it where it lies. The CRCs are as in every part.
- Order of an update: as every other .CGP, before the core. For whoever comes from the giac build: the old core still starts with the new parts beside it (it says that
  they are of another version), as before.
- Room: from the giac build it needs none more: 7.5 MB before and after.
- 26 Dec 07:00 (v200font): CGFONT.CGP is new, no subject's, ticked by default. Without it those pages are in Casio's letters. The format did not change.
- v210numpy (for 2.1): CGNUMPY.CGP is new. Its pack is only opened from inside CGPYTHON.CGP's; an installer sends it like any other. There can be 64 packs in all the parts together (V210PACK; it was 32).
- v210check (for 2.1): CGMATHS.CGP has a pack more, Check My Working.
- 27 Dec (v210sciengine): CGFORMS.CGP is new: the engine of the sciences' and GCSE Maths' forms, until now in the core. "required": true, so an installer that reads parts.json
  sends it to everyone and shows no tick; the four subjects have it in "needs". Without it they count as not installed. The format did not change; 27 packs now.
- 27 Dec (v210land, for 2.1): all of these are together. CGDOCS.CGP and CGCAS.CGP are "default": false. The pictures beside Solve a Question's list moved from the core into
  CGMATHS.CGP, which only its list draws. The format did not change.
- 28 Dec (v210gcsesci, for 2.1): three subjects more, gcsebio, gcsechem and gcsephys, "level": "GCSE". They have notes and no tools, so their file is one of notes,
  with the mark `CGNOTE_1` where a part has its set id: it fits every build. Their entries are in cgos/parts-info.json, "listed": false like CGNOTES.CGP, which they
  need: they come into parts.json when the notes do. The format did not change.
- 28 Dec (v210notesland, for 2.1): the subjects' notes are there: seven files CGN*.CGP, 1,265,656 bytes together, "default": true, each with its subject; and CGNOTES.CGP, "required": true.
  The GCSE sciences' entries are no longer held back: they come into parts.json with their files. The format did not change. **With everything ticked a calculator without the 15 MB unlock is too small now.**
- 29 Dec (v210gcsenotes, for 2.1): the notes of the GCSE sciences are written: CGNGBIO.CGP, CGNGCHEM.CGP and CGNGPHYS.CGP, 314 KB together, are in parts.json with "default": false: nobody gets
  them who hasn't ticked GCSE Biology, GCSE Chemistry or GCSE Physics; whoever ticks one gets its file, as with every subject. The format did not change.
- 29 Dec (casiofont): CGFONT.CGP is gone: those pages are always in CASIO's letters, which are in the calculator. One left from before is not opened and can be deleted. The format did not change.
- CGECON.CGP, the E-CON5 app, is new. Without it HOME's E-CON5 is grey. The format did not change.
- 29 Dec (v210cubin, for 2.1): Casio Unlocked's loader is called `cu.bin`. Its OS image from 2.1 on looks for that first and then for `mpm.bin`; every image before it only knows `mpm.bin`. So an installer
  puts the same file there under both names. A loader from 2.1 on says its version (the word CUVN at 0x48, the version behind it): never put an older one over it or beside it. The parts did not change.
