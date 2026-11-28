# C64 NTSC Composite Color Tests

Can a stock NTSC C64 produce steady extra tints from black-and-white pixels over composite? These three test programs let you try it on your own hardware. The test targets the **6567R8** and needs no REU or hardware modification.

**[Download all three PRGs and the test guide](https://github.com/CurtisAccelerate/c64-ntsc-composite-tests/releases/download/v0.1.0/ntsc-composite-monitor-tests.zip)**

| Program | What to look for |
| --- | --- |
| `color-test.prg` | The top three rows contain 13 test swatches and two controls at the bottom right. Look for distinct, steady tints. The two short strips at the bottom show the 16 native VIC-II colors in numerical order. |
| `gradient-four-grays.prg` | The smoothest of the tested ramps. Look for gradual brightness changes and faint but consistent color. |
| `gradient-hires.prg` | Stronger color from single-dot black and white. Look for texture, flicker and banding as well as color. |

## Try it on a real C64

1. Use the monitor's **composite** input first. On a Commodore 1702 use the front composite input. On a Sony PVM choose a composite LINE input.
2. Autostart the PRG or load and run it. The pattern appears immediately and alternates fields automatically. Look at it from your normal viewing distance before taking a close-up.
3. Switch to **S-Video or separate luma and chroma** on the same monitor if you have the cable. Keep the tint, saturation and camera exposure fixed. On a clean separated path the composite tint should largely disappear. The native color chips should retain their color.
4. [Report what you see](https://github.com/CurtisAccelerate/c64-ntsc-composite-tests/issues/new?template=hardware-result.yml), even if the patterns look gray. A photo or a few seconds of video of both inputs is especially useful.

The program compensates for the VIC-II's alternating field phase. It has no measurement of the initial phase relative to the analog burst. A run can show a different set of hue angles from the modeled preview. You can test for visible color without resetting.

## What the data says

Ten swatches stayed distinguishable from one another across 48 modeled cases. The simulated hue, luminance and saturation depend on the assumed source path and receiver. The three PRGs matched all 64,000 source dots in each of two successive VICE fields with the 6567R8 selected. A physical C64 running these PRGs has yet to be measured. VICE's ordinary output is useful for checking the test patterns.

![Modeled four-gray and hires ramps. The upper panels show the decoded texture. The lower panels show averages.](images/gradient-preview.png)

[Read the model assumptions and quantitative findings](FINDINGS.md) · [View the modeled swatches](images/color-test-preview.png)

## Rebuild and replay

Python 3.12, Java and [Kick Assembler 5.25](https://theweb.dk/KickAssembler/) can rebuild the original binaries. The build checks the SHA-256 of each PRG against the saved VICE receipt.

```sh
python tools/build.py /path/to/KickAss.jar
```

The model can be replayed separately. For the full 48-case swatch sweep, use the independent decoder at its pinned revision. Omitting `--reference` runs the 36 local swatch cases. Both runs recheck the shipped ramps.

```sh
python -m pip install -r requirements.txt
git clone https://github.com/joeyballentine/ntsc-simulator.git reference
git -C reference checkout 03ade4cfc4c0838810e7005ba40deeb2cbeae782
python -m pip install -r reference/requirements.txt
python tools/replay.py --reference reference
```

The binaries, source images as VIC data, exact, ordered swatch words, model profiles and digital test receipts are all versioned with the release.
