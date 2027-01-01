"""A single growth-age camera track for Blender and the zForth director."""
from math import cos, sin, tau

# Age in seconds, turns from -Y, horizontal distance, eye height, focus XYZ.
# Follow the leading shoot, reveal the fork, visit two outer boughs, then
# rise over the crown and settle back into the fixed measuring view.
KEYS = (
    (  0, -.055, 1.23,  .50,   .04,  .00,  .24),
    ( 10,  .070, 1.36,  .85,   .17,  .04,  .69),
    ( 18,  .160, 1.65, 1.64,   .23,  .07, 1.23),
    ( 30,  .310, 3.65, 2.60,   .00,  .00, 1.65),
    ( 43,  .460, 2.00, 3.25,  -.38, 1.25, 2.52),
    ( 52,  .540, 1.65, 3.87,  -.63, 1.49, 2.69),
    ( 65,  .670, 3.40, 4.70,  -.65,  .30, 2.70),
    ( 78,  .790, 1.88, 4.05, -2.00,  .32, 3.11),
    ( 90,  .860, 3.80, 5.75,  -.50,  .00, 2.90),
    (105,  .940, 5.50, 4.10,   .00,  .00, 2.25),
    (120, 1.000, 5.85, 2.55,   .00,  .00, 1.89),
)


def segments():
    """Monotone cubic Hermite segments, at rest at the start and end."""
    def slope(i, axis):
        if i == 0 or i == len(KEYS)-1:
            return 0.
        a,b,c = KEYS[i-1:i+2]
        u = (b[axis]-a[axis])/(b[0]-a[0])
        v = (c[axis]-b[axis])/(c[0]-b[0])
        return 2*u*v/(u+v) if u*v > 0 else 0.

    for i,(a,b) in enumerate(zip(KEYS,KEYS[1:])):
        span = b[0]-a[0]
        coeffs = []
        for axis in range(1,7):
            delta = b[axis]-a[axis]
            u,v = span*slope(i,axis), span*slope(i+1,axis)
            coeffs.append((a[axis],u,3*delta-2*u-v,u+v-2*delta))
        yield a[0], b[0], coeffs


def pose(age):
    for start,end,coeffs in segments():
        if age <= end:
            t = (age-start)/(end-start)
            angle,r,z,x,y,h = (d+t*(c+t*(b+t*a)) for d,c,b,a in coeffs)
            return (x+r*sin(tau*angle),y-r*cos(tau*angle),z), (x,y,h)
    raise ValueError(age)


def script():
    # 140..145 hold the interpolated track. 146 is the local time within a
    # segment. Only the active polynomial is evaluated, even on an age seek.
    def number(value):
        return f'{value:.6f}'.rstrip('0').rstrip('.') if abs(value) >= .000001 else '0'

    words = [': m-step 146 read-mailbox * + ;', ': m-cubic m-step m-step m-step ;']
    choices = []
    for start,end,coeffs in segments():
        calls = [f'{end-start} {start} m-ramp 146 write-mailbox']
        for m,terms in enumerate(coeffs,140):
            calls.append(' '.join(map(number,terms)) + f' m-cubic {m} write-mailbox')
        words.append(f': m-shot{start} ' + ' '.join(calls) + ' ;')
        choices.append(f'136 read-mailbox {end} < if m-shot{start} else')
    choices[-1] = f'm-shot{start}'
    words.append(': m-track ' + ' '.join(choices) + ' then'*(len(choices)-1) + ' ;')
    return words
