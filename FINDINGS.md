## What held up

A 3.2 MHz one-pole filter retains 66.6% of a 3.58 MHz sine wave. The oversampled model retained 67.1%, compared with 0.11% in the earlier 257-tap cutoff stress test. The cutoff frequency alone cannot predict attenuation. The CRT path and the C64 path both matter.

| Modeled luma path | Exact carrier retained | Mean electrical luma, black = 0 and white = 1 | Phase vs ideal source |
| --- | ---: | ---: | ---: |
| 6.0 MHz RC only | 86.4% | .500 | −20.8° |
| 3.2 MHz RC only | 67.1% | .500 | −37.6° |
| RC and 180/75 ns 10–90% edges | 51.9% | .367 | −59.4° |
| RC and 210/60 ns 10–90% edges | 44.8% | .320 | −65.2° |
| RC and 240/45 ns 10–90% edges | 36.0% | .279 | −72.1° |
| Slow values interpreted as literal exponential time constants | 19.4% | .211 | −91.2° |

These numbers apply to the repeated half-duty anchor and its rotations. They describe a stress sweep, with no calibration of the real luma-to-burst delay. The relative 22.5° spacing of this family's exact carrier follows from translating one repeated waveform. Other bit patterns can change level, phase and saturation under asymmetric slew. Treating a 10–90% transition time as an exponential constant slows the modeled edge by a factor of ln(9). The note's saturation percentages, absolute tints and accuracy estimate do not follow from the available hardware evidence.

The documented 6567R56A/R8 swap demonstrates composite false color on its hardware. The R8 looked tinted on the author's TV while the R8 capture card showed little color. Those decoded images cannot separate source edge slew, RF modulator response, receiver filtering, gain and phase. Groepaz also reports that bypassing the RF modulator removes the documented black bleeding on the tested board. The 1702's luma trap is in a different branch from its chroma demodulation. A perfect 1H comb routes two equal and opposite lines entirely to chroma in the model. The Sony model's actual gain remains unmeasured.

Sources: [2018 C64 hardware comparison](https://nerdlypleasures.blogspot.com/2018/05/the-search-for-artifact-color-on.html), [Groepaz's C64 video measurements](https://hitmen.c02.at/temp/palstuff/), [1702 service manual](https://hardwarecomputerist.atariverse.com/media/pdf/manual/Commodore%201701-1702%20-%20Service.pdf), [Sony PVM operating manual](https://pro.sony/s3/cms-static-content/operation-manual/3859663251.pdf), [measured VIC-II luma levels](https://www.zimmers.net/anonftp/pub/cbm/documents/chipdata/656x-luminances.txt).

## Which recipes held up

The color set covered all 16 rotations of one half-duty 16-dot word. It swept six source paths, two local decoders, two independent decoder modes on the nominal and slowest source, and phases of −25°, 0° and +25°. Ten choices stayed at least 10 ΔE76 from each other across all 48 cases. A separate selection with a minimum 8 ΔE76 clearance from the fixed Pepto palette yields eight. That second count uses modeled display RGB and a stock palette reference. It does not establish an eight-color increase on every display. The test card has ten shortlisted words, three extra probes and two controls.

All four gradient candidates were compared across the six source paths and two local decoders. The test measured the largest eight-line change in averaged display color to quantify banding, then checked how much texture remained in the unaveraged pixels. The four-gray ramp scored 3.75 ΔE76 for its largest eight-line change, versus 7.20 for continuous hires, 13.12 for nine mixed hires steps and 28.17 for nine hard hires steps. Four gray levels also cut modeled brightness texture roughly in half under the nominal comb case. Continuous hires had the strongest minimum separation from its gray reference along its ramps. The textures in the upper row of the gradient preview are from the decoded pixels. The lower row averages across each band so its brightness curve is easier to judge.

The three delivery PRGs ran with REU disabled in VICE on the 6567R8. Each captured field agreed with its exact source image across all 64,000 dots. The previews model composite decoding. No picture from a physical C64 running these PRGs has been measured yet.
