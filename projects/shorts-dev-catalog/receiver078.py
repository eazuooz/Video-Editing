"""Compare the floor to the first surface at the sampled ray, not at the central dot's Z."""
from sight078 import FLOOR, observe, segment
from snack078 import Camera

def floor_sample(eye):
    hit=observe(eye,FLOOR)
    dy=Camera(eye).direction(hit.xy)[1]
    plane=-eye/dy
    # At the silhouette the centre of this texel can just clear the crate,
    # even when the exact line to the marked point still touches it.
    visible=plane<=hit.nearest+1.e-6 and segment(eye,FLOOR)[2]==FLOOR[2]
    return hit._replace(cameraZ=plane,visible=visible)
