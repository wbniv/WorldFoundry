\ Independent screen and insert seats; dimensions from window-spec.json.
: bw@ read-mailbox ; : bw! write-mailbox ;
: bw-x INDEXOF_X_POS swap write-actor-mailbox ; : bw-y INDEXOF_Y_POS swap write-actor-mailbox ;
: bw-z INDEXOF_Z_POS swap write-actor-mailbox ; : bw-a INDEXOF_ROTATION_A swap write-actor-mailbox ;
: bw-b INDEXOF_ROTATION_B swap write-actor-mailbox ; : bw-c INDEXOF_ROTATION_C swap write-actor-mailbox ;
: bw-toward 475 bw@ * >r over - dup 0 < if r> negate max else r> min then + ;
: bw-selected 401 bw@ dup 0 = swap rot = | ;
: bw-wrap dup 0 < if 1 + then dup 1 >= if 1 - then ;
: bw-sin bw-wrap dup .5 > if .5 - -1 else 1 then >r 2 * dup 1 swap - * dup 16 * swap 4 * 5 swap - / r> * ;
: bw-cos .25 + bw-sin ;
: bw-settings
 {{actor:WindowOptions}} 129 property@ if 400 bw! else drop then
 {{actor:WindowOptions}} 130 property@ if 401 bw! else drop then
 {{actor:WindowOptions}} 131 property@ if 402 bw! else drop then
 {{actor:WindowOptions}} 132 property@ if 403 bw! else drop then
 {{actor:WindowOptions}} 133 property@ if 404 bw! else drop then
 {{actor:WindowOptions}} 134 property@ if 405 bw! else drop then
 {{actor:WindowOptions}} 135 property@ if 406 bw! else drop then
 {{actor:WindowOptions}} 136 property@ if 407 bw! else drop then
 {{actor:WindowOptions}} 137 property@ if 408 bw! else drop then
 408 bw@ if 0 438 bw! 0 400 bw! 0 402 bw! 0 403 bw! 0 404 bw! then ;
: bw-frame bw-settings
 INDEXOF_DELTA_TIME bw@ 0 max .05 min 475 bw!
 400 bw@ 401 bw@ 4 * + 402 bw@ 28 * + 403 bw@ 224 * + 404 bw@ 448 * + 405 bw@ 1344 * + 406 bw@ 2688 * + 407 bw@ 5376 * + 408 bw@ 10752 * + dup 461 bw@ <> if 0 438 bw! then 461 bw!
 473 bw@ 0 = if 1 470 bw! 1 473 bw! then
 INDEXOF_HARDWARE_JOYSTICK1_RAW bw@ dup 1 & if drop 0 then 450 bw! 450 bw@ dup 451 bw@ & - 452 bw!
 452 bw@ 510 & if 438 bw@ 0 = if 400 bw@ 430 bw! 401 bw@ 431 bw! 402 bw@ 432 bw! 403 bw@ 433 bw! 404 bw@ 434 bw! 405 bw@ 435 bw! 406 bw@ 436 bw! 407 bw@ 437 bw! then 1 438 bw! then
 438 bw@ if
 452 bw@ 2 & if 430 bw@ 1 + 3 mod 430 bw! 0 434 bw! then
 452 bw@ 4 & if 432 bw@ 1 + 8 mod 432 bw! then
 452 bw@ 8 & if 433 bw@ 0 = 433 bw! 0 434 bw! then
 452 bw@ 16 & if 434 bw@ 1 + 5 mod 434 bw! 0 433 bw! then
 452 bw@ 32 & if 431 bw@ 1 + 7 mod 431 bw! 0 434 bw! then
 452 bw@ 64 & if 435 bw@ 0 = 435 bw! then
 452 bw@ 128 & if 436 bw@ 0 = 436 bw! then
 452 bw@ 256 & if 437 bw@ 0 = 437 bw! then
 430 bw@ 400 bw! 431 bw@ 401 bw! 432 bw@ 402 bw! 433 bw@ 403 bw! 434 bw@ 404 bw! 435 bw@ 405 bw! 436 bw@ 406 bw! 437 bw@ 407 bw! then
 450 bw@ 451 bw!
 404 bw@ 0 > if 0 403 bw! 0 406 bw! then
 400 bw@ 0 = if 18 else 8 then 576 bw!
 400 bw@ 0 = if 404 bw@ 0 > 487 bw@ .001 > | 486 bw@ .001 > | if 574 bw@ 8.150683 18 bw-toward 574 bw! else 574 bw@ 0 18 bw-toward 574 bw! then else 0 574 bw! then
 400 bw@ 0 > 574 bw@ 8.149683 >= | 577 bw!
 404 bw@ 3 = if 577 bw@ if 486 bw@ 576 bw@ 20 bw-toward 486 bw! then 486 bw@ 576 bw@ .001 - >= if 487 bw@ 300 300 bw-toward 487 bw! then else 487 bw@ 0 300 bw-toward 487 bw! 487 bw@ .001 <= if 486 bw@ 404 bw@ 2 = 577 bw@ & if 576 bw@ else 0 then 20 bw-toward 486 bw! then then
 404 bw@ 0 > 486 bw@ .001 > | 487 bw@ .001 > | 574 bw@ .001 > | 488 bw!
 574 bw@ 360 / bw-sin 578 bw! 574 bw@ 360 / bw-cos 579 bw!
 404 bw@ 489 bw! 404 bw@ 0 = 488 bw@ & if 4 489 bw! then
 405 bw@ 300 bw!
 406 bw@ 400 bw@ 2 = & dup 301 bw! 0 = 302 bw! 407 bw@ 303 bw!
 402 bw@ 422 bw@ <> if 402 bw@ 421 bw! 402 bw@ 422 bw! then
 401 bw@ 1 = 304 bw!
 401 bw@ 2 = 305 bw!
 401 bw@ 3 = 306 bw!
 401 bw@ 4 = 307 bw!
 401 bw@ 5 = 308 bw!
 401 bw@ 6 = 309 bw!
 472 bw@ 0 = 100 bw!
 1 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 103 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C1_screen}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C1_screen}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C1_screen}} bw-a
 1 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & & 104 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C1_screen_section}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C1_screen_section}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C1_screen_section}} bw-a
 1 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 105 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C1_mesh}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C1_mesh}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C1_mesh}} bw-a
 1 bw-selected 410 bw!
 400 bw@ 2 < 106 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C1_magnets}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C1_magnets}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C1_magnets}} bw-a
 1 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & 0 = & 107 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C1_rain}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C1_rain}} bw-z
 1 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & & 108 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C1_rainsection}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C1_rainsection}} bw-z
 1 bw-selected 410 bw!
 400 bw@ 1 = 109 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C1_raincaps}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C1_raincaps}} bw-z
 1 bw-selected 410 bw!
 400 bw@ 1 = 110 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C1_rainstrike}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C1_rainstrike}} bw-z
 1 bw-selected 410 bw!
 400 bw@ 2 = 111 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C1_pvstrike}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C1_pvstrike}} bw-z
 1 bw-selected 410 bw!
 400 bw@ 2 >= 112 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C1_rim}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C1_rim}} bw-z
 1 bw-selected 410 bw!
 400 bw@ 2 >= 113 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C1_rimadapter}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C1_rimadapter}} bw-z
 1 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 114 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0.5 + {{actor:C1_pv60}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 111.653438 + {{actor:C1_pv60}} bw-z
 1 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & & 115 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0.5 + {{actor:C1_pvsection}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 111.653438 + {{actor:C1_pvsection}} bw-z
 1 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 116 bw!
 410 bw@ if 403 bw@ if 65 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C1_fill60}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C1_fill60}} bw-z
 1 bw-selected 410 bw!
 400 bw@ 0 > 117 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C1_seals}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C1_seals}} bw-z
 1 bw-selected 410 bw!
 1 118 bw!
 1 bw-selected 410 bw!
 1 119 bw!
 1 bw-selected 410 bw!
 1 120 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C1_catch1}} bw-b
 1 bw-selected 410 bw!
 1 121 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C1_catchpad1}} bw-b
 1 bw-selected 410 bw!
 1 122 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C1_catch2}} bw-b
 1 bw-selected 410 bw!
 1 123 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C1_catchpad2}} bw-b
 1 bw-selected 410 bw!
 1 124 bw!
 1 bw-selected 410 bw!
 1 125 bw!
 1 bw-selected 410 bw!
 400 bw@ 2 < 126 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C1_screenlock1}} bw-b
 1 bw-selected 410 bw!
 400 bw@ 2 < 127 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C1_screenlowerlock1}} bw-b
 1 bw-selected 410 bw!
 400 bw@ 2 < 128 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C1_screenlock2}} bw-b
 1 bw-selected 410 bw!
 400 bw@ 2 < 129 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C1_screenlowerlock2}} bw-b
 1 bw-selected 410 bw!
 400 bw@ 2 < 130 bw!
 2 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 131 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C2_screen}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C2_screen}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C2_screen}} bw-a
 2 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & & 132 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C2_screen_section}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C2_screen_section}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C2_screen_section}} bw-a
 2 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 133 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C2_mesh}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C2_mesh}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C2_mesh}} bw-a
 2 bw-selected 410 bw!
 400 bw@ 2 < 134 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C2_magnets}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C2_magnets}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C2_magnets}} bw-a
 2 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & 0 = & 135 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C2_rain}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C2_rain}} bw-z
 2 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & & 136 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C2_rainsection}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C2_rainsection}} bw-z
 2 bw-selected 410 bw!
 400 bw@ 1 = 137 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C2_raincaps}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C2_raincaps}} bw-z
 2 bw-selected 410 bw!
 400 bw@ 1 = 138 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C2_rainstrike}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C2_rainstrike}} bw-z
 2 bw-selected 410 bw!
 400 bw@ 2 = 139 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C2_pvstrike}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C2_pvstrike}} bw-z
 2 bw-selected 410 bw!
 400 bw@ 2 >= 140 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C2_rim}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C2_rim}} bw-z
 2 bw-selected 410 bw!
 400 bw@ 2 >= 141 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C2_rimadapter}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C2_rimadapter}} bw-z
 2 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 142 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0.5 + {{actor:C2_pv60}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 111.653438 + {{actor:C2_pv60}} bw-z
 2 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & & 143 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0.5 + {{actor:C2_pvsection}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 111.653438 + {{actor:C2_pvsection}} bw-z
 2 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 144 bw!
 410 bw@ if 403 bw@ if 65 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C2_fill60}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C2_fill60}} bw-z
 2 bw-selected 410 bw!
 400 bw@ 0 > 145 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C2_seals}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C2_seals}} bw-z
 2 bw-selected 410 bw!
 1 146 bw!
 2 bw-selected 410 bw!
 1 147 bw!
 2 bw-selected 410 bw!
 1 148 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C2_catch1}} bw-b
 2 bw-selected 410 bw!
 1 149 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C2_catchpad1}} bw-b
 2 bw-selected 410 bw!
 1 150 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C2_catch2}} bw-b
 2 bw-selected 410 bw!
 1 151 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C2_catchpad2}} bw-b
 2 bw-selected 410 bw!
 1 152 bw!
 2 bw-selected 410 bw!
 1 153 bw!
 2 bw-selected 410 bw!
 400 bw@ 2 < 154 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C2_screenlock1}} bw-b
 2 bw-selected 410 bw!
 400 bw@ 2 < 155 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C2_screenlowerlock1}} bw-b
 2 bw-selected 410 bw!
 400 bw@ 2 < 156 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C2_screenlock2}} bw-b
 2 bw-selected 410 bw!
 400 bw@ 2 < 157 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C2_screenlowerlock2}} bw-b
 2 bw-selected 410 bw!
 400 bw@ 2 < 158 bw!
 3 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 159 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C3_screen}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C3_screen}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C3_screen}} bw-a
 3 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & & 160 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C3_screen_section}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C3_screen_section}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C3_screen_section}} bw-a
 3 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 161 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C3_mesh}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C3_mesh}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C3_mesh}} bw-a
 3 bw-selected 410 bw!
 400 bw@ 2 < 162 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C3_magnets}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C3_magnets}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C3_magnets}} bw-a
 3 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & 0 = & 163 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C3_rain}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C3_rain}} bw-z
 3 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & & 164 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C3_rainsection}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C3_rainsection}} bw-z
 3 bw-selected 410 bw!
 400 bw@ 1 = 165 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C3_raincaps}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C3_raincaps}} bw-z
 3 bw-selected 410 bw!
 400 bw@ 1 = 166 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C3_rainstrike}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C3_rainstrike}} bw-z
 3 bw-selected 410 bw!
 400 bw@ 2 = 167 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C3_pvstrike}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C3_pvstrike}} bw-z
 3 bw-selected 410 bw!
 400 bw@ 2 >= 168 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C3_rim}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C3_rim}} bw-z
 3 bw-selected 410 bw!
 400 bw@ 2 >= 169 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C3_rimadapter}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C3_rimadapter}} bw-z
 3 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 170 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0.5 + {{actor:C3_pv60}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 111.653438 + {{actor:C3_pv60}} bw-z
 3 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & & 171 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0.5 + {{actor:C3_pvsection}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 111.653438 + {{actor:C3_pvsection}} bw-z
 3 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 172 bw!
 410 bw@ if 403 bw@ if 65 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C3_fill60}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C3_fill60}} bw-z
 3 bw-selected 410 bw!
 400 bw@ 0 > 173 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C3_seals}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C3_seals}} bw-z
 3 bw-selected 410 bw!
 1 174 bw!
 3 bw-selected 410 bw!
 1 175 bw!
 3 bw-selected 410 bw!
 1 176 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C3_catch1}} bw-b
 3 bw-selected 410 bw!
 1 177 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C3_catchpad1}} bw-b
 3 bw-selected 410 bw!
 1 178 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C3_catch2}} bw-b
 3 bw-selected 410 bw!
 1 179 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C3_catchpad2}} bw-b
 3 bw-selected 410 bw!
 1 180 bw!
 3 bw-selected 410 bw!
 1 181 bw!
 3 bw-selected 410 bw!
 400 bw@ 2 < 182 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C3_screenlock1}} bw-b
 3 bw-selected 410 bw!
 400 bw@ 2 < 183 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C3_screenlowerlock1}} bw-b
 3 bw-selected 410 bw!
 400 bw@ 2 < 184 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C3_screenlock2}} bw-b
 3 bw-selected 410 bw!
 400 bw@ 2 < 185 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C3_screenlowerlock2}} bw-b
 3 bw-selected 410 bw!
 400 bw@ 2 < 186 bw!
 4 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 187 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C4_screen}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C4_screen}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C4_screen}} bw-a
 4 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & & 188 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C4_screen_section}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C4_screen_section}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C4_screen_section}} bw-a
 4 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 189 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C4_mesh}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C4_mesh}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C4_mesh}} bw-a
 4 bw-selected 410 bw!
 400 bw@ 2 < 190 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C4_magnets}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C4_magnets}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C4_magnets}} bw-a
 4 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & 0 = & 191 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C4_rain}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C4_rain}} bw-z
 4 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & & 192 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C4_rainsection}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C4_rainsection}} bw-z
 4 bw-selected 410 bw!
 400 bw@ 1 = 193 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C4_raincaps}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C4_raincaps}} bw-z
 4 bw-selected 410 bw!
 400 bw@ 1 = 194 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C4_rainstrike}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C4_rainstrike}} bw-z
 4 bw-selected 410 bw!
 400 bw@ 2 = 195 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C4_pvstrike}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C4_pvstrike}} bw-z
 4 bw-selected 410 bw!
 400 bw@ 2 >= 196 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C4_rim}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C4_rim}} bw-z
 4 bw-selected 410 bw!
 400 bw@ 2 >= 197 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C4_rimadapter}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C4_rimadapter}} bw-z
 4 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 198 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0.5 + {{actor:C4_pv60}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 111.653438 + {{actor:C4_pv60}} bw-z
 4 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & & 199 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0.5 + {{actor:C4_pvsection}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 111.653438 + {{actor:C4_pvsection}} bw-z
 4 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 200 bw!
 410 bw@ if 403 bw@ if 65 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C4_fill60}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C4_fill60}} bw-z
 4 bw-selected 410 bw!
 400 bw@ 0 > 201 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C4_seals}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C4_seals}} bw-z
 4 bw-selected 410 bw!
 1 202 bw!
 4 bw-selected 410 bw!
 1 203 bw!
 4 bw-selected 410 bw!
 1 204 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C4_catch1}} bw-b
 4 bw-selected 410 bw!
 1 205 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C4_catchpad1}} bw-b
 4 bw-selected 410 bw!
 1 206 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C4_catch2}} bw-b
 4 bw-selected 410 bw!
 1 207 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C4_catchpad2}} bw-b
 4 bw-selected 410 bw!
 1 208 bw!
 4 bw-selected 410 bw!
 1 209 bw!
 4 bw-selected 410 bw!
 400 bw@ 2 < 210 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C4_screenlock1}} bw-b
 4 bw-selected 410 bw!
 400 bw@ 2 < 211 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C4_screenlowerlock1}} bw-b
 4 bw-selected 410 bw!
 400 bw@ 2 < 212 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C4_screenlock2}} bw-b
 4 bw-selected 410 bw!
 400 bw@ 2 < 213 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C4_screenlowerlock2}} bw-b
 4 bw-selected 410 bw!
 400 bw@ 2 < 214 bw!
 5 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 215 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C5_screen}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C5_screen}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C5_screen}} bw-a
 5 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & & 216 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C5_screen_section}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C5_screen_section}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C5_screen_section}} bw-a
 5 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 217 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C5_mesh}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C5_mesh}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C5_mesh}} bw-a
 5 bw-selected 410 bw!
 400 bw@ 2 < 218 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C5_magnets}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C5_magnets}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C5_magnets}} bw-a
 5 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & 0 = & 219 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C5_rain}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C5_rain}} bw-z
 5 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & & 220 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C5_rainsection}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C5_rainsection}} bw-z
 5 bw-selected 410 bw!
 400 bw@ 1 = 221 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C5_raincaps}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C5_raincaps}} bw-z
 5 bw-selected 410 bw!
 400 bw@ 1 = 222 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C5_rainstrike}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C5_rainstrike}} bw-z
 5 bw-selected 410 bw!
 400 bw@ 2 = 223 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C5_pvstrike}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C5_pvstrike}} bw-z
 5 bw-selected 410 bw!
 400 bw@ 2 >= 224 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C5_rim}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C5_rim}} bw-z
 5 bw-selected 410 bw!
 400 bw@ 2 >= 225 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C5_rimadapter}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C5_rimadapter}} bw-z
 5 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 226 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0.5 + {{actor:C5_pv60}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 111.653438 + {{actor:C5_pv60}} bw-z
 5 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & & 227 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0.5 + {{actor:C5_pvsection}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 111.653438 + {{actor:C5_pvsection}} bw-z
 5 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 228 bw!
 410 bw@ if 403 bw@ if 65 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C5_fill60}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C5_fill60}} bw-z
 5 bw-selected 410 bw!
 400 bw@ 0 > 229 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C5_seals}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C5_seals}} bw-z
 5 bw-selected 410 bw!
 1 230 bw!
 5 bw-selected 410 bw!
 1 231 bw!
 5 bw-selected 410 bw!
 1 232 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C5_catch1}} bw-b
 5 bw-selected 410 bw!
 1 233 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C5_catchpad1}} bw-b
 5 bw-selected 410 bw!
 1 234 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C5_catch2}} bw-b
 5 bw-selected 410 bw!
 1 235 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C5_catchpad2}} bw-b
 5 bw-selected 410 bw!
 1 236 bw!
 5 bw-selected 410 bw!
 1 237 bw!
 5 bw-selected 410 bw!
 400 bw@ 2 < 238 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C5_screenlock1}} bw-b
 5 bw-selected 410 bw!
 400 bw@ 2 < 239 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C5_screenlowerlock1}} bw-b
 5 bw-selected 410 bw!
 400 bw@ 2 < 240 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C5_screenlock2}} bw-b
 5 bw-selected 410 bw!
 400 bw@ 2 < 241 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C5_screenlowerlock2}} bw-b
 5 bw-selected 410 bw!
 400 bw@ 2 < 242 bw!
 6 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 243 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C6_screen}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C6_screen}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C6_screen}} bw-a
 6 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & & 244 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C6_screen_section}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C6_screen_section}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C6_screen_section}} bw-a
 6 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 245 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C6_mesh}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C6_mesh}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C6_mesh}} bw-a
 6 bw-selected 410 bw!
 400 bw@ 2 < 246 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = if 487 bw@ 0.1 * + then else 0 then 2.5 + {{actor:C6_magnets}} bw-y
 410 bw@ 400 bw@ 0 = & if 486 bw@ 0.1 * else 0 then 107.5 + {{actor:C6_magnets}} bw-z
 410 bw@ if 574 bw@ -360 / else 0 then {{actor:C6_magnets}} bw-a
 6 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & 0 = & 247 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C6_rain}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C6_rain}} bw-z
 6 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & & 248 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C6_rainsection}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C6_rainsection}} bw-z
 6 bw-selected 410 bw!
 400 bw@ 1 = 249 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C6_raincaps}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C6_raincaps}} bw-z
 6 bw-selected 410 bw!
 400 bw@ 1 = 250 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C6_rainstrike}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C6_rainstrike}} bw-z
 6 bw-selected 410 bw!
 400 bw@ 2 = 251 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C6_pvstrike}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C6_pvstrike}} bw-z
 6 bw-selected 410 bw!
 400 bw@ 2 >= 252 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C6_rim}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C6_rim}} bw-z
 6 bw-selected 410 bw!
 400 bw@ 2 >= 253 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C6_rimadapter}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C6_rimadapter}} bw-z
 6 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 254 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0.5 + {{actor:C6_pv60}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 111.653438 + {{actor:C6_pv60}} bw-z
 6 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & & 255 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0.5 + {{actor:C6_pvsection}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 111.653438 + {{actor:C6_pvsection}} bw-z
 6 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 256 bw!
 410 bw@ if 403 bw@ if 65 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C6_fill60}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C6_fill60}} bw-z
 6 bw-selected 410 bw!
 400 bw@ 0 > 257 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > if 487 bw@ 0.1 * + then else 0 then 0 + {{actor:C6_seals}} bw-y
 410 bw@ 400 bw@ 0 > & if 486 bw@ 0.1 * else 0 then 105 + {{actor:C6_seals}} bw-z
 6 bw-selected 410 bw!
 1 258 bw!
 6 bw-selected 410 bw!
 1 259 bw!
 6 bw-selected 410 bw!
 1 260 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C6_catch1}} bw-b
 6 bw-selected 410 bw!
 1 261 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C6_catchpad1}} bw-b
 6 bw-selected 410 bw!
 1 262 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C6_catch2}} bw-b
 6 bw-selected 410 bw!
 1 263 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 > & if .25 else 0 then {{actor:C6_catchpad2}} bw-b
 6 bw-selected 410 bw!
 1 264 bw!
 6 bw-selected 410 bw!
 1 265 bw!
 6 bw-selected 410 bw!
 400 bw@ 2 < 266 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C6_screenlock1}} bw-b
 6 bw-selected 410 bw!
 400 bw@ 2 < 267 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C6_screenlowerlock1}} bw-b
 6 bw-selected 410 bw!
 400 bw@ 2 < 268 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C6_screenlock2}} bw-b
 6 bw-selected 410 bw!
 400 bw@ 2 < 269 bw!
 410 bw@ 488 bw@ & 400 bw@ 0 = & if .25 else 0 then {{actor:C6_screenlowerlock2}} bw-b
 6 bw-selected 410 bw!
 400 bw@ 2 < 270 bw!
 450 bw@ 512 & if 481 bw@ 475 bw@ + 481 bw! 481 bw@ .6 >= 482 bw@ 0 = & if 472 bw@ 0 = 472 bw! 1 482 bw! then else 481 bw@ 0 > 482 bw@ 0 = & if 1 470 bw! 0 471 bw! then 0 481 bw! 0 482 bw! then
 402 bw@ 474 bw@ <> if 1 470 bw! 0 471 bw! then 402 bw@ 474 bw!
 450 bw@ 2048 & if 470 bw@ dup 475 bw@ 1.5 * * - .025 max 470 bw! then
 450 bw@ 4096 & if 470 bw@ dup 475 bw@ 1.5 * * + 3 min 470 bw! then
 450 bw@ 8192 & if 471 bw@ 475 bw@ .12 * + bw-wrap 471 bw! then
 450 bw@ 16384 & if 471 bw@ 475 bw@ .12 * - bw-wrap 471 bw! then
 471 bw@ bw-cos 476 bw! 471 bw@ bw-sin 477 bw!
 402 bw@ 0 max 7 min 423 bw!
 423 bw@ 0 = if
 0 478 bw!
 1 479 bw! 0 480 bw!
 165 485 bw!
 470 bw@ 0.025 max 484 bw! 320 484 bw@ * 479 bw@ * 568 bw!
 0 478 bw@ + {{actor:Aim0}} bw-x
 0 480 bw@ + {{actor:Aim0}} bw-y
 485 bw@ {{actor:Aim0}} bw-z
 0 476 bw@ * 320 477 bw@ * - 484 bw@ * 479 bw@ * 0 + 478 bw@ + {{actor:View0}} bw-x
 0 477 bw@ * 320 476 bw@ * + 484 bw@ * 479 bw@ * 0 + 480 bw@ + {{actor:View0}} bw-y
 0 484 bw@ * 479 bw@ * 485 bw@ + {{actor:View0}} bw-z
 {{actor:View0}} INDEXOF_CAMSHOT bw! then
 423 bw@ 1 = if
 0 478 bw!
 1 479 bw! 0 480 bw!
 165 485 bw!
 470 bw@ 0.025 max 484 bw! 320 484 bw@ * 479 bw@ * 568 bw!
 0 478 bw@ + {{actor:Aim1}} bw-x
 0 480 bw@ + {{actor:Aim1}} bw-y
 485 bw@ {{actor:Aim1}} bw-z
 0 476 bw@ * -320 477 bw@ * - 484 bw@ * 479 bw@ * 0 + 478 bw@ + {{actor:View1}} bw-x
 0 477 bw@ * -320 476 bw@ * + 484 bw@ * 479 bw@ * 0 + 480 bw@ + {{actor:View1}} bw-y
 0 484 bw@ * 479 bw@ * 485 bw@ + {{actor:View1}} bw-z
 {{actor:View1}} INDEXOF_CAMSHOT bw! then
 423 bw@ 2 = if
 0 478 bw!
 1 479 bw! 0 480 bw!
 165 485 bw!
 470 bw@ 0.025 max 484 bw! 475.105251 484 bw@ * 479 bw@ * 568 bw!
 0 478 bw@ + {{actor:Aim2}} bw-x
 0 480 bw@ + {{actor:Aim2}} bw-y
 485 bw@ {{actor:Aim2}} bw-z
 300 476 bw@ * -350 477 bw@ * - 484 bw@ * 479 bw@ * 0 + 478 bw@ + {{actor:View2}} bw-x
 300 477 bw@ * -350 476 bw@ * + 484 bw@ * 479 bw@ * 0 + 480 bw@ + {{actor:View2}} bw-y
 115 484 bw@ * 479 bw@ * 485 bw@ + {{actor:View2}} bw-z
 {{actor:View2}} INDEXOF_CAMSHOT bw! then
 423 bw@ 3 = if
 401 bw@ 0 > if 401 bw@ else 3 then 1 - 43.833333 * -109.583333 + 478 bw!
 1 479 bw! 0 480 bw!
 403 bw@ if 2 479 bw! 400 bw@ 2 = if 65 else 32 then 480 bw! then 487 bw@ 0.1 * 480 bw@ + 480 bw!
 404 bw@ 0 > if 1.6 479 bw! then
 165 485 bw!
 472 bw@ 400 bw@ 2 = & if 478 bw@ 17.5 + 478 bw! 480 bw@ 2 + 480 bw! 155.8 485 bw! then
 485 bw@ 486 bw@ 0.1 * + 485 bw!
 470 bw@ 0.035831 max 484 bw! 69.771054 484 bw@ * 479 bw@ * 568 bw!
 0 478 bw@ + {{actor:Aim3}} bw-x
 3 480 bw@ + {{actor:Aim3}} bw-y
 485 bw@ {{actor:Aim3}} bw-z
 32 476 bw@ * 62 477 bw@ * - 484 bw@ * 479 bw@ * 0 + 478 bw@ + {{actor:View3}} bw-x
 32 477 bw@ * 62 476 bw@ * + 484 bw@ * 479 bw@ * 3 + 480 bw@ + {{actor:View3}} bw-y
 0 484 bw@ * 479 bw@ * 485 bw@ + {{actor:View3}} bw-z
 {{actor:View3}} INDEXOF_CAMSHOT bw! then
 423 bw@ 4 = if
 401 bw@ 0 > if 401 bw@ else 3 then 1 - 43.833333 * -109.583333 + 478 bw!
 1 479 bw! 0 480 bw!
 400 bw@ 0 = if 478 bw@ 2 - 478 bw! 0.9 480 bw! then
 213.3 485 bw!
 400 bw@ 0 = if 214.1 485 bw! -1.6 480 bw! then
 470 bw@ 0.110568 max 484 bw! 22.610549 484 bw@ * 479 bw@ * 568 bw!
 -14.916667 478 bw@ + {{actor:Aim4}} bw-x
 4.2 480 bw@ + {{actor:Aim4}} bw-y
 485 bw@ {{actor:Aim4}} bw-z
 8.916667 476 bw@ * 19.8 477 bw@ * - 484 bw@ * 479 bw@ * -14.916667 + 478 bw@ + {{actor:View4}} bw-x
 8.916667 477 bw@ * 19.8 476 bw@ * + 484 bw@ * 479 bw@ * 4.2 + 480 bw@ + {{actor:View4}} bw-y
 -6.3 484 bw@ * 479 bw@ * 485 bw@ + {{actor:View4}} bw-z
 {{actor:View4}} INDEXOF_CAMSHOT bw! then
 423 bw@ 5 = if
 401 bw@ 0 > if 401 bw@ else 3 then 1 - 43.833333 * -109.583333 + 478 bw!
 1 479 bw! 0 480 bw!
 108.5 485 bw!
 470 bw@ 0.089921 max 484 bw! 27.802058 484 bw@ * 479 bw@ * 568 bw!
 -17.166667 478 bw@ + {{actor:Aim5}} bw-x
 3.9 480 bw@ + {{actor:Aim5}} bw-y
 485 bw@ {{actor:Aim5}} bw-z
 5.166667 476 bw@ * 20.1 477 bw@ * - 484 bw@ * 479 bw@ * -17.166667 + 478 bw@ + {{actor:View5}} bw-x
 5.166667 477 bw@ * 20.1 476 bw@ * + 484 bw@ * 479 bw@ * 3.9 + 480 bw@ + {{actor:View5}} bw-y
 18.5 484 bw@ * 479 bw@ * 485 bw@ + {{actor:View5}} bw-z
 {{actor:View5}} INDEXOF_CAMSHOT bw! then
 423 bw@ 6 = if
 401 bw@ 0 > if 401 bw@ else 3 then 1 - 43.833333 * -109.583333 + 478 bw!
 1 479 bw! 0 480 bw!
 401 bw@ 6 = if 478 bw@ 42.433333 - 478 bw! then
 155.9 485 bw!
 400 bw@ 0 = if 3 1 579 bw@ - * 484 578 bw@ * + 487 bw@ + 0.1 * 480 bw@ + 480 bw! 3 578 bw@ * 484 579 bw@ 1 - * + 486 bw@ + 0.1 * 485 bw@ + 485 bw! then
 470 bw@ 0.095521 max 484 bw! 26.172314 484 bw@ * 479 bw@ * 568 bw!
 21.216667 478 bw@ + {{actor:Aim6}} bw-x
 1.7 480 bw@ + {{actor:Aim6}} bw-y
 485 bw@ {{actor:Aim6}} bw-z
 13.7 476 bw@ * 22.3 477 bw@ * - 484 bw@ * 479 bw@ * 21.216667 + 478 bw@ + {{actor:View6}} bw-x
 13.7 477 bw@ * 22.3 476 bw@ * + 484 bw@ * 479 bw@ * 1.7 + 480 bw@ + {{actor:View6}} bw-y
 0.1 484 bw@ * 479 bw@ * 485 bw@ + {{actor:View6}} bw-z
 {{actor:View6}} INDEXOF_CAMSHOT bw! then
 423 bw@ 7 = if
 0 478 bw!
 1 479 bw! 0 480 bw!
 120 485 bw!
 470 bw@ 0.025 max 484 bw! 575.586657 484 bw@ * 479 bw@ * 568 bw!
 260 478 bw@ + {{actor:Aim7}} bw-x
 30 480 bw@ + {{actor:Aim7}} bw-y
 485 bw@ {{actor:Aim7}} bw-z
 0 476 bw@ * 570 477 bw@ * - 484 bw@ * 479 bw@ * 260 + 478 bw@ + {{actor:View7}} bw-x
 0 477 bw@ * 570 476 bw@ * + 484 bw@ * 479 bw@ * 30 + 480 bw@ + {{actor:View7}} bw-y
 80 484 bw@ * 479 bw@ * 485 bw@ + {{actor:View7}} bw-z
 {{actor:View7}} INDEXOF_CAMSHOT bw! then
 INDEXOF_X_POS {{actor:Camera}} read-actor-mailbox 550 bw!
 INDEXOF_Y_POS {{actor:Camera}} read-actor-mailbox 551 bw!
 INDEXOF_Z_POS {{actor:Camera}} read-actor-mailbox 552 bw!
 INDEXOF_ROTATION_C {{actor:Camera}} read-actor-mailbox 553 bw!
 INDEXOF_ROTATION_B {{actor:Camera}} read-actor-mailbox 554 bw!
 553 bw@ bw-sin 555 bw! 553 bw@ bw-cos 556 bw! 554 bw@ bw-sin 557 bw! 554 bw@ bw-cos 558 bw!
 555 bw@ 558 bw@ * 559 bw! 556 bw@ 558 bw@ * 560 bw! 557 bw@ 561 bw!
 556 bw@ 562 bw! 555 bw@ negate 563 bw! 555 bw@ 557 bw@ * negate 564 bw! 556 bw@ 557 bw@ * negate 565 bw! 558 bw@ 566 bw!
 401 bw@ 0 > if 401 bw@ else 3 then 1 - 43.833333 * -131.5 + 569 bw!
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:HeadLegend}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:HeadLegend}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:HeadLegend}} bw-z
 554 bw@ {{actor:HeadLegend}} bw-a 0 {{actor:HeadLegend}} bw-b 553 bw@ negate {{actor:HeadLegend}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:SillLegend}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:SillLegend}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:SillLegend}} bw-z
 554 bw@ {{actor:SillLegend}} bw-a 0 {{actor:SillLegend}} bw-b 553 bw@ negate {{actor:SillLegend}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:JointLegend}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:JointLegend}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:JointLegend}} bw-z
 554 bw@ {{actor:JointLegend}} bw-a 0 {{actor:JointLegend}} bw-b 553 bw@ negate {{actor:JointLegend}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:PVLegend}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:PVLegend}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:PVLegend}} bw-z
 554 bw@ {{actor:PVLegend}} bw-a 0 {{actor:PVLegend}} bw-b 553 bw@ negate {{actor:PVLegend}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:OverviewLegend}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:OverviewLegend}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:OverviewLegend}} bw-z
 554 bw@ {{actor:OverviewLegend}} bw-a 0 {{actor:OverviewLegend}} bw-b 553 bw@ negate {{actor:OverviewLegend}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:ScreenLegend}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:ScreenLegend}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:ScreenLegend}} bw-z
 554 bw@ {{actor:ScreenLegend}} bw-a 0 {{actor:ScreenLegend}} bw-b 553 bw@ negate {{actor:ScreenLegend}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:StepLegend0}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:StepLegend0}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:StepLegend0}} bw-z
 554 bw@ {{actor:StepLegend0}} bw-a 0 {{actor:StepLegend0}} bw-b 553 bw@ negate {{actor:StepLegend0}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:StepLegend1}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:StepLegend1}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:StepLegend1}} bw-z
 554 bw@ {{actor:StepLegend1}} bw-a 0 {{actor:StepLegend1}} bw-b 553 bw@ negate {{actor:StepLegend1}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:StepLegend2}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:StepLegend2}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:StepLegend2}} bw-z
 554 bw@ {{actor:StepLegend2}} bw-a 0 {{actor:StepLegend2}} bw-b 553 bw@ negate {{actor:StepLegend2}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:StepLegend3}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:StepLegend3}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:StepLegend3}} bw-z
 554 bw@ {{actor:StepLegend3}} bw-a 0 {{actor:StepLegend3}} bw-b 553 bw@ negate {{actor:StepLegend3}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:StepLegend4}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:StepLegend4}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:StepLegend4}} bw-z
 554 bw@ {{actor:StepLegend4}} bw-a 0 {{actor:StepLegend4}} bw-b 553 bw@ negate {{actor:StepLegend4}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:InspectionFooter}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:InspectionFooter}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:InspectionFooter}} bw-z
 554 bw@ {{actor:InspectionFooter}} bw-a 0 {{actor:InspectionFooter}} bw-b 553 bw@ negate {{actor:InspectionFooter}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:InspectionKeys}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:InspectionKeys}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:InspectionKeys}} bw-z
 554 bw@ {{actor:InspectionKeys}} bw-a 0 {{actor:InspectionKeys}} bw-b 553 bw@ negate {{actor:InspectionKeys}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:SolarHandling}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:SolarHandling}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:SolarHandling}} bw-z
 554 bw@ {{actor:SolarHandling}} bw-a 0 {{actor:SolarHandling}} bw-b 553 bw@ negate {{actor:SolarHandling}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:ScreenRelease}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:ScreenRelease}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:ScreenRelease}} bw-z
 554 bw@ {{actor:ScreenRelease}} bw-a 0 {{actor:ScreenRelease}} bw-b 553 bw@ negate {{actor:ScreenRelease}} bw-c
 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {{actor:ScreenLift}} bw-x
 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {{actor:ScreenLift}} bw-y
 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {{actor:ScreenLift}} bw-z
 554 bw@ {{actor:ScreenLift}} bw-a 0 {{actor:ScreenLift}} bw-b 553 bw@ negate {{actor:ScreenLift}} bw-c
 405 bw@ 402 bw@ 4 = 400 bw@ 0 > & & 520 bw!
 405 bw@ 402 bw@ 5 = 400 bw@ 0 > & & 521 bw!
 405 bw@ 402 bw@ 6 = & 522 bw!
 405 bw@ 402 bw@ 3 = 400 bw@ 2 = & & 523 bw!
 405 bw@ 402 bw@ 3 < 402 bw@ 7 = | 402 bw@ 3 = 400 bw@ 2 < & | 400 bw@ 0 > & & 524 bw!
 405 bw@ 400 bw@ 0 = 402 bw@ 6 <> & & 544 bw!
 405 bw@ 489 bw@ 0 = &  525 bw!
 405 bw@ 489 bw@ 1 = & 400 bw@ 0 > & 526 bw!
 405 bw@ 489 bw@ 2 = & 400 bw@ 0 > & 527 bw!
 405 bw@ 489 bw@ 3 = &  528 bw!
 405 bw@ 489 bw@ 4 = &  529 bw!
 405 bw@ 400 bw@ 0 = & 489 bw@ 1 = & 542 bw!
 405 bw@ 400 bw@ 0 = & 489 bw@ 2 = & 543 bw!
 405 bw@ 530 bw!
 400 bw@ 2 = 404 bw@ 0 > & dup 570 bw! 0 = 405 bw@ & 531 bw! 570 bw@ 405 bw@ & 532 bw!
 405 bw@ 402 bw@ 4 = & 533 bw!
 7 569 bw@ + 571 bw! 4.7 572 bw! 212.3 573 bw!
 400 bw@ 0 = if 5 569 bw@ + 571 bw! 2.9 572 bw! 212.8 573 bw! then
 488 bw@ if 4 569 bw@ + 571 bw! 4.7 572 bw! 214.5 573 bw! then
 400 bw@ 0 = 488 bw@ & if 3.2 569 bw@ + 571 bw! 2.9 572 bw! 214.1 573 bw! then
 571 bw@ 550 bw@ - 559 bw@ * 572 bw@ 551 bw@ - 560 bw@ * + 573 bw@ 552 bw@ - 561 bw@ * + 580 bw!
 1.3 580 bw@ 1 max / 581 bw!
 571 bw@ 550 bw@ - 562 bw@ * 572 bw@ 551 bw@ - 563 bw@ * + 581 bw@ * 582 bw!
 571 bw@ 550 bw@ - 564 bw@ * 572 bw@ 551 bw@ - 565 bw@ * + 573 bw@ 552 bw@ - 566 bw@ * + 581 bw@ * 583 bw!
 533 bw@ 580 bw@ 1 > & 582 bw@ -.9 >= & 582 bw@ .9 <= & 583 bw@ -.7 >= & 583 bw@ .7 <= & if
 else 0 582 bw! 0 583 bw! 0 533 bw! then
 550 bw@ 559 bw@ 1.3 * + 562 bw@ 582 bw@ * + 564 bw@ 583 bw@ * + {{actor:TagA}} bw-x
 551 bw@ 560 bw@ 1.3 * + 563 bw@ 582 bw@ * + 565 bw@ 583 bw@ * + {{actor:TagA}} bw-y
 552 bw@ 561 bw@ 1.3 * + 566 bw@ 583 bw@ * + {{actor:TagA}} bw-z
 554 bw@ {{actor:TagA}} bw-a 0 {{actor:TagA}} bw-b 553 bw@ negate {{actor:TagA}} bw-c
 .045 INDEXOF_X_SCALE {{actor:TagA}} write-actor-mailbox
 .045 INDEXOF_Y_SCALE {{actor:TagA}} write-actor-mailbox
 .045 INDEXOF_Z_SCALE {{actor:TagA}} write-actor-mailbox
 405 bw@ 402 bw@ 4 = & 400 bw@ 0 > & 534 bw!
 7 569 bw@ + 571 bw! 5.1 572 bw! 215.3 573 bw!
 571 bw@ 550 bw@ - 559 bw@ * 572 bw@ 551 bw@ - 560 bw@ * + 573 bw@ 552 bw@ - 561 bw@ * + 580 bw!
 1.3 580 bw@ 1 max / 581 bw!
 571 bw@ 550 bw@ - 562 bw@ * 572 bw@ 551 bw@ - 563 bw@ * + 581 bw@ * 582 bw!
 571 bw@ 550 bw@ - 564 bw@ * 572 bw@ 551 bw@ - 565 bw@ * + 573 bw@ 552 bw@ - 566 bw@ * + 581 bw@ * 583 bw!
 534 bw@ 580 bw@ 1 > & 582 bw@ -.9 >= & 582 bw@ .9 <= & 583 bw@ -.7 >= & 583 bw@ .7 <= & if
 else 0 582 bw! 0 583 bw! 0 534 bw! then
 550 bw@ 559 bw@ 1.3 * + 562 bw@ 582 bw@ * + 564 bw@ 583 bw@ * + {{actor:TagB}} bw-x
 551 bw@ 560 bw@ 1.3 * + 563 bw@ 582 bw@ * + 565 bw@ 583 bw@ * + {{actor:TagB}} bw-y
 552 bw@ 561 bw@ 1.3 * + 566 bw@ 583 bw@ * + {{actor:TagB}} bw-z
 554 bw@ {{actor:TagB}} bw-a 0 {{actor:TagB}} bw-b 553 bw@ negate {{actor:TagB}} bw-c
 .045 INDEXOF_X_SCALE {{actor:TagB}} write-actor-mailbox
 .045 INDEXOF_Y_SCALE {{actor:TagB}} write-actor-mailbox
 .045 INDEXOF_Z_SCALE {{actor:TagB}} write-actor-mailbox
 405 bw@ 402 bw@ 4 = & 400 bw@ 0 > & 535 bw!
 9 569 bw@ + 571 bw! 5.1 572 bw! 211.5 573 bw!
 572 bw@ 487 bw@ 0.1 * + 572 bw! 573 bw@ 486 bw@ 0.1 * + 573 bw!
 571 bw@ 550 bw@ - 559 bw@ * 572 bw@ 551 bw@ - 560 bw@ * + 573 bw@ 552 bw@ - 561 bw@ * + 580 bw!
 1.3 580 bw@ 1 max / 581 bw!
 571 bw@ 550 bw@ - 562 bw@ * 572 bw@ 551 bw@ - 563 bw@ * + 581 bw@ * 582 bw!
 571 bw@ 550 bw@ - 564 bw@ * 572 bw@ 551 bw@ - 565 bw@ * + 573 bw@ 552 bw@ - 566 bw@ * + 581 bw@ * 583 bw!
 535 bw@ 580 bw@ 1 > & 582 bw@ -.9 >= & 582 bw@ .9 <= & 583 bw@ -.7 >= & 583 bw@ .7 <= & if
 else 0 582 bw! 0 583 bw! 0 535 bw! then
 550 bw@ 559 bw@ 1.3 * + 562 bw@ 582 bw@ * + 564 bw@ 583 bw@ * + {{actor:TagC}} bw-x
 551 bw@ 560 bw@ 1.3 * + 563 bw@ 582 bw@ * + 565 bw@ 583 bw@ * + {{actor:TagC}} bw-y
 552 bw@ 561 bw@ 1.3 * + 566 bw@ 583 bw@ * + {{actor:TagC}} bw-z
 554 bw@ {{actor:TagC}} bw-a 0 {{actor:TagC}} bw-b 553 bw@ negate {{actor:TagC}} bw-c
 .045 INDEXOF_X_SCALE {{actor:TagC}} write-actor-mailbox
 .045 INDEXOF_Y_SCALE {{actor:TagC}} write-actor-mailbox
 .045 INDEXOF_Z_SCALE {{actor:TagC}} write-actor-mailbox
 405 bw@ 402 bw@ 5 = & 536 bw!
 4.75 569 bw@ + 571 bw! 3.7 572 bw! 108.5 573 bw!
 400 bw@ 0 = if 5 569 bw@ + 571 bw! 5.5 572 bw! 106.5 573 bw! then
 571 bw@ 550 bw@ - 559 bw@ * 572 bw@ 551 bw@ - 560 bw@ * + 573 bw@ 552 bw@ - 561 bw@ * + 580 bw!
 1.3 580 bw@ 1 max / 581 bw!
 571 bw@ 550 bw@ - 562 bw@ * 572 bw@ 551 bw@ - 563 bw@ * + 581 bw@ * 582 bw!
 571 bw@ 550 bw@ - 564 bw@ * 572 bw@ 551 bw@ - 565 bw@ * + 573 bw@ 552 bw@ - 566 bw@ * + 581 bw@ * 583 bw!
 536 bw@ 580 bw@ 1 > & 582 bw@ -.9 >= & 582 bw@ .9 <= & 583 bw@ -.7 >= & 583 bw@ .7 <= & if
 else 0 582 bw! 0 583 bw! 0 536 bw! then
 550 bw@ 559 bw@ 1.3 * + 562 bw@ 582 bw@ * + 564 bw@ 583 bw@ * + {{actor:TagD}} bw-x
 551 bw@ 560 bw@ 1.3 * + 563 bw@ 582 bw@ * + 565 bw@ 583 bw@ * + {{actor:TagD}} bw-y
 552 bw@ 561 bw@ 1.3 * + 566 bw@ 583 bw@ * + {{actor:TagD}} bw-z
 554 bw@ {{actor:TagD}} bw-a 0 {{actor:TagD}} bw-b 553 bw@ negate {{actor:TagD}} bw-c
 .045 INDEXOF_X_SCALE {{actor:TagD}} write-actor-mailbox
 .045 INDEXOF_Y_SCALE {{actor:TagD}} write-actor-mailbox
 .045 INDEXOF_Z_SCALE {{actor:TagD}} write-actor-mailbox
 405 bw@ 402 bw@ 5 = & 537 bw!
 4.75 569 bw@ + 571 bw! 4.5 572 bw! 108.8 573 bw!
 571 bw@ 550 bw@ - 559 bw@ * 572 bw@ 551 bw@ - 560 bw@ * + 573 bw@ 552 bw@ - 561 bw@ * + 580 bw!
 1.3 580 bw@ 1 max / 581 bw!
 571 bw@ 550 bw@ - 562 bw@ * 572 bw@ 551 bw@ - 563 bw@ * + 581 bw@ * 582 bw!
 571 bw@ 550 bw@ - 564 bw@ * 572 bw@ 551 bw@ - 565 bw@ * + 573 bw@ 552 bw@ - 566 bw@ * + 581 bw@ * 583 bw!
 537 bw@ 580 bw@ 1 > & 582 bw@ -.9 >= & 582 bw@ .9 <= & 583 bw@ -.7 >= & 583 bw@ .7 <= & if
 else 0 582 bw! 0 583 bw! 0 537 bw! then
 550 bw@ 559 bw@ 1.3 * + 562 bw@ 582 bw@ * + 564 bw@ 583 bw@ * + {{actor:TagE}} bw-x
 551 bw@ 560 bw@ 1.3 * + 563 bw@ 582 bw@ * + 565 bw@ 583 bw@ * + {{actor:TagE}} bw-y
 552 bw@ 561 bw@ 1.3 * + 566 bw@ 583 bw@ * + {{actor:TagE}} bw-z
 554 bw@ {{actor:TagE}} bw-a 0 {{actor:TagE}} bw-b 553 bw@ negate {{actor:TagE}} bw-c
 .045 INDEXOF_X_SCALE {{actor:TagE}} write-actor-mailbox
 .045 INDEXOF_Y_SCALE {{actor:TagE}} write-actor-mailbox
 .045 INDEXOF_Z_SCALE {{actor:TagE}} write-actor-mailbox
 405 bw@ 402 bw@ 6 = & 400 bw@ 2 < & 538 bw!
 43.133333 569 bw@ + 571 bw! 2.2 572 bw! 155.9 573 bw!
 401 bw@ 6 = if 0.7 569 bw@ + 571 bw! then
 400 bw@ 0 = if 25 3 579 bw@ * - 484 578 bw@ * + 487 bw@ + 0.1 * 572 bw! 1075 3 578 bw@ * + 484 579 bw@ * + 486 bw@ + 0.1 * 573 bw! then
 571 bw@ 550 bw@ - 559 bw@ * 572 bw@ 551 bw@ - 560 bw@ * + 573 bw@ 552 bw@ - 561 bw@ * + 580 bw!
 1.3 580 bw@ 1 max / 581 bw!
 571 bw@ 550 bw@ - 562 bw@ * 572 bw@ 551 bw@ - 563 bw@ * + 581 bw@ * 582 bw!
 571 bw@ 550 bw@ - 564 bw@ * 572 bw@ 551 bw@ - 565 bw@ * + 573 bw@ 552 bw@ - 566 bw@ * + 581 bw@ * 583 bw!
 538 bw@ 580 bw@ 1 > & 582 bw@ -.9 >= & 582 bw@ .9 <= & 583 bw@ -.7 >= & 583 bw@ .7 <= & if
 else 0 582 bw! 0 583 bw! 0 538 bw! then
 550 bw@ 559 bw@ 1.3 * + 562 bw@ 582 bw@ * + 564 bw@ 583 bw@ * + {{actor:TagF}} bw-x
 551 bw@ 560 bw@ 1.3 * + 563 bw@ 582 bw@ * + 565 bw@ 583 bw@ * + {{actor:TagF}} bw-y
 552 bw@ 561 bw@ 1.3 * + 566 bw@ 583 bw@ * + {{actor:TagF}} bw-z
 554 bw@ {{actor:TagF}} bw-a 0 {{actor:TagF}} bw-b 553 bw@ negate {{actor:TagF}} bw-c
 .045 INDEXOF_X_SCALE {{actor:TagF}} write-actor-mailbox
 .045 INDEXOF_Y_SCALE {{actor:TagF}} write-actor-mailbox
 .045 INDEXOF_Z_SCALE {{actor:TagF}} write-actor-mailbox
 405 bw@ 402 bw@ 6 = & 400 bw@ 0 > & 539 bw!
 43.633333 569 bw@ + 571 bw! 3 572 bw! 155 573 bw!
 401 bw@ 6 = if 0.2 569 bw@ + 571 bw! then
 572 bw@ 487 bw@ 0.1 * + 572 bw! 573 bw@ 486 bw@ 0.1 * + 573 bw!
 571 bw@ 550 bw@ - 559 bw@ * 572 bw@ 551 bw@ - 560 bw@ * + 573 bw@ 552 bw@ - 561 bw@ * + 580 bw!
 1.3 580 bw@ 1 max / 581 bw!
 571 bw@ 550 bw@ - 562 bw@ * 572 bw@ 551 bw@ - 563 bw@ * + 581 bw@ * 582 bw!
 571 bw@ 550 bw@ - 564 bw@ * 572 bw@ 551 bw@ - 565 bw@ * + 573 bw@ 552 bw@ - 566 bw@ * + 581 bw@ * 583 bw!
 539 bw@ 580 bw@ 1 > & 582 bw@ -.9 >= & 582 bw@ .9 <= & 583 bw@ -.7 >= & 583 bw@ .7 <= & if
 else 0 582 bw! 0 583 bw! 0 539 bw! then
 550 bw@ 559 bw@ 1.3 * + 562 bw@ 582 bw@ * + 564 bw@ 583 bw@ * + {{actor:TagG}} bw-x
 551 bw@ 560 bw@ 1.3 * + 563 bw@ 582 bw@ * + 565 bw@ 583 bw@ * + {{actor:TagG}} bw-y
 552 bw@ 561 bw@ 1.3 * + 566 bw@ 583 bw@ * + {{actor:TagG}} bw-z
 554 bw@ {{actor:TagG}} bw-a 0 {{actor:TagG}} bw-b 553 bw@ negate {{actor:TagG}} bw-c
 .045 INDEXOF_X_SCALE {{actor:TagG}} write-actor-mailbox
 .045 INDEXOF_Y_SCALE {{actor:TagG}} write-actor-mailbox
 .045 INDEXOF_Z_SCALE {{actor:TagG}} write-actor-mailbox
 405 bw@ 402 bw@ 3 = & 400 bw@ 2 = & 540 bw!
 39.416667 569 bw@ + 571 bw! 3.9 572 bw! 155.8 573 bw!
 572 bw@ 487 bw@ 0.1 * + 572 bw! 573 bw@ 486 bw@ 0.1 * + 573 bw!
 571 bw@ 550 bw@ - 559 bw@ * 572 bw@ 551 bw@ - 560 bw@ * + 573 bw@ 552 bw@ - 561 bw@ * + 580 bw!
 1.3 580 bw@ 1 max / 581 bw!
 571 bw@ 550 bw@ - 562 bw@ * 572 bw@ 551 bw@ - 563 bw@ * + 581 bw@ * 582 bw!
 571 bw@ 550 bw@ - 564 bw@ * 572 bw@ 551 bw@ - 565 bw@ * + 573 bw@ 552 bw@ - 566 bw@ * + 581 bw@ * 583 bw!
 540 bw@ 580 bw@ 1 > & 582 bw@ -.9 >= & 582 bw@ .9 <= & 583 bw@ -.7 >= & 583 bw@ .7 <= & if
 else 0 582 bw! 0 583 bw! 0 540 bw! then
 550 bw@ 559 bw@ 1.3 * + 562 bw@ 582 bw@ * + 564 bw@ 583 bw@ * + {{actor:TagJ}} bw-x
 551 bw@ 560 bw@ 1.3 * + 563 bw@ 582 bw@ * + 565 bw@ 583 bw@ * + {{actor:TagJ}} bw-y
 552 bw@ 561 bw@ 1.3 * + 566 bw@ 583 bw@ * + {{actor:TagJ}} bw-z
 554 bw@ {{actor:TagJ}} bw-a 0 {{actor:TagJ}} bw-b 553 bw@ negate {{actor:TagJ}} bw-c
 .045 INDEXOF_X_SCALE {{actor:TagJ}} write-actor-mailbox
 .045 INDEXOF_Y_SCALE {{actor:TagJ}} write-actor-mailbox
 .045 INDEXOF_Z_SCALE {{actor:TagJ}} write-actor-mailbox
 405 bw@ 402 bw@ 3 = & 400 bw@ 2 = & 541 bw!
 42.333333 569 bw@ + 571 bw! 3.4 572 bw! 155.8 573 bw!
 572 bw@ 487 bw@ 0.1 * + 572 bw! 573 bw@ 486 bw@ 0.1 * + 573 bw!
 571 bw@ 550 bw@ - 559 bw@ * 572 bw@ 551 bw@ - 560 bw@ * + 573 bw@ 552 bw@ - 561 bw@ * + 580 bw!
 1.3 580 bw@ 1 max / 581 bw!
 571 bw@ 550 bw@ - 562 bw@ * 572 bw@ 551 bw@ - 563 bw@ * + 581 bw@ * 582 bw!
 571 bw@ 550 bw@ - 564 bw@ * 572 bw@ 551 bw@ - 565 bw@ * + 573 bw@ 552 bw@ - 566 bw@ * + 581 bw@ * 583 bw!
 541 bw@ 580 bw@ 1 > & 582 bw@ -.9 >= & 582 bw@ .9 <= & 583 bw@ -.7 >= & 583 bw@ .7 <= & if
 else 0 582 bw! 0 583 bw! 0 541 bw! then
 550 bw@ 559 bw@ 1.3 * + 562 bw@ 582 bw@ * + 564 bw@ 583 bw@ * + {{actor:TagRim}} bw-x
 551 bw@ 560 bw@ 1.3 * + 563 bw@ 582 bw@ * + 565 bw@ 583 bw@ * + {{actor:TagRim}} bw-y
 552 bw@ 561 bw@ 1.3 * + 566 bw@ 583 bw@ * + {{actor:TagRim}} bw-z
 554 bw@ {{actor:TagRim}} bw-a 0 {{actor:TagRim}} bw-b 553 bw@ negate {{actor:TagRim}} bw-c
 .045 INDEXOF_X_SCALE {{actor:TagRim}} write-actor-mailbox
 .045 INDEXOF_Y_SCALE {{actor:TagRim}} write-actor-mailbox
 .045 INDEXOF_Z_SCALE {{actor:TagRim}} write-actor-mailbox
 405 bw@ 402 bw@ 4 = & 400 bw@ 0 > & 403 bw@ 0 = & 545 bw!
 569 bw@ {{actor:HeadGapWitness}} bw-x 0 {{actor:HeadGapWitness}} bw-y 105 {{actor:HeadGapWitness}} bw-z
 405 bw@ 402 bw@ 5 = & 400 bw@ 0 > & 403 bw@ 0 = & 546 bw!
 569 bw@ {{actor:LiftWitness}} bw-x 0 {{actor:LiftWitness}} bw-y 105 {{actor:LiftWitness}} bw-z
 405 bw@ 402 bw@ 5 = & 400 bw@ 0 = & 403 bw@ 0 = & 547 bw!
 569 bw@ {{actor:ScreenLiftWitness}} bw-x 0 {{actor:ScreenLiftWitness}} bw-y 105 {{actor:ScreenLiftWitness}} bw-z
; bw-frame
