"""Composite decoder for the tested 6567R8 source timing."""

import subprocess
import sys

import numpy as np
from scipy.signal import fftconvolve, firwin


FSC = 3_579_545.06


DOTS_PER_LINE = 520


LINES_PER_FIELD = 263


SAMPLES_PER_CARRIER = 16


SAMPLES_PER_DOT = 7


WIDTH = 320


HEIGHT = 200


YIQ_TO_RGB = np.array([[1., .956, .621], [1., -.272, -.647], [1., -1.106, 1.703]])


AXES = np.deg2rad([123, 33])


REF_COMMIT = "03ade4cfc4c0838810e7005ba40deeb2cbeae782"


def word_bits(word):
    return ((word >> np.arange(15, -1, -1)) & 1).astype(np.uint8)


def filtered(samples, low_or_band):
    kernel = firwin(257, low_or_band, pass_zero=isinstance(low_or_band, (int, float)),
                    fs=SAMPLES_PER_CARRIER * FSC)
    padded = np.pad(samples, ((0, 0), (0, 128)), mode="edge")
    return fftconvolve(padded, kernel[None, :], mode="same", axes=1)[:, :samples.shape[1]]


def yiq_images(signal, mode, phase):
    result = []
    x = np.arange(signal.shape[2]) % SAMPLES_PER_CARRIER
    half_cycles_per_line = DOTS_PER_LINE * 7 // 8
    for index, samples in enumerate(signal):
        parity = ((index * LINES_PER_FIELD + np.arange(HEIGHT)) * half_cycles_per_line) % 2
        theta = 2 * np.pi * x[None, :] / SAMPLES_PER_CARRIER + np.pi * parity[:, None]
        theta = theta + np.deg2rad(phase)
        if mode == "notch":
            chroma = filtered(samples, (2.6e6, 4.25e6))
            luma = samples - chroma
        elif mode == "comb-1h":
            adjacent = samples[np.r_[1, np.arange(HEIGHT - 1)]]
            luma = 0.5 * (samples + adjacent)
            chroma = 0.5 * (samples - adjacent)
        elif mode == "clean-yc":
            chroma = np.zeros_like(samples)
            luma = samples
        else:
            raise ValueError(mode)
        y = filtered(luma, 3.2e6)
        i = filtered(2 * chroma * np.cos(theta + AXES[0]), 1.3e6)
        q = filtered(2 * chroma * np.cos(theta + AXES[1]), .55e6)
        yiq = np.stack([y, i, q], axis=-1).reshape(HEIGHT, WIDTH, SAMPLES_PER_DOT, 3)
        result.append(yiq.mean(axis=2))
    return np.asarray(result)


def decode_external(signal, checkout, comb, phase_deg):
    revision = subprocess.check_output(["git", "-C", str(checkout), "rev-parse", "HEAD"],
                                       text=True).strip()
    if revision != REF_COMMIT:
        raise ValueError(f"ntsc-simulator checkout must be {REF_COMMIT}, got {revision}")
    if subprocess.check_output(["git", "-C", str(checkout), "status", "--porcelain"], text=True).strip():
        raise ValueError("ntsc-simulator checkout must be clean")
    sys.path.insert(0, str(checkout))
    from ntsc_simulator.constants import (ACTIVE_SAMPLES, BLANKING_V, BURST_SAMPLES,
                                         COMPOSITE_OFFSET, COMPOSITE_SCALE,
                                         SAMPLES_PER_LINE, TOTAL_LINES, VISIBLE_LINES)
    from ntsc_simulator.decoder import _ACTIVE_START, _BURST_START, decode_frame

    assert SAMPLES_PER_LINE == DOTS_PER_LINE * 7 // 4 == 910
    # Fit the two C64 windows into the package's field slots. The line lengths,
    # horizontal sample times, and both physical phase changes stay exact.
    active_x = (_ACTIVE_START + 64 + 3) // 4 * 4
    luma_4fsc = signal[:, :, ::4]
    signal_width = luma_4fsc.shape[-1]
    assert active_x + signal_width < SAMPLES_PER_LINE
    composite = np.full((TOTAL_LINES, SAMPLES_PER_LINE), BLANKING_V, dtype=np.float32)
    composite[:, _ACTIVE_START:] = COMPOSITE_OFFSET
    b = np.arange(_BURST_START, _BURST_START + BURST_SAMPLES)
    carrier = np.cos((b % 4) * (np.pi / 2) - np.deg2rad(phase_deg))
    signs = 1 - 2 * (np.arange(TOTAL_LINES) % 2)
    composite[:, b] = BLANKING_V - .14 * signs[:, None] * carrier[None, :]
    for f, top in enumerate((20, 283)):
        composite[top:top + HEIGHT, active_x:active_x + signal_width] = (
            COMPOSITE_OFFSET + COMPOSITE_SCALE * luma_4fsc[f])
    rgb = decode_frame(composite.ravel(), output_width=ACTIVE_SAMPLES, output_height=VISIBLE_LINES,
                       comb_1h=comb)
    x = active_x - _ACTIVE_START
    return np.stack([rgb[f:2 * HEIGHT:2, x:x + signal_width] for f in (0, 1)]) / 255.


def lab(rgb):
    rgb = np.asarray(rgb)
    linear = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    xyz = linear @ np.array([[.4124564, .3575761, .1804375],
                             [.2126729, .7151522, .0721750],
                             [.0193339, .1191920, .9503041]]).T
    xyz /= [.95047, 1., 1.08883]
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]),
                     200 * (f[..., 1] - f[..., 2])], axis=-1)


def to_rgb(yiq):
    return np.clip(yiq @ YIQ_TO_RGB.T, 0., 1.)
