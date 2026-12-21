\ Inputs 600..607 low to high, 608 reduced motion. 240..263 visibility, 800..823 pose status.
: @c read-mailbox ;
: !c write-mailbox ;
: dt INDEXOF_DELTA_TIME @c .055 min 0 max ;
: phase 321 @c ;
: sway phase sin-rev ;
: lift 322 @c ;
: motion 608 @c if .15 else 1 then ;
: follow ( goal rate cell -- )
  >r dt * 1 min swap r@ @c - * r@ @c + r> !c ;
: setup
  609 @c 610 !c
  7 INDEXOF_CAMSHOT !c
  1 706 !c 1 707 !c 1 708 !c 1 709 !c
  320 @c dt .21 * motion * + dup floor - 320 !c ;
: band ( index -- )
  310 !c
  310 @c 600 + @c 0 max 1 min 8 310 @c 330 + follow
  310 @c 330 + @c 322 !c
  310 @c 2 mod 311 !c
  310 @c 3.5 - 1.60 * 312 !c
  311 @c if .96 else -2.18 then lift motion * 1.18 * + 313 !c ;
: join
  316 @c 440 + 317 !c
  315 @c 0 < if .40 else .70 then
  317 @c @c if .13 - then lift < 1 & 317 @c !c
  317 @c @c dup if 6 else 3 then 316 @c 470 + follow
  316 @c 470 + @c 318 !c ;
: stage ( side slot actor -- )
  314 !c 316 !c 315 !c
  320 @c 310 @c .382 * + 315 @c .255 * + 321 !c
  315 @c if join else 1 318 !c then
  318 @c .04 > 1 & 316 @c 240 + !c
  311 @c if 3.4 else .4 then lift 3.35 * motion * -
  315 @c if 1 318 @c - 25 * 1.6 + + then 319 !c
  319 @c 13 + 13 / 323 !c
  312 @c 315 @c .73 * + 323 @c * INDEXOF_X_POS 314 @c write-actor-mailbox
  319 @c .635 * INDEXOF_Y_POS 314 @c write-actor-mailbox
  313 @c sway .065 * motion * +
  315 @c if 1.1 lift .32 * + 311 @c if + else - then then
  323 @c * 315 @c if .17 else .36 then - INDEXOF_Z_POS 314 @c write-actor-mailbox
  -.055 sway .02 * motion * + INDEXOF_ROTATION_A 314 @c write-actor-mailbox
  sway .017 * motion * INDEXOF_ROTATION_B 314 @c write-actor-mailbox
  312 @c -.012 * sway .02 * motion * + INDEXOF_ROTATION_C 314 @c write-actor-mailbox
  ;
