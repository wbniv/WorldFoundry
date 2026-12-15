"""Generate content-only Forth consumers for every BalconySettings inspection field."""
import math
import model
import inspection
CELLS={'Configuration':400,'Carrier':401,'View':402,'Presentation':403,'Handling':404,'Labels':405,'Solar enabled':406,'Battery loads':407,'Reset view':408}
def n(x):return f'{x:.6f}'.rstrip('0').rstrip('.') or '0'
def actor(name):return '{{actor:'+name+'}}'
def director(parts,fields):
 lines=['\\ Independent screen and insert seats; dimensions from window-spec.json.',
 ': bw@ read-mailbox ; : bw! write-mailbox ;',
 ': bw-x INDEXOF_X_POS swap write-actor-mailbox ; : bw-y INDEXOF_Y_POS swap write-actor-mailbox ;',
 ': bw-z INDEXOF_Z_POS swap write-actor-mailbox ; : bw-a INDEXOF_ROTATION_A swap write-actor-mailbox ;',
 ': bw-b INDEXOF_ROTATION_B swap write-actor-mailbox ; : bw-c INDEXOF_ROTATION_C swap write-actor-mailbox ;',
 ': bw-toward 475 bw@ * >r over - dup 0 < if r> negate max else r> min then + ;',
 ': bw-selected 401 bw@ dup 0 = swap rot = | ;',
 ': bw-wrap dup 0 < if 1 + then dup 1 >= if 1 - then ;',
 ': bw-sin bw-wrap dup .5 > if .5 - -1 else 1 then >r 2 * dup 1 swap - * dup 16 * swap 4 * 5 swap - / r> * ;',
 ': bw-cos .25 + bw-sin ;',
 ': bw-settings']
 for key,cell in CELLS.items():lines.append(f' {actor("WindowOptions")} {fields[key]} property@ if {cell} bw! else drop then')
 lines+=[' 408 bw@ if 0 438 bw! 0 400 bw! 0 402 bw! 0 403 bw! 0 404 bw! then ;',': bw-frame bw-settings',
 ' INDEXOF_DELTA_TIME bw@ 0 max .05 min 475 bw!',
 ' 400 bw@ 401 bw@ 4 * + 402 bw@ 28 * + 403 bw@ 224 * + 404 bw@ 448 * + 405 bw@ 1344 * + 406 bw@ 2688 * + 407 bw@ 5376 * + 408 bw@ 10752 * + dup 461 bw@ <> if 0 438 bw! then 461 bw!',
 ' 473 bw@ 0 = if 1 470 bw! 1 473 bw! then',
 ' INDEXOF_HARDWARE_JOYSTICK1_RAW bw@ dup 1 & if drop 0 then 450 bw! 450 bw@ dup 451 bw@ & - 452 bw!',
 ' 452 bw@ 510 & if 438 bw@ 0 = if 400 bw@ 430 bw! 401 bw@ 431 bw! 402 bw@ 432 bw! 403 bw@ 433 bw! 404 bw@ 434 bw! 405 bw@ 435 bw! 406 bw@ 436 bw! 407 bw@ 437 bw! then 1 438 bw! then',
 ' 438 bw@ if',
 ' 452 bw@ 2 & if 430 bw@ 1 + 3 mod 430 bw! 0 434 bw! then',
 ' 452 bw@ 4 & if 432 bw@ 1 + 8 mod 432 bw! then',
 ' 452 bw@ 8 & if 433 bw@ 0 = 433 bw! 0 434 bw! then',
 ' 452 bw@ 16 & if 434 bw@ 1 + 5 mod 434 bw! 0 433 bw! then',
 ' 452 bw@ 32 & if 431 bw@ 1 + 7 mod 431 bw! 0 434 bw! then',
 ' 452 bw@ 64 & if 435 bw@ 0 = 435 bw! then',
 ' 452 bw@ 128 & if 436 bw@ 0 = 436 bw! then',
 ' 452 bw@ 256 & if 437 bw@ 0 = 437 bw! then',
 ' 430 bw@ 400 bw! 431 bw@ 401 bw! 432 bw@ 402 bw! 433 bw@ 403 bw! 434 bw@ 404 bw! 435 bw@ 405 bw! 436 bw@ 406 bw! 437 bw@ 407 bw! then',
 ' 450 bw@ 451 bw!',
 ' 404 bw@ 0 > if 0 403 bw! 0 406 bw! then',
 ' 400 bw@ 0 = if 18 else 8 then 576 bw!',
 ' 400 bw@ 0 = if 404 bw@ 0 > 487 bw@ .001 > | 486 bw@ .001 > | if 574 bw@ '+n(model.I['screen_tilt_degrees'])+' 18 bw-toward 574 bw! else 574 bw@ 0 18 bw-toward 574 bw! then else 0 574 bw! then',
 ' 400 bw@ 0 > 574 bw@ '+n(model.I['screen_tilt_degrees']-.001)+' >= | 577 bw!',
 ' 404 bw@ 3 = if 577 bw@ if 486 bw@ 576 bw@ 20 bw-toward 486 bw! then 486 bw@ 576 bw@ .001 - >= if 487 bw@ 300 300 bw-toward 487 bw! then else 487 bw@ 0 300 bw-toward 487 bw! 487 bw@ .001 <= if 486 bw@ 404 bw@ 2 = 577 bw@ & if 576 bw@ else 0 then 20 bw-toward 486 bw! then then',
 ' 404 bw@ 0 > 486 bw@ .001 > | 487 bw@ .001 > | 574 bw@ .001 > | 488 bw!',
 ' 574 bw@ 360 / bw-sin 578 bw! 574 bw@ 360 / bw-cos 579 bw!',
 ' 404 bw@ 489 bw! 404 bw@ 0 = 488 bw@ & if 4 489 bw! then',
 ' 405 bw@ 300 bw!',
 ' 406 bw@ 400 bw@ 2 = & dup 301 bw! 0 = 302 bw! 407 bw@ 303 bw!',
 ' 402 bw@ 422 bw@ <> if 402 bw@ 421 bw! 402 bw@ 422 bw! then']
 for i in range(6):lines.append(f' 401 bw@ {i+1} = {304+i} bw!')
 for p in parts:
  kind=p['kind'];i=p['carrier'];ref=actor(p['name'])
  if i<0:
   if kind=='frame':lines.append(f' 472 bw@ 0 = {p["visibility"]} bw!')
   continue
  lines.append(f' {i+1} bw-selected 410 bw!')
  if kind in ('screen','mesh','magnet'):cond='400 bw@ 2 <'
  elif kind=='screensection':cond='400 bw@ 2 < 472 bw@ 410 bw@ & &'
  elif kind=='rainstrike':cond='400 bw@ 1 ='
  elif kind=='pvstrike':cond='400 bw@ 2 ='
  elif kind=='raincaps':cond='400 bw@ 1 ='
  elif kind=='rain':cond='400 bw@ 1 = 472 bw@ 410 bw@ & 0 = &'
  elif kind=='rainsection':cond='400 bw@ 1 = 472 bw@ 410 bw@ & &'
  elif kind=='pvsection':cond='400 bw@ 2 = 472 bw@ 410 bw@ & &'
  elif kind=='seal':cond='400 bw@ 0 >'
  elif kind=='rimadapter':cond='400 bw@ 2 >='
  elif kind in ('screenlock','screenbase'):cond='400 bw@ 2 <'
  elif kind=='rim':cond='400 bw@ 2 >='
  elif kind in ('filler60','pv60'):cond='400 bw@ 2 ='
  else:cond='1'
  if kind in ('screen','mesh','filler60','pv60'):cond+=' 472 bw@ 410 bw@ & 0 = &'
  lines.append(f' {cond} {p["visibility"]} bw!')
  baseY=p['origin'][1]*model.SCALE
  if model.explode_mm(kind):
   moving='400 bw@ 0 =' if kind in ('screen','screensection','mesh','magnet') else '400 bw@ 0 >'
   lines.append(f' 410 bw@ if 403 bw@ if {n(model.explode_mm(kind)*model.SCALE)} else 0 then {moving} if 487 bw@ {n(model.SCALE)} * + then else 0 then {n(baseY)} + {ref} bw-y')
   lines.append(f' 410 bw@ {moving} & if 486 bw@ {n(model.SCALE)} * else 0 then {n(p["origin"][2]*model.SCALE)} + {ref} bw-z')
  if kind in ('screen','screensection','mesh','magnet'):lines.append(f' 410 bw@ if 574 bw@ -360 / else 0 then {ref} bw-a')
  if kind in ('catch','catchpad','screenlock'):
   active='400 bw@ 0 =' if kind=='screenlock' else '400 bw@ 0 >'
   lines.append(f' 410 bw@ 488 bw@ & {active} & if .25 else 0 then {ref} bw-b')
 # Camera navigation remains level content; physical geometry is never scaled.
 lines += [
 ' 450 bw@ 512 & if 481 bw@ 475 bw@ + 481 bw! 481 bw@ .6 >= 482 bw@ 0 = & if 472 bw@ 0 = 472 bw! 1 482 bw! then else 481 bw@ 0 > 482 bw@ 0 = & if 1 470 bw! 0 471 bw! then 0 481 bw! 0 482 bw! then',
 ' 402 bw@ 474 bw@ <> if 1 470 bw! 0 471 bw! then 402 bw@ 474 bw!',
 ' 450 bw@ 2048 & if 470 bw@ dup 475 bw@ 1.5 * * - .025 max 470 bw! then',
 ' 450 bw@ 4096 & if 470 bw@ dup 475 bw@ 1.5 * * + 3 min 470 bw! then',
 ' 450 bw@ 8192 & if 471 bw@ 475 bw@ .12 * + bw-wrap 471 bw! then',
 ' 450 bw@ 16384 & if 471 bw@ 475 bw@ .12 * - bw-wrap 471 bw! then',
 ' 471 bw@ bw-cos 476 bw! 471 bw@ bw-sin 477 bw!',
 ' 402 bw@ 0 max 7 min 423 bw!']
 for i,(cam,target) in enumerate(model.VIEWPOSES):
  lines.append(f' 423 bw@ {i} = if')
  if i in (3,4,5,6):
   lines.append(f' 401 bw@ 0 > if 401 bw@ else 3 then 1 - {n(model.PITCH*model.SCALE)} * {n((25+model.PITCH/2-model.W/2)*model.SCALE)} + 478 bw!')
  else:lines.append(' 0 478 bw!')
  lines.append(' 1 479 bw! 0 480 bw!')
  if i==3:
   lines.append(f' 403 bw@ if 2 479 bw! 400 bw@ 2 = if {n(650*model.SCALE)} else {n(320*model.SCALE)} then 480 bw! then 487 bw@ {n(model.SCALE)} * 480 bw@ + 480 bw!')
  if i==4:
   lines.append(f' 400 bw@ 0 = if 478 bw@ {n(20*model.SCALE)} - 478 bw! {n(9*model.SCALE)} 480 bw! then')
  if i==3:lines.append(' 404 bw@ 0 > if 1.6 479 bw! then')
  if i==6:lines.append(f' 401 bw@ 6 = if 478 bw@ {n(2*target[0]*model.SPEC["world_units_per_metre"])} - 478 bw! then')
  units=model.SPEC['world_units_per_metre']
  ref=actor('View'+str(i));aim=actor('Aim'+str(i));dx=(cam[0]-target[0])*units;dy=(cam[1]-target[1])*units;dz=(cam[2]-target[2])*units
  lines.append(f' {n(target[2]*units)} 485 bw!')
  if i==4:lines.append(f' 400 bw@ 0 = if {n((1050+model.H-19)*model.SCALE)} 485 bw! {n(-16*model.SCALE)} 480 bw! then')
  if i==6:
   lines.append(f' 400 bw@ 0 = if 3 1 579 bw@ - * 484 578 bw@ * + 487 bw@ + {n(model.SCALE)} * 480 bw@ + 480 bw! 3 578 bw@ * 484 579 bw@ 1 - * + 486 bw@ + {n(model.SCALE)} * 485 bw@ + 485 bw! then')
  if i==3:
   lines.append(f' 472 bw@ 400 bw@ 2 = & if 478 bw@ {n(175*model.SCALE)} + 478 bw! 480 bw@ {n(20*model.SCALE)} + 480 bw! {n(1558*model.SCALE)} 485 bw! then')
  if i==3:lines.append(f' 485 bw@ 486 bw@ {n(model.SCALE)} * + 485 bw!')
  closest=max(.025,.025/math.dist(cam,target))
  lines.append(f' 470 bw@ {n(closest)} max 484 bw! {n(math.dist(cam,target)*units)} 484 bw@ * 479 bw@ * 568 bw!')
  lines += [f' {n(target[0]*units)} 478 bw@ + {aim} bw-x',f' {n(target[1]*units)} 480 bw@ + {aim} bw-y',f' 485 bw@ {aim} bw-z',
   f' {n(dx)} 476 bw@ * {n(dy)} 477 bw@ * - 484 bw@ * 479 bw@ * {n(target[0]*units)} + 478 bw@ + {ref} bw-x',
   f' {n(dx)} 477 bw@ * {n(dy)} 476 bw@ * + 484 bw@ * 479 bw@ * {n(target[1]*units)} + 480 bw@ + {ref} bw-y',
   f' {n(dz)} 484 bw@ * 479 bw@ * 485 bw@ + {ref} bw-z',
   f' {ref} INDEXOF_CAMSHOT bw! then']
 lines+=inspection.runtime(actor,n)
 lines+=['; bw-frame']
 return '\n'.join(lines)
