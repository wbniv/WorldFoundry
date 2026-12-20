"""Small flat-colour Advent surprises, centred in each rotating niche."""
import math


def wreath(g, green, red):
    """Closed evergreen ring around the spin axis, with a red wrap at the foot."""
    # Alternate thick and thin sections to give the foliage a scalloped outline. The old
    # discs were all in one plane and vanished for half of each revolution.
    sections = []
    for i in range(12):
        angle = math.tau * i / 12
        tube = .08 if i % 2 else .10
        section = []
        for j in range(6):
            a = math.tau * j / 6
            radius = .25 + tube * math.cos(a)
            section.append((radius * math.cos(angle), tube * math.sin(a), radius * math.sin(angle)))
        sections.append(section)
    for i, section in enumerate(sections):
        following = sections[(i + 1) % len(sections)]
        colour = red if i in (8, 9) else green
        for j in range(6):
            k = (j + 1) % 6
            g.face([section[j], section[k], following[k], following[j]], colour, snowy=False)


def make(g, n, colour):
    red, gold = colour('#b83d32'), colour('#e2b94e')
    white, green = colour('#f3efe1'), colour('#315d3b')
    brown, blue = colour('#805436'), colour('#5482a7')
    def box(x, y, z, w, d, h, c):
        g.box(x, y, z, w, d, h, c, snowy=False)
    def cone(x, y, z, r, h, c):
        g.cone(x, y, z, r, h, c, n=8, snowy=False)
    def disc(x, z, r, c):
        g.disc(x, -.16, z, r, c, n=12)
    if n == 1:  # candle
        box(0,0,-.35,.26,.26,.60,white); cone(0,0,.25,.13,.25,gold)
    elif n == 2:  # robin
        box(0,0,-.22,.52,.28,.35,brown); disc(0,-.05,.17,red); cone(.2,0,.07,.15,.2,brown)
    elif n == 3:  # holly
        box(0,0,-.10,.7,.12,.18,green); box(0,0,-.32,.17,.12,.65,green)
        for x in (-.1,.1): disc(x,.05,.09,red)
    elif n == 4:  # rocking horse
        box(0,0,-.05,.52,.22,.22,brown); box(.23,0,.05,.15,.2,.28,brown)
        box(0,0,-.30,.66,.18,.08,gold)
        for x in (-.18,.18): box(x,0,-.24,.08,.12,.2,brown)
    elif n == 5:  # mitten
        box(0,0,-.30,.36,.18,.51,red); box(.22,0,-.09,.18,.18,.18,red); box(0,0,-.33,.39,.2,.1,white)
    elif n == 6:  # St Nicholas
        box(0,0,-.36,.36,.25,.46,red); box(0,0,.09,.25,.24,.2,white); cone(0,0,.29,.17,.18,red)
    elif n == 7:  # present
        box(0,0,-.3,.52,.4,.55,red); box(0,-.215,-.3,.08,.03,.55,gold); box(0,0,.25,.58,.43,.08,gold)
    elif n == 8:  # candy cane
        box(-.12,0,-.38,.14,.18,.62,white); box(0,0,.17,.35,.18,.13,white); box(.13,0,.07,.12,.18,.12,red)
        for z in (-.25,-.05,.14): box(-.12,-.105,z,.15,.03,.07,red)
    elif n == 9:  # drum
        box(0,0,-.25,.54,.35,.46,red); box(0,0,-.27,.58,.38,.09,gold); box(0,0,.18,.58,.38,.09,gold)
    elif n == 10:  # bell
        cone(0,0,-.25,.31,.52,gold); box(0,0,-.3,.6,.22,.08,gold); disc(0,-.34,.06,brown)
    elif n == 11:  # snowman
        for z,r in ((-.22,.23),(.12,.16),(.36,.11)): disc(0,z,r,white)
        box(0,-.15,.35,.25,.1,.06,dark(colour))
    elif n == 12:  # star
        pts=[]
        for i in range(10):
            a=math.pi/2+i*math.pi/5; r=.4 if i%2==0 else .17
            pts.append((r*math.cos(a),-.1,r*math.sin(a)))
        g.face(pts,gold,snowy=False,outward=(0,-1,0))
    elif n == 13:  # train
        box(-.06,0,-.20,.57,.3,.3,blue); box(.17,0,.1,.13,.14,.16,brown)
        for x in (-.22,.16): disc(x,-.22,.11,dark(colour))
    elif n == 14:  # music box
        box(0,0,-.28,.54,.38,.47,brown); box(0,0,.16,.57,.4,.1,gold)
    elif n == 15:  # squirrel
        box(-.1,0,-.25,.28,.22,.44,brown); box(.1,0,.1,.22,.2,.2,brown); disc(.25,-.05,.17,brown)
    elif n == 16:  # stocking
        box(-.07,0,-.15,.28,.18,.45,red); box(.08,0,-.35,.45,.18,.20,red); box(-.07,0,.28,.32,.2,.09,white)
    elif n == 17:  # gingerbread house
        box(0,0,-.32,.52,.35,.42,brown); g.gable(0,0,.1,.52,.35,.25,white)
    elif n == 18:  # lantern
        box(0,0,-.28,.36,.28,.46,gold); box(0,-.16,-.20,.24,.03,.30,white); box(0,0,.18,.45,.32,.08,brown)
    elif n == 19:  # skates
        for x in (-.16,.16):
            box(x,0,-.16,.22,.2,.42,white); box(x,0,-.28,.26,.16,.06,blue)
    elif n == 20:  # wreath
        wreath(g, green, red)
    elif n == 21:  # toy soldier
        box(0,0,-.19,.27,.22,.38,red); box(0,0,.19,.21,.2,.16,white); box(0,0,.34,.26,.22,.12,dark(colour))
        for x in (-.08,.08): box(x,0,-.38,.09,.13,.2,dark(colour))
    elif n == 22:  # sleigh
        box(0,0,-.14,.6,.28,.24,red); box(0,0,-.3,.7,.32,.07,gold)
    elif n == 23:  # angel
        cone(0,0,-.36,.25,.55,white); disc(0,.23,.12,white)
        for x in (-.26,.26): disc(x,.06,.14,white)
        box(0,0,.38,.28,.12,.04,gold)
    elif n == 24:  # tree
        for z,r in ((-.35,.35),(-.12,.27),(.08,.2)): cone(0,0,z,r,.4,green)
        disc(0,.42,.08,gold)


def dark(colour):
    return colour('#343b50')
