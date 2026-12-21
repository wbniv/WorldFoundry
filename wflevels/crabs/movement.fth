\ Shared state. 300-307 live choices, 310-319 camera, 320-339 movement,
\ 340-359 leg solver, 360-379 action, 380-389 camera tour, 700-799 POSE scratch, 800+ statuses.
: getc read-mailbox ;
: putc write-mailbox ;
: ct INDEXOF_TIME getc ;
: part dup floor - ;
: limit 0 max 1 min ;
: ease limit dup dup * swap 2 * 3 swap - * ;
: key-edge dup INDEXOF_HARDWARE_JOYSTICK1_RAW getc & swap 310 getc & 0 = if 0 <> else drop 0 then ;
: input-crabs
  300 getc 311 getc <> if
    300 getc dup 311 putc 8 = if 0 else 300 getc then
    dup 312 putc 0 > if 1 313 putc else 0 313 putc then
    0 387 putc
  then
  JOYSTICK_BUTTON_RIGHT key-edge if 312 getc 1 + dup 7 > if drop 1 then 312 putc 1 313 putc then
  JOYSTICK_BUTTON_LEFT key-edge if 312 getc 1 - dup 1 < if drop 7 then 312 putc 1 313 putc then
  \ A long press opens the engine settings. Only act on a short release.
  JOYSTICK_BUTTON_A key-edge if ct 318 putc then
  310 getc JOYSTICK_BUTTON_A = INDEXOF_HARDWARE_JOYSTICK1_RAW getc 0 = &
  ct 318 getc - .7 < & if
    380 getc 1 >= 380 getc 7 <= & if 380 getc 312 putc then
    312 getc 1 max 312 putc 1 313 getc - 313 putc
    1 387 putc
  then
  INDEXOF_HARDWARE_JOYSTICK1_RAW getc 310 putc ;
: xyz ( x y z actor -- )
  >r INDEXOF_Z_POS r@ write-actor-mailbox INDEXOF_Y_POS r@ write-actor-mailbox
  INDEXOF_X_POS r> write-actor-mailbox ;
: home ( x y z -- ) 322 putc 321 putc 320 putc ;
: cx 320 getc ; : cy 321 getc ; : cz 322 getc ;
: arrive ( actor -- ) >r cx cy cz r> xyz ;
\ Each visit lasts 13 seconds. Shorten the swim hold near neighbouring legs.
\ Centre the blue shots on peak swim speed and the decorator on its pickup.
: visit ( subject centre -- )
  386 getc swap - dup abs 6.5 < if
    388 putc 380 putc
  else 2drop then ;
: tour-camera
  0 380 putc 0 381 putc 0 382 putc
  300 getc 8 = 313 getc 0 = & 302 getc 0 = & if
    ct 165 / part 165 * 386 putc
    \ Both wings fit inside the first 50 s of a one-minute Aquarium rotation.
    386 getc 13 - dup abs 11 < if 388 putc 9 380 putc else drop then
    386 getc 37 - dup abs 11 < if 388 putc 10 380 putc else drop then
    1 55 visit 4 71.5 visit 6 85 visit
    1 110 visit 4 126.5 visit 6 145 visit
    380 getc 0 = if 0 387 putc then
    \ Returning from a manual shot waits for the next complete approach.
    387 getc if 0 380 putc then
    380 getc if
      380 getc 8 > if 11 388 getc abs - 8 /
      else 6.5 388 getc abs - 380 getc 4 = if 5 else 4 then / then ease 381 putc
      381 getc dup 1 swap - * 381 getc + 382 putc
    then
  then ;
: look-here ( number distance -- )
  swap 313 getc if 312 getc else 380 getc then = if
    317 putc cx 314 putc cy 315 putc cz .3 + 316 putc
  else drop then ;
: frame-crab ( aim-x aim-y aim-z eye-x back height -- )
  385 putc 384 putc 383 putc
  316 getc + 316 putc 315 getc + 315 putc 314 getc + 314 putc ;
: compose-view ( wide-back wide-height -- )
  313 getc if
    2drop 0 383 putc 317 getc .55 * 384 putc 317 getc .79 * 385 putc
  else
    380 getc if
      380 getc 1 = if .10 -.13 .085 -.41 1.20 .94 frame-crab then
      380 getc 4 = if 0 -.17 0 .20 1.22 2.27 frame-crab then
      380 getc 6 = if .06 -.08 .225 .33 1.78 1.30 frame-crab then
      380 getc 9 = if .67 0 .04 -.5 2.4 2.9 frame-crab then
      380 getc 10 = if 0 .65 .24 .28 4.2 3.45 frame-crab then
      314 getc 382 getc * 314 putc
      315 getc 382 getc * 315 putc
      316 getc 382 getc * 316 putc
      383 getc 388 getc .048 * + 381 getc * 383 putc
      dup 385 getc swap - 381 getc * + 385 putc
      dup 384 getc swap - 381 getc * + 384 putc
    else
      385 putc 384 putc 0 383 putc 0 314 putc 0 315 putc 0 316 putc
    then
  then ;
: camera-here ( actor -- )
  >r 314 getc 383 getc + 315 getc 384 getc - 316 getc 385 getc + r> xyz ;
\ A cycle per 0.32 shell units of signed travel. Two feet on either side
\ have the same phase, offset by half a cycle from their neighbours.
: feet ( travel-in-model-units -- ) .32 / 323 putc ;
: step-pair ( offset base -- )
  >r 323 getc + part
  dup .5 < if .5 swap - .16 * .04 - 2 * 0
  else .5 - 2 * dup .5 - .16 * swap .5 * sin-rev .12 * then
  303 getc * r@ 1 + putc 303 getc * r> putc ;
: step-cycle 0 324 step-pair .5 326 step-pair ;
\ Two-link inverse kinematics in the XZ plane. Coordinates are reflected
\ into the positive half-plane for left legs. Angles are turns.
: sq dup * ;
: inverse-leg ( x z length1 length2 a0 b0 side cell -- )
  347 putc 346 putc 345 putc 344 putc 343 putc 342 putc 341 putc 340 putc
  340 getc sq 341 getc sq + 342 getc sq - 343 getc sq -
  342 getc 343 getc * 2 * / -1 max 1 min acos-rev 348 putc
  344 getc 341 getc 340 getc atan2-rev -
  343 getc 348 getc sin-rev * 342 getc 343 getc 348 getc cos-rev * + atan2-rev -
  346 getc * 347 getc putc
  348 getc 345 getc - 346 getc * 347 getc 3 + putc ;
: xstep ( side offset -- shift ) getc * ;
: cwave 360 getc sin-rev 304 getc * ;
: pulse 360 getc cos-rev 1 swap - .5 * 304 getc * ;
: common-pose
  360 getc 2 * sin-rev .5 * .5 + 305 getc * 700 putc
  1 706 putc 1 707 putc 1 708 putc 1 709 putc
  step-cycle ;
: placed ( x0 y0 x1 y1 x2 y2 -- x y )
  301 getc 2 = if 2swap 2drop 2swap 2drop else 2drop
    301 getc 1 = if 2swap 2drop else 2drop then then ;
