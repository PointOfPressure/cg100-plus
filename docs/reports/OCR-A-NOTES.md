# OCR A science notes: implementation status

Branch: `ocr-mei-clean`

This report tracks CG100+ note coverage for OCR A Biology (H420), Chemistry (H432) and Physics (H556). A note is counted as OCR coverage only when it is explicitly tagged `boards: ocr` and written against the OCR specification. Existing AQA notes are not automatically counted as OCR coverage.

## OCR-specific notes added

| Subject | OCR reference | File | Coverage added |
|---|---|---|---|
| Biology | 6.2.1 | `cgos/notes/biology/ocr-6.2.1-cloning-biotechnology.md` | Plant and animal cloning, micropropagation, microbial biotechnology, fermentation, growth curves and immobilised enzymes |
| Biology | 6.3.2 | `cgos/notes/biology/ocr-6.3.2-populations-sustainability.md` | Population limiting factors, carrying capacity, predator–prey relationships, competition, conservation and sustainable resource management |
| Chemistry | 5.3.2 | `cgos/notes/chemistry/ocr-5.3.2-ion-tests.md` | OCR ion identification: anions, ammonium and transition-metal cations, observations and ionic equations |
| Physics | 3.4 | `cgos/notes/physics/ocr-3.4-materials.md` | Springs, force–extension graphs, stress, strain, Young modulus and material behaviour |
| Physics | 4.1.2 | `cgos/notes/physics/ocr-4.1.2-drift-velocity.md` | Mean drift velocity, current equation and charge-carrier density |

| Biology | Practical endorsement | `cgos/notes/biology/ocr-practical-endorsement.md` | PAG 1–12, CPAC competencies, practical planning and evaluation |
| Chemistry | Practical endorsement | `cgos/notes/chemistry/ocr-practical-endorsement.md` | PAG 1–12, CPAC competencies, quantitative, synthesis, kinetics and electrochemistry skills |
| Physics | Practical endorsement | `cgos/notes/physics/ocr-practical-endorsement.md` | PAG 1–12, CPAC competencies, measurement, uncertainty and investigation skills |

## Still to audit

- **Biology:** all of Modules 2–5 and remaining Module 6 topics; Module 1 practical skills and the OCR PAG requirements.
- **Chemistry:** Modules 2–6 against the existing AQA notes, including OCR-specific practical requirements and the PAG programme.
- **Physics:** Modules 2–6 against the existing AQA notes, including OCR-specific practical requirements and PAGs.
- **All three:** mathematical skills, command-word coverage, practical planning/evaluation, note search terms and board-specific reference ordering.

## Validation status

The notes have been committed to the feature branch, but the note builder, simulator, public test suites and physical calculator have not yet been run against these additions. Do not treat this report as a claim of full OCR coverage or successful on-device testing.

## Source specifications

- Biology A H420, Cambridge OCR specification version 4.1 (April 2026): https://www.ocr.org.uk/Images/687834-download-a-level-specification.pdf
- Chemistry A H432, OCR specification version 2.9 (June 2025): https://www.ocr.org.uk/images/171720-specification-accredited-a-level-gce-chemistry-a-h432.pdf
- Physics A H556, OCR specification version 2.8 (June 2025): https://www.ocr.org.uk/Images/171726-specification-accredited-a-level-gce-physics-a-h556.pdf
