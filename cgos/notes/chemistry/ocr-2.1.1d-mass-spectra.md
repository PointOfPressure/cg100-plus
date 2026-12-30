ref: ocr 2.1.1d
group: ocr Atomic structure
boards: ocr
find: mass spectrometry relative atomic mass from isotopes, molecular ion peak, M+1 peak carbon-13, fragmentation peaks fragment ions, m/z 15 29 43 31, relative isotopic mass abundance, mass spectrum of an organic compound

# Mass Spectra

A mass spectrum shows **m/z** along the bottom and **abundance** up. With a 1+ charge, m/z is the **mass** of the ion. OCR doesn't ask how the machine works.

## Ar from isotopes
find: calculate relative atomic mass from isotopic abundances, find the abundance of an isotope

$$A_r="total of (mass × abundance)"/"total abundance"$$ learn
**Boron:** 20.0% is ¹⁰B and 80.0% is ¹¹B.
$$(10×20.0+11×80.0)/100=10.8$$
**The other way round:** gallium has ⁶⁹Ga and ⁷¹Ga, Ar 69.8. Let x% be ⁶⁹Ga.
$$(69x+71(100-x))/100=69.8$$
$$7100-2x=6980$$
x = 60, so **60% ⁶⁹Ga** and 40% ⁷¹Ga.

## A molecule: the last peak
find: what is the molecular ion peak, why is there a small peak at M+1

+ **M⁺, the molecular ion**: the peak at the highest m/z, apart from a tiny one. Its m/z is **Mr**.
+ **M+1**: the tiny peak one further on. A few molecules have an atom of **¹³C**.
Molecular ion: CH₃CH₂OH + e⁻ → CH₃CH₂OH⁺ + 2e⁻
! Taking the **tallest** peak for M⁺. It is often a fragment.

## Fragments
find: suggest the structure of the fragment ion, what fragment gives the peak at m/z 43, analysis of fragmentation peaks

M⁺ can break: one piece stays **positive** and is seen, the other is a **radical** and isn't.

```fig 142
line 40 112 340 112 thick
line 40 112 40 8
line 82 112 82 82 thick
line 128 112 128 74 thick
line 178 112 178 16 thick red
line 272 112 272 60 thick blue
line 280 112 280 107 thick
text 82 74 "15" c
text 128 66 "29" c
text 190 22 "43" l red
text 272 50 "72" c blue
text 286 98 "M+1" l grey
text 340 126 "m/z" r
text 46 14 "%" l grey
cap Butanone, CH₃COCH₂CH₃: 72 is M⁺, 43 is CH₃CO⁺.
```
| m/z | Ion |
|---|---|
| 15 | CH₃⁺ |
| 17 | OH⁺ |
| 28 | CO⁺ or C₂H₄⁺ |
| 29 | C₂H₅⁺ or CHO⁺ |
| 31 | CH₂OH⁺ |
| 43 | C₃H₇⁺ or CH₃CO⁺ |
| 45 | COOH⁺ |
| 57 | C₄H₉⁺ or C₂H₅CO⁺ |
| 77 | C₆H₅⁺ |

C₄H₈O⁺ → CH₃CO⁺ + •C₂H₅
! Leaving out the **+** on the fragment.

## Tell two isomers apart
find: use fragments to distinguish isomers propan-1-ol propan-2-ol, combined techniques

Both alcohols C₃H₈O have M⁺ at 60.
+ **Propan-1-ol**: a big peak at **31**, CH₂OH⁺.
+ **Propan-2-ol**: a big peak at **45**, CH₃CHOH⁺, as a CH₃ is lost.
**All together:** elemental analysis gives the empirical formula, M⁺ the molecular formula, infrared the groups, fragments the pieces.

## Go on
[Infrared](note:3.3.6.3)
[Empirical formula](note:3.1.2.4)
