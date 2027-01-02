\ Choir transport. Per-band envelopes, pulses and last rig results are contiguous.
: @c read-mailbox ;
: !c write-mailbox ;
: dt INDEXOF_DELTA_TIME @c .055 min 0 max ;
: bass-input 600 ;
: reduced 608 @c ;
: clock-t 320 @c ;
: col 310 @c ;
: level-cell 330 + ;
: volume col level-cell @c ;
: pulse-cell col 360 + ;
: wave-z volume 2.70 * 1.20 + ;
: fraction dup floor - ;
: phase reduced crab-motion 0 = | if 0 else clock-t .21 * col .382 * + fraction then ;
: sway phase sin-rev ;
: lift crab-motion reduced 0 = & if volume else 0 then ;
: shine reduced if .35 else volume then ;
: leader 340 @c ;
: highest 341 @c ;
: candidate 342 @c ;
: best-level highest 1 - level-cell @c ;
: champ col 1 + leader = leader 0 > & ;
: lead-off 0 340 !c 0 342 !c 0 343 !c ;
: setup
  wide INDEXOF_CAMSHOT !c
  full-crab-detail 1 & dup 261 !c 0 = 1 & 260 !c
  1 706 !c 1 707 !c 1 708 !c 1 709 !c
  clock-t dt + dup 120 >= if 120 - then 320 !c
  0 341 !c
  camera-drift reduced 0 = & if clock-t 20 / sin-rev .85 * else 0 then
  INDEXOF_X_POS wide write-actor-mailbox
  reflection 0 = reduced | if lead-off then
  0 INDEXOF_POINT_POWER_SCALE glint write-actor-mailbox ;
: requested
  test-pattern 0 = if bass-input col + @c 0 max 1 min exit then
  test-pattern 1 = if 0 exit then
  test-pattern 2 = if clock-t 1.5 / floor 8 mod col = 1 & exit then
  test-pattern 3 = if col 2 mod if .18 else .86 then exit then
  test-pattern 4 = if 1 exit then
  clock-t col .19 * 1.2 + / col .27 * + sin-rev .39 * .48 +
  clock-t 2 * col .43 * + sin-rev .12 * + 1 min 0 max ;
: speed
  reduced if 3 exit then
  requested volume > if 12 else 4 then
  response 0 = if .6 * then response 2 = if 1.5 * then ;
\ 370..377 store clearance above the water. 380..387 store world speed.
\ The two rigs of a species share one flight. Only water contact adds speed.
: gap-cell col 370 + ;
: velocity-cell col 380 + ;
: gap gap-cell @c ;
: velocity velocity-cell @c ;
: land 0 gap-cell !c 0 velocity-cell !c ;
: rise volume 311 @c - 2.70 * ;
: travel velocity dt 6 * - dt * ;
: buoyant-push
  rise dt 1.5 * - 0 max 3.8 * velocity +
  dt 2.6 * 1 + / 3.1 min velocity-cell !c ;
: flight
  reduced crab-motion 0 = | crab-momentum 0 = | if land exit then
  dt 0 = if exit then
  gap 0 = if
    velocity .4 < travel rise 0 max <= | if buoyant-push exit then
  then
  gap travel + rise - dup 0 <= if drop land exit then
  gap-cell !c
  velocity dt 12 * - velocity-cell !c ;
: band ( column -- )
  310 !c
  volume 311 !c
  requested volume - dt speed * 1 min * volume + col level-cell !c
  flight
  highest 0 = if 1 341 !c else volume best-level > if col 1 + 341 !c then then
  rising-pulse reduced 0 = & if
    pulse-cell @c 0 > if pulse-cell @c dt - 0 max pulse-cell !c
    else 311 @c .45 < volume .45 >= & if .55 pulse-cell !c then then
  else 0 pulse-cell !c then ;
: fill-water >r wave-z INDEXOF_Z_SCALE r> write-actor-mailbox ;
: edge-light >r
  wave-z INDEXOF_Z_POS r@ write-actor-mailbox
  surface-light if shine .5 * .4 + else 0 then INDEXOF_EMISSION_SCALE r@ write-actor-mailbox
  water-surface reduced 0 = & if phase sin-rev .004 * else 0 then
  INDEXOF_ROTATION_B r> write-actor-mailbox ;
: cap-water >r
  wave-z INDEXOF_Z_POS r@ write-actor-mailbox
  champ 1 & INDEXOF_RECEIVE_LOCAL_LIGHT r> write-actor-mailbox
  champ if
    col 3.5 - 1.25 * INDEXOF_X_POS glint write-actor-mailbox
    wave-z .27 + INDEXOF_Z_POS glint write-actor-mailbox
    volume .20 - 2.5 * 1 min 0 max INDEXOF_POINT_POWER_SCALE glint write-actor-mailbox
  then ;
: bubbles-up >r
  bubbles reduced 0 = & 1 & col 240 + !c
  wave-z .75 * INDEXOF_Z_SCALE r@ write-actor-mailbox
  clock-t .36 * col .14 * + fraction wave-z * .23 * INDEXOF_Z_POS r> write-actor-mailbox ;
: accent >r
  pulse-cell @c 0 > 1 & col 250 + !c
  pulse-cell @c .55 / .5 * sin-rev INDEXOF_EMISSION_SCALE r@ write-actor-mailbox
  1 pulse-cell @c .55 / - wave-z .18 - * .09 + INDEXOF_Z_POS r> write-actor-mailbox ;
: spill >r point-lights if shine .8 * .2 + else 0 then INDEXOF_POINT_POWER_SCALE r> write-actor-mailbox ;
: sill-light >r sills if shine .6 * .4 + else 0 then INDEXOF_EMISSION_SCALE r> write-actor-mailbox ;
: ride ( offset actor -- ) >r
  wave-z + gap + INDEXOF_Z_POS r@ write-actor-mailbox
  -.04 INDEXOF_ROTATION_A r> write-actor-mailbox ;
: choose
  reduced reflection 0 = | if lead-off exit then
  leader if leader 1 - level-cell @c .20 < if lead-off then then
  best-level .45 >= highest leader <> & if
    leader if best-level leader 1 - level-cell @c - .12 < if 0 342 !c 0 343 !c exit then then
    highest candidate <> if highest 342 !c 0 343 !c then
    343 @c dt + dup 343 !c .18 >= if highest 340 !c 0 342 !c 0 343 !c then
  else 0 342 !c 0 343 !c then ;
