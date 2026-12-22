"""Orthographic software reference for the Phong plan. Run with an output directory."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

import teapot

WIDTH, HEIGHT = 512, 292
LIGHT = np.array([-.5, -.6, .7])
LIGHT /= np.linalg.norm(LIGHT)


def render(n):
    samples = []
    vertices, faces = teapot.tessellate(n, samples=samples)
    # Camera above the negative Y axis. Identical coverage and depth tests for both modes.
    transform = np.array([[1, 0, 0], [0, -.28, -.96], [0, -.96, .28]])
    screen = (np.array(vertices) - [.22, 0, 1.55]) @ transform * 73 + [256, 146, 0]
    depth = np.full((HEIGHT, WIDTH), -np.inf)
    out = np.zeros((HEIGHT, WIDTH, 2))
    for tri, (patch, uv) in zip(faces, samples, strict=True):
        a, b, c = screen[list(tri)]
        ab, ac = b-a, c-a
        det = ab[0]*ac[1]-ab[1]*ac[0]
        if det >= -1e-9:
            continue
        x0, y0 = np.ceil(np.minimum.reduce([a, b, c])[:2]).astype(int)
        x1, y1 = np.floor(np.maximum.reduce([a, b, c])[:2]).astype(int)
        y, x = np.mgrid[y0:y1+1, x0:x1+1]
        u = ((x-a[0])*ac[1]-(y-a[1])*ac[0])/det
        v = ((y-a[1])*ab[0]-(x-a[0])*ab[1])/det
        z = a[2]+u*ab[2]+v*ac[2]
        keep = (u >= -1e-9) & (v >= -1e-9) & (u+v <= 1+1e-9) & (z > depth[y, x])
        if not keep.any():
            continue
        ix = y[keep], x[keep]
        depth[ix] = z[keep]
        p, q, r = (vertices[i] for i in tri)
        face = np.array(teapot._cross(teapot._sub(q, p), teapot._sub(r, p)))
        normals = np.array([teapot.normal(patch, *pair) for pair in uv])
        weights = np.column_stack(((1-u-v)[keep], u[keep], v[keep]))
        smooth = weights @ normals
        out[ix] = np.column_stack((np.full(len(weights), face @ LIGHT / np.linalg.norm(face)),
                                    smooth @ LIGHT / np.linalg.norm(smooth, axis=1)))
    return np.isfinite(depth), .2 + .8*np.maximum(out, 0)


def main(directory):
    directory.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(Path(__file__).with_name('baseline.json').read_text())['teapots']
    ref_mask, ref = render(32)
    print('triangles,flat_mae,phong_mae,reduction_pct,outline_mismatch_pct')
    for n in cfg['segments']:
        mask, pair = render(n)
        shared = mask & ref_mask
        interior = np.lib.stride_tricks.sliding_window_view(np.pad(shared, 2), (5, 5)).all((-1, -2))
        flat, phong = np.abs(pair[interior]-ref[interior, 1:]).mean(axis=0)
        mismatch = (mask ^ ref_mask).sum() / (mask | ref_mask).sum()
        count = teapot.face_count(n)
        print('%d,%.5f,%.5f,%.1f,%.2f' % (count, flat, phong, 100*(1-phong/flat), 100*mismatch))
        rgb = np.concatenate([pair[:, :, i, None] * [246, 194, 125] for i in range(2)], axis=1)
        rgb[~np.tile(mask, (1, 2))] = [21, 51, 56]
        Image.fromarray(rgb.astype('uint8')).save(directory / f'{count}.png')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    main(parser.parse_args().directory)
