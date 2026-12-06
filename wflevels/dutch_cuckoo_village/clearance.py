"""Check the authored Journey against the exported town before cooking the level."""
import math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from director import ROUTE, coefficients


def check(models):
    points,faces,owner=[],[],[]
    for name,(mesh,origin,_) in models.items():
        offset=len(points)
        points.extend(tuple(a+b for a,b in zip(p,origin)) for p in mesh.vertices)
        faces.extend(tuple(offset+i for i in face) for face in mesh.faces)
        owner.extend([name]*len(mesh.faces))          # so a failure names what the camera hits
    world=BVHTree.FromPolygons(points,faces)
    nearest=float('inf')
    for leg in range(len(ROUTE)):
        co=coefficients(leg)
        for step in range(101):
            u=step/100
            pose=[((a*u+b)*u+c)*u+d for a,b,c,d in co]
            eye=Vector(pose[:3])
            forward=(Vector(pose[3:])-eye).normalized()
            right=forward.cross(Vector((0,0,1))).normalized()
            up=right.cross(forward)
            distance=world.find_nearest(eye)[3]
            nearest=min(nearest,distance)
            if distance < .60:
                near=world.find_nearest(eye)
                raise ValueError(f'Journey leg {leg} at {u:.2f}: camera only {distance:.2f} m from {owner[near[2]]}')
            # The desktop's one-metre near plane at 60° vertical FOV, 16:9.
            # Sweep rays across its edges and centre to catch roof clipping.
            half=math.tan(math.radians(30))
            for x in (-1,0,1):
                for y in (-1,0,1):
                    ray=forward + right*(x*half*16/9) + up*(y*half)
                    hit,_,face,_=world.ray_cast(eye,ray.normalized(),ray.length+.10)
                    if hit is not None:
                        raise ValueError(f'Journey leg {leg} at {u:.2f}: near plane intersects {owner[face]} at '
                                         f'({hit.x:.2f}, {hit.y:.2f}, {hit.z:.2f}) from the eye at '
                                         f'({eye.x:.2f}, {eye.y:.2f}, {eye.z:.2f})')
    print(f'Journey clearance: {nearest:.2f} m minimum eye distance; 1,010 near-plane samples clear')
