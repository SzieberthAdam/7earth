+++
title = "Seeing like a dichromat"
short = "CVD simulation"
deck = "Two published models predict how protanopes, deuteranopes and tritanopes see a colour. The choice between them changes which palette wins."
section = "Methods"
date = 2026-12-04
rank = 3
tags = ["Colour vision", "Methods"]
+++

A palette for colour blind readers can only be judged through a model of their vision.
The CVF palettes use two, each where it is strongest.

## Protanopia and deuteranopia

The model of Machado, Oliveira and Fernandes (2009) is physiological.
The cone responses are combined into opponent channels, and a deficiency is a shift of one type of cone.
For full dichromacy the result is one 3 × 3 matrix per condition, which acts on linear sRGB.

The matrices are the authors' published values at full severity.
Greys are passed through unchanged, as the model intends; the six-digit matrices miss this by a millionth, enough to give greys a false tint under CIEDE2000.

## Tritanopia

Machado's paper says that its model does not cover tritanopia.
Its tritan matrix describes a 20 nm shift of the blue cones, a mild anomaly, not the loss of a cone type: unlike the other two, it does not collapse colour space onto a plane.
The 2021 palettes used that matrix all the same.

Tritanopia now uses the model of Brettel, Viénot and Mollon (1997).
A dichromat sees a colour as the point, on one of two half-planes, that excites the two remaining cones in the same way.
Both half-planes contain the neutral axis, and each is anchored at a spectral colour that people with one normal and one dichromatic eye see alike with both: 485 and 660 nm for tritanopia.

For protanopia and deuteranopia the two models agree closely, with a median difference of about 2 ΔE00.
For tritanopia they do not: the median difference is 7.6, and it reaches 21.

## No clipping

Many simulated colours fall outside what a screen can show, from 15 % to 37 % depending on the condition and the model.
To show them they must be clipped, and clipping moves them by a median of 2 to 5 ΔE00, and by up to 20.

But clipping is a step of the display, not of the eye.
The palettes are therefore compared on the unclipped, unrounded prediction of the model.
Only the pictures and hex codes of simulated colours are clipped.

## Why it matters

Re-evaluated with these choices, the 2021 palettes lose their places.
Even the 8-bit rounding of the old pipeline was enough to change the best palette of six colours; clipping changes the ranking from six colours up; and with the new tritan model the tritan view becomes the weakest from five colours on, 4 to 5 ΔE00 lower than the old model said.

That is why the [CVF palettes](/cvf-palettes) were searched again from scratch.

## Use it yourself

The simulations can be exported as Hald CLUT images for ImageMagick, G'MIC or GIMP:

```
python -m cvdpal.cvd clut
```
