\ Signal Cathedral. One director owns the network and the performance clock.
\ 300 ready, 301 slot, 302 fraction, 303 scored, 304 prediction,
\ 305 hit, 306 error, 307 queued inversion, 308 pause, 309 camera time.
\ 310..317 score, 320..329 controls, 330..339 scratch.
\ 400..455 hidden rows, 456..464 readout, 470..475 past, 480..487 hidden.
: getsc read-mailbox ;
: putsc write-mailbox ;
: add-to dup getsc rot + swap putsc ;
: sat 0 max 1 min ;
: phase 302 getsc ;
: forecast 304 getsc ;
: hit 305 getsc ;
: surprise 306 getsc ;
: slot 301 getsc ;
: sq dup * ;
\ Rational approximation, saturated outside the central interval.
: squash -3 max 3 min dup sq dup 27 + swap 9 * 27 + / * ;
: row 330 getsc 7 * 400 + ;
: unit 330 getsc 480 + ;
: weight 330 getsc 456 + ;
: advance-unit 1 330 add-to 330 getsc 8 >= ;
: feature 331 getsc 470 + getsc ;
: connection row 331 getsc + ;
: next-feature 1 331 add-to 331 getsc 6 >= ;
: predict
  464 getsc 0 330 putsc
  begin
    row 6 + getsc 0 331 putsc
    begin feature connection getsc * + next-feature until
    squash dup unit putsc weight getsc * +
    advance-unit until
  .5 * squash 1 + .5 * 304 putsc ;
: learn
  surprise .44 * 332 putsc
  0 330 putsc
  begin
    332 getsc weight getsc * 1 unit getsc sq - * 333 putsc
    0 331 putsc
    begin feature 333 getsc * connection add-to next-feature until
    333 getsc row 6 + add-to
    332 getsc unit getsc * weight add-to
    advance-unit until
  332 getsc 464 add-to ;
: remember
  471 getsc 470 putsc 472 getsc 471 putsc 473 getsc 472 putsc
  474 getsc 473 putsc 475 getsc 474 putsc hit 475 putsc ;
: observe
  321 getsc if
    slot 8 mod 310 + getsc
    slot 64 mod 37 = 307 getsc 0 <> | if 1 swap - then
  else
    322 getsc 0 322 putsc
  then
  305 putsc hit forecast - 306 putsc
  slot 6 >= if learn then
  0 307 putsc 1 303 putsc ;
: reset-brain
  300 begin 0 over putsc 1 + dup 310 >= until drop
  456 begin 0 over putsc 1 + dup 488 >= until drop
  init-weights
  1 310 putsc 0 311 putsc 0 312 putsc 1 313 putsc
  0 314 putsc 1 315 putsc 1 316 putsc 0 317 putsc
  predict 1 300 putsc ;
: edge INDEXOF_HARDWARE_JOYSTICK1_RAW_JUSTPRESSED getsc & ;
: controls
  JOYSTICK_BUTTON_LEFT edge if reset-brain then
  JOYSTICK_BUTTON_RIGHT edge if 1 307 putsc then
  JOYSTICK_BUTTON_UP edge if 1 320 getsc - 320 putsc then
  JOYSTICK_BUTTON_DOWN edge if 1 308 getsc - 308 putsc then ;
\ The Android activity publishes B0..B7 and reduced motion in 600..608.
\ 350..357 envelope, 360..365 display mix. Only tests opt into score 321.
: demo 321 getsc ;
: reduced 608 getsc ;
: live 324 getsc 0 > demo 0 <> | ;
: band 330 getsc 600 + getsc sat ;
: env 330 getsc 350 + ;
: listen
  0 330 putsc 0 340 putsc
  begin
    band 340 getsc max 340 putsc
    band env getsc - dup 0 > if 18 else 5 then *
    INDEXOF_DELTA_TIME getsc .05 min * env add-to
    env getsc 500 330 getsc + getsc if .12 else .20 then > 1 & 500 330 getsc + putsc
    env getsc 508 330 getsc + getsc if .48 else .63 then > 1 & 508 330 getsc + putsc
    advance-unit until
  350 getsc 360 putsc 351 getsc 361 putsc
  352 getsc 353 getsc + .5 * 362 putsc 354 getsc 363 putsc
  355 getsc 364 putsc 356 getsc 357 getsc + .5 * 365 putsc
  600 getsc 601 getsc max 602 getsc .65 * max sat
  dup 323 getsc - .115 > if 1 322 putsc then 323 putsc
  340 getsc .01 > if .9 324 putsc else
    324 getsc INDEXOF_DELTA_TIME getsc - 0 max 324 putsc
  then
  live 0 = if
    0 322 putsc 0 302 putsc 0 303 putsc 0 305 putsc 0 306 putsc
  then ;
: tick
  300 getsc 0 = if reset-brain then
  controls listen
  7 INDEXOF_CAMSHOT putsc
  308 getsc 0 = if
    INDEXOF_DELTA_TIME getsc 0 max .20 min
    320 getsc 0 = reduced 0 = & if dup 309 add-to then
    live if 1.6 * 302 add-to else drop then
    phase 1 >= if
      remember phase 1 - 302 putsc
      slot 1 + dup 8192 >= if drop 64 then 301 putsc
      0 303 putsc 0 305 putsc 0 306 putsc predict
    then
    phase .52 >= 303 getsc 0 = & if observe then
  then ;
\ Wall meters, like Homeboard's analyser. 620..639 levels, left wall then right, bass first; 640 set when the
\ player sends them, else the eight bands are spread over the ten bays. 650.. bar, 670.. peak, 690.. hold.
: which 341 getsc ;
: goal which 640 getsc if 620 + else 10 mod .8 * floor 600 + then getsc sat ;
: bar which 650 + ;
: peak which 670 + ;
: hold which 690 + ;
: beat INDEXOF_DELTA_TIME getsc 0 max .2 min ;
: meter ( k bar-actor peak-actor -- )
  343 putsc 342 putsc 341 putsc
  goal bar getsc - beat 16 * 1 min * bar add-to
  bar getsc peak getsc >= if
    bar getsc peak putsc 1 hold putsc
  else
    hold getsc 0 > if beat -1 * hold add-to else
      peak getsc beat .3333 * - bar getsc max peak putsc then
  then
  bar getsc .002 max 3042 342 getsc write-actor-mailbox
  peak getsc .015 > if peak getsc 13.8 * 1.6 + else -5 then INDEXOF_Z_POS 343 getsc write-actor-mailbox ;
: xyz >r INDEXOF_Z_POS r@ write-actor-mailbox
  INDEXOF_Y_POS r@ write-actor-mailbox INDEXOF_X_POS r> write-actor-mailbox ;
: flight 309 getsc 96 / ;
: lens
  320 getsc 0 = reduced 0 = & if
    flight sin-rev 1.4 * 1 flight cos-rev - 18 * 14 - 1 flight cos-rev - 1.2 * 9 +
  else 0 -14 9 then
  334 putsc 335 putsc 336 putsc
  336 getsc 335 getsc 334 getsc 5 xyz
  336 getsc 335 getsc 334 getsc 7 xyz
  336 getsc 55 334 getsc 6 xyz ;
: ring-step forecast 5 * .5 + floor ;
: ripple phase .52 - .48 / sat 5 * floor ;
: display
  0 330 putsc
  begin
    330 getsc ring-step = live & 1 & 240 330 getsc + putsc
    surprise -.45 < reduced 0 = & 330 getsc 5 ripple - = & 1 & 246 330 getsc + putsc
    surprise .45 > reduced 0 = & 330 getsc ripple = & 1 & 252 330 getsc + putsc
    demo if 330 getsc 470 + getsc else 330 getsc 360 + getsc .09 > 1 & then 258 330 getsc + putsc
    1 330 add-to 330 getsc 6 >=
  until
  hit 264 putsc
  0 330 putsc
  begin
    unit getsc 0 > live & 1 & 265 330 getsc + putsc
    unit getsc 0 < live & 1 & 273 330 getsc + putsc
    advance-unit until ;


: lamp ( x z channel actor -- )
  >r 350 + getsc reduced if .32 else 3.3 then * + swap 27 rot r> xyz ;
: voice ( x z channel actor -- )
  >r 360 + getsc reduced if .15 else 1.35 then * + swap 10 rot r> xyz ;
