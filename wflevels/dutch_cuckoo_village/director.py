"""Compile the local-time timetable and a periodic camera spline to level zForth."""
from town import BERTHS, BRIDGE, MARKET, SPAN, RAIN_CELL, RAIN_GROUPS, RAIN_TOP, RAIN_TRAVEL, RAIN_WIND, RING_FRAMES, FRIET_OPEN, FRIET_CLOSE, FRY_QUEUE_VIS
import forth
import time_of_day as tod        # forth puts clock_common on the path

# Landing, the fry shop, the coffeeshop, over the west quay, courtyard lane, square, footbridge, boatyard,
# mill panorama and growers' bank. Each knot pairs an eye with its point of interest.
ROUTE = [
    (-2.3,-10.3,6.15,-2.15,-.80,2.25),
    # Low over the canal in front of the fry shop, looking in under its awning through the serving window (Will,
    # 2026-12-06: "we don't see into the fry stall"; open water in front of the front row leaves the camera a clear run).
    (2.49,-3.40,1.55,2.49,-.60,.75),
    # Over the canal, low and close to the coffeeshop's awning, terrace and sign (plan 2026-12-04-dutch-village-coffeeshop).
    (-3.30,-4.10,2.90,-4.05,-1.00,.95),
    (-5.95,-3.65,5.75,-6.55,.75,1.45),
    (-6.48,1.50,4.80,-6.80,4.65,.98),
    (-6.28,3.45,4.55,-3.52,4.65,1.15),
    (-2.15,2.74,3.60,-.12,5.54,.95),
    (1.20,2.74,4.20,3.94,4.28,1.12),
    (7.25,4.26,5.25,7.70,.60,1.15),
    (7.47,-1.32,5.30,9.30,1.30,1.63),
    (12.50,-5.32,8.02,3.65,1.42,1.45),
    (6.30,-12.0,8.30,-.65,.25,2.00),
]
STILL=(-1.6,-17.6,14.6,-.5,-1.65,.85)


def coefficients(leg):
    prev,p,q,following=(ROUTE[(leg+k)%len(ROUTE)] for k in (-1,0,1,2))
    return [((-a+3*b-3*c+d)/2,(2*a-5*b+4*c-d)/2,(-a+c)/2,b)
            for a,b,c,d in zip(prev,p,q,following)]


def write_camera_component(ix,component):
    axis='xyz'[component%3]
    if component<3:
        # Pose the physical camera too: the bungee otherwise cuts straight through
        # the blocks between the landing and a mid-lap start or a clock correction.
        return f'dup {ix["Camera"]} cv-w{axis} {ix["cs_wide"]} cv-w{axis}'
    return f'{ix["LookAt"]} cv-w{axis}'


def camera_words(ix):
    # The eye and target have matching tangents on either side of a knot.
    out=[]
    for i in range(len(ROUTE)):
        out.append(f': quay-leg-{i}')
        for j,co in enumerate(coefficients(i)):
            expr=' cv-u cv@ * '.join([forth.n(co[0])]+[forth.n(term)+' +' for term in co[1:]])
            out.append(f' {expr} {write_camera_component(ix,j)}')
        out.append(';')
    out+=[': quay-camera quay-still if']
    for i,value in enumerate(STILL):
        out.append(f' {value} {write_camera_component(ix,i)}')
    out+=[' else',' cv-mi cv@ 15 cv-mod 60 * cv-sc cv@ + cv-lap cv!',
          ' cv-mi cv@ 15 < if 24 else 8 then cv-hold cv!',
          ' cv-lap cv@ cv-hold cv@ - 0 max 900 cv-hold cv@ - / 4 * cv-frac',
          # Slow the first and last eight percent of each lap down to a stop.
          ' dup .08 < if dup .08 / dup 2 swap - * * else',
          ' dup .92 > if 1 swap - dup .08 / dup 2 swap - * * 1 swap - then then',
          f' {len(ROUTE)} * dup floor cv-k cv! cv-frac cv-u cv!']
    out += [f' cv-k cv@ {i} = if quay-leg-{i} then' for i in range(len(ROUTE))]
    return out+[' then ;']


def rainfall_words(ix):
    # Release each batch at cloud height. Decide its visibility at release time
    # so an entire flight stays continuous through the onset and tail of a shower.
    out = [': quay-rain']
    for speed, period in enumerate((2, 2.5)):
        out.append(f' cv-sc cv@ {period} / cv-frac cv-f cv!')
        for i in range(speed, RAIN_GROUPS, 2):
            actor = ix[f'RainFlight{i:02}']
            phase = (i+.5)/RAIN_GROUPS
            delay = ((i*7)%RAIN_GROUPS)*7.5/(RAIN_GROUPS-1)
            out += [
                f' cv-f cv@ {phase:.6f} + cv-frac cv-u cv!',
                f' cv-s cv@ cv-u cv@ {period} * - dup {delay:.5f} >= swap {90-period-delay:.5f} < &',
                f' if 1 else 0 then {RAIN_CELL+i} cv!',
                f' cv-u cv@ {RAIN_TRAVEL} * dup {RAIN_WIND} * {actor} cv-wx',
                f' {RAIN_TOP} swap - {actor} cv-wz',
            ]
    return out+[' ;']


# Every visibility mailbox of the rain: the gutter runoff, the eight ring frames on the canal and the falling flights.
RAIN_CELLS = (216, *range(217, 217+RING_FRAMES), *range(RAIN_CELL, RAIN_CELL+RAIN_GROUPS))
SKY_CELLS = (284, 285, 286)     # visibility mailboxes of the night, day and twilight domes
# Budget probes (generate.py sets them from DUTCH_SKY_ALL and DUTCH_STILL): draw all three domes all the time, as
# the level first did, and make Still the default camera so runs compare one fixed view.
SKY_ALL = False
STILL_DEFAULT = 0
# Light colours: night base, what day adds on top of it, and the extra warmth at dawn and dusk.
LIGHTS = (('Sun', (.20, .24, .36), (.78, .76, .69), (.14, .04, 0)),
          ('Ambient', (.28, .31, .42), (.64, .63, .62), (.04, .01, 0)))


def sky_words(ix):
    # Same envelope as the German village (cuckoo_village/daynight.py): dawn 05:30-06:30, dusk 17:30-18:30.
    out = [': quay-sky',
           ' cv-look-sod cv-s cv!',
           ' cv-s cv@ 19800 - 3600 / cv-sm 1 cv-s cv@ 63000 - 3600 / cv-sm - * cv-f cv!',   # daylight
           ' cv-f cv@ 1 cv-f cv@ - * 4 * cv-w cv!',                                          # twilight warmth
           f' cv-f cv@ 3051 {ix["DutchSkyDay"]} write-actor-mailbox',
           f' cv-w cv@ .45 * 3051 {ix["DutchSkyWarm"]} write-actor-mailbox']
    out += [f' {night} cv-f cv@ {day-night:.4f} * + cv-w cv@ {warm} * + {cell} {ix[actor]} write-actor-mailbox'
            for actor, night_rgb, day_rgb, warm_rgb in LIGHTS
            for cell, night, day, warm in zip((3048, 3049, 3050), night_rgb, day_rgb, warm_rgb)]
    if SKY_ALL:
        return out + [' ' + ' '.join(f'1 {c} cv!' for c in SKY_CELLS) + ' ;']
    # Only the layers this moment needs (as Lantern Bridge found on cast1, three stacked full-screen domes cost
    # 6 to 7 fps): the day dome by day, the night dome by night, all three only while dawn or dusk crossfades them.
    night, day, warm = SKY_CELLS
    return out + [f' cv-f cv@ .999 < if 1 else 0 then {night} cv!',
                  f' cv-f cv@ .001 > if 1 else 0 then {day} cv!',
                  f' cv-w cv@ .005 > if 1 else 0 then {warm} cv! ;']


def script(ix,fields):
    who=ix['DutchCuckooVillageSettings']
    out=forth.common_words()+[': cv-sgn 1 ;']
    for word,label,default in [('quay-still','Camera motion',STILL_DEFAULT),('quay-lights','Window lights',1),
                               ('quay-wet','Rain',1)]:
        out.append(f': {word} {who} {fields[label]} property@ if else drop {default} then ;')
    out+=tod.choice_word('cv',who,fields[tod.FIELD])+tod.seconds_word('cv','cv-hr cv@ 3600 * cv-tm cv@ +')
    out+=forth.hand_words(ix)+forth.clockwork_words(ix)
    out+=camera_words(ix)
    out+=sky_words(ix)
    out+=rainfall_words(ix)
    x,y,z=BRIDGE
    mx,my=MARKET
    out+=[': quay-crossing',
          ' cv-tm cv@ 4 / cv-sm 1 cv-tm cv@ 16 - 5 / cv-sm - * .216 * cv-th cv!',
          f' cv-th cv@ dup {ix["BridgeLeaf"]} cv-wa {ix["BridgeBeam"]} cv-wa',
          f' cv-th cv@ cv-cos {SPAN} * {y} + {ix["BridgeChains"]} cv-wy',
          f' cv-th cv@ cv-sin {SPAN} * {z} + {ix["BridgeChains"]} cv-wz',
          ' cv-tm cv@ 4 - 12 / cv-sm .92 * cv-tm cv@ 16 - 8 / cv-sm .08 * +',
          ' cv-hr cv@ 2 cv-mod if 1 swap - then',
          f' {BERTHS[1]-BERTHS[0]} * {BERTHS[0]} + dup {ix["BulbBarge"]} cv-wx {ix["Wake"]} cv-wx',
          ' cv-tm cv@ 4 > cv-tm cv@ 24 < & if 1 else 0 then 215 cv!',
          f' cv-o cv@ -.23 * {ix["Hatch"]} cv-wc ;',
          ': quay-market',
          ' cv-sc cv@ 20 - 3 / cv-sm 1 cv-sc cv@ 27 - 5 / cv-sm - * cv-f cv!',
          ' cv-sc cv@ 22 - 2 / cv-sm 1 cv-sc cv@ 27 - 4 / cv-sm - *',
          ' cv-sc cv@ 23 - 4 / cv-sm .5 * 1 swap - * -.035 * cv-th cv!',
          f' cv-th cv@ {ix["Balance"]} cv-wb',
          ' cv-th cv@ cv-sin .45 * cv-bow cv!',
          f' .67 cv-bow cv@ + {ix["CheesePan"]} cv-wz .67 cv-bow cv@ - {ix["WeightPan"]} cv-wz',
          f' cv-f cv@ .30 * {mx-.39} + dup {ix["WeighedWheel"]} cv-wx {ix["MerchantHand"]} cv-wx',
          f' .66 cv-f cv@ .053 cv-bow cv@ + * + dup {ix["WeighedWheel"]} cv-wz .07 + {ix["MerchantHand"]} cv-wz ;',
          ': quay-weather',
          ' cv-mi cv@ 10 cv-mod 60 * cv-sc cv@ + cv-s cv!',
          ' cv-s cv@ 10 / cv-sm 1 cv-s cv@ 80 - 10 / cv-sm - * cv-w cv!',
          # Rain Off (a live setting, read each tick): no falling rain, no rings on the canal and no runoff. With Rain
          # On the words run exactly as they did before the setting existed.
          ' quay-wet if',
          ' cv-s cv@ 120 < if 1 else 0 then 216 cv!',
          ' quay-rain',
          f' cv-sc cv@ cv-frac {RING_FRAMES} * floor cv-i cv!',
          *[f' cv-i cv@ {i} = cv-w cv@ 0 > & if 1 else 0 then {217+i} cv!' for i in range(RING_FRAMES)],
          ' else',
          ' ' + ' '.join(f'0 {c} cv!' for c in RAIN_CELLS),
          ' then',
          f' cv-sc cv@ 2 * cv-frac -.16 * cv-s cv@ 90 - 30 / cv-sm 1.4 * - {ix["Runoff"]} cv-wz',
          f' cv-sc cv@ 12 / cv-sin .13 * {ix["WaterGlints"]} cv-wx',
          ' cv-look-sod 60 / floor cv-s cv!']      # the windows' minute of the day
    for i in range(8):
        out.append(f' cv-sc cv@ 6 / {i*.123} + cv-sin .075 * {ix["Lamplight"+str(i)]} cv-wx')
        stagger=(i*5%8)*7.5
        out.append(f' cv-s cv@ {1050+stagger} >= cv-s cv@ {330+stagger} < + quay-lights & if 1 else 0 then {200+i} cv!')
    # The fry stall keeps Vleminckx's hours: open 11:00, closed 19:00 (20:00 on Thursdays). WALL_DAY counts days from
    # 2000-01-01, a Saturday, so (day + 5) mod 7 is the weekday with Monday 0 and Thursday 3. The doors swing almost half a
    # turn (169.2 degrees) about their hinges, eased over 6 s (0.1 minute), and the queue shows while they are more than half open.
    out+=[' ;',': fry-hours',
          f' INDEXOF_WALL_DAY cv@ 5 + 7 cv-mod 3 = if {FRIET_CLOSE[1]} else {FRIET_CLOSE[0]} then cv-w cv!',
          ' cv-hr cv@ 60 * cv-mi cv@ + cv-sc cv@ 60 / + cv-s cv!',
          f' cv-s cv@ {FRIET_OPEN} - .1 / cv-sm 1 cv-s cv@ cv-w cv@ - .1 / cv-sm - * cv-f cv!',
          f' cv-f cv@ -.47 * {ix["FryDoorL"]} cv-wc',
          f' cv-f cv@ .47 * {ix["FryDoorR"]} cv-wc',
          f' cv-f cv@ .5 > if 1 else 0 then {FRY_QUEUE_VIS} cv! ;',
          ': quay-tick',
          ' INDEXOF_WALL_SECOND cv@ cv-sc cv! INDEXOF_WALL_MINUTE cv@ cv-mi cv! INDEXOF_WALL_HOUR cv@ cv-hr cv!',
          ' cv-mi cv@ 60 * cv-sc cv@ + cv-tm cv!',
          f' cv-tm cv@ 48 / cv-frac {ix["PostMillSails"]} cv-wb',
          f' cv-tm cv@ 72 / .087 + cv-frac {ix["PolderMillSails"]} cv-wb',
          ' cv-hands cv-figs cv-bird quay-crossing quay-market quay-weather quay-sky quay-camera fry-hours ;','quay-tick']
    return '\n'.join(out)+'\n'
