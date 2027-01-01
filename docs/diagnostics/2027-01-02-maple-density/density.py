"""Compare mature Garden shoot counts in two laps each, with the same camera."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'investigations/2026-12-31-mature-maple'))
import replay

OUT = replay.ROOT/'build-docker/maple-density'
MODES = (0,1,2,0,2,1)


def director(script, keys, modes):
    owner, fields = replay.settings()
    field = fields['Shoot density']
    script = script.replace('INDEXOF_WALL_HOUR read-mailbox','10').replace(
        'INDEXOF_WALL_MINUTE read-mailbox','8')
    words = [f': density-get {owner} {field} property@ drop ;',
             ': density INDEXOF_WALL_MINUTE read-mailbox 6 mod']
    for i,mode in enumerate(modes[:-1]):
        words.append(f'dup {i} = if drop {mode} else')
    words.append(f'drop {modes[-1]}'+' then'*(len(modes)-1)+' ;')
    words.append(f': bench density dup density-get <> if dup {owner} {field} property! drop then '
                 'density-get = if INDEXOF_WALL_SECOND read-mailbox 4 / dup floor - '
                 '122 write-mailbox m-tree else m-clear then ;')
    assert script.count(': bp-tick ') == script.count('m-clock m-tree') == 1
    return script.replace(': bp-tick ', ' '.join(words)+' : bp-tick ').replace(
        'm-clock m-tree','m-clock bench')


if __name__=='__main__':
    replay.prepare(OUT, (), MODES, compile_director=director)
