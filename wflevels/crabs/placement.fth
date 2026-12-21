\ Three independent patches. Distances in cm until publication.
\ 277..283 placement settings. 284 entry seed, 285/286 requested seed/gap,
\ 287 patch (1..3, 4 done), 288 active mode, 289..291 active counts.
\ 400..471 published triples, 500..571 pending. 480..482 pending counts.
\ 483 attempts, 484 stream, 485..487 candidate, 488 base, 489 radius,
\ 490 capacity, 491 clear, 492..494 attempts by patch.
: area-rand 484 getc 251 * 13849 + 65536 mod dup 484 putc ;
: px 485 getc ; : py 486 getc ;
: box-offset ( cx cy half-width half-depth -- dx dy )
  >r >r py - abs swap px - abs r> - swap r> - ;
: inside-box box-offset max 489 getc + 0 <= ;
: clear-box box-offset 0 max sq swap 0 max sq + 489 getc sq >= ;
: dist-sq ( x y -- d ) py - sq swap px - sq + ;
: inside-circle 489 getc - >r dist-sq r@ sq <= r> 0 >= & ;
: clear-circle 489 getc + sq >r dist-sq r> >= ;
: count-cell 287 getc 479 + ;
: nsites count-cell getc ;
: slot ( index -- base ) 3 * 488 getc + ;
: spaced
  1 491 putc
  nsites 0 > if
    nsites 0 do
      i slot dup getc swap 1 + getc dist-sq
      489 getc 2 * 286 getc + sq < if 0 491 putc then
    loop
  then 491 getc ;
: candidate ( x0 y0 nx ny -- )
  area-rand swap mod >r area-rand swap mod >r
  r> rot + 485 putc r> + 486 putc
  area-rand 65536 / 487 putc ;
: accept-site
  spaced if
    nsites slot >r px r@ putc py r@ 1 + putc 487 getc r> 2 + putc
    nsites 1 + count-cell putc
  then ;
: patch-start ( base radius capacity -- )
  490 putc 489 putc 488 putc 0 count-cell putc
  285 getc 287 getc 997 * + 65536 mod 484 putc ;
: publish-sites
  24 0 do
    i 3 * 500 + >r
    r@ getc 100 / r@ 100 - putc r@ 1 + getc 100 / r@ 99 - putc
    r@ 2 + getc r> 98 - putc
  loop
  3 0 do i 480 + getc i 289 + putc loop
  2 288 putc 1 499 putc ;
: placement-seed
  278 getc if
    284 getc 0 = if random 65535 mod 1 + 284 putc then 284 getc
  else 279 getc then ;
