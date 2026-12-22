import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "wflevels/baseline"))
import profile_android as p

p.TRIAL = """
: trial-clock INDEXOF_WALL_MINUTE read-mailbox 60 * INDEXOF_WALL_SECOND read-mailbox + ;
: trial-elapsed
  base-init read-mailbox 0 = if trial-clock 132 write-mailbox then
  trial-clock 132 read-mailbox - dup 0 < if 3600 + then ;
: trial-mode
  trial-elapsed
  dup 50 < if drop 0 else
  dup 100 < if drop 1 else
  dup 150 < if drop 0 else
  200 < if 2 else 0 then then then then ;
: base-pots
  0 base-cel-pots write-mailbox 0 base-upper-pots write-mailbox
  1 base-lower-pots write-mailbox
  trial-mode dup 133 read-mailbox <> base-init read-mailbox 0 = + if
    dup 133 write-mailbox
    dup 8720 + 1 sys 10 0 sys
    dup base-set-teapot
  then
  dup 0 = base-flat-label write-mailbox
  dup 1 = base-solo-label write-mailbox
  2 = base-cel-solo write-mailbox ;
"""
if __name__ == "__main__":
    p.main()
