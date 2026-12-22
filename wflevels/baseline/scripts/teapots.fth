\ Solo trials reuse the lower eight meshes and the original camera.
: base-cel-only base-flat base-phong max 0 = if base-cel else 0 then ;
: base-pots
  base-init read-mailbox 0 = if 1 base-set-phong 2 base-set-cel then
  base-flat base-flat-label write-mailbox
  base-flat base-phong max base-cel max base-lower-pots write-mailbox
  base-flat base-phong & base-upper-pots write-mailbox
  base-flat base-phong max base-cel & base-cel-pots write-mailbox
  base-cel-only if 2 else base-flat 0 = base-phong & then
  base-cel-solo read-mailbox if 2 else base-solo-label read-mailbox then
  over <> if base-set-teapot else drop then
  base-flat 0 = base-phong & base-solo-label write-mailbox
  base-cel-only base-cel-solo write-mailbox ;
