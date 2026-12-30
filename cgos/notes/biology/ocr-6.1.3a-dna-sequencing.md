ref: ocr 6.1.3a
group: ocr Manipulating genomes
boards: ocr
find: Sanger sequencing chain termination, high throughput sequencing next generation, terminator bases, bioinformatics computational biology, genome-wide comparisons, synthetic biology, predict amino acid sequence, epidemiology genotype phenotype

# DNA Sequencing

Sequencing :: finding the **order of the bases** in DNA
- **Sanger**: chains of every length, each ended by a **coloured terminator base**.
- **High throughput**: millions of pieces **at the same time**. Much faster and cheaper.

## Sanger sequencing
find: describe the principles of Sanger sequencing 5 marks, what is a terminator nucleotide, role of electrophoresis in sequencing

```fig 150
text 10 10 "template" l grey
text 90 10 "T A C G" l mono grey
text 10 34 "chains" l grey
text 90 34 "A" l mono bold green
text 90 54 "A T" l mono
text 90 74 "A T G" l mono
text 90 94 "A T G C" l mono
circle 95 34 8 green
circle 113 54 8 red
circle 130 74 8 black
circle 148 94 8 blue
text 190 34 "shortest, moves furthest" l
text 190 94 "longest, moves least" l
arrow 178 94 178 34
cap A ring marks the terminator base. From shortest to longest the ends read **A T G C**.
```
1. Mix single-stranded **DNA** with a **primer**, **DNA polymerase** and free **nucleotides**.
2. Add a few **terminator** nucleotides, each base with its own **fluorescent colour**.
3. When one is built in, **by chance**, the chain **stops**.
4. That gives chains of **every length**, each ending in a coloured base.
5. **Electrophoresis** sorts them by **length**; a **laser** reads the colours.
6. The order of the colours is the order of the **new** strand, **complementary** to the template.
! "Terminators stop polymerase for good." They stop **that chain**: no other nucleotide can be joined to it.

## High throughput
find: advantages of new sequencing techniques, how has sequencing advanced

+ **Many fragments at once**, read by machine while they are copied.
+ A whole human genome: once years of work, now about a **day**.
+ **Cheap** enough to use in medicine.
How each method works doesn't have to be known.

## What it is used for
find: how has gene sequencing allowed genome-wide comparisons, use of bioinformatics, how does sequencing help track disease

Bioinformatics :: **software and databases** that store and compare biological data
Computational biology :: uses that data to **build models** and test ideas
| Use | How |
|---|---|
| **Between species** | fewer differences: more closely related |
| **Between people** | find alleles that go with a **disease**: genotype to phenotype |
| **Epidemiology** | sequence the **pathogen**: where an outbreak began, how it spreads, which drug works |

## From genes to proteins
find: predict amino acid sequence from DNA sequence, why is it difficult to predict proteins from a genome

The **genetic code** gives the amino acids: the **primary structure** can be predicted.
+ Harder in eukaryotes: the **introns** have to be known, and one gene can give **several proteins**.

## Synthetic biology
find: what is synthetic biology examples

Synthetic biology :: designing and making **new** biological parts or systems, or changing existing ones
- bacteria with new genes that make a **medicine** or a fuel
- a **synthetic genome** put into a cell
- enzymes and genes built from their sequence
