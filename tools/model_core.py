"""Causal luma path and selection helpers from the test-card experiment."""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.signal import lfilter
from scipy.sparse import coo_array

import decoder as mosaic


FS = mosaic.FSC * mosaic.SAMPLES_PER_CARRIER


STRIDE = mosaic.SAMPLES_PER_DOT


@dataclass(frozen=True)
class PathModel:
    name: str
    corner_mhz: float
    rise_ns: float | None = None
    fall_ns: float | None = None
    edge_values_are_tau: bool = False


def output_stage(dots, model):
    """RC follows an asymmetric exponential transition on a held input dot."""
    if model.rise_ns is None:
        samples = np.repeat(dots, STRIDE, axis=-1).astype(float)
    else:
        scale = 1 if model.edge_values_are_tau else np.log(9)
        subdot = np.arange(1, STRIDE + 1) / FS
        rise = np.exp(-scale * subdot / (model.rise_ns * 1e-9))
        fall = np.exp(-scale * subdot / (model.fall_ns * 1e-9))
        samples = np.empty(dots.shape + (STRIDE,))
        current = dots[..., 0].astype(float)
        for x in range(dots.shape[-1]):
            target = dots[..., x]
            decay = np.where((target >= current)[..., None], rise, fall)
            samples[..., x, :] = target[..., None] + (current - target)[..., None] * decay
            current = samples[..., x, -1]
        samples = samples.reshape(*dots.shape[:-1], -1)
    pole = np.exp(-2 * np.pi * model.corner_mhz * 1e6 / FS)
    return lfilter([1 - pole], [1, -pole], samples, axis=-1, zi=pole * samples[..., :1])[0]


def rotate_word(word, phase):
    return ((word << phase) | (word >> (16 - phase))) & 0xFFFF


def swatch_means(rgb, start=0, count=15):
    scale = rgb.shape[2] / 320
    colors = []
    for index in range(start, start + count):
        y, x = divmod(index, 5)
        left = round((x * 64 + 16) * scale)
        right = round((x * 64 + 48) * scale)
        colors.append(rgb[:, y * 56 + 12:y * 56 + 44, left:right].mean(axis=(1, 2)))
    return np.stack(colors)


def decode(signal, mode, phase=0):
    return mosaic.to_rgb(mosaic.yiq_images(signal, mode, phase))


STOCK_LEVELS = np.asarray([590, 1825, 950, 1380, 1030, 1210, 860, 1560, 1030,
                           860, 1210, 950, 1160, 1560, 1160, 1380])


STOCK_LUMA = (STOCK_LEVELS - 590) / (1825 - 590)


def largest_set(eligible, pair, threshold, quality):
    ids = np.flatnonzero(eligible)
    if not len(ids):
        return []
    conflict = np.argwhere(np.triu(pair[np.ix_(ids, ids)] < threshold, k=1))
    # A secondary score below one guarantees maximizing count comes first.
    priority = quality[ids] - quality[ids].min()
    if priority.max() > 0:
        priority /= priority.max()
    objective = -1 - priority / (len(ids) + 1)
    if len(conflict):
        matrix = coo_array((np.ones(2 * len(conflict)),
                            (np.arange(len(conflict)).repeat(2), conflict.ravel())),
                           shape=(len(conflict), len(ids))).tocsc()
        constraints = LinearConstraint(matrix, 0, 1)
    else:
        constraints = ()
    fit = milp(objective, integrality=np.ones(len(ids)),
               bounds=Bounds(np.zeros(len(ids)), np.ones(len(ids))), constraints=constraints,
               options={"mip_rel_gap": 0.0})
    if not fit.success:
        raise RuntimeError(fit.message)
    select = ids[fit.x > .5]
    distances = pair[np.ix_(select, select)]
    assert np.all(distances[np.triu_indices(len(select), k=1)] >= threshold)
    return select.tolist()


def rgb_hex(rgb):
    return "#{:02X}{:02X}{:02X}".format(*np.rint(255 * rgb).astype(int))
