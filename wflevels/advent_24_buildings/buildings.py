"""Distinctive roof and upper-storey silhouettes for the Advent buildings.

Geometry is added to each building's existing mesh; all measurements stay within its
footprint so the neighbouring houses and the plaque assemblies retain their space.
"""


BANDS_23 = (.27, .755)    # the collars of the lighthouse, inside the two bands its art paints red (they were at .28 and .62: one stood out above its band, one lay on the white)
WINDMILL_HUB_DZ = 1.0     # the windmill's sails hub above the top of its tower (blender_create_advent_24_buildings.py puts the sails platform there)


def dress(g, n, x, y, z, w, d, h, rgb, colour, fitted=None, chimney=2.0, soft=None):
    """soft: the softened outline of the body (fronts.Soft), for what follows a wall; None is a square one."""
    roof = colour('#4a3426')
    snow = colour('#e5e8ec')
    gold = colour('#d5ab4a')
    stone = colour('#aaa9a2')
    dark = colour('#343b50')
    top = z + h
    front = y - d / 2
    if fitted is not None:
        # A fitted front (fronts.py) carries its own roofline; only the chimney of 7 and 24 is added here, as high as that roof needs.
        if n in (1, 7, 24):
            g.box(x + w * .28, y + d * .14, top, .65, .65, fitted, stone)
            g.box(x + w * .28, y + d * .14, top + fitted - .1, .85, .85, .22, snow, snowy=False)    # snowy would pile cones on the cap
        return
    # Frame only the sides and upper edge: the numbered door and swing remain clear.
    post = .075 if soft else 0.0                             # corner posts end where the bevel starts
    if n in (1, 7, 18, 24):
        for side in (-1, 1):
            g.box(x + side * (w/2 - .20 - post), front + .08, z, .26, .20, h, roof, snowy=False)
        g.box(x, front + .08, top - .30, w, .20, .26, roof, snowy=False)
    elif n in (2, 4, 8, 12, 19, 21):
        g.box(x, front + .08, top - .30, w, .20, .24, gold if n == 21 else snow, snowy=False)
    elif n in (3, 10, 11, 13, 16):
        for side in (-1, 1):                    # day 16's corner posts are dark timber in the art
            g.box(x + side * (w/2 - .18 - post), front + .08, z, .22, .20, h, colour('#3a2a1c') if n == 16 else stone, snowy=False)
    if n in (1, 7, 18, 24):
        # Chimney is behind the eave and away from the plaque's swing.
        g.box(x + w * .28, y + d * .14, top, .65, .65, chimney, stone)
        g.box(x + w * .28, y + d * .14, top + chimney - .1, .85, .85, .22, snow, snowy=False)
    elif n in (2, 8, 19):
        # Projecting cornice and columns at the outer edges of the front.
        g.box(x, y - d/2 + .18, top - .35, w, .36, .35, snow)
        for sign in (-1, 1):
            g.box(x + sign * (w/2 - .4), y - d/2 + .13, z, .38, .28, h - .35, snow)
    elif n == 3:
        # Narrow stepped Dutch gable.
        for i in range(3):
            g.box(x, y, top + i * .65, w * (1 - (i + 1) * .18), d * .65, .65, rgb)
    elif n == 4:
        g.box(x, y, top, w * .8, d * .8, .8, dark)
        for dx in (-w*.23, w*.23):
            g.box(x + dx, y, top + .8, .7, .7, .65, stone)
    elif n in (5, 9, 13):
        # Parapet blocks retain a recognizable castle/tower outline.
        g.box(x, y, top, w*.86, d*.86, .65, stone, tex='stone')          # textured: the art's grey stone (a plain colour looked flat beside the textured tower)
        for dx in (-.36, -.12, .12, .36):
            g.box(x + dx*w, y - d*.39, top + .65, w*.14, .45, .7, stone, tex='stone')
    elif n in (6, 15, 22):
        # Low faceted dome, with a lantern at the peak.
        g.box(x, y, top, w*.57, d*.57, .55, stone)
        g.cone(x, y, top + .55, min(w,d)*.30, 2.3, gold if n in (6,22) else dark, n=12, snowy=False)
        g.box(x, y, top + 2.85, .3, .3, .5, gold)
    elif n == 10:
        g.box(x, y - d/2 + .1, top - .4, w*.9, .3, .35, gold)
    elif n == 11:
        for dx in (-1, 1):
            g.box(x + dx*(w/2-.35), y - d/2+.14, z, .3, .3, h, colour('#37583c'))
    elif n == 12:
        g.box(x, y, top, w*.40, d*.65, 1.4, stone)
        g.gable(x, y, top+1.4, w*.40, d*.65, .8, roof)
    elif n == 14:
        for i in range(3):
            g.box(x, y, top + i*1.05, w*(.8-i*.17), d*(.8-i*.17), .6, rgb)
            g.box(x, y, top + .6 + i*1.05, w*(.95-i*.17), d*(.95-i*.17), .22, roof)
    elif n == 16:
        g.box(x+w*.3, y, top, .55, .55, 1.5, stone)
    elif n == 17:
        for dx in (-.35, -.18, 0, .18, .35):
            g.box(x+dx*w, y-d/2+.12, z, .15, .2, h, snow)
    elif n == 21:
        g.box(x, y, top, w*.82, d*.6, 1.0, rgb)
        g.box(x, y-d*.31, top+.7, w*.9, .25, .3, gold)
    elif n == 23:
        for fraction in BANDS_23:
            low, high = (soft.lean(h*fraction + k) if soft else 0.0 for k in (0, .32))
            g.cylinder(x, y, z + h*fraction, w + .03 - 2*low, d + .03 - 2*low, .32, colour('#b33a37'), lean=high - low)
        # No lantern, gallery or roof on top (Will, 2026-12-04: "you could just get rid of the new top, too -- it's already a very tall building"):
        # the art shows only the white tower and its two red bands, and the tower ends flat.
    elif n == 20:
        # The windmill's conical cap (the art: a shingled cone overhanging the tapered stone tower); the sails' hub stands on its front,
        # on a short axle, at WINDMILL_HUB_DZ above the top of the tower (the generator places the sails there).
        cap_r, cap_h, cap_dz = w / 2 + .25, 2.8, -.45
        g.cone(x, y, top + cap_dz, cap_r, cap_h, colour('#6f6258'), n=16, snowy=False, tex='shingle')    # textured: weathered shingles, as the art shows
        surface = cap_r * (1 - (WINDMILL_HUB_DZ - cap_dz) / cap_h)               # the cap's radius at the hub's height
        back, ahead = y - surface + .15, front - .1
        g.box(x, (back + ahead) / 2, top + WINDMILL_HUB_DZ - .11, .22, back - ahead, .22, roof, snowy=False)
