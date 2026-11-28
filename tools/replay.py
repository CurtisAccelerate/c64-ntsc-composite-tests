"""Recompute the published swatch and gradient model measurements."""

from argparse import ArgumentParser
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import uniform_filter1d

import decoder as mosaic
from model_core import PathModel, STOCK_LUMA, decode, largest_set, output_stage, swatch_means

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / "measurements" / (name + ".json")).read_text())


def swatch_fixture(words):
    shape = (2, 200, 320)
    dots = np.zeros(shape)
    rows = np.arange(56)
    for index, word in enumerate(words + [0xAAAA, 0xA5A5]):
        y, x = divmod(index, 5)
        bits = mosaic.word_bits(word)
        for field in range(2):
            doubled = np.stack((bits, np.roll(bits, 8)))
            dots[field, y * 56:y * 56 + 56, x * 64:x * 64 + 64] = np.tile(doubled[(rows + field) % 2], (1, 4))
    dots[:, 168:184] = np.repeat(STOCK_LUMA[:8], 40)
    dots[:, 184:] = np.repeat(STOCK_LUMA[8:], 40)
    return dots


def colors(report, reference):
    rows = report["colors"]["rows"]
    words = [int(row["word"], 16) for row in rows]
    models = {model["name"]: PathModel(**model) for model in report["paths"]}
    profiles = [(path, mode, phase) for path, mode, phase in report["colors"]["profiles"]
                if reference or not mode.startswith("external")]
    rendered = []
    for group in (words[:13], words[13:]):
        fixture = swatch_fixture(group + [0] * (13 - len(group)))
        signals = {name: output_stage(fixture, model) for name, model in models.items()}
        results = []
        for name, mode, phase in profiles:
            if mode.startswith("external"):
                frame = mosaic.decode_external(signals[name], reference, mode == "external-comb", phase)
            else:
                frame = decode(signals[name], mode, phase)
            results.append(swatch_means(frame)[:len(group)])
        rendered.append(results)
    lab = mosaic.lab(np.concatenate(rendered, axis=1))
    pair = np.linalg.norm(lab[:, :, None] - lab[:, None, :], axis=-1).min(axis=(0, 3))
    chroma = np.linalg.norm(lab[..., 1:], axis=-1).min(axis=(0, 2))
    fields = np.linalg.norm(lab[:, :, 0] - lab[:, :, 1], axis=-1).max(axis=0)
    eligible = (chroma >= 8) & (fields <= 3)
    stock = mosaic.lab(np.asarray(load("stock-color-reference")) / 255)
    clearance = np.linalg.norm(lab[..., None, :] - stock, axis=-1).min(axis=(0, 2, 3))
    counts = {str(step): len(largest_set(eligible, pair, step, chroma)) for step in (6, 8, 10, 12)}
    clear = len(largest_set(eligible & (clearance >= 8), pair, 10, chroma))
    return {"profiles": len(profiles), "separableAtDeltaE": counts, "clearOfStockReference": clear}


def gradients(name, models):
    planes = []
    for field in range(2):
        path = ROOT / "src" / name / f"bitmap-{field}.bin"
        bitmap = np.frombuffer(path.read_bytes(), dtype=np.uint8).reshape(25, 40, 8)
        planes.append(np.unpackbits(bitmap.transpose(0, 2, 1).reshape(200, 40), axis=1))
    dots = np.stack(planes)
    if name == "gradient-four-grays":
        dot_colors = np.asarray([0, 11, 15, 1])[2 * dots[..., ::2] + dots[..., 1::2]]
        dots = STOCK_LUMA[dot_colors].repeat(2, axis=2)
    largest = 0.
    texture = 0.
    for index, model in enumerate(models):
        signal = output_stage(dots, model)
        for mode in ("comb-1h", "notch"):
            rgb = decode(signal, mode)
            for x in range(0, 320, 80):
                band = rgb[:, :, x + 16:x + 64]
                smoothed = uniform_filter1d(band.mean(axis=2), 8, axis=1, mode="nearest")
                curves = mosaic.lab(smoothed[:, 8:-8])
                largest = max(largest, np.linalg.norm(curves[:, 8:] - curves[:, :-8], axis=-1).max())
                if index == 0 and mode == "comb-1h":
                    lstar = mosaic.lab(band)[..., 0]
                    average = uniform_filter1d(lstar.mean(axis=2), 8, axis=1, mode="nearest")
                    delta = lstar[:, 8:-8] - average[:, 8:-8, None]
                    texture = max(texture, np.sqrt(np.mean(delta ** 2)))
    return {"max8LineStepDeltaE76": round(float(largest), 2), "maxTextureLstarRMS": round(float(texture), 2)}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, help="Pinned ntsc-simulator checkout for all 48 cases")
    args = parser.parse_args()
    report = load("color-model")
    palette = colors(report, args.reference)
    if args.reference:
        assert palette["separableAtDeltaE"] == report["colors"]["separableAtDeltaE"]
        assert palette["clearOfStockReference"] == report["colors"]["separableAndClearOfPeptoAtDeltaE10"]
    results = {"colors": palette}
    for name in ("gradient-four-grays", "gradient-hires"):
        results[name] = gradients(name, [PathModel(**model) for model in report["paths"]])
        expected = load(name)["ramps"]
        assert results[name]["max8LineStepDeltaE76"] == max(row["largest8LineStepDeltaE"] for row in expected)
        assert results[name]["maxTextureLstarRMS"] == max(row["nominalRawTextureLstarRMS"] for row in expected)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
