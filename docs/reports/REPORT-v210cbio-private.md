# v210cbio-private: the Biology notes, checked

For 2.1. All 90 notes for A-level Biology (AQA 7402) read line by line, twice, by somebody who did not write them. **54 of the 90 were changed.** Most changes are small: about 40 red crosses stood beside a true sentence. Around 30 were a wrong fact, a wrong or misleading drawing, or loose wording. Only notes were changed, no code. The branch isn't merged by the chain, and nothing was run on a real calculator.

![Drawings before and after](../shots/v210cbio-private/drawings-1.png)
![More drawings before and after](../shots/v210cbio-private/drawings-2.png)

## A better path

**Keep punctuation with the word before it.** Where bold text is followed by a comma, full stop or closing bracket, that sign can wrap alone to the start of the next line, and an opening bracket can stay behind ("triose phosphate (" / "sugar)" in 3.5.1). Many Biology notes show it, and the Computer Science check found it too. The cause is how `cgos/src/cudb.c` breaks lines. One rule there would mend every subject: a piece with no space before it stays with the piece before. I left it, because v210typeset is rewriting that file.

## Mistakes found

"Mark schemes" are AQA's for the papers named. Sources are named, not quoted. The spec is AQA 7402, current version.

### Facts and wording

| Note | It said | Now | Source |
|---|---|---|---|
| 0.6 Essay | "better 5" topics; "go wide: 4 or 5"; beyond the course is "small, one-liners" | 4 topics (more earn nothing and their mistakes count), what counts as one topic, the limits of 20 and 23 marks, a link at A-level depth, a whole paragraph beyond the course with six starting points | AQA's guide to the Paper 3 essay, 2025; examiners' report, June 2019 |
| 0.6 Essay | model link ended "without it cells would die" | a link through glycolysis; "Without it we would die" is now a cross | the same guide |
| 0.1, 0.3, 3.4.7 | "significant" only after a statistical test | the **difference** is significant, by a test or by bars that don't overlap; overlap: likely due to chance | mark schemes, June 2023 Papers 1 and 2, June 2025 Paper 2; spec 3.4.7 |
| 3.8.2.1 | iPS cells come from "adult unipotent cells" | from adult body (somatic) cells | spec 3.8.2.1 |
| 3.2.4 | an antigen is "on the surface of a cell" (leaves out toxins) | a foreign molecule, usually a protein on a cell's surface | spec 3.2.4 |
| 3.2.3b | ψ = ψs + ψp | taken out: AQA doesn't ask for it | not in the spec or the papers |
| 3.6.4.2 | insulin adds "carrier proteins" | "channel (carrier) proteins" | spec 3.6.4.2 |
| 3.6.2.2 | the drug has the "same shape" as the transmitter | a similar shape | the note's own rule about "same shape" |
| 3.6.4.1 | table row "Heat" | "Temperature" | wording |
| 3.4.4b | "2.25 times larger"; clear zone: "bacteria killed" | "2.25 times as large"; "no growth" | worked out; growth may only be stopped |
| 3.3.4.2b | sucrose goes to all sinks "not faster" | "at about the same rate, not faster" | wording |
| 3.2.3c RP3 | "Why leave them for hours?" | "long enough": AQA's own method takes 20 to 30 minutes at 30 °C | practical handbook |
| 3.2.1.1, 3.2.1.3, 3.7.4 | three sentences that could be misread | reworded | – |
| 3.5.3, 3.8.3 | "Three equations" over two; two steps on one line | mended | – |

### Drawings and formulas

| Note | It showed | Now |
|---|---|---|
| 3.1.2 | glucose without the groups on carbons 2 and 3 | the whole ring, α and β |
| 3.1.4.2 | the competitive curve never came near the maximum rate, and the substrate curve didn't level off | both do, as the text says |
| 3.1.5.2 | both DNA polymerases moving the same way | opposite ways, with arrows |
| 3.2.4d | ELISA antibodies holding the antigen by their stems | by their arms; the enzyme is on the stem |
| 3.3.4.1b | the label "semi-lunar valves" ended in the atrium, and none was drawn | both kinds drawn, in the colours of their labels |
| 3.5.1 | H₂O → O₂ + H⁺ + e⁻, not balanced | H₂O → ½O₂ + 2H⁺ + 2e⁻ |
| 3.3.1 | volume of a sphere drawn as 4/(3πr³) | (4/3)πr³ |
| 3.6.4.2b | a calibration line read beyond its last standard, which the note itself forbids; no unit | stops at 8 mmol dm⁻³, with the unit |
| 3.7.4b | 11 animals beside a sum that gives 20 | 20 animals |
| 3.2.4b | the second infection's dot after its curve had begun to rise | dot first |
| 3.5.4 | "3 3" under one box | one 3 under each arrow |
| 3.8.2.2 | a slider "Genes: 1 on, 0 off"; a word wider than its box | two steps, with and without acetyl groups |
| 3.2.1.1, 3.6.1.2b | labels in the wrong place | moved |
| 3.1.1 | words split in the table ("mono- saccharide") | whole words |

### Crosses beside a true sentence

A red cross marks a usual mistake, so it must stand on the mistake itself. These were rewritten: 0.3, 3.1.4.2, 3.1.4.2b, 3.2.1.2, 3.2.4, 3.3.2, 3.3.4.1, 3.3.4.1b, 3.4.1, 3.4.2, 3.4.3, 3.4.4, 3.4.4b, 3.4.7, 3.5.1, 3.5.1c, 3.5.1e, 3.5.4, 3.5.4b, 3.6.1.1, 3.6.1.2, 3.6.1.3, 3.6.2.1, 3.6.2.2, 3.6.4.2, 3.6.4.3, 3.7.1, 3.7.1b, 3.7.4, 3.7.4b, 3.8.2.2, 3.8.2.3, 3.8.3, 3.8.4.1, 3.8.4.2.

### Missing from the map, now written

- Nerves compared with hormones (3.6, in 3.6.4.1).
- Axons without myelin (3.6.2.1).
- Tissue culture of plants, with the cauliflower explant (3.8.2.1).
- ATP as evidence for evolution (3.1.1).
- Mean, median and mode, order of magnitude, circumference (maths requirements, 0.2).
- Point quadrats (3.7.4b; AQA's method for practical 12 uses one).

## How it was checked

| What | How | Result |
|---|---|---|
| every line | read twice against the spec and mark schemes; practicals against AQA's handbook | the lists above |
| worked examples | 59 worked again by a script | all right; two are only rounded |
| critical values | Spearman for 8 pairs: counted from every order of the ranks. χ² and t: compared with the usual values from memory, **not** worked out | agree |
| "given" or "learn" | AQA Biology has no formula booklet, so the notes say learn. Papers name the Hardy–Weinberg equation without printing it | right |
| drawings | every note's picture looked at, and the changed drawings again, light theme only | the list above |
| the notes' own check | after merging main | nothing wrong; 22 remarks that a short answer is longer than one screen |
| suites | `v210notestest` 159 of 159, `v200notefindtest` 48 of 48. No others: this is content | at baseline |
| calculator build | after merging main | 0 errors; CGOS.g3a is 2,036,036 bytes, limit 2,097,152 |

## What a student would type

34 searches in the simulator, with Maths and Biology taken. The right note was the first note in 32.

- "How does oestrogen switch on a gene" had it second, after Cancer. Its search words were mended and it is now first.
- "Tapeworm" finds nothing. The spec doesn't ask for it.
- For some, one of CG100+'s calculators is lit above the notes: "hardy weinberg carriers" opens Hardy-Weinberg, which helps. "Why is there a time lag predator prey" opens Slope Field, which doesn't; the note is still in the list.

Some of the others: "how does insulin lower blood glucose", "how is a resting potential maintained", "counter current gills", "what is epistasis", "how is the essay marked", "why wash the well", "what happens to rubp when the light goes off".

## Notes for others

- **Inbox:** one note, 27 Dec 15:50, about drawing typed-out maths. It leaves the conversion to v210tsci-private, so I only mended what was wrong.
- **For Criftal:** nothing found.
- **Other repositories:** no branches.
- **Not done:** the other themes, the emulator, a real calculator.
