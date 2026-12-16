"""M6 design poses in millimetres. Multiply on the left of the original world matrix."""
from math import pi, sin, cos, radians
from mathutils import Matrix


def lock_delta(i, u, slide):
    """68/76. u=0 source pose, 1 parked. Reverse after slide=-196 to refit.

    The upright M6 cannot lift straight past the Z rail. A short omitted interval
    between two sampled poses is illustrative, not a continuous clearance test.
    """
    assert i in (68, 76)
    side = 1 if i == 68 else -1
    T, R = Matrix.Translation, Matrix.Rotation

    def ease(a, b):
        t = min(1., max(0., (u - a) / (b - a)))
        return t * t * (3 - 2 * t)

    stowed = slide < -98
    x = side * 185.
    y = 17.5 + slide
    # R4.1_Folded and R4D retain original Z, including the gap under the
    # knob shoulder. Thread engagement is illustrative, not a clamping test.
    if u <= 0.:
        return T((0., slide, 0.))
    turns = 13 * ease(0., .26)
    spin = 2 * pi * turns
    h = turns + 21 * ease(.26, .572)
    tilt = offset = 0.
    if not stowed:
        # The shaft clears both hole walls in the shown poses. The unshown
        # 1.3 mm at the Z rail is not a model of the physical removal path.
        tilt = (.49 / (29.25 - min(h, 21.45))) * ease(.26, .395)
        offset = -.295 * ease(.26, .395)
        # Frames 305 and 306 naturally straddle this range at 24 fps.
        if h < 22.10:
            h = min(h, 21.45)
        else:
            h = max(h, 22.75)
            tilt = radians(5.45)

    a = ease(.50, .80)
    b = ease(.54, .94)
    c = ease(.64, 1.)
    d = h - 11.35
    cx = x + side * 48 * a
    cy = (y + offset - d * sin(tilt)) * (1 - b) - 93 * b
    cz = (90.3 + d * cos(tilt)) * (1 - c) + 16.9 * c
    flip = ease(.61, .88)
    angle = tilt + (pi - tilt) * flip
    return (T((cx, cy, cz)) @ R(angle, 4, 'X') @ R(spin, 4, 'Z')
            @ T((-x, -17.5, -78.95)))
