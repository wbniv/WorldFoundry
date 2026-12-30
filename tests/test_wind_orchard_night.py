"""Wind Orchard at night: the sky covers the whole 16:9 view over the camera's glide, and night by the clock
lights the orchard like Time of day: Night.

Both are read from the shipped wind_orchard.lev: its geometry, and its director run in the engine's VM. Before
the fix the night sky ended at x = +/-49, so the day-blue matte showed at the edge of a turned camera, and in
Local the sky turned to night by the clock while the hills and pinwheels kept the day's light.
"""
import math
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "wflevels/clock_common"), str(ROOT / "tests")]

import time_of_day as tod  # noqa: E402

LEV = ROOT / "wflevels/wind_orchard/wind_orchard.lev"
ASPECT = 16 / 9

pytestmark = pytest.mark.skipif(shutil.which("c++") is None, reason="needs a C++ compiler")


def objects():
    """name -> (actor index, the object's text); the index is the 1-based order in the .lev."""
    out = {}
    for index, block in enumerate(LEV.read_text().split("{ 'OBJ'")[1:], start=1):
        out[re.search(r"\{ 'NAME' \"([^\"]*)\" \}", block).group(1)] = (index, block)
    return out


def numbers(block: str, chunk: str, name: str) -> list[float]:
    data = re.search(rf"\{{ '{chunk}' \{{ 'NAME' \"{name}\" \}} \{{ 'DATA' (.*?)//", block, re.S).group(1)
    return [float(v) for v in re.findall(r"(-?\d+\.\d+)\(1\.15\.16\)", data)]


@pytest.fixture(scope="module")
def level():
    return objects()


@pytest.fixture(scope="module")
def director(level, tmp_path_factory):
    """(frame(hour, second, choice) -> the director's writes, mailbox ids)."""
    import verify_tide_harbour_forth as v  # its host runs a generated director in the engine's VM

    text = re.search(r"\{ 'NAME' \"Script\" \} \{ 'STR' \"(.*?)\" \}", level["Director"][1], re.S).group(1)
    script = text.encode().decode("unicode_escape")
    script, found = re.subn(r"\nwo-tick\s*$", "\n: th-tick wo-tick ;\n", script)
    assert found == 1, "the director's last line runs wo-tick"
    owner, field = re.search(r": wo-tod (\d+) (\d+) property@", script).groups()

    class Director:
        default_indices = staticmethod(dict)
        definitions = staticmethod(lambda ix: script)

    tmp = tmp_path_factory.mktemp("wind-orchard-vm")
    ids, _ = v.mm.build_with(tmp, v.HOST, v.CONSTANTS, Director)
    with open(tmp / "bootstrap.fth", "a") as f:
        f.write(": property@ 178 sys ;\n")
    host = v.Host(tmp, ids)

    def frame(hour: int, second: float = 0.0, choice: int = tod.LOCAL) -> dict:
        host.proc.stdin.write(f"Q\nP {owner} {field} {choice}\n")
        result, data_stack, return_stack, writes = host.frame(hour * 3600 + second)
        assert (result, data_stack, return_stack) == (0, 0, 0)
        return writes

    yield frame, ids
    host.close()


def camera_path(level, director) -> list[tuple[int, tuple]]:
    frame, ids = director
    camshot = level["cs_wide"][0]
    return [(s, tuple(frame(22, s)[camshot, ids[f"{axis}_POS"]] for axis in "XYZ")) for s in range(60)]


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def unit(a):
    length = math.sqrt(sum(x * x for x in a))
    return tuple(x / length for x in a)


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def missed(level, director, name: str, depth, low: float, high: float) -> list:
    """The rays of the glide's whole view that reach the depth of `name` between these heights, past the ground, but beside it."""
    vfov = float(re.search(r"kVerticalFovDegrees\s*=\s*([\d.]+)f",
                           (ROOT / "wfsource/source/gfx/authored_view.hp").read_text()).group(1))
    half = math.tan(math.radians(vfov) / 2)
    target = numbers(level["LookAt"][1], "VEC3", "Position")
    box = numbers(level[name][1], "BOX3", "Global Bounding Box")  # min x y z, max x y z
    ground = numbers(level["Hills"][1], "BOX3", "Global Bounding Box")
    path = camera_path(level, director)
    assert len({p for _, p in path}) > 30, "the camera glides"

    holes = []
    for second, camera in path:
        forward = unit(sub(target, camera))
        right = unit(cross(forward, (0, 0, 1)))
        up = cross(right, forward)
        for i in range(-20, 21):
            for j in range(-20, 21):
                sx, sy = i / 20, j / 20
                ray = tuple(forward[k] + right[k] * sx * half * ASPECT + up[k] * sy * half for k in range(3))
                if ray[2] < 0:  # down to the ground's lowest height, still over the field: the hills hide what is behind
                    s = (ground[2] - camera[2]) / ray[2]
                    x, y = camera[0] + s * ray[0], camera[1] + s * ray[1]
                    if ground[0] <= x <= ground[3] and ground[1] <= y <= ground[4]:
                        continue
                s = (box[depth] - camera[1]) / ray[1]
                x, z = camera[0] + s * ray[0], camera[2] + s * ray[2]
                if low <= z <= high and not (box[0] <= x <= box[3] and box[2] <= z <= box[5]):
                    holes.append((abs(x), second, sx, sy, round(x, 1), round(z, 1)))
    return holes


def test_the_night_sky_covers_the_view_over_the_whole_glide(level, director):
    # The backdrop quad is the farthest part (4: the box's largest y); the stars and the moon stand in front of it.
    holes = missed(level, director, "Moonlight", 4, -math.inf, math.inf)
    assert not holes, f"{len(holes)} rays miss the night sky; the farthest at (|x|, second, screen x, screen y, x, z) = {max(holes)}"


def test_the_ridges_run_out_of_view_on_both_sides(level, director):
    # The haze stands farthest back, so it needs the most width; its skyline lies between 3 and 8.
    box = numbers(level["Foothills"][1], "BOX3", "Global Bounding Box")
    holes = missed(level, director, "Foothills", 4, box[2], box[5])
    assert not holes, f"{len(holes)} rays pass a ridge's end; the farthest at (|x|, second, screen x, screen y, x, z) = {max(holes)}"


def lights(level, director, hour: int, choice: int = tod.LOCAL) -> dict:
    frame, _ = director
    actors = {level["Ambient"][0], level["Sun"][0]}
    return {key: round(value, 4) for key, value in frame(hour, 30.0, choice).items() if key[0] in actors}


def colours(level, look: dict) -> list:
    return [tuple(look[level[name][0], mailbox] for mailbox in (tod.LIGHT_RED, tod.LIGHT_GREEN, tod.LIGHT_BLUE))
            for name in ("Ambient", "Sun")]


def test_night_by_the_clock_is_lit_like_time_of_day_night(level, director):
    night = lights(level, director, 12, tod.NIGHT)
    assert colours(level, night) == [tod.AMBIENT[tod.NIGHT], tod.SUN[tod.NIGHT][:3]]
    for hour in (0, 5, 18, 22):
        assert lights(level, director, hour) == night, f"Local at {hour:02d}:00 is night"


def test_local_by_day_and_the_other_choices_keep_their_light(level, director):
    for hour in (6, 12, 17):
        assert colours(level, lights(level, director, hour)) == [tod.AMBIENT[tod.LOCAL], tod.SUN[tod.LOCAL][:3]]
    for choice in (tod.DAWN, tod.DAY, tod.DUSK, tod.NIGHT):
        assert lights(level, director, 22, choice) == lights(level, director, 12, choice)
