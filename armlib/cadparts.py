"""CadQuery builders for the continuum arm.  Axes: z up along the arm, all mm.

Segment local frame: bottom face of the disc at z = 0, top face at z = t.  The ball stud sits on top (centre at
t + g/2), the socket hangs below (it captures the previous segment's ball, centre at z = -g/2).
Tendon channels at radius r_t on the triangle corners (90 / 210 / 330 deg), spring pockets at r_s between them.
"""
from __future__ import annotations

import math

import cadquery as cq

from .kinematics import G0, PHI_S, PHI_T

TOL = dict(sliding=0.30, press=0.10, ball_clearance=0.10, pin_clear=0.15)   # printed-fit tolerances (mm)

PRINT = {
    "segment": dict(material="PLA", orientation="socket down on the build plate (cup opening down), ball up", supports="none",
                    infill_pct=40, walls=4, layer_mm=0.16, notes="0.16 mm layers for a smooth ball; ream tendon holes 4.2 mm"),
    "socket_clip": dict(material="PETG (springier than PLA)", orientation="flat", supports="none", infill_pct=100, layer_mm=0.16),
    "spring_seat": dict(material="PLA", orientation="stub up", supports="none", infill_pct=100, layer_mm=0.12),
    "tendon_guide": dict(material="PETG or use 4/2 mm PTFE tube cut to 6 mm", orientation="upright", supports="none",
                         infill_pct=100, layer_mm=0.12, notes="0.25 mm nozzle recommended"),
    "base_adapter": dict(material="PLA", orientation="flange down", supports="none", infill_pct=50, walls=4, layer_mm=0.16),
    "wrist_adapter": dict(material="PLA", orientation="large (gripper) end down", supports="tree, inside the socket only",
                          infill_pct=40, walls=4),
    "palm": dict(material="PLA", orientation="bottom flange down", supports="none", infill_pct=40, walls=4),
    "yoke": dict(material="PLA", orientation="flat", supports="none", infill_pct=100),
    "finger_proximal": dict(material="PLA", orientation="on its side (pin holes vertical)", supports="none", infill_pct=50, walls=4),
    "finger_distal": dict(material="PLA", orientation="on its side", supports="none", infill_pct=50, walls=4),
    "finger_pad": dict(material="TPU 95A, or silicone cast", orientation="flat", supports="none", infill_pct=20),
    "spool": dict(material="PLA", orientation="flange down", supports="none", infill_pct=100, layer_mm=0.16),
    "motor_mount": dict(material="PLA / PETG", orientation="base flat", supports="none", infill_pct=50, walls=4),
    "tensioner_body": dict(material="PLA / PETG", orientation="base flat", supports="none", infill_pct=50, walls=4),
    "tensioner_slider": dict(material="PETG", orientation="flat", supports="none", infill_pct=100),
    "servo_mount": dict(material="PLA", orientation="base flat", supports="none", infill_pct=40),
    "servo_spool": dict(material="PLA", orientation="flange down", supports="none", infill_pct=100),
    "base_tray": dict(material="PLA", orientation="floor down", supports="none", infill_pct=15, walls=3, layer_mm=0.28,
                      notes="230 x 230 mm: needs a 235 mm+ bed; ~14 h"),
    "base_top": dict(material="PLA", orientation="flat", supports="none", infill_pct=25, walls=3),
    "maintenance_panel": dict(material="PLA", orientation="flat", supports="none", infill_pct=20),
    "joystick_box": dict(material="PLA", orientation="top face down", supports="none", infill_pct=20),
    "joystick_lid": dict(material="PLA", orientation="flat", supports="none", infill_pct=20),
    "cable_duct": dict(material="PLA", orientation="open side up", supports="none", infill_pct=20),
    "calib_jig": dict(material="PLA", orientation="flat face down", supports="none", infill_pct=20),
}


# ------------------------------------------------------------------ helpers
def box(lx, ly, lz, x=0.0, y=0.0, z=0.0):
    return cq.Workplane("XY").box(lx, ly, lz).translate((x, y, z))


def cyl_z(r, L, x=0.0, y=0.0, z0=0.0):
    return cq.Workplane("XY").center(x, y).circle(r).extrude(L).translate((0, 0, z0))


def cyl_x(r, L, y=0.0, z=0.0, x=0.0):
    return cq.Workplane("YZ").center(y, z).circle(r).extrude(L / 2, both=True).translate((x, 0, 0))


def cyl_y(r, L, x=0.0, z=0.0, y=0.0):
    return cq.Workplane("XZ").center(x, z).circle(r).extrude(L / 2, both=True).translate((0, y, 0))


def tri_profile(R=42.0, fillet=8.0, t=6.0, z0=0.0):
    """Equilateral triangle (corners at 90/210/330 deg, sharp circumradius R) with filleted vertical edges."""
    pts = [(R * math.cos(a), R * math.sin(a)) for a in PHI_T]
    return cq.Workplane("XY").polyline(pts).close().extrude(t).edges("|Z").fillet(fillet).translate((0, 0, z0))


def _tendon_holes(s, z0, h, d=4.2, r=None):
    r = r or G0.r_t
    for a in PHI_T:
        s = s.cut(cyl_z(d / 2, h, r * math.cos(a), r * math.sin(a), z0))
    return s


def _spring_pockets(s, z_face, up=True, d=8.0, depth=G0.pocket):
    for a in PHI_S:
        x, y = G0.r_s * math.cos(a), G0.r_s * math.sin(a)
        s = s.cut(cyl_z(d / 2, depth, x, y, z_face - depth if up else z_face))
    return s


def ball_stud(z_face, g=G0):
    """Neck + ball on top of a face at z_face (ball centre at z_face + g/2) and the conical-stop collar."""
    zc = z_face + g.g / 2
    neck = cyl_z(3.75, g.g / 2 + 0.01, z0=z_face - 0.01)
    ball = cq.Workplane("XY").sphere(g.d_ball / 2).translate((0, 0, zc))
    collar = cyl_z(11.5, 2.2, z0=z_face - 0.01).cut(cyl_z(7.5, 3, z0=z_face - 0.5))
    return neck.union(ball).union(collar)


def socket(z_face, g=G0, slits=True, locked=False):
    """Cup hanging below a face at z_face, capturing a ball whose centre is at z_face - g/2."""
    zc = z_face - g.g / 2
    r_in = g.d_ball / 2 + TOL["ball_clearance"]
    depth = g.g / 2 + 2.5                       # rim 2.5 mm below the ball centre -> 0.35 mm snap per side
    cup = cyl_z(9.0, depth, z0=z_face - depth)
    cup = cup.cut(cq.Workplane("XY").sphere(r_in).translate((0, 0, zc)))
    if slits:
        for k in range(4):
            a = math.radians(45 + 90 * k)
            cup = cup.cut(box(1.0, 20, 5.0, z=z_face - depth + 2.5).rotate((0, 0, 0), (0, 0, 1), math.degrees(a) + 90)
                          .translate((0, 0, 0)).intersect(cyl_z(10, depth, z0=z_face - depth).cut(cyl_z(4, depth + 1, z0=z_face - depth - 0.5))))
    if locked:
        cup = cup.cut(cyl_x(1.4, 12, z=zc + 4, x=6))     # M3 set-screw hole (tapped into PLA) locks the wrist joint
    return cup


# ------------------------------------------------------------------ arm parts
def segment(g=G0):
    """Repeating triangular vertebra: disc + tendon channels + spring pockets + ball (top) + socket (bottom)."""
    d = tri_profile(t=g.t)
    d = d.union(ball_stud(g.t, g)).union(socket(0.0, g))
    d = _tendon_holes(d, -1, g.t + 2)
    d = _spring_pockets(d, g.t, up=True)
    d = _spring_pockets(d, 0.0, up=False)
    d = d.cut(cyl_z(g.bore / 2, 40, z0=-15))
    # lightening windows between the springs and the tendons (keeps 3 mm webs)
    for a in PHI_S:
        x, y = 27 * math.cos(a), 27 * math.sin(a)
        d = d.cut(cyl_z(3.0, g.t + 2, x, y, -1))
    return d


def socket_clip(r_in=9.05, r_out=11.0, h=3.0):
    c = cyl_z(r_out, h).cut(cyl_z(r_in, h + 2, z0=-1))
    return c.cut(box(8, 14, h + 2, y=-r_out, z=h / 2))              # C opening (snap on sideways)


def spring_seat(d=7.6, t=G0.seat_t, stub_d=3.2, stub_h=4.0):
    return cyl_z(d / 2, t).union(cyl_z(stub_d / 2, stub_h, z0=t - 0.01))


def tendon_guide(od=4.2 + TOL["press"], length=6.0, id_=1.4, flare=0.8):
    g = cyl_z(od / 2, length).cut(cyl_z(id_ / 2, length + 2, z0=-1))
    cone = cq.Workplane("XY").circle(id_ / 2 + flare).workplane(offset=flare).circle(id_ / 2).loft()
    g = g.cut(cone.translate((0, 0, -0.001)))
    g = g.cut(cone.mirror("XY").translate((0, 0, length + 0.001)))
    return g


def base_adapter(g=G0):
    """Fixed first vertebra: flange bolted to the base top plate, ball on top, tendon holes, spigot below."""
    flange = cyl_z(44, 5)
    for k in range(3):
        a = math.radians(30 + 120 * k)
        flange = flange.cut(cyl_z(1.7, 7, 38 * math.cos(a), 38 * math.sin(a), -1))
    d = flange.union(tri_profile(t=g.t, z0=5 - 0.01))
    spig = cyl_z(14, 6, z0=-6)
    d = d.union(spig).union(ball_stud(5 + g.t, g))
    d = _tendon_holes(d, -8, 20)
    d = _spring_pockets(d, 5 + g.t, up=True)
    return d.cut(cyl_z(g.bore / 2, 40, z0=-10))


def wrist_adapter(g=G0, h=30.0, d_top=44.0):
    """Tapered transition: triangular socket end -> round gripper flange.  Tendon anchors (knot pockets + M3 set
    screws) terminate the three arm tendons; the central bore carries the gripper Bowden cable."""
    bottom = tri_profile(t=4.0)
    loft = cq.Workplane("XY").workplane(offset=3.99).circle(31.0).workplane(offset=h - 4).circle(d_top / 2).loft()
    w = bottom.union(loft)
    inner = cq.Workplane("XY").workplane(offset=6.0).circle(27.0).workplane(offset=h - 9.0).circle(19.0).loft()
    w = w.cut(inner)                                        # 3 mm conical wall, 3 mm top flange: light tip
    w = w.union(cyl_z(6.5, h - 3 - 4 + 0.5, z0=3.99))       # central boss (Bowden bore)
    for a in PHI_T:                                         # tendon anchor bosses
        x, y = g.r_t * math.cos(a), g.r_t * math.sin(a)
        w = w.union(cyl_z(5.0, 14.0, x, y, 3.99).intersect(cyl_z(30.5, 20, z0=0)))
    w = w.union(socket(0.0, g, locked=True))
    w = _spring_pockets(w, 0.0, up=False)
    for a in PHI_T:                                         # tendon channel, knot / crimp pocket, M3 clamp screw
        x, y = g.r_t * math.cos(a), g.r_t * math.sin(a)
        w = w.cut(cyl_z(1.2, 20, x, y, -1))
        w = w.cut(cyl_z(3.0, 6, x, y, 12.0))
    for k in range(3):
        a = math.radians(30 + 120 * k)
        w = w.cut(cyl_z(1.4, 10, 19 * math.cos(a), 19 * math.sin(a), h - 6))
    return w.cut(cyl_z(g.bore / 2, h + 20, z0=-12))


# ------------------------------------------------------------------ gripper
FINGER = dict(L1=36.0, L2=28.0, w=12.0, th=10.0, pin=3.0, r_pivot=20.0)


def palm(d=50.0, h=22.0):
    """Gripper palm: flange to the wrist (3 x M3 at r 17), three finger clevises at 120 deg (on the tendon
    corners), central cavity for the floating yoke and the Bowden stop."""
    p = cyl_z(d / 2, h).cut(cyl_z(d / 2 - 3, h - 3, z0=3))
    for k in range(3):
        a = math.radians(30 + 120 * k)
        p = p.cut(cyl_z(1.7, 5, 19 * math.cos(a), 19 * math.sin(a), -1))
    for a in PHI_T:
        c = (box(16, 12 + 8, 14, z=h + 5).cut(box(16 + 2, FINGER["w"] + 2 * TOL["pin_clear"] + 0.4, 14, z=h + 7))
             .cut(cyl_y(FINGER["pin"] / 2 + TOL["pin_clear"], 30, z=h + 7)))
        c = c.rotate((0, 0, 0), (0, 0, 1), math.degrees(a)).translate((FINGER["r_pivot"] * math.cos(a),
                                                                               FINGER["r_pivot"] * math.sin(a), 0))
        p = p.union(c)
        p = p.cut(cyl_z(1.2, h + 4, 14 * math.cos(a), 14 * math.sin(a), 1))      # finger tendon channel
    p = p.cut(cyl_z(2.6, 6, z0=-1))                                             # Bowden tube stop (4 mm PTFE)
    return p


def yoke(r=14.0, t=4.0):
    pts = [(r * 1.25 * math.cos(a), r * 1.25 * math.sin(a)) for a in PHI_T]
    y = cq.Workplane("XY").polyline(pts).close().extrude(t).edges("|Z").fillet(3)
    for a in PHI_T:
        y = y.cut(cyl_z(1.0, t + 2, r * math.cos(a), r * math.sin(a), -1))
    return y.cut(cyl_z(1.0, t + 2, z0=-1)).union(cyl_z(3.0, 3, z0=t - 0.01).cut(cyl_z(1.0, 6, z0=-1)))


def _link(L, w, th, pin, tip=False):
    """Finger link along +z from a pin at the origin (pin axis = y); rounded ends around the pins."""
    body = box(th, w, L + th, z=L / 2).edges("|Y").fillet(th / 2 - 0.3)
    body = body.cut(cyl_y(pin / 2 + TOL["pin_clear"], w + 2))
    if not tip:
        body = body.cut(cyl_y(pin / 2 + TOL["pin_clear"], w + 2, z=L))
        body = body.cut(box(th + 2, w / 2 + 0.6, th + 4, z=L + 2))               # clevis slot for the distal tongue
    body = body.cut(box(2.2, w * 0.7, L - 14, x=-th / 2 + 0.6, z=L / 2))        # pad slot (inner face, -x)
    body = body.cut(cyl_z(0.9, L + th + 4, x=-th / 2 + 3.4, z0=-th))            # tendon channel along the inner side
    body = body.union(box(3, 4, 3, x=th / 2 + 1.4, z=L * 0.6))                  # return-elastic hook (back, +x)
    return body.cut(cyl_y(0.8, 6, x=th / 2 + 1.9, z=L * 0.6))


def finger_proximal():
    f = FINGER
    return _link(f["L1"], f["w"], f["th"], f["pin"])


def finger_distal():
    f = FINGER
    d = _link(f["L2"], f["w"] / 2 - 0.4, f["th"], f["pin"], tip=True)
    return d.cut(cyl_x(0.9, 20, z=f["L2"] - 2))                                 # tendon anchor cross-hole


def finger_pad(L=24.0, w=8.0, t=3.0):
    """Replaceable gripping surface: dovetail-ish rail (slides into the link slot) + ribbed pad."""
    rail = box(2.0, w - 0.4, L)
    pad = box(t, w + 3, L, x=-(1.0 + t / 2))
    for k in range(5):
        pad = pad.cut(box(1.0, w + 5, 1.2, x=-(1.0 + t) + 0.4, z=-L / 2 + 3 + k * (L - 6) / 4))
    return rail.union(pad)


# ------------------------------------------------------------------ base drive parts
def spool(r=G0.r_spool, L=16.0, flange=15.0, bore=5.0):
    s = cyl_z(r, L).union(cyl_z(flange, 2, z0=-2)).union(cyl_z(flange, 2, z0=L)).union(cyl_z(8, 8, z0=L + 2))
    s = s.cut(cyl_z(bore / 2 + TOL["press"], L + 20, z0=-5).cut(box(10, 10, 40, x=5 + 2.0, z=10)))   # D-bore
    s = s.cut(cyl_x(1.4, 20, z=L + 6, x=5))                                    # M3 grub screw
    return s.cut(cyl_y(0.8, 2 * r + 2, z=L / 2)).cut(cyl_z(1.6, 5, x=r - 2.5, z0=L / 2))   # tendon anchor


def motor_mount(t=5.0):
    """L-bracket for a NEMA 17 (31 mm hole square, 22 mm boss)."""
    face = box(t, 46, 46, z=23).cut(cyl_x(11.5, 20, z=23))
    for sy in (-1, 1):
        for sz in (-1, 1):
            face = face.cut(cyl_x(1.7, 20, y=sy * 15.5, z=23 + sz * 15.5))
    foot = box(36, 46, t, x=-(18 - t / 2), z=t / 2)
    br = foot.union(face)
    for sy in (-1, 1):
        br = br.union(cq.Workplane("XZ").polyline([(-t / 2, t), (-30, t), (-t / 2, 38)]).close().extrude(2.0, both=True)
                      .translate((0, sy * 22, 0)))
        br = br.cut(cyl_z(1.7, 10, x=-26, y=sy * 14, z0=-1))
    return br


def tensioner_body(L=40.0, W=24.0, H=52.0):
    """Vertical guide for the idler slider; compression spring above the slider pushes it down (tensions the
    tendon); M3 adjuster screw sets spring preload; mounting for a miniature microswitch (tension switch)."""
    b = box(W, 18, H, z=H / 2).cut(box(W - 8, 20, H - 10, z=H / 2 - 2))
    b = b.union(box(L, 24, 4, y=3, z=2))
    for sx in (-1, 1):
        b = b.cut(cyl_z(1.7, 6, x=sx * (L / 2 - 4), y=10, z0=-1))
    b = b.cut(cyl_z(1.4, 8, x=0, y=3, z0=H - 6))                                # adjuster screw (tapped)
    b = b.cut(cyl_z(1.6, 12, x=0, y=-5, z0=H - 8))                              # tendon entry hole (vertical run)
    b = b.cut(cyl_y(1.2, 30, x=W / 2 - 2, z=H * 0.55)).cut(cyl_y(1.2, 30, x=W / 2 - 2, z=H * 0.55 + 9.5))   # switch holes
    return b


def tensioner_slider(W=15.0, H=16.0, t=16.0):
    s = box(W, t, H).cut(box(5.0, t + 2, 13.6, z=-H / 2 + 6.8 - 0.01))          # slot for a 623 bearing (10 x 4), open below
    s = s.cut(box(5.4, t / 2 + 1, H + 2, y=-t / 4 - 0.5))                       # open on the inner side: vertical tendon run
    return s.cut(cyl_x(1.6, W + 4)).cut(cyl_z(2.6, 2.0, z0=H / 2 - 2.0))        # M3 axle; spring locator recess


def servo_mount(t=4.0, W=29.0):
    """MG996R-class servo cradle (body 40.5 x 20, ears 54 mm, 49.5 mm hole spacing); servo hangs by its ears."""
    m = box(60, W, t, z=t / 2)
    m = m.union(box(60, t, 40, y=-W / 2 + t / 2, z=20)).union(box(60, t, 40, y=W / 2 - t / 2, z=20))
    top = box(60, W, 4, z=38).cut(box(41.0, 20.6, 10, z=38))
    for sx in (-1, 1):
        for sy in (-1, 1):
            top = top.cut(cyl_z(1.4, 10, sx * 24.75, sy * 5.0, 34))
    return m.union(top).cut(box(41.0, 20.6, 50, z=38 - 25))


def servo_spool(r=10.0, L=10.0):
    s = cyl_z(r, L).union(cyl_z(14, 1.6)).union(cyl_z(14, 1.6, z0=L))
    s = s.cut(cyl_z(3.0, 4, z0=-1))                                             # horn hub recess
    for k in range(4):
        a = math.radians(90 * k)
        s = s.cut(cyl_z(1.0, L + 4, 8 * math.cos(a), 8 * math.sin(a), -1))     # horn screws
    return s.cut(cyl_y(0.8, 2 * r + 2, z=L / 2))


def base_tray(W=240.0, H=85.0, wall=3.0, floor=3.0):
    t = box(W, W, H, z=H / 2).edges("|Z").fillet(10).cut(box(W - 2 * wall, W - 2 * wall, H, z=H / 2 + floor).edges("|Z").fillet(7))
    for sx in (-1, 1):                                                          # maintenance openings (both sides)
        t = t.cut(box(10, 150, 60, x=sx * (W / 2), z=floor + 12 + 30))
        for sy in (-1, 1):
            for z in (floor + 6, floor + 78):
                t = t.cut(cyl_x(1.4, 12, y=sy * 82, z=z, x=sx * (W / 2 - 1)))
    t = t.cut(cyl_y(5.6, 10, x=-30, z=30, y=W / 2))                            # 12 V DC jack (rear)
    t = t.cut(cyl_y(4.0, 10, x=0, z=30, y=W / 2))                               # joystick cable gland (rear)
    t = t.cut(box(14, 10, 13, x=-10, z=15, y=-W / 2))                           # USB-B to the Uno (front)
    for k in range(6):                                                          # vents (front, above the Uno)
        t = t.cut(box(4, 10, 24, x=-25 + k * 10, z=58, y=-W / 2))
    for sx in (-1, 1):                                                          # lid screw bosses
        for sy in (-1, 1):
            t = t.union(cyl_z(5, H - floor - 0.01, sx * (W / 2 - 9), sy * (W / 2 - 9), floor).cut(
                cyl_z(1.4, 12, sx * (W / 2 - 9), sy * (W / 2 - 9), H - 11)))
    t = t.union(box(30, 30, 6, x=0, y=0, z=floor + 3).cut(box(25, 25, 8, z=floor + 4)))   # ballast pocket (steel plates)
    return t


def base_top(W=240.0, t=4.0):
    p = box(W, W, t, z=t / 2).edges("|Z").fillet(10)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = p.cut(cyl_z(1.7, t + 2, sx * (W / 2 - 9), sy * (W / 2 - 9), -1))
    p = p.cut(cyl_z(14.3, t + 2, z0=-1))                                         # arm adapter spigot
    for k in range(3):
        a = math.radians(30 + 120 * k)
        p = p.cut(cyl_z(1.7, t + 2, 38 * math.cos(a), 38 * math.sin(a), -1))
    for a in PHI_T:
        p = p.cut(cyl_z(3.0, t + 2, G0.r_t * math.cos(a), G0.r_t * math.sin(a), -1))
    p = p.cut(cyl_z(11.2, t + 2, 85, -85, -1))                                  # 22 mm E-stop
    p = p.cut(box(19.2, 13.2, t + 2, x=45, y=-95, z=t / 2))                     # rocker power switch
    return p


def maintenance_panel(L=160.0, H=70.0, t=3.0):
    p = box(t, L, H).edges("|X").fillet(4)
    for sy in (-1, 1):
        for sz in (-1, 1):
            p = p.cut(cyl_x(1.7, 6, y=sy * 82, z=sz * 36))
    for k in range(6):
        p = p.cut(box(6, 3, 40, y=-25 + k * 10))
    return p


def joystick_box(L=110.0, W=70.0, H=35.0, wall=2.4):
    b = box(L, W, H, z=H / 2).edges("|Z").fillet(8).cut(box(L - 2 * wall, W - 2 * wall, H, z=H / 2 - wall).edges("|Z").fillet(6))
    b = b.cut(cyl_z(13.0, 6, x=-25, z0=H - 4))                                  # thumb-joystick (KY-023 style)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b = b.cut(cyl_z(1.6, 6, -25 + sx * 10.25, sy * 13.3, H - 4))
    b = b.cut(cyl_z(3.6, 6, x=20, y=12, z0=H - 4))                               # gripper potentiometer (7 mm bush)
    b = b.cut(cyl_z(6.1, 6, x=20, y=-14, z0=H - 4))                              # calibrate / home button (12 mm)
    b = b.cut(cyl_x(4.0, 10, z=12, x=-L / 2))                                    # cable gland
    for sx in (-1, 1):
        for sy in (-1, 1):
            b = b.union(cyl_z(3.5, H - wall + 0.5, sx * (L / 2 - 7), sy * (W / 2 - 7), 0).cut(
                cyl_z(1.2, 10, sx * (L / 2 - 7), sy * (W / 2 - 7), -1)))
    return b


def joystick_lid(L=110.0, W=70.0, t=2.4):
    p = box(L, W, t, z=t / 2).edges("|Z").fillet(8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = p.cut(cyl_z(1.7, t + 2, sx * (L / 2 - 7), sy * (W / 2 - 7), -1))
    return p


def cable_duct(L=100.0, W=14.0, H=10.0, t=1.6):
    d = box(L, W, H, z=H / 2).cut(box(L + 2, W - 2 * t, H, z=H / 2 + t))
    for k in range(int(L // 12)):
        d = d.cut(box(2.0, W + 2, H - 4, x=-L / 2 + 8 + 12 * k, z=H / 2 + 3))
    return d.cut(cyl_z(1.6, 4, x=-L / 2 + 5, z0=-1)).cut(cyl_z(1.6, 4, x=L / 2 - 5, z0=-1))


def calib_jig(n_seg=4, g=G0):
    """Half of a straightening sleeve: holds n_seg segments coaxial while the neutral position is calibrated.
    Print two halves; join with rubber bands.  Profile clears the triangle discs."""
    L = n_seg * g.pitch
    outer = cyl_z(g.R_disc + 4, L).cut(cyl_z(g.R_disc + 0.6, L + 2, z0=-1))
    return outer.intersect(box(100, 50, L + 4, y=25, z=L / 2))


# ------------------------------------------------------------------ commercial reference models
def nema17(L=40.0):
    m = box(42.3, 42.3, L, z=-L / 2).edges("|Z").chamfer(4)
    m = m.union(cyl_z(11, 2, z0=-0.01)).union(cyl_z(2.5, 24, z0=1.99).cut(box(4, 10, 30, x=1.95 + 2, z=15)))   # D-shaft
    return m


def mg996r():
    return box(40.5, 20, 38, z=19).union(box(54, 20, 2.5, z=28)).union(cyl_z(3, 4, x=10, z0=38))


def uno_shield():
    b = box(68.6, 53.4, 1.6, z=0.8).union(box(53, 50, 1.6, x=2, z=14))
    for k in range(3):
        b = b.union(box(15, 20, 12, x=-16 + 16 * k, y=4, z=22))
    return b.union(box(16, 12, 11, x=-30, y=10, z=7)).union(box(13, 9, 11, x=-30, y=-14, z=7))


def buck():
    return box(43, 21, 14, z=7)


def estop():
    return cyl_z(11, 35, z0=-35).union(cyl_z(20, 18, z0=0)).union(cyl_z(14, 4, z0=0))


def rocker():
    return box(19, 13, 22, z=-11).union(box(21, 15, 4, z=2))


def bearing623():
    return cyl_x(5, 4).cut(cyl_x(1.5, 6))


def spring_coil(L=17.0, od=6.0, wire=0.6):
    return cyl_z(od / 2, L).cut(cyl_z(od / 2 - wire, L + 2, z0=-1))


def thumbstick():
    return box(34, 26, 1.6, z=0.8).union(cyl_z(8, 12, z0=1.6)).union(cyl_z(3, 14, z0=12))


def pot():
    return cyl_z(8, 9, z0=-9).union(cyl_z(3.5, 8, z0=0)).union(cyl_z(3, 14, z0=7))


def tube_x(od=6.0, id_=4.8):
    """Unit-length tube along x (scaled to length in the assembly): compression springs."""
    return cyl_x(od / 2, 1.0).cut(cyl_x(id_ / 2, 1.2))
