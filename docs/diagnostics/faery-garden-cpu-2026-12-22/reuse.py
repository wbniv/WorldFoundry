"""Compare adjacent GL draws from trace.c. Pass a folder with still.log, ticking.log and walk.log."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys


def compare(path):
    frames = defaultdict(dict)
    uniforms = {}
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("MATRIX "):
            _, frame, loc, length, sha = line.split()
            uniforms[int(loc)] = (frame, int(length), sha)
        if line.startswith("INDEX "):
            _, frame, vao, size, sha = line.split()
            row = frames[int(frame)]
            key = (vao, sum(name == vao for name, _ in row))
            assert uniforms[0][0] == uniforms[16][0] == frame
            row[key] = (int(size), sha, uniforms[0][1:], uniforms[16][1:])
            uniforms.clear()

    # Skip startup and the capture at frame 9. Require 15 adjacent comparisons.
    assert len(frames) >= 26
    selected = list(frames.values())[-16:]
    rows = []
    for prev, curr in zip(selected, selected[1:]):
        same = [k for k, v in curr.items() if k in prev and v[:2] == prev[k][:2]]
        exact = [k for k in same if curr[k] == prev[k]]
        small = [k for k, v in curr.items() if v[0] <= 6 * 64]
        rows.append(
            dict(
                draws=len(curr),
                bytes=sum(v[0] for v in curr.values()),
                repeat=len(same),
                repeat_bytes=sum(curr[k][0] for k in same),
                repeat_with_matrices=len(exact),
                matrix_bytes_matched=sum(curr[k][0] for k in exact),
                up_to_384_bytes=len(small),
                small_bytes=sum(curr[k][0] for k in small),
            )
        )
    totals = {k: sum(row[k] for row in rows) for k in rows[0]}
    return dict(totals=totals, comparisons=rows)


root = Path(sys.argv[1])
results = {
    view: compare(root / (view + ".log")) for view in ("still", "ticking", "walk")
}
Path(__file__).with_name("reuse.json").write_text(json.dumps(results, indent=2) + "\n")
for view, r in results.items():
    print(view, r["totals"])


def distribution(path):
    by_frame = defaultdict(list)
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("PAGE "):
            _, frame, vbo, stride = line.split()
        if line.startswith("INDEX "):
            _, time, vao, size, sha = line.split()
            assert time == frame
            by_frame[frame].append((vbo, int(stride), int(size)))
    assert len(by_frame) >= 6
    draws = list(by_frame.values())[-1]
    return dict(
        draws=len(draws),
        index_bytes=sum(size for _, _, size in draws),
        vbos=len({v for v, _, _ in draws}),
        paged=sum(s > 0 for _, s, _ in draws),
        adjacent_same_vbo=sum(a[0] == b[0] for a, b in zip(draws, draws[1:])),
        up_to_384_bytes=sum(size <= 384 for _, _, size in draws),
    )


groups = {
    k: distribution(root / (k + ".log"))
    for k in (
        "still",
        "Houses",
        "Window lights",
        "Bank trios",
        "Oak clusters",
        "Dial markers",
        "Hour blooms",
    )
}
Path(__file__).with_name("groups.json").write_text(json.dumps(groups, indent=2) + "\n")


# Record the repeated material sequences without relying on specific VAO IDs.
def sequences(path):
    by_frame = defaultdict(lambda: defaultdict(list))
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("STATE "):
            _, frame, vao, program, texture, lit, tex, cutout, compact = line.split()
            by_frame[frame][vao].append((lit, tex))
    return dict(
        Counter(
            " ".join(x + y for x, y in seq)
            for seq in list(by_frame.values())[-1].values()
        )
    )


states = {name: sequences(root / (name + ".log")) for name in ("still", "Houses")}
Path(__file__).with_name("states.json").write_text(json.dumps(states, indent=2) + "\n")
