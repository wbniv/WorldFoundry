"""Exercise every carry in the four-spindle wall clock."""
from pathlib import Path


def test_daily_cycle(monkeypatch):
    levels = Path(__file__).resolve().parents[1] / 'wflevels'
    monkeypatch.syspath_prepend(str(levels / 'clock_common'))
    monkeypatch.syspath_prepend(str(levels / 'monastery_village'))
    import mani
    from clockexpr import Program, X

    clock = Program('test', extra_inputs=('enabled',))
    mani.animate(clock, *(X('v', name) for name in ('hr', 'mi', 'sc')), enabled=X('v', 'enabled') > 0)
    previous = '2359'
    for minute in range(1440):
        h, m = divmod(minute, 60)
        current = f'{h:02}{m:02}'
        for second in (.6, 2):
            writes, cells = clock.run(dict(day=1, enabled=1, hr=h, mi=m, sc=second), {})
            assert {i for i, value in cells.items() if value} == {
                mani.FIRST_CELL + 10 * slot + int(n) for slot, n in enumerate(current)}
            for slot, n in enumerate(current):
                angle = writes[f'Mani{slot}_{n}', 'c']
                assert angle == (.5 if second == .6 and previous[slot] != n else 0)
        previous = current
    _, hidden = clock.run(dict(day=1, enabled=0, hr=23, mi=59, sc=59), {})
    assert not any(hidden.values())


def test_clockface_visibility():
    import level_modules
    layout, timeline = level_modules.load('monastery_village', 'layout', 'timeline')
    for mode in (1, 0, 1):
        _, cells = timeline.frame(23, 59, 50, wheels=0, effects={'Clockface': mode})
        assert cells[layout.RACK_CELL] == mode
        assert cells[layout.DIAL_CELL] == cells[layout.DIALLIT_CELL] == 1 - mode
        assert sum(cells[i] for i in cells if 1100 <= i < 1140) == 4 * mode
