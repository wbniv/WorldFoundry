\ The betta of the unlock page swims by itself: eleven stops, and then again. It turns to its left
\ and to its right about equally. setups.json holds the stops; self_running.py writes tb-route from it.
\ The same rules in JavaScript, with a check that nothing is touched: tm30-assistant,
\ docs/plans/2027-01-01-betta-swim/source/swim.js. Change both together.
: tb-leg 1020 ; : tb-stay 1021 ; : tb-spin 1022 ; : tb-turning 1023 ; : tb-err 1024 ;
: tb-gap 1025 ; : tb-here 1026 ; : tb-look 1027 ; : tb-meet 1028 ; : tb-flip 1029 ; : tb-ready 1030 ; : tb-show 1031 ;
: tb-clamp ( v limit -- v ) dup >r negate max r> min ;
\ TB-TABLES
\ Eight numbers for each stop: x y z pace side near stay show.
: tb-stop ( field -- v ) tb-leg tk@ 8 * + 1040 + tk@ ;
: tb-side 4 tb-stop tb-flip tk@ * ;
: tb-dx 0 tb-stop INDEXOF_X_POS tk@ - ; : tb-dy 1 tb-stop INDEXOF_Y_POS tk@ - ;
: tb-start
  pl-pick tb-route
  tb-flip tk@ 0 < if INDEXOF_X_POS tk@ negate INDEXOF_X_POS tk! .5 tk-heading tk! then
  tb-side tb-turning tk! 1 tb-ready tk! ;
: tb-caps
  tk-fx tk@ tk-limit-x negate tk-limit-x INDEXOF_X_POS tk@ tk-axis-cap
  tk-fy tk@ -1.15 .95 INDEXOF_Y_POS tk@ tk-axis-cap min
  tk-fz tk@ tk-bottom tk-top INDEXOF_Z_POS tk@ tk-axis-cap min
  tk-drive tk@ min tk-drive tk! ;
: tb-next tb-leg tk@ 1 + dup 10 > if drop 0 then tb-leg tk! tb-side tb-turning tk! ;
: tb-tick
  0 INDEXOF_INPUT tk!
  tb-ready tk@ 0 = if tb-start then
  tb-stay tk@ 0 > if 1 else 0 then tb-here tk!
  tb-dx dup * tb-dy dup * + sqrt tb-gap tk!
  \ How far is it still to turn? While it is a long way, the stop says which way round.
  tb-here tk@ if 7 tb-stop if tb-meet else tb-look then tk@ else tb-dy tb-dx tk-atan2 then
  tk-heading tk@ - tk-wrap tb-err tk!
  tb-here tk@ 0 = tb-err tk@ tb-turning tk@ * 0 < & tb-err tk@ abs .08 > & if
    tb-err tk@ tb-turning tk@ + tb-err tk! then
  tb-err tk@ abs .25 < if 0 tb-turning tk! then
  tb-err tk@ 2.4 * .21 tb-clamp tb-spin tk@ - tk-dt@ 4.84 * 1 min * tb-spin tk@ + tb-spin tk!
  tk-heading tk@ tb-spin tk@ tk-dt@ * + tk-frac tk-heading tk!
  \ Up or down, gently, and a lean into the turn.
  tb-here tk@ if 0 else 2 tb-stop INDEXOF_Z_POS tk@ - tb-gap tk@ .5 max / .2 * .065 tb-clamp then
  tk-pitch tk@ - tk-dt@ .10 * tb-clamp tk-pitch tk@ + tk-pitch tk!
  tb-spin tk@ -.09 * .022 tb-clamp tk-roll tk-v
  \ Speed: easing in and out, slower in a wide turn.
  tb-here tk@ if 0 else tk-speed 3 tb-stop * tb-err tk@ abs .2 > if .72 * then then
  tk-drive tk@ - tk-dt@ tb-here tk@ if 2.2 else 3 then * 1 min * tk-drive tk@ + tk-drive tk!
  tb-here tk@ 7 tb-stop * tb-show tk!
  tk-forward tb-caps
  tk-drive tk@ .002 < if 0 tk-drive tk! then
  \ ts-speedf: the setting Speed (tank_settings.py), 1 at Normal.
  tk-drive tk@ tk-fx tk@ * dup tk-vx tk! ts-speedf * INDEXOF_XSPEED tk!
  tk-drive tk@ tk-fy tk@ * dup tk-vy tk! ts-speedf * INDEXOF_YSPEED tk!
  tk-drive tk@ tk-fz tk@ * dup tk-vz tk! ts-speedf * INDEXOF_ZSPEED tk!
  \ There yet? Stay a while, or go on to the next stop.
  tb-here tk@ if
    tb-stay tk@ tk-dt@ - 0 max dup tb-stay tk! 0 = if tb-next then
  else
    tb-gap tk@ 5 tb-stop > if else
      6 tb-stop 0 > if 6 tb-stop tb-stay tk! else tb-next then
    then
  then ;
