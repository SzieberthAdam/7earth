+++
title = "A palette for every eye"
short = "CVF palettes"
deck = "Colour vision friendly palettes of 2 to 16 colours stay distinct for normal vision, for the three dichromacies and in grey."
section = "Palettes"
date = 2026-12-04
rank = 1
tags = ["Palettes", "Colour vision"]
excerpt = 4
paper = "cvf"
+++

> “Considering the enormous variations in color vision deficiencies, it is difficult to come up with a color scheme that accommodates all types of deficiencies.”
> — Thomas G. Wolfmaier, 1999 [1]

A chart, a map or a board game needs a few colours that nobody can mix up.
Most palettes are made for normal colour vision, and about one man in twelve of European descent does not have it [2].
The CVF (colour vision friendly) palettes are made for everyone at once: their colours stay as far apart as possible for normal vision, for protanopia, deuteranopia and tritanopia, and for grayscale vision.

Distance means perceived difference, measured with the CIEDE2000 formula (ΔE00) [3–5].
A palette is as good as its weakest pair: the quality of a palette is the smallest difference between any two of its colours, in whichever vision makes it smallest.
By the usual reading, a difference of about 1 is just noticeable side by side, about 2 is where a match stops being acceptable [6], 10 is plain at a glance, and black and white are 100 apart.

*A personal note: I am a deuteranope myself, and the colours of CVF16 that are 16 to 17 apart in deuteranope vision I could tell apart only with great difficulty, unless they stand side by side.*

The palettes were first published in 2021.
This is a new edition: every step was rebuilt, checked and documented again, and the search now runs on the graphics card.

## The collection {#collection}

::: cvf-table

Each size has a set of palettes, the best first.
The last column tells how much of each size has been searched, against all of its palettes.
A palette of N colours takes black, white and one colour from each of the N − 2 grey levels between them, so there are 116,137 palettes of three colours and about 2e67, a 2 followed by 67 zeros, of sixteen.
*All* means that every palette was evaluated, or that an exhaustive search ruled out every one that could be better.
*6 % of 4e19* means that such a search is running, with its share done so far.
From seven colours on, the first number is how many distinct local optima the local search has found: each was reached from a start of its own, so they are a sample, and beside the whole a vanishing one.
An asterisk marks the sizes whose best palette also had the fine check of its neighbourhood.

Click a size for its set, with every palette shown as each vision sees it, and its files: hex codes, a JASC-PAL palette for GIMP, Aseprite and the like, a PNG strip with one pixel per colour, and a report of all the differences.
The palettes of a size are named by their rank, from CVF16.01, the best of 16 colours, to CVF16.12.

## How a CVF palette is built

### Seeing with other eyes

How does a colour look to someone with protanopia?
Vision scientists have published models that answer this: given a colour, they give the colour that a person with the deficiency sees.
The CVF palettes use the model of Machado, Oliveira and Fernandes for protanopia and deuteranopia [8], and that of Brettel, Viénot and Mollon for tritanopia [9].
The models are taken at full strength, the most severe form of each deficiency; the milder forms see more difference, not less.
In grayscale vision every colour becomes the grey of the same lightness.

So every colour of a palette has five versions, one for each vision, and every pair of colours has five differences.

### Grey first

Grayscale vision is always the bottleneck.
Without colour, the only thing left to tell colours apart is how light or dark they are, and there are only so many steps between black and white.
With four or more colours the smallest grey difference is far below what any other vision can reach.

So the grey levels of a CVF palette of N colours are fixed first: they are the levels of the [GRAYSCALE palette](/grayscale-palettes) of N greys, the best N greys there are.
For five colours these are 00, 43, 77, AF and FF in hex, at least 18.5 apart; for sixteen colours only 4.8.
A grayscale reader sees the best possible palette of its size, whatever colours are chosen afterwards.

### Then the colours

Each grey level is shared by thousands of sRGB [7] colours of every hue, from deep blues to bright oranges: from about 9,000 to 124,000 per level.
Within its level, each colour is chosen so that the smallest difference over all pairs, in normal vision and in the three simulated dichromacies, is as large as possible.
The four visions count equally.

The first colour is always pure black and the last always pure white.
Ties are broken by the next weakest differences, so of two palettes with the same weakest pair the one with stronger second pairs wins.
For example, whichever two colours of CVF05.01 you take, and whichever of the four visions you look with, they differ by at least 31.1.

### Why it is hard

Choosing one colour for each grey sounds simple, but the numbers explode.
Three colours leave one free level, and all of its 116,137 colours are tried.
Five colours leave three levels, with about 60,000, 116,000 and 88,000 colours: 6·10¹⁴ palettes.
Sixteen colours have about 2·10⁶⁷, and checking them one by one would take longer than the age of the universe, even at billions a second.

So two kinds of search are used: a fast one that finds very good palettes, and a slow one that proves which palette is the best.

### The fast search: climbing hills

Imagine a landscape where every point is a palette and its height is its score.
The search drops climbers at random points and lets each of them walk uphill until no step leads higher.

- **One step** replaces one colour with the best colour of the same grey.
  The graphics card checks every candidate colour of a level against the rest of the palette.
- **A double step** replaces two colours at once, when no single change helps: it finds the way up when two colours block each other.
- **A close look** checks, around the best palettes, many combinations of nearby colours in all levels at once, as far as a time limit allows.

A climber stops on a hilltop, a palette that no small change improves.
The landscape has many hilltops, so the search restarts again and again, half of the climbers at random and half near the best palettes found so far.
Every hilltop is saved, and the next run carries on from them.

The colour differences are computed with OpenCL on the GPU, about a thousand times faster than NumPy on one processor core, and 256 climbers move together so that the card is kept busy.
This search cannot prove that no better palette exists elsewhere; on the larger sizes it keeps finding better ones with more time.

### The slow search: checking everything

For the smaller sizes every palette can be checked, with a trick that skips almost all of them without looking.
Once a palette with a score of, say, 31 is known, any colour closer than that to black, to white or to a colour already chosen can be crossed out.
Each colour chosen crosses out many colours of the other levels, and soon few are left.
A palette that would beat the known one is never crossed out, so nothing better is missed.

| Size | Palettes | Result |
|---|---|---|
| CVF03 | 116,137 | every one evaluated |
| CVF04 | 8.5·10⁹ | proven in about a minute: none better than 35.45 |
| CVF05 | 6.1·10¹⁴ | proven in 46 minutes: none better than 31.11 |
| CVF06 | 4.0·10¹⁹ | proven: none better than 28.44 |

From seven colours on, the fast search is the only practical one, and the best palettes there are the best found so far, not proven best.
The share of the palettes it reaches is too small to tell how far they are from the optimum.

### The set of each size

The best palette is not always the one you need: its blue may clash with your brand, or you may need a red.
So each size offers alternatives.
The candidates are all palettes within 90 % of the best, and from four colours on there are hundreds or thousands of them.
Twelve are shown, chosen to be as different from each other as possible: the best comes first, and each next one is the candidate farthest from all those already chosen [10], measured by the mean difference of their colours in normal vision.
So the twelve cover the whole range of good palettes, instead of twelve near copies of the best one.

### What the numbers do not tell

- **They are models.**
  The simulations describe typical eyes; real people vary, and a mild deficiency sees more than the model.
- **They assume a standard screen.**
  The colours are exact sRGB values; an uncalibrated screen, a projector or a printer shifts them.
- **Many colours are close for everyone.**
  Sixteen colours cannot all be far apart: the best sixteen keep every pair only about 16.7 apart in colour vision, and their neighbouring greys only 4.8.
  Use as few colours as the chart needs.
- **Neighbours are the hardest pairs in grey.**
  The colours of a palette go from black to white, so the colours next to each other in the palette are the closest ones for a grayscale reader.

## What changed since 2021

- The simulation of tritanopia is new [9]; the old model described a milder, anomalous condition.
  With the new model the tritan view is the weakest from five colours on, and most of the 2021 palettes are no longer the best of their size.
- Simulated colours are no longer clipped to the screen's gamut or rounded to 8 bits before they are compared, because clipping moved them by up to 20 ΔE00.
- The grey conversion is exact and takes two seconds instead of hours.
- The sizes go up to 16 colours instead of 8.

The scores of 2021 and of today were measured with different models, so they are not directly comparable.

## The code

The palettes are made by the open-source project [cvf-palettes](https://github.com/SzieberthAdam/cvf-palettes), written in Python with NumPy and Pillow only, and an OpenCL kernel called through ctypes.
The repository holds the palette files, the documentation of every step and the tests.

## Licence

The palettes are in the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/): use them for anything, with no permission and no credit needed.
A mention of the project is welcome all the same.
The code of cvf-palettes is under the [MIT licence](https://github.com/SzieberthAdam/cvf-palettes/blob/main/LICENSE).

## References

1. Wolfmaier, T. G. (1999). Designing for the color-challenged: A challenge.
   *internetworking*, 2(1). Internet Technical Group.
2. Birch, J. (2012). Worldwide prevalence of red-green color deficiency.
   *Journal of the Optical Society of America A*, 29(3), 313–320.
   <https://doi.org/10.1364/JOSAA.29.000313>
3. CIE (2001). *Improvement to industrial colour-difference evaluation* (CIE 142-2001).
   Vienna: Commission Internationale de l’Éclairage.
4. Luo, M. R., Cui, G., & Rigg, B. (2001). The development of the CIE 2000 colour-difference formula: CIEDE2000.
   *Color Research & Application*, 26(5), 340–350.
   <https://doi.org/10.1002/col.1049>
5. Sharma, G., Wu, W., & Dalal, E. N. (2005). The CIEDE2000 color-difference formula: Implementation notes, supplementary test data, and mathematical observations.
   *Color Research & Application*, 30(1), 21–30.
   <https://doi.org/10.1002/col.20070>
6. Paravina, R. D., Ghinea, R., Herrera, L. J., Della Bona, A., Igiel, C., Linninger, M., Sakai, M., Takahashi, H., Tashkandi, E., & Perez, M. M. (2015). Color difference thresholds in dentistry.
   *Journal of Esthetic and Restorative Dentistry*, 27(S1), S1–S9.
   <https://doi.org/10.1111/jerd.12149>
7. IEC 61966-2-1:1999. *Multimedia systems and equipment – Colour measurement and management – Part 2-1: Colour management – Default RGB colour space – sRGB*.
   Geneva: International Electrotechnical Commission.
8. Machado, G. M., Oliveira, M. M., & Fernandes, L. A. F. (2009). A physiologically-based model for simulation of color vision deficiency.
   *IEEE Transactions on Visualization and Computer Graphics*, 15(6), 1291–1298.
   <https://doi.org/10.1109/TVCG.2009.113>
9. Brettel, H., Viénot, F., & Mollon, J. D. (1997). Computerized simulation of color appearance for dichromats.
   *Journal of the Optical Society of America A*, 14(10), 2647–2655.
   <https://doi.org/10.1364/JOSAA.14.002647>
10. Gonzalez, T. F. (1985). Clustering to minimize the maximum intercluster distance.
    *Theoretical Computer Science*, 38, 293–306.
    <https://doi.org/10.1016/0304-3975(85)90224-5>
