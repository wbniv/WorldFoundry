"""Midnight Painters layout in metres. +Y goes up the plan, +Z is height."""
import json
import math
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "howto/cuckoo-clock-village"))
import village_layout_checks as checks

village = [-24, -14, 24, 38]
bounds = [-72, -58, 72, 98]
rise_start, grade = 14, 0.34
# x, y, width, depth, ridge height, rotation, kind. Keep the first half in view.
cottages = [
    (-10.95, 3.5, 3.2, 2.4, 3.6, 17, 'loft'),
    (-1.5, 8.2, 2.9, 2.5, 2.9, 9, 'cottage'),
    (-7.85, 8.3, 3.2, 2.5, 3.8, -12, 'loft'),
    (10.8, 10.2, 2.7, 2.5, 3.8, 14, 'loft'),
    (17.16, 7.82, 2.22, 2.4, 3.2, -23, 'cottage'),
    (-4.7, 11.8, 3.3, 2.6, 3.4, 8, 'cottage'),
    (-18.8, 9.6, 3.1, 2.5, 3.9, 19, 'loft'),
    (-20.5, 2.84, 3.2, 2.6, 3.3, -15, 'cottage'),
    (-11.9, -3.1, 2.9, 2.3, 3.5, 19, 'loft'),
    (15.8, -.3, 3.2, 2.5, 3.6, -13, 'loft'),
    (19.2, -4.6, 3.1, 2.5, 3.2, -22, 'cottage'),
    (21.64, 10, 3.1, 2.6, 3.2, -10, 'cottage'),
    (7.1, 11.45, 2.8, 2.2, 3.6, -8, 'loft'),
    (-9.53, 12.5, 3.12, 2.3, 3.3, -8, 'cottage'),
    (-0.65, 11.9, 2.5, 2.3, 3.2, -6, 'loft'),
    (-21.4, 6, 2.7, 2.5, 3.4, 22, 'cottage'),
]
# F467. The terrace faces the painters across the public lane.
cafe = [-4.9, 5.32, 4.55, 2.9, 4.58, 0, 'cafe']
terrace = [-7.18, 1.18, -2.62, 3.87]
tables = [(-6.48, 2.85), (-5.16, 1.98), (-3.48, 2.78)]

# F565. Long farmhouses with enclosed yards. Each is on a level shelf.
farms = [
    (-42, -26, 8.6, 4.5, 5.3, -12, 'farm'),
    (45, 53, 9.4, 4.4, 5.1, 19, 'farm'),
    (-24, 69, 8.9, 4.3, 5, -8, 'farm'),
    (51, -16, 8.1, 4.8, 5.55, 15, 'farm'),
    (-55, 47, 8.4, 4.7, 4.9, -16, 'farm'),
    (15, 85, 9.2, 4.2, 5.45, 12, 'farm'),
    (15, -40, 8.7, 4.5, 4.9, -21, 'farm'),
    (-58, 6, 8.8, 4.4, 5.2, 9, 'farm'),
]
# Keep the first twelve sites. Fill the village before revealing more farms.
houses = [site for i,farm in enumerate(farms[:4]) for site in (*cottages[2*i:2*i+2],farm)]
houses.extend(cottages[8:12])
houses.extend(site for pair in zip(farms[4:], cottages[12:], strict=True) for site in pair)
def gate(site):
    x,y,_,d,_,rot,_=site
    r=d/2+4
    return [x+r*math.sin(math.radians(rot)),y-r*math.cos(math.radians(rot))]

# Core clock house plus painted doorways in low side wings.
clock = [5, 6.3, 6.5, 4.6, 7.9, 0, 'clock']
spire = dict(eave=8.5, bend=10, tip=25.0, base=2.3, neck=1.2, centre_y=5.13)
wings = [(x, 5.3, 2.8, 2.6, 2.6, 0, 'wing') for x in (-.05, 10.05)]
bays = [(x, 3.86) for x in (-.72, .62, 9.38, 10.72)]
dial, radius, hatch = [5, 3.95, 4.33], 1.5, [5, 3.94, 6.55]
marks = [(x, -.8) for x in (-4.5, -1.9, .7, 3.3)]
# Each stack is an asymmetric volume inside a circular envelope. x,y,radius,height.
stacks = {
    'South': [(-15,-32,3.12,4.25),(-10,-30,1.85,2.4),
              (10,-24,2.35,2.3),(14,-27,2.1,2.45)],
    'West': [(-34,13,1.8,2.05),(-31,16,1.88,2.55),
             (-50,26,1.95,2.2),(-54,24,1.86,2.9)],
    'Ridge': [(-19,42.5,1.85,2.65),(-15.2,43,1.44,2.1),(-12.8,52,2.2,2.45),
              (-10.8,42,1.65,2.15),(-2,51.5,1.7,2.55),(-6.1,40.7,1.9,2.55),
              (3.4,48.5,1.85,2.6),(9,46.5,1.52,2.3),(19,46.5,2.15,2.9),
              (23,43.8,1.8,2.75),(26,45.5,1.5,2.1)],
    'Outlying': [(-49,-22,2.35,3.6),(-59,-25,1.7,2.55),(-33,-25,2.65,3.2),
                 (-66,10,2.8,3.6),(-55,14,2.35,3.1),(-29,8,3,3.5),
                 (61,-21,2.35,3.2),(58,-26,2.25,2.75),(22,-45,2.2,3.2),
                 (-61,54,2.4,3.7),(-56,55,1.9,3.3),(-23,53,2.6,3.6),
                 (53,57,2.45,3.7),(57,55,1.9,3),(14,53,2.2,3.7),
                 (-13,74,2.5,3.4),(22,75,2.25,3.5),(26,79,2,3)]
}
# Polylines shared by both views. Each starts with its width.
roads = [
    (2.15,[(.3,-14),(-1.35,-10),(-1,-8),(1.55,-5.5),(1.9,-3.75),(1.25,-.8)]),
    (2.08,[(-24,-1.8),(-19,0),(-14,1),(-8,.1),(-5,-.8),(4,-.8),(8,.35),(13,2.35),(18,3.25),(24,6.95)]),
    (1.75,[(5,-.52),(5,4)]),
    (1.42,[(-8,.1),(-7.85,3.3),(-8.9,5.6),(-10.7,7.2),(-11,9.9),(-12.65,12),(-14.8,15.6),(-13.2,19.9),(-8,22.2),(0,21),(6,19.2),(12,19.8),(18,17),(24,16)]),
    (1.25,[(18,3.25),(19.2,5.2),(20.45,7.15),(17.95,10.5),(18.4,14.5),(18,17)]),
    (1.15,[(-14.8,15.6),(-8,15.8),(0,16.6),(7,15.8),(12,16.2),(18,17)]),
    (1.05,[(0,21),(3,24),(4,29),(4.1,34),(2.2,38)])
]
trees = [(-14.5, -2.7, .47, 3.4),(-18.9,5,.55,4),
         (-15.8,12,.92,3.5),(-16.2,14.2,.85,3.6),
         (14.6,8.6,.4,2.6),(21,13.3,1.05,3.9),
         (21.7,-1.75,.9,3.6),(-20,17,1.4,4.1),(10,14,.6,2.1),(-6,14.3,.58,2.3)]
# Road junctions at the edge of the old map are retained for the close-up.
roads += [
    (2.7,[(.3,-14),(-5,-25),(-3,-34),(4,-48),(2,-58)]),
    (2.4,[(-5,-25),(-23,-23),(-36,-34),(-51,-36),(-67,-24),(-72,-25)]),
    (2.5,[(-24,-1.8),(-34,-5),(-47,-2),(-67,-7),(-72,-6)]),
    (2.3,[(-51,-36),(-54,-22),(-47,-2),(-41,13),(-48,32),(-42,42),(-45,60),(-35,77),(-40,98)]),
    (2.55,[(24,6.95),(35,5),(41,0),(54,3),(72,10)]),
    (2.1,[(41,0),(39,-18),(45,-28),(63,-39),(72,-36)]),
    (2.1,[(-3,-34),(9,-32),(26,-35),(45,-28)]),
    (2.35,[(24,16),(35,25),(33,37),(42,42),(33,57),(40,72),(38,89),(46,98)]),
    (2.15,[(2.2,38),(-5,46),(-7,58),(0,70),(-1,84),(-8,98)]),
    (2.1,[(-42,42),(-29,48),(-5,46),(14,41),(33,37)]),
    (2.05,[(-45,60),(-32,57),(-17,60),(-7,58)]),
    (2.2,[(0,70),(10,74),(24,68),(40,72)]),
]
approaches = [[(-36,-34)], [(42,42)], [(-17,60)], [(45,-28)], [(-48,32),(-58,36)],
              [(10,74)], [(4,-48),(11,-49)], [(-67,-7),(-60,-5)]]
def drive(path,site):
    # The final stretch heads straight through the opening between the posts.
    x,y=gate(site)
    a=math.radians(site[5])
    return 1.86,path+[(x+2*math.sin(a),y-2*math.cos(a)),(x,y)]

drives = [drive(path,f) for path,f in zip(approaches,farms)]

# F683 and F717. Clumps of unequal height and isolated trees at bends.
# The first pass places one landmark per group, later passes fill in pairs.
groups = [
    (12.34,-.12,8.3),(-13.8,5.8,7.6),(-10.7,17.9,7.5),(13.35,5.7,7.8),
    (-21,20,6.2),(24.6,15.4,8.4),(-22,-10,6.9),(-4.5,8.5,6.65),
    (-15.6,7.5,6.3), (11.8,7.27,6.75), (1.3,17.9,6), (-16.9,18.1,8),
    (-35,-28,10.2),(39,48,8.8),(-30,65,7.6),(43,-19,9.6),
    (-62,40,9.8),(10,80,7.4),(7,-43,9.2),(-51,2,9),
    (-5,-19,10.5),(2,-26,7.8),(-33,-1,10),(-27,30,8.1),
    (30,33,11.4),(34,9,7.3),(27,-14,9.4),(-34,49,8.5),
    (7,37,6.2),(-23,40,7.6),(4,57,8.1),(17,64,9.7),
    (50,75,9.6),(-56,79,8.6),(58,-31,8.3),(-30,-42,8.9),
    (-58,-19,9.3),(-40,21,9.2),(55,18,9.3),(57,42,8.7),
    (-16,-17,7.3),(27,53,9.4),(-33,82,8.5),(23,-30,8)
]
eye, aim = (0,-20,3.32), (0,4,10.05)
views = {
    'Show': [eye, aim],
    'Café': [(-9.15, -.48, 1.71),(-3.5,1.92,2.08)],
    'Farm': [(-46,-42,2.3),(-41.3,-26,2.75)],
    'Cypresses': [(1,-36,2.35),(-4,-21,4.1)],
    'Ridge': [(-4,24,9.6), (1,7,2.1)],
    'Lane': [(-5.35,-2.2,2.28), (3.1,2,2.55)],
    'Aerial': [(-31,-63,155), (0,12,2)]
}
route = [eye,(5,-10,6.2),(11,-6,12),(21,1,13),(38,2,14),(52,-6,13),
         (60,-20,13),(33,-25,14),(28,-1,15),(38,23,22),(52,41,24),
         (34,59,24),(9,69,23),(-19,54,22),(-13,37,21),views['Ridge'][0],
         (-13,20,14),(-33,13,16),(-53,-4,14),(-56,-31,14),(-39,-40,15),
         (-24,-21,13),(-14,-11,9),(-8,-12,6.4),(-2,-12,3.9),eye]

def ground(y):
    return max(0, min(y,village[3])-rise_start)*grade

def seg_distance(pt, a, b):
    u, v = [x-y for x,y in zip(pt,a)], [x-y for x,y in zip(b,a)]
    t = max(0,min(1,sum(x*y for x,y in zip(u,v))/sum(x*x for x in v)))
    return math.hypot(*(x-t*y for x,y in zip(u,v)))

def building_sites():
    return [(x,y,math.hypot(w,d)/2,spire["tip"] if kind=="clock" else h) for x,y,w,d,h,_,kind in houses+[clock,cafe]+wings]

def route_samples():
    for a,b in zip(route,route[1:]):
        for i in range(101):
            yield [u+(v-u)*i/100 for u,v in zip(a,b)]

def gap(pt,o):
    return math.hypot(max(0,math.dist(pt[:2],o[:2])-o[2]),max(0,pt[2]-ground(o[1])-o[3]))

def cypress_sites():
    samples=list(route_samples())
    sites=[]
    occupied=building_sites()+sum(stacks.values(),[])+trees
    for dx,dy,f in [(0,0,1),(1.86,.82,.74),(-1.7,-1.35,.63),(2.8,2.55,.86),
                    (-3.2,1.9,.82),(1.9,-3.1,.68),(-4.4,-1.7,.93),
                    (4.6,.55,.72),(-.6,4.6,.74),(4.7,-3.7,.84)]:
        for i,(x,y,h) in enumerate(groups):
            x+=dx*(-1 if i%2 else 1)
            y+=dy
            r=round(min(1.33,h*.112)*f,2)
            if any(math.hypot(u-x,v-y)<r+a+.14 for u,v,a,_ in occupied+sites):
                continue
            if any(seg_distance((x,y),a,b)<w/2+r for w,path in roads+drives for a,b in zip(path,path[1:])):
                continue
            if any(math.dist((x,y),gate(site))<6 for site in farms):
                continue
            if any(math.dist((x,y),v[0][:2])<r+2 for v in views.values()):
                continue
            site=(round(x,2),round(y,2),r,round(h*f,2))
            if any(gap(p,site)<3 for p in samples):
                continue
            # Leave the lane and its eastern approach open.
            if -9<x<13 and -14<y<6:
                continue
            sites.append(site)
            if len(sites)==192:
                return sites
    return sites

cypresses=cypress_sites()
settings={'Cypresses':{'min':0,'max':len(cypresses),'default':min(64,len(cypresses)),'live':True},
          'Houses':{'min':0,'max':len(houses),'default':16,'live':True}}

def validate():
    problems = checks.house_problems(houses, bounds, [(-1.5,3.95,11.45,6.6),(1.75,4,8.25,8.6),(-6,-2,5,.4)])
    problems += checks.sight_problems(houses, 5, eye[1],3.95) + checks.mark_problems(marks)
    share = checks.dial_fraction(eye,dial,radius)
    assert share >= .10
    objects = building_sites()
    assert len(houses)==24 and len(cypresses)==192, len(cypresses)
    assert min(math.dist(a[:2],b[:2]) for a,b in combinations(farms,2))>30
    for x,y,*_ in farms:
        assert math.hypot(max(0,abs(x)-24),max(0,-14-y,y-38))>=15
    piles = sum(stacks.values(),[])
    # Even the widest skirt must stay outside the whole village, including the gardens.
    west,south,east,north = village
    for x,y,r,_ in piles:
        if math.hypot(max(west-x,0,x-east),max(south-y,0,y-north)) <= r:
            problems.append(f'stack encroaches on village at {x,y}')
    for a,b in combinations(piles+trees+cypresses,2):
        if math.dist(a[:2],b[:2]) < a[2]+b[2]:
            problems.append(f'overlapping sites {a}, {b}')
    for a in piles+trees+cypresses:
        x,y,r,h=a
        assert bounds[0]+r<x<bounds[2]-r and bounds[1]+r<y<bounds[3]-r
        for b in objects:
            if math.dist(a[:2],b[:2]) < a[2]+b[2]:
                problems.append(f'check building clearance {a},{b}')
        if a in piles:
            for w,path in roads+drives:
                if min(seg_distance(a[:2],s,t) for s,t in zip(path,path[1:]))<r+w/2:
                    problems.append(f'stack in road {a}')
    # Conservative clearance from full building cylinders to every camera segment.
    clearance = 100
    for p in route_samples():
        d=min([p[2]-ground(p[1])]+[gap(p,o) for o in objects+piles+trees+cypresses])
        if d < clearance: clearance, closest = d,p
    if clearance < 3: problems.append(f'camera clearance {clearance:.2f} at {closest}')
    # Include the four-metre front yard in each rotated farmhouse footprint.
    for x,y,w,d,h,rot,_ in farms:
        a=math.radians(rot)
        for u,v,r,_ in piles+cypresses:
            dx=(u-x)*math.cos(a)+(v-y)*math.sin(a)
            dy=(v-y)*math.cos(a)-(u-x)*math.sin(a)
            if math.hypot(max(0,abs(dx)-w/2),max(0,abs(dy+2)-d/2-2))<r:
                problems.append(f'farmyard at {x,y} overlaps {u,v}')
    assert len(drives) == len(farms)
    assert all(math.dist(drive[-1],gate(f))<.01 for (_,drive),f in zip(drives,farms))
    assert not problems, '\n'.join(problems)
    print(f'layout holds together · dial {share:.1%} · sampled route clearance {clearance:.2f} m')

if __name__=='__main__':
    validate()
    cfg=settings['Cypresses']
    (HERE/'cypresses.inc').write_text(
        f'TYPEENTRYINT32(Cypresses,,{cfg["min"]},{cfg["max"]},{cfg["default"]},"",'
        'SHOW_AS_SLIDER|SHOW_AS_LIVE,"Number of cypress trees along the lanes and fields")\n')
    names='village cafe tables terrace drives cypresses settings bounds rise_start grade houses clock spire wings bays dial radius hatch marks stacks roads trees views route'
    (HERE/'layout.json').write_text(json.dumps({key:globals()[key] for key in names.split()},indent=1)+'\n')
