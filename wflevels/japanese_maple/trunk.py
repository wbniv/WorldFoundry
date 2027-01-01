"""Sweep a curved maple trunk and spreading surface roots at fixed vertex indices."""
import math
import random
from mathutils import Vector

# X, Y, height, nominal radius in metres. The main stem turns away from
# the lower fork, then returns towards the crown on a different plane.
STATIONS = (
    (0, 0, 0, .318), (-.016, .008, .105, .254), (-.092, .043, .265, .198),
    (-.149, .108, .46, .171), (-.088, .124, .64, .166),
    (.09, .066, .80, .169), (.285, -.047, .99, .187),
    (.446, -.092, 1.21, .147), (.438, -.041, 1.395, .154),
    (.26, .088, 1.61, .113), (-.047, .199, 1.79, .119),
    (-.226, .16, 2.01, .092), (-.195, .035, 2.235, .094),
    (.04, .09, 2.59, .075), (.11, .06, 2.99, .059),
    (.36, .18, 3.38, .041), (.25, .26, 3.75, .014),
)
# The foliage generator takes its attachment positions from the sweep.
SOCKETS = (0, 3, 5, 6, 10, 12, 13, 14, 15, 16)
# Heading, reach, sideways bend, width. Their bearings also shape the flare.
ROOTS = ((.12,.71,-.12,.115), (.88,.50,.12,.092), (1.95,.59,-.09,.10),
         (2.52,.79,.14,.126), (3.46,.61,-.11,.094), (4.12,.51,.065,.082),
         (5.20,.75,.16,.119), (5.83,.48,-.075,.086))
STEPS = 4
SIDES = 18


def spline(a,b,c,d,t):
    """Catmull-Rom, passing through the sockets at both ends."""
    return b + .5*t*((c-a) + t*((2*a-5*b+4*c-d) + t*(3*(b-c)+d-a)))


def connect(group, start, width, end=None):
    if end is None:
        end = start+width
    for k in range(width):
        i,j = start+k, start+(k+1)%width
        group.faces.append((i,j,end+(k+1)%width,end+k))


def axes(points):
    # Carry the frame forward without letting a change of bend direction
    # flip the ridge running up the stem. Collapsed tips retain the last frame.
    across = Vector((1,0,0))
    tangent = Vector((0,0,1))
    for i in range(len(points)):
        delta = points[min(i+1,len(points)-1)] - points[max(0,i-1)]
        if delta.length > 1e-6:
            tangent = delta.normalized()
        across = (across - tangent*across.dot(tangent)).normalized()
        yield across, tangent.cross(across)


def sweep(group, ages, rng, garden=False, seed=42):
    path = [Vector(row) for row in STATIONS]
    if seed!=42:
        # Alter the leader before sampling sockets. The root flare stays fixed.
        form = random.Random(seed)
        lean, twist = form.uniform(-.35,.35), form.uniform(.6,1.15)
        for point in path:
            t = max(0,(point.z-.265)/(3.75-.265))
            point.x += lean*t + .19*math.sin(math.tau*t)*twist
            point.y += .28*(1-math.cos(math.tau*t))*twist - .22*t
    rings = []
    for i in range(len(path)-1):
        for j in range(STEPS):
            rings.append(spline(path[max(0,i-1)],path[i],path[i+1],
                                path[min(i+2,len(path)-1)],j/STEPS))
    rings.append(path[-1])

    centres, frames = [], []
    # Extend the leader first. Older wood thickens and develops a stronger
    # sweep. Keep the young stem slender and the root centre fixed.
    heights = (0.435, 1.17, 2.64, 3.75, 3.75, 3.75)
    for age,height in zip(ages,heights,strict=True):
        bend = .29 + .71*min(1,age/60)**.74
        tip = next(i for i,p in enumerate(rings) if p.z >= height)
        a,b = rings[tip-1:tip+1]
        end = a.lerp(b,(height-a.z)/(b.z-a.z))
        line = [Vector((p.x*bend,p.y*bend,p.z)) for p in rings[:tip]+[end]*(len(rings)-tip)]
        centres.append(line)
        frames.append(list(axes(line)))

    # A sparse field of bark tones interpolates lengthwise along each ridge.
    grain = [[rng.uniform(.88,1.10) for k in range(SIDES)] for j in range(11)]
    # Sample the same rings and transport frames for both views. The wider
    # garden view needs fewer points between sockets and around each ring.
    stride = 2 if garden else 1
    width = SIDES//stride
    for i,(_,_,z,r) in enumerate(rings):
        if i%stride:
            continue
        start = len(group.shades)
        for k in range(0,SIDES,stride):
            angle = math.tau*k/SIDES
            ridge = .091*math.cos(4*angle-2.8*z) + .057*math.sin(7*angle+2.3*z)
            # Local swelling on the outside of the low fork and next elbow.
            for h,direction in ((.94,3.32),(1.38,-.36),(1.77,1.72)):
                ridge += .18*math.exp(-((z-h)/.15)**2 - 3*(1-math.cos(angle-direction)))
            flare = sum(.29*math.exp(-24*(1-math.cos(angle-a))) for a,*_ in ROOTS)
            points = []
            for j,age in enumerate(ages):
                u,v = frames[j][i]
                normal = u*math.cos(angle)+v*math.sin(angle)
                maturity = (age/120)**.64
                thickness = (.072+.928*maturity)*min(1,max(0,(heights[j]-z)/.21))
                if i == len(rings)-1 and age >= 60:
                    thickness = .072+.928*maturity
                relief = 1 + maturity*(ridge+flare*math.exp(-z/.15))
                # Keep the first ring just beneath the grid, even on a slope.
                if i == 0:
                    normal.z = -.10
                points.append(centres[j][i]+normal*r*thickness*relief)
            g = 10*i/(len(rings)-1)
            row = min(9,int(g))
            shade = grain[row][k]*(1-(g-row))+grain[row+1][k]*(g-row)
            shade *= .70 + .22*normal.z - .15*normal.x - .16*normal.y + ridge
            group.vertex(points,tuple(shade*c for c in (.58,.455,.363)))
        if i:
            connect(group,start-width,width)
    roots(group,ages, garden)
    return [[line[index*STEPS] for line in centres] for index in SOCKETS]


def bough(group,stem,vector,born,ages,rng,edge,bend):
    """Arch a lower bough, leaving a ring for the next segment to share."""
    first = edge is None
    growth = [min(1,max(0,(age-born)/18)) for age in ages]
    arch = Vector((0,0,.126 if first else -.052))
    arch += Vector((-vector.y,vector.x,0)).normalized()*bend
    tones = [rng.uniform(.84,1.06) for _ in range(8)]
    for step in range(0 if first else 1,7):
        t = step/6
        start = len(group.shades)
        centre = vector*t + arch*(4*t*(1-t))
        tangent = (vector + arch*(4-8*t)).normalized()
        across = Vector((-vector.y,vector.x,0)).normalized()
        normal = tangent.cross(across).normalized()
        across = normal.cross(tangent)
        if first:
            radius = (.124-.039*t)*(1+.22*math.exp(-((t-.23)/.16)**2))
        else:
            radius = .085-.037*t
        for k in range(8):
            a = math.tau*k/8
            n = across*math.cos(a)+normal*math.sin(a)
            shade = (.70+.22*n.z-.12*n.x-.1*n.y)*tones[k]
            points = [p+(centre+n*radius*(.18+.82*(age/120)**.65))*f
                      for p,f,age in zip(stem,growth,ages,strict=True)]
            group.vertex(points,tuple(shade*c for c in (.58,.455,.363)))
        if edge is not None:
            connect(group,edge,8,start)
        edge = start
    return [p+vector*f for p,f in zip(stem,growth,strict=True)],edge


def roots(group,ages,garden=False):
    # Each buttress starts inside the swollen base, sweeps sideways and
    # sinks below the floor. Precompute the same rings at every growth age.
    sides,steps = (5,3) if garden else (10,9)
    for a,reach,bend,width in ROOTS:
        out = Vector((math.cos(a), math.sin(a),0))
        side = Vector((-out.y,out.x,0))
        for i in range(steps+1):
            t = i/steps
            start = len(group.shades)
            for k in range(sides):
                angle = math.tau*k/sides
                x = .08 + (reach-.08)*t
                y = bend*math.sin(4*t)*t + width*(1-t)**.82*math.cos(angle)
                z = .215*(1-t)**2 - .041*t + width*1.03*(1-t)*math.sin(angle)
                points = []
                for age in ages:
                    spread = .09+.91*(age/120)**.62
                    points.append((out*x+side*y+Vector((0,0,z)))*spread)
                shade = .53+.32*math.sin(angle)-.08*side.y*math.cos(angle)
                group.vertex(points,tuple(shade*c for c in (.58,.455,.363)))
            if i:
                connect(group,start-sides,sides)
