"""Verify the saved-choice and lifecycle trace recorded by the debug picker walk."""
from pathlib import Path
import re
import sys

phases = ['before', 'browse', 'preview', 'bass', 'paused', 'resumed', 'disconnected',
          'return', 'reduced-reconnect', 'reduced', 'after']
for name in sys.argv[1:]:
    rows = Path(name).read_text().splitlines()
    events = [r for r in rows if 'TankWalk:' in r]
    assert len({line.split()[2] for line in events}) == 1
    assert len(events) == len(phases)
    fields = [dict(re.findall(r'(\w+)=(\S+)', line)) for line in events]
    assert len({row['saved'] for row in fields}) == 1
    for phase, line, data in zip(phases, events, fields):
        assert f' {phase} saved=' in line and data['same']=='true', line
        assert (data['attached']=='true') == (phase in (
            'preview', 'bass', 'paused', 'resumed', 'reduced-reconnect', 'reduced')), line
        if phase in ('before','browse','return','after'):
            assert data['picker']=='true', line
        if phase in ('bass','resumed','disconnected','reduced','paused'):
            assert (data['playing']=='true') == (phase!='paused'), line
    print(name, 'two previews, release, reconnect, unchanged choice', fields[0]['saved'])
