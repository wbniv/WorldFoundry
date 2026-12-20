"""Rank brief quadrant-local changes in a recording. Requires ffmpeg and NumPy."""

import argparse
from collections import deque
import subprocess

import numpy as np


def rank(frames):
    # For each possible 1–5 frame excursion compare the first affected frame
    # with the last clean frame and the candidate return frame. Subtract the
    # start-to-end difference to suppress ordinary continuous motion.
    window = deque(maxlen=7)
    for end, frame in enumerate(frames):
        window.append(frame)
        for span in range(1, len(window) - 1):
            before, first = window[-span - 2], window[-span - 1]
            jump = np.minimum(np.abs(first - before), np.abs(first - frame))
            returned = np.abs(frame - before)
            mask = np.max(jump - returned, axis=2) >= 32
            h, w = mask.shape
            parts = mask.reshape(2, h // 2, 2, w // 2).mean(axis=(1, 3)).ravel()
            yield (parts[3] - max(parts[:3]), end - span, span, *parts)


def decode(path):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-map", "0:v:0", "-vsync", "0",
           "-vf", "scale=160:90,settb=1/30,setpts=N", "-enc_time_base", "1:30", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        while data := proc.stdout.read(160 * 90 * 3):
            yield np.frombuffer(data, np.uint8).reshape(90, 160, 3).astype(np.int16)
        if proc.wait():
            raise RuntimeError("ffmpeg decode failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie")
    args = parser.parse_args()
    candidates = sorted(rank(decode(args.movie)), key=lambda x: (-x[0], x[2]))
    print("Zero-based start, span, changed fractions TL TR BL BR")
    for score, i, length, *fractions in candidates[:10]:
        print(i, length, *(f"{x:.2%}" for x in fractions))
