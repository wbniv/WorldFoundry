"""Make matching poses of one Acer palmatum. Distances are in metres."""
import math
import random
from mathutils import Vector

AGES = (0, 10, 30, 60, 90, 120)
Z = Vector((0, 0, 1))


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


def generate():
    rng = random.Random(42)
    groups = {}
    origin = [Vector((0, 0, 0)) for t in AGES]

    def limb(group, parent, vector, radius, end_radius, born, duration, sides=5):
        # A segment starts at its parent's moving endpoint, at every sample.
        across = vector.orthogonal().normalized()
        normal = vector.normalized().cross(across)
        length = [ramp((t-born)/duration) for t in AGES]
        tip = [p + vector * f for p, f in zip(parent, length)]
        start = len(group.shades)
        for k in range(sides):
            a = math.tau*k/sides
            n = across*math.cos(a) + normal*math.sin(a)
            shade = (.70 + .22*n.z - .12*n.x - .1*n.y) * rng.uniform(.84, 1.06)
            rgb = tuple(v*shade for v in (.63, .415, .265))
            for path, r in ((parent, radius), (tip, end_radius)):
                # Extend wood into the next segment to close the outer elbow.
                overlap = vector.normalized() * r * (.38 if path is tip else -.38)
                points = [p+(n*r+overlap)*f*(.3+.7*(t/120)**.65) for p, f, t in zip(path, length, AGES)]
                group.vertex(points, rgb)
            i, j = start + 2*k, start + 2*((k+1) % sides)
            group.faces.append((i, j, j+1, i+1))
        return tip

    def spray(group, root, d, born, index):
        # Each card carries a lateral shoot. The base follows its parent twig.
        # Turn neighbouring cards around the shoot to preserve depth in orbit.
        span = unit(d+math.pi/2)
        axis = (unit(d)*.78 + Z*(.67 if index%2 else -.56)).normalized()
        length = .39 + .06*math.cos(d*4)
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

    trunk = groups['WoodTrunk'] = Group()
    nodes = [origin]
    path = [(0,0,0),(.03,0,.48),(.27,.04,.96),(.35,.12,1.38),(.08,.08,1.8),
            (-.13,.12,2.25),(.04,.09,2.59),(.11,.06,2.99),(.36,.18,3.38),(.25,.26,3.75)]
    for i,(a,b) in enumerate(zip(path,path[1:])):
        nodes.append(limb(trunk,nodes[-1],Vector(b)-Vector(a),.164-.016*i,
                          .153-.016*i,-12+i*6,20,12))
    for i in range(10):
        limb(trunk,origin,unit(i*2.4)*rng.uniform(.4,.69)-Z*.011,.11,.008,-8,55,8)

    # Low sweeping boughs, then successively shorter groups higher up.
    for i,(node,azimuth,reach,lift) in enumerate([
            (3,3.32,2.12,.36),(3,-.36,1.65,.71),(4,1.72,1.54,.68),
            (5,-1.85,1.51,.57),(5,2.7,1.80,.67),(6,.5,1.77,.52),
            (6,-.71,1.45,.64),(7,2.01,1.23,.57),(7,3.63,1.45,.51),
            (8,-.63,.87,.32),(9,1.2,.61,.14)]):
        wood = groups[f'Wood{i}'] = Group()
        leaves = groups[f'Foliage{i}'] = Group()
        sprays = groups[f'FoliageSpray{i}'] = Group()
        born = i*4+2
        if i==0:
            for j in range(3):
                pair(leaves,nodes[1],j*2.4,-24+j*4)
        stem = nodes[node]
        for j in range(4):
            angle = azimuth+rng.uniform(-.23,.23)
            v = unit(angle)*reach*.25 + Z*lift*(.52,.36,.24,-.12)[j]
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
                        twig = limb(wood,twig,v*.25,.0055,.003,t+m*2,14,3)
                        if m in (0,2,3):
                            spray(sprays,twig,direction+m*.85-.9,t+m*2,m+k)
                        if m in (1,3):
                            pair(leaves,twig,d+m*1.57+rng.uniform(-.4,.4),t+m*2)
    return groups
