"""Run after build_preview.sh. Check the live player's visibility against the shared calendar."""
from datetime import date
import os
from pathlib import Path
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2] / "tests"))
sys.path.insert(0, str(here.parents[1] / "howto/cuckoo-clock-village/seasonal-events"))
from debug_bridge_client import BridgeClient
from season_calendar import Annual, wall_day

calendar = Annual((12, 1), (3, 1))


def check(day, houses=1, season=0, events=1, snowfall=1, depth=1, details=1):
    winter = bool(events and calendar.active(wall_day(date.fromisoformat(day)), 0)) if season == 0 else season == 2
    props = {"Houses": houses, "Season": season, "Seasonal events": events,
             "Snowfall": snowfall, "Snow accumulation": depth,
             "Animal tracks": details, "Icicles": details, "Visible breath": details}
    expected = {710: winter, 711: not winter, 712: winter and details,
                713: winter and details and houses > 0, 714: winter and details, 715: houses > 0}
    for i in range(3):
        expected[720+i] = winter and depth == i
        expected[723+i] = winter and snowfall > i
        expected[726+i] = winter and houses > 0 and depth == i
    for i in (0, 1, 95, 96, 97, 98, 99):
        expected[800+i] = houses > i
        expected[900+i] = winter and houses > i
        expected[1000+i] = winter and details and houses > i
    env = dict(os.environ, SDL_VIDEODRIVER="offscreen", WF_WALL_CLOCK=day+"T10:08:17@0")
    args = ["bash", str(here/"run_preview.sh"), "--debug-port", "17964"]
    args.extend(f"--property=BeechSettings.{k}={v}" for k, v in props.items())
    with tempfile.TemporaryFile() as log, subprocess.Popen(args, env=env, stdout=log, stderr=log) as game:
        try:
            client = BridgeClient(port=17964, timeout=15)
            for box in expected:
                client.watch(4, box)
            assert client.wait_for(lambda _: all(client.mailbox_values.get((4, box)) == value
                                                  for box, value in expected.items()), timeout=6), client.mailbox_values
            client.close()
            print(day, props, "OK", flush=True)
        except Exception:
            log.seek(0)
            print(log.read().decode(errors="replace")[-1500:])
            raise
        finally:
            game.terminate()


if __name__ == "__main__":
    for boundary in ("2026-11-30", "2026-12-01", "2027-02-28", "2027-03-01", "2028-02-29", "2028-03-01"):
        check(boundary)
    check("2026-12-22", houses=0)
    check("2026-12-22", events=0)
    check("2026-12-22", season=1)
    check("2026-07-01", houses=96, season=2, events=0, depth=2, snowfall=3)
    check("2026-12-22", houses=2, depth=0, snowfall=0, details=0)
    check("2026-12-22", snowfall=2)
    for houses in range(97, 101):
        check("2026-12-22", houses=houses, depth=2, snowfall=3)
