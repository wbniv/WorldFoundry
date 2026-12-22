\ When either row is shown alone use the original positions for both measurements.
: base-pots
  base-init read-mailbox 0 = if 1 base-set-phong then
  base-flat base-flat-label write-mailbox
  base-flat base-phong max base-lower-pots write-mailbox
  base-flat base-phong & base-upper-pots write-mailbox
  base-flat 0 = base-phong & dup base-solo-label read-mailbox <> if
    dup base-set-teapot
  then base-solo-label write-mailbox ;
