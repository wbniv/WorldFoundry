\ Independent screen and insert seats; dimensions from window-spec.json.
: bw@ read-mailbox ; : bw! write-mailbox ;
: bw-x INDEXOF_X_POS swap write-actor-mailbox ; : bw-y INDEXOF_Y_POS swap write-actor-mailbox ;
: bw-z INDEXOF_Z_POS swap write-actor-mailbox ; : bw-a INDEXOF_ROTATION_A swap write-actor-mailbox ;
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
 400 bw@ 401 bw@ 4 * + 402 bw@ 28 * + 403 bw@ 224 * + 404 bw@ 448 * + 405 bw@ 1344 * + 406 bw@ 2688 * + 407 bw@ 5376 * + 408 bw@ 10752 * + dup 461 bw@ <> if 0 438 bw! then 461 bw!
 473 bw@ 0 = if 1 470 bw! 1 473 bw! then
 INDEXOF_HARDWARE_JOYSTICK1_RAW bw@ dup 1 & if drop 0 then 450 bw! 450 bw@ dup 451 bw@ & - 452 bw!
 452 bw@ 510 & if 438 bw@ 0 = if 400 bw@ 430 bw! 401 bw@ 431 bw! 402 bw@ 432 bw! 403 bw@ 433 bw! 404 bw@ 434 bw! 405 bw@ 435 bw! 406 bw@ 436 bw! 407 bw@ 437 bw! then 1 438 bw! then
 438 bw@ if
 452 bw@ 2 & if 430 bw@ 1 + 3 mod 430 bw! then
 452 bw@ 4 & if 432 bw@ 1 + 8 mod 432 bw! then
 452 bw@ 8 & if 433 bw@ 0 = 433 bw! then
 452 bw@ 16 & if 434 bw@ 1 + 3 mod 434 bw! then
 452 bw@ 32 & if 431 bw@ 1 + 7 mod 431 bw! then
 452 bw@ 64 & if 435 bw@ 0 = 435 bw! then
 452 bw@ 128 & if 436 bw@ 0 = 436 bw! then
 452 bw@ 256 & if 437 bw@ 0 = 437 bw! then
 430 bw@ 400 bw! 431 bw@ 401 bw! 432 bw@ 402 bw! 433 bw@ 403 bw! 434 bw@ 404 bw! 435 bw@ 405 bw! 436 bw@ 406 bw! 437 bw@ 407 bw! then
 450 bw@ 451 bw!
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
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C1_screen}} bw-y
 1 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & & 104 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C1_screen_section}} bw-y
 1 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 105 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C1_mesh}} bw-y
 1 bw-selected 410 bw!
 400 bw@ 2 < 106 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C1_magnets}} bw-y
 1 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & 0 = & 107 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C1_rain}} bw-y
 1 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & & 108 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C1_rainsection}} bw-y
 1 bw-selected 410 bw!
 400 bw@ 2 >= 109 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C1_rim}} bw-y
 1 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 110 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0.5 + {{actor:C1_pv60}} bw-y
 1 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & & 111 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0.5 + {{actor:C1_pvsection}} bw-y
 1 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 112 bw!
 410 bw@ if 403 bw@ if 65 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C1_fill60}} bw-y
 1 bw-selected 410 bw!
 400 bw@ 0 > 113 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C1_seals}} bw-y
 1 bw-selected 410 bw!
 1 114 bw!
 1 bw-selected 410 bw!
 1 115 bw!
 1 bw-selected 410 bw!
 1 116 bw!
 410 bw@ 404 bw@ 0 > & 403 bw@ 410 bw@ & | if .25 else 0 then {{actor:C1_catches}} bw-a
 1 bw-selected 410 bw!
 1 117 bw!
 2 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 118 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C2_screen}} bw-y
 2 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & & 119 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C2_screen_section}} bw-y
 2 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 120 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C2_mesh}} bw-y
 2 bw-selected 410 bw!
 400 bw@ 2 < 121 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C2_magnets}} bw-y
 2 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & 0 = & 122 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C2_rain}} bw-y
 2 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & & 123 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C2_rainsection}} bw-y
 2 bw-selected 410 bw!
 400 bw@ 2 >= 124 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C2_rim}} bw-y
 2 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 125 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0.5 + {{actor:C2_pv60}} bw-y
 2 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & & 126 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0.5 + {{actor:C2_pvsection}} bw-y
 2 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 127 bw!
 410 bw@ if 403 bw@ if 65 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C2_fill60}} bw-y
 2 bw-selected 410 bw!
 400 bw@ 0 > 128 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C2_seals}} bw-y
 2 bw-selected 410 bw!
 1 129 bw!
 2 bw-selected 410 bw!
 1 130 bw!
 2 bw-selected 410 bw!
 1 131 bw!
 410 bw@ 404 bw@ 0 > & 403 bw@ 410 bw@ & | if .25 else 0 then {{actor:C2_catches}} bw-a
 2 bw-selected 410 bw!
 1 132 bw!
 3 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 133 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C3_screen}} bw-y
 3 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & & 134 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C3_screen_section}} bw-y
 3 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 135 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C3_mesh}} bw-y
 3 bw-selected 410 bw!
 400 bw@ 2 < 136 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C3_magnets}} bw-y
 3 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & 0 = & 137 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C3_rain}} bw-y
 3 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & & 138 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C3_rainsection}} bw-y
 3 bw-selected 410 bw!
 400 bw@ 2 >= 139 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C3_rim}} bw-y
 3 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 140 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0.5 + {{actor:C3_pv60}} bw-y
 3 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & & 141 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0.5 + {{actor:C3_pvsection}} bw-y
 3 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 142 bw!
 410 bw@ if 403 bw@ if 65 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C3_fill60}} bw-y
 3 bw-selected 410 bw!
 400 bw@ 0 > 143 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C3_seals}} bw-y
 3 bw-selected 410 bw!
 1 144 bw!
 3 bw-selected 410 bw!
 1 145 bw!
 3 bw-selected 410 bw!
 1 146 bw!
 410 bw@ 404 bw@ 0 > & 403 bw@ 410 bw@ & | if .25 else 0 then {{actor:C3_catches}} bw-a
 3 bw-selected 410 bw!
 1 147 bw!
 4 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 148 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C4_screen}} bw-y
 4 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & & 149 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C4_screen_section}} bw-y
 4 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 150 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C4_mesh}} bw-y
 4 bw-selected 410 bw!
 400 bw@ 2 < 151 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C4_magnets}} bw-y
 4 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & 0 = & 152 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C4_rain}} bw-y
 4 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & & 153 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C4_rainsection}} bw-y
 4 bw-selected 410 bw!
 400 bw@ 2 >= 154 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C4_rim}} bw-y
 4 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 155 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0.5 + {{actor:C4_pv60}} bw-y
 4 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & & 156 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0.5 + {{actor:C4_pvsection}} bw-y
 4 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 157 bw!
 410 bw@ if 403 bw@ if 65 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C4_fill60}} bw-y
 4 bw-selected 410 bw!
 400 bw@ 0 > 158 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C4_seals}} bw-y
 4 bw-selected 410 bw!
 1 159 bw!
 4 bw-selected 410 bw!
 1 160 bw!
 4 bw-selected 410 bw!
 1 161 bw!
 410 bw@ 404 bw@ 0 > & 403 bw@ 410 bw@ & | if .25 else 0 then {{actor:C4_catches}} bw-a
 4 bw-selected 410 bw!
 1 162 bw!
 5 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 163 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C5_screen}} bw-y
 5 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & & 164 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C5_screen_section}} bw-y
 5 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 165 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C5_mesh}} bw-y
 5 bw-selected 410 bw!
 400 bw@ 2 < 166 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C5_magnets}} bw-y
 5 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & 0 = & 167 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C5_rain}} bw-y
 5 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & & 168 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C5_rainsection}} bw-y
 5 bw-selected 410 bw!
 400 bw@ 2 >= 169 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C5_rim}} bw-y
 5 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 170 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0.5 + {{actor:C5_pv60}} bw-y
 5 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & & 171 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0.5 + {{actor:C5_pvsection}} bw-y
 5 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 172 bw!
 410 bw@ if 403 bw@ if 65 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C5_fill60}} bw-y
 5 bw-selected 410 bw!
 400 bw@ 0 > 173 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C5_seals}} bw-y
 5 bw-selected 410 bw!
 1 174 bw!
 5 bw-selected 410 bw!
 1 175 bw!
 5 bw-selected 410 bw!
 1 176 bw!
 410 bw@ 404 bw@ 0 > & 403 bw@ 410 bw@ & | if .25 else 0 then {{actor:C5_catches}} bw-a
 5 bw-selected 410 bw!
 1 177 bw!
 6 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 178 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C6_screen}} bw-y
 6 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & & 179 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C6_screen_section}} bw-y
 6 bw-selected 410 bw!
 400 bw@ 2 < 472 bw@ 410 bw@ & 0 = & 180 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C6_mesh}} bw-y
 6 bw-selected 410 bw!
 400 bw@ 2 < 181 bw!
 410 bw@ if 403 bw@ if 18 else 0 then 400 bw@ 0 = 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C6_magnets}} bw-y
 6 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & 0 = & 182 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C6_rain}} bw-y
 6 bw-selected 410 bw!
 400 bw@ 1 = 472 bw@ 410 bw@ & & 183 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C6_rainsection}} bw-y
 6 bw-selected 410 bw!
 400 bw@ 2 >= 184 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C6_rim}} bw-y
 6 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 185 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0.5 + {{actor:C6_pv60}} bw-y
 6 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & & 186 bw!
 410 bw@ if 403 bw@ if 85 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0.5 + {{actor:C6_pvsection}} bw-y
 6 bw-selected 410 bw!
 400 bw@ 2 = 472 bw@ 410 bw@ & 0 = & 187 bw!
 410 bw@ if 403 bw@ if 65 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C6_fill60}} bw-y
 6 bw-selected 410 bw!
 400 bw@ 0 > 188 bw!
 410 bw@ if 403 bw@ if 45 else 0 then 400 bw@ 0 > 404 bw@ 2 = & if 90 + then else 0 then 0 + {{actor:C6_seals}} bw-y
 6 bw-selected 410 bw!
 1 189 bw!
 6 bw-selected 410 bw!
 1 190 bw!
 6 bw-selected 410 bw!
 1 191 bw!
 410 bw@ 404 bw@ 0 > & 403 bw@ 410 bw@ & | if .25 else 0 then {{actor:C6_catches}} bw-a
 6 bw-selected 410 bw!
 1 192 bw!
 INDEXOF_DELTA_TIME bw@ 0 max .05 min 475 bw!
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
 470 bw@ 0.025 max 484 bw!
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
 470 bw@ 0.025 max 484 bw!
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
 470 bw@ 0.025 max 484 bw!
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
 403 bw@ if 2 479 bw! 400 bw@ 2 = if 65 else 32 then 480 bw! then 404 bw@ 2 = if 90 480 bw@ + 480 bw! then
 165 485 bw!
 472 bw@ 400 bw@ 2 = & if 478 bw@ 17.5 + 478 bw! 480 bw@ 2 + 480 bw! 155.8 485 bw! then
 470 bw@ 0.035831 max 484 bw!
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
 212 485 bw!
 470 bw@ 0.109501 max 484 bw!
 0 478 bw@ + {{actor:Aim4}} bw-x
 3.5 480 bw@ + {{actor:Aim4}} bw-y
 485 bw@ {{actor:Aim4}} bw-z
 10 476 bw@ * 20.5 477 bw@ * - 484 bw@ * 479 bw@ * 0 + 478 bw@ + {{actor:View4}} bw-x
 10 477 bw@ * 20.5 476 bw@ * + 484 bw@ * 479 bw@ * 3.5 + 480 bw@ + {{actor:View4}} bw-y
 1 484 bw@ * 479 bw@ * 485 bw@ + {{actor:View4}} bw-z
 {{actor:View4}} INDEXOF_CAMSHOT bw! then
 423 bw@ 5 = if
 401 bw@ 0 > if 401 bw@ else 3 then 1 - 43.833333 * -109.583333 + 478 bw!
 1 479 bw! 0 480 bw!
 108.5 485 bw!
 470 bw@ 0.116442 max 484 bw!
 -17.166667 478 bw@ + {{actor:Aim5}} bw-x
 3.9 480 bw@ + {{actor:Aim5}} bw-y
 485 bw@ {{actor:Aim5}} bw-z
 5.166667 476 bw@ * 20.1 477 bw@ * - 484 bw@ * 479 bw@ * -17.166667 + 478 bw@ + {{actor:View5}} bw-x
 5.166667 477 bw@ * 20.1 476 bw@ * + 484 bw@ * 479 bw@ * 3.9 + 480 bw@ + {{actor:View5}} bw-y
 5.5 484 bw@ * 479 bw@ * 485 bw@ + {{actor:View5}} bw-z
 {{actor:View5}} INDEXOF_CAMSHOT bw! then
 423 bw@ 6 = if
 401 bw@ 0 > if 401 bw@ else 3 then 1 - 43.833333 * -109.583333 + 478 bw!
 1 479 bw! 0 480 bw!
 401 bw@ 6 = if 478 bw@ 42.433333 - 478 bw! then
 155.9 485 bw!
 470 bw@ 0.095521 max 484 bw!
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
 470 bw@ 0.025 max 484 bw!
 260 478 bw@ + {{actor:Aim7}} bw-x
 30 480 bw@ + {{actor:Aim7}} bw-y
 485 bw@ {{actor:Aim7}} bw-z
 0 476 bw@ * 570 477 bw@ * - 484 bw@ * 479 bw@ * 260 + 478 bw@ + {{actor:View7}} bw-x
 0 477 bw@ * 570 476 bw@ * + 484 bw@ * 479 bw@ * 30 + 480 bw@ + {{actor:View7}} bw-y
 80 484 bw@ * 479 bw@ * 485 bw@ + {{actor:View7}} bw-z
 {{actor:View7}} INDEXOF_CAMSHOT bw! then
; bw-frame
