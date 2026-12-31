"""Make matching poses of one Acer palmatum. Distances are in metres."""
import math
import random
from mathutils import Vector

import trunk

AGES = (0, 10, 30, 60, 90, 120)
Z = Vector((0, 0, 1))
# Both garden scenes use the same visibility channels. Only one card set is active.
GARDEN = {'GardenWood': 103, 'GardenLeaves': 104, 'GardenSprays': 105,
          'GardenTips': 109, 'TrimTips': 131, 'TrimSprays': 132}
# Coordinates in the 256 px shoot texture, measured from the top left.
# Leave a filtering margin around the silhouette and keep the root at (128,256).
TRIM = ((30, 256), (226, 256), (256, 20), (0, 20))



def unit(angle):
    return Vector((math.cos(angle), math.sin(angle), 0))


def ramp(x):
    return min(1., max(0., x))


class Group:
    def __init__(self):
        self.pose = [[] for _ in AGES]
        self.faces = []
        self.shades = []
        self.uv = []

    def vertex(self, points, rgb):
        for dst, point in zip(self.pose, points, strict=True):
            dst.append(point)
        self.shades.append(rgb)

    def wind(self):
        for p in self.pose[-1]:
            # Same displacement at each join, including across separate actors.
            yield p + Vector((.053, .014, -.008)) * (p.z / 4)**2 * (1 + .22 * p.x)


def trimmed_cards(source):
    """Restrict each quad to a trapezoid in the same texture and pose planes."""
    result = Group()
    for face in source.faces:
        a, b, _, d = face
        for x, y in TRIM:
            u, v = x/256, y/256
            result.uv.append((u, v))
            result.vertex([pose[a] + (pose[b]-pose[a])*u + (pose[d]-pose[a])*(1-v)
                           for pose in source.pose], source.shades[a])
        result.faces.append(face)
    return result


def generate(garden=False):
    """Sample the same tree at either detail level, including the same RNG draws."""
    rng = random.Random(42)
    groups = {}

    def limb(group, parent, vector, radius, end_radius, born, duration, sides=5):
        # A segment starts at its parent's moving endpoint, at every sample.
        across = vector.orthogonal().normalized()
        normal = vector.normalized().cross(across)
        length = [ramp((t-born)/duration) for t in AGES]
        tip = [p + vector * f for p, f in zip(parent, length)]
        grain = [rng.uniform(.84, 1.06) for _ in range(sides)]
        if group is None:
            return tip
        if garden:
            sides = 4 if sides==8 else 3
        start = len(group.shades)
        for k in range(sides):
            a = math.tau*k/sides
            n = across*math.cos(a) + normal*math.sin(a)
            shade = (.70 + .22*n.z - .12*n.x - .1*n.y) * grain[k]
            rgb = tuple(v*shade for v in (.63, .415, .265))
            for path, r in ((parent, radius), (tip, end_radius)):
                # Extend wood into the next segment to close the outer elbow.
                overlap = vector.normalized() * r * (.38 if path is tip else -.38)
                points = [p+(n*r+overlap)*f*(.3+.7*(t/120)**.65) for p, f, t in zip(path, length, AGES)]
                group.vertex(points, rgb)
            i, j = start + 2*k, start + 2*((k+1) % sides)
            group.faces.append((i, j, j+1, i+1))
        return tip

    def fine_twig(group,root,tip):
        # The tiny final four lengths are collinear. Their endpoint still
        # follows all four growth stages, even on this single tapered face.
        start = len(group.shades)
        for sign in (-1,1):
            group.vertex([p+Z*(sign*.025*(q-p).length) for p,q in zip(root,tip)],
                         (.39,.25,.16))
        group.vertex(tip,(.54,.32,.18))
        group.faces.append((start,start+1,start+2))

    def spray(group, root, d, born, index):
        # Each card carries a lateral shoot. The base follows its parent twig.
        # Turn neighbouring cards around the shoot to preserve depth in orbit.
        span = unit(d+math.pi/2)
        axis = (unit(d)*.78 + Z*(.67 if index%2 else -.56)).normalized()
        length = (.39 + .06*math.cos(d*4)) * (1.16 if garden else 1)
        b = .91+.09*math.sin(d*11)
        start = len(group.shades)
        for u,v in [(0,0),(1,0),(1,1),(0,1)]:
            points = []
            for t,p in zip(AGES,root):
                f = ramp((t-born)/25)
                points.append(p+(axis*v+span*((u-.5)*f))*length*f)
            group.vertex(points,(b,b,.92*b))
            group.uv.append((u,1-v))
        group.faces.append((start,start+1,start+2,start+3))

    def pair(group, root, angle, born):
        for side in (0, math.pi):
            direction = unit(angle+side)
            across = unit(angle+side+math.pi/2)
            axis = (direction+Z*rng.uniform(-.95,.42)).normalized()
            normal = axis.cross(across)
            width = rng.uniform(.071,.10)
            stalk = rng.uniform(.03,.04)
            brightness = rng.uniform(.58,1)
            hue = rng.uniform(.72,1)
            if group is None:
                continue
            def shade(light):
                return tuple(light*brightness*v for v in (hue,1,.72))
            size = [ramp((t-born)/32) for t in AGES]
            base = [p+(direction+Z*.28)*stalk*min(1,f*1.35) for f,p in zip(size,root)]
            start = len(group.shades)
            for path in (root,base):
                for sign in (-1,1):
                    group.vertex([p+across*(sign*.0014*f) for p,f in zip(path,size)],shade(.76))
            group.faces.append((start,start+1,start+3,start+2))
            hub = start+4
            group.vertex(base,shade(.64))
            # Seven veins with a deep sinus between neighbouring tips.
            for k in range(-7,8):
                a = k*.282
                r = width*(.65-.008*k*k)*(.39 if k%2 else 1)
                lateral, forward = math.sin(a)*r, math.cos(a)*r
                coords = []
                for p,f in zip(base,size):
                    spread = .25+.75*f
                    lift = abs(lateral)*(1-spread) - .09*forward
                    coords.append(p+(axis*forward+across*lateral*spread+normal*lift)*f)
                group.vertex(coords,shade(.82 if k%2 else 1))
                if k>-7:
                    group.faces.append((hub,hub+7+k,hub+8+k))

    trunk_mesh = Group()
    nodes = trunk.sweep(trunk_mesh, AGES, rng, garden)
    if garden:
        # Merge by material and visibility so the pond has four tree actors.
        wood = groups['GardenWood'] = trunk_mesh
        leaves = groups['GardenLeaves'] = Group()
        tips = groups['GardenTips'] = Group()
        sprays = groups['GardenSprays'] = Group()
    else:
        groups['WoodTrunk'] = trunk_mesh

    # Low sweeping boughs, then successively shorter groups higher up.
    for i,(node,azimuth,reach,lift) in enumerate([
            (3,3.32,2.12,.76),(3,-.36,1.65,1.08),(4,1.72,1.54,.68),
            (5,-1.85,1.51,.57),(5,2.7,1.80,.67),(6,.5,1.77,.52),
            (6,-.71,1.45,.64),(7,2.01,1.23,.57),(7,3.63,1.45,.51),
            (8,-.63,.87,.32),(9,1.2,.61,.14)]):
        if not garden:
            wood = groups[f'Wood{i}'] = Group()
            leaves = groups[f'Foliage{i}'] = Group()
            sprays = groups[f'FoliageSpray{i}'] = Group()
        born = i*4+2
        if i==0:
            for j in range(3):
                pair(leaves,nodes[1],j*2.4,-24+j*4)
        stem = nodes[node]
        edge = None
        for j in range(4):
            angle = azimuth+rng.uniform(-.23,.23)
            v = unit(angle)*reach*.25 + Z*lift*(.52,.36,.24,-.12)[j]
            if i<3 and j<2:
                stem,edge = trunk.bough(wood,stem,v,born+j*5,AGES,rng,edge,
                                        .08 if i%2 else -.08)
            else:
                stem = limb(wood,stem,v,.076-.016*j,.06-.016*j,born+j*5,18,8)
            if j==0:
                pair(leaves,stem,angle,born)
            for side in (-1,1):
                d = angle+side*rng.uniform(.57,1.35)
                fork_time = born+5*j+4
                fork = limb(wood,stem,unit(d)*rng.uniform(.24,.49)+Z*rng.uniform(.06,.28),
                            .021,.009,fork_time,18)
                for k in range(5):
                    t = fork_time+k*2+5
                    direction = d+(k-2)*.71
                    v = unit(direction)*rng.uniform(.18,.39)+Z*rng.uniform(-.13,.24)
                    twig = fork
                    for m in range(4):
                        twig = limb(None if garden else wood,twig,v*.25,.0055,.003,t+m*2,14,3)
                        if m in (0,3) or (m==2 and not garden):
                            cards = tips if garden and m==3 else sprays
                            spray(cards,twig,direction+m*.85-.9,t+m*2,m+k)
                        if m in (1,3):
                            pair(None if garden else leaves,twig,d+m*1.57+rng.uniform(-.4,.4),t+m*2)
                    if garden:
                        fine_twig(wood,fork,twig)
    if garden:
        groups['TrimTips'] = trimmed_cards(tips)
        groups['TrimSprays'] = trimmed_cards(sprays)
    return groups
