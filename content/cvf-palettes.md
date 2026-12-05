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

### Grey first

Grayscale vision is always the bottleneck.
When colours turn grey, every colour collapses onto one axis, and with four or more colours the smallest grey difference is far below what any other vision can reach.

So the grey levels of a CVF palette of N colours are fixed first: they are the levels of the [GRAYSCALE palette](/grayscale-palettes) of N greys, the best N greys there are.
A grayscale reader sees the best possible palette of its size, whatever colours are chosen afterwards.

### Then the colours

Each grey level is shared by tens of thousands of sRGB [7] colours, from 30,000 to 120,000 per level.
Within its level, each colour is chosen so that the smallest difference over all pairs, in normal vision and in the three simulated dichromacies [8, 9], is as large as possible.
The four visions count equally.

The first colour is always pure black and the last always pure white.
Ties are broken by the next weakest differences, so of two palettes with the same weakest pair the one with stronger second pairs wins.

### The search

Three colours leave one free level, and all of its colours are tried.
Five colours already have about 6·10¹⁴ combinations.

From four colours on, the search is a local search on the graphics card, restarted many times from random palettes and from small changes of the best palettes found so far.
A palette improves by changing one colour at a time while that helps, then two at once, and the best ones finally get a fine check of their neighbourhood, with all colours moving together, as far as a time limit allows.
The colour differences are computed with OpenCL on the GPU, about a thousand times faster than NumPy on one processor core, and 256 palettes descend together so that the card is kept busy.

For three to five colours an exhaustive search proved the result: no palette of 4 colours is better than 35.45, and none of 5 is better than 31.11.
For larger sizes the search cannot prove the optimum, and the share of the palettes it can reach is too small to tell how far the best one found is from it.

### The set of each size

The best palette is not always the one you need, so each size offers alternatives.
The candidates are all palettes within 90 % of the best, and from four colours on there are hundreds or thousands of them.
Twelve are shown, chosen to be as different from each other as possible: the best comes first, and each next one is the candidate farthest from all those already chosen [10], measured by the mean difference of their colours in normal vision.
So the twelve cover the whole range of good palettes, instead of twelve near copies of the best one.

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
