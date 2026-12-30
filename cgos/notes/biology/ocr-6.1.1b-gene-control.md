ref: ocr 6.1.1b
group: ocr Cellular control
boards: ocr
find: lac operon, control of gene expression transcriptional post-transcriptional post-translational, repressor operator promoter structural genes, transcription factors, introns exons splicing, cyclic AMP, homeobox Hox genes body plan, apoptosis mitosis development

# Control of Genes, Body Plan

| Level | What happens |
|---|---|
| **Transcriptional** | genes on or off: **lac operon**, **transcription factors** |
| **Post-transcriptional** | primary mRNA is **edited**: introns out |
| **Post-translational** | **cyclic AMP** activates proteins |

## The lac operon
find: explain how the lac operon works when lactose is present and absent, 5 marks, E. coli beta-galactosidase lactose permease

```fig 130
step 1-2
line 10 66 352 66 thick
box 14 54 50 24 "I" fill:grey
box 98 54 62 24 "promoter" fill:green
box 160 54 62 24 "operator" fill:yellow
box 222 54 42 24 "Z" fill:blue
box 264 54 42 24 "Y" fill:blue
box 306 54 42 24 "A" fill:blue
text 39 92 "regulator" c
text 285 92 "structural genes" c
step 1
box 160 26 62 24 "repressor" full:red
text 118 16 "RNA polymerase can't bind" c
cap **No lactose**: the repressor sits on the operator. The genes are **off**.
step 2
ell 130 38 32 12 0 fill:purple
arrow 164 38 250 38 purple thick
text 130 16 "RNA polymerase" c
text 180 116 "repressor + lactose: it can't bind" c red
cap **Lactose there**: the repressor lets go. The genes are **transcribed**.
```
Operon :: a group of genes under the control of **one promoter**
**Without lactose:**
1. The **regulator gene** codes for a **repressor** protein.
2. It binds to the **operator** and keeps **RNA polymerase** off the **promoter**.
3. No transcription: no enzymes are wasted.
**With lactose:**
1. Lactose binds to the **repressor** and **changes its shape**.
2. It can't bind to the operator any more.
3. **RNA polymerase** binds to the promoter and transcribes the genes.
4. **Z** makes β-galactosidase, which splits lactose; **Y** a protein that lets lactose in.
+ When there is little glucose, **cyclic AMP** speeds transcription up.
! "Lactose binds to the operator." It binds to the **repressor**.

## In eukaryotes
find: role of transcription factors, how is primary mRNA edited, difference between introns and exons, activation of proteins by cyclic AMP

- **Transcription factors** are proteins that bind to DNA and help or stop **RNA polymerase**.
- **Primary mRNA** has **introns**, which don't code. They are cut out and the **exons** joined: **mature mRNA**.
+ Exons can be joined in different ways: **one gene, several proteins**.
- **Cyclic AMP** binds to an inactive enzyme (a protein kinase) and changes its shape: it becomes **active** and adds phosphate to others.

## Hox genes
find: what is a homeobox, role of Hox genes in controlling body plan, why are homeobox genes highly conserved

Homeobox :: a sequence of **180 base pairs** found in genes that control development
+ It codes for the part of a protein (60 amino acids) that **binds to DNA**: a **transcription factor**.
+ **Hox genes** are homeobox genes of **animals**. They switch other genes on in the right **place** and at the right **time**, from head to tail.
+ Homeobox sequences are **very alike** in animals, plants and fungi: **highly conserved**. A mutation would change many genes at once and usually kills, so it is selected against.
! "Homeobox genes are only in animals." **Hox** genes are.

## Mitosis and apoptosis
find: describe apoptosis, importance of apoptosis in development, fingers and toes, what if apoptosis goes wrong

Apoptosis :: **programmed cell death**, in a controlled way
1. Enzymes break down the **cytoskeleton**; the cell shrinks.
2. **DNA** and nucleus break up.
3. The cell splits into **vesicles** with a membrane round them.
4. **Phagocytes** take them in: no enzymes leak out and nothing else is harmed.
+ **Mitosis** makes tissue, **apoptosis** shapes it: the cells **between fingers and toes** die.
+ Too little: a **tumour**. Too much: tissue is lost.
Genes for both answer to signals **inside** the cell (DNA damage) and **outside** (hormones, growth factors, stress).
