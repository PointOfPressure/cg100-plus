# OCR A science notes: implementation status

Branch: `ocr-mei-clean`

This report tracks CG100+ note coverage for OCR A Biology (H420), Chemistry (H432) and Physics (H556). It is a conservative audit: a topic is not counted as shared merely because an AQA note has a similar title. Existing notes default to AQA; OCR-specific notes are explicitly tagged `boards: ocr`.

## OCR-specific notes added

| Subject | OCR reference | File | Coverage added |
|---|---|---|---|
| Biology | 6.2.1 | `cgos/notes/biology/ocr-6.2.1-cloning-biotechnology.md` | Plant and animal cloning, micropropagation, microbial biotechnology, fermentation, growth curves and immobilised enzymes |
| Biology | 6.3.2 | `cgos/notes/biology/ocr-6.3.2-populations-sustainability.md` | Population limiting factors, carrying capacity, predator–prey relationships, competition, conservation and sustainable resource management |
| Biology | Practical endorsement | `cgos/notes/biology/ocr-practical-endorsement.md` | PAG 1–12, CPAC competencies, practical planning and evaluation |
| Chemistry | 5.3.2 | `cgos/notes/chemistry/ocr-5.3.2-ion-tests.md` | OCR ion identification: anions, ammonium and transition-metal cations, observations and ionic equations |
| Chemistry | Practical endorsement | `cgos/notes/chemistry/ocr-practical-endorsement.md` | PAG 1–12, quantitative, synthesis, kinetics and electrochemistry skills |
| Physics | 3.4 | `cgos/notes/physics/ocr-3.4-materials.md` | Springs, force–extension graphs, stress, strain, Young modulus and material behaviour |
| Physics | 4.1.2 | `cgos/notes/physics/ocr-4.1.2-drift-velocity.md` | Mean drift velocity, current equation and charge-carrier density |
| Physics | Practical endorsement | `cgos/notes/physics/ocr-practical-endorsement.md` | PAG 1–12, measurement, uncertainty and investigation skills |

## Module-by-module overlap audit

The existing AQA libraries contain substantial material whose *subject matter* overlaps OCR, but their AQA reference numbers are not OCR references. The following is a candidate map for a line-by-line content audit, not a claim that every specification statement is already covered.

### Biology A H420

| OCR module | Existing candidate material | Audit status |
|---|---|---|
| 1 Practical skills | `0.1-command-words.md`, `0.2-maths.md`, `0.3-statistics.md`, `0.4-evaluate-data.md`, `0.5-practicals.md`, `0.6-essay.md`, plus OCR practical endorsement | General skills overlap; OCR written-practical wording and PAG evidence need explicit checking |
| 2 Foundations in biology | `3.1.*`, `3.2.1.*`, `3.2.2.*`, `3.2.3.*` | Strong candidate overlap: molecules, nucleic acids, enzymes, membranes, cells and division; check OCR depth and terminology |
| 3 Exchange and transport | `3.3.*` | Strong candidate overlap: exchange surfaces, animal transport and plant transport; check OCR-specific detail |
| 4 Biodiversity, evolution and disease | `3.2.4.*`, `3.4.4*`, `3.4.5*`, `3.4.6*`, `3.4.7*` | Candidate overlap: immunity, communicable disease, biodiversity, classification and evolution |
| 5 Communication, homeostasis and energy | `3.5.*`, `3.6.*` | Strong candidate overlap: photosynthesis, respiration, neuronal/hormonal communication, responses and homeostasis; check excretion detail |
| 6 Genetics, evolution and ecosystems | `3.4.1*`, `3.4.2*`, `3.4.3*`, `3.7.*`, `3.8.*`, plus OCR 6.2.1 and 6.3.2 | Candidate overlap for inheritance, genome manipulation, ecosystems; OCR cloning and sustainability notes added |

### Chemistry A H432

| OCR module | Existing candidate material | Audit status |
|---|---|---|
| 1 Practical skills | `0.1-command-words.md`, `0.2-maths-skills.md`, `0.3-practical-questions.md`, `RP*.md`, plus OCR practical endorsement | General skills overlap; check OCR PAG evidence and written practical assessment |
| 2 Foundations in chemistry | `3.1.1*`, `3.1.2*`, `3.1.3*` | Candidate overlap: atoms, amount, equations, redox, bonding and structure |
| 3 Periodic table and energy | `3.2.*`, `3.1.4*`, `3.1.5*`, `3.1.6.1*`, plus OCR 5.3.2 ion tests | Candidate overlap: periodicity, Groups 2/7, enthalpy, rates and qualitative equilibrium; OCR ion tests added |
| 4 Core organic chemistry | `3.3.1*` through `3.3.6*` | Candidate overlap: organic basics, hydrocarbons, alcohols, haloalkanes, synthesis, IR and MS |
| 5 Physical chemistry and transition elements | `3.1.5*` through `3.1.12*`, `3.2.5*`, `3.2.6*` | Candidate overlap: kinetics, equilibrium, pH, buffers, energetics, electrode potentials and transition elements |
| 6 Organic chemistry and analysis | `3.3.7*` through `3.3.16*` | Candidate overlap: aromatic/carbonyl/carboxylic/nitrogen chemistry, polymers, synthesis, chromatography and NMR |

### Physics A H556

| OCR module | Existing candidate material | Audit status |
|---|---|---|
| 1 Practical skills | `0.1-command-words.md`, `0.2-maths-skills.md`, `0.3-practical-questions.md`, `0.4-booklet.md`, `RP*.md`, plus OCR practical endorsement | General skills overlap; check OCR PAG evidence and written practical assessment |
| 2 Foundations in physics | `3.1.1-units.md`, `3.1.2-uncertainty.md`, `3.1.2b-graph-uncertainty.md`, `3.1.3-estimation.md` | Candidate overlap: units, measurements, uncertainty and scalars/vectors |
| 3 Forces and motion | `3.4.1*`, `3.4.2*`, plus OCR 3.4 materials | Candidate overlap: motion, forces, work/energy/power, materials and momentum |
| 4 Electrons, waves and photons | `3.5.1*`, `3.3.*`, `3.2.2*`, plus OCR 4.1.2 drift velocity | Candidate overlap: current, resistance, circuits, waves and quantum physics |
| 5 Newtonian world and astrophysics | `3.6.*`, `3.7.2*`, `3.9.*`, `3.6.2*` | Candidate overlap: thermal physics, circular motion, SHM, gravitational fields and astrophysics |
| 6 Particles and medical physics | `3.7.4*`, `3.7.5*`, `3.8.*`, `3.2.1*`, `3.10.*` | Candidate overlap: capacitors, fields, electromagnetism, nuclear/particle physics and medical imaging |

## Gaps and next work

1. Complete statement-by-statement checks of the candidate overlap above against the current OCR specifications. Only then add `boards: aqa, ocr` to a genuinely equivalent note; otherwise write a separate OCR note.
2. Prioritise OCR-specific subtopics or required depth not represented by the existing notes. Module-level overlap is not proof of full coverage.
3. Check OCR mathematical requirements, practical skills assessed in written papers, PAG activity coverage, and practical endorsement criteria separately.
4. Check note search terms, OCR reference ordering and internal links on the calculator.
5. Run the simulator-backed note checks, note build, full project tests and a physical fx-CG100 check before calling this complete.

## Validation status

No note-builder checks, simulator checks, full build, public test suite or physical calculator tests have been run against these additions. GitHub access can inspect and edit the repository but cannot execute its local build. Do not treat this report as a claim of full OCR coverage or successful on-device testing.

## Source specifications

- Biology A H420, Cambridge OCR specification version 4.1 (April 2026): https://www.ocr.org.uk/Images/687834-download-a-level-specification.pdf
- Chemistry A H432, OCR specification version 2.9 (June 2025): https://www.ocr.org.uk/images/171720-specification-accredited-a-level-gce-chemistry-a-h432.pdf
- Physics A H556, OCR specification version 2.8 (June 2025): https://www.ocr.org.uk/Images/171726-specification-accredited-a-level-gce-physics-a-h556.pdf
