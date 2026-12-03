"""Full assembly: base (drives, electronics), arm chain posed by (theta, phi), wrist, gripper, joystick box.

World frame: base floor at z = 0, arm axis = z through (0, 0).  Base top plate top face at z = 89.
"""
from __future__ import annotations

import math

import numpy as np

from .geometry import CQ, Cyl, Part, T_align_x, T_rot, T_translate, cq_part
from .kinematics import CONFIGS, G0, PHI_S, PHI_T, H, rot_axis, segment_frames

TRAY_H, TOP_T = 85.0, 4.0
Z_TOP = TRAY_H + TOP_T              # 89: top face of the base top plate
ADAPTER_TOP = Z_TOP + 5 + G0.t      # top face of the base adapter's disc (first "lower face")
R_IDLER = G0.r_t + 5.0              # idler centre radius (tendon runs down at r_t, wraps the 623 bearing, goes outward)
Z_IDLER = 38.5
Z_TENDON = Z_IDLER - 5.0            # horizontal tendon run to the spool top
R_SPOOL = 71.0
Z_SHAFT = 26.0                      # motor-bracket shaft height (23 + 3 mm floor)
BODY_SIDE = {0: -1, 1: -1, 2: +1}   # which tangential side each motor body sits on (layout)
FINGER_L1, FINGER_L2, FINGER_PIVOT_Z, FINGER_R = 36.0, 28.0, 29.0, 20.0
PALM_Z0 = 30.0                      # palm sits on the wrist adapter top (wrist local z = 30)


def frame(x, y, z, origin):
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2] = x, y, z
    T[:3, 3] = origin
    return T


def rod(p1, p2, d):
    """Unit-length cylinder spec scaled to span p1 -> p2 (tendons, springs, Bowden)."""
    p1, p2 = np.asarray(p1, float), np.asarray(p2, float)
    L = max(np.linalg.norm(p2 - p1), 1e-3)
    T = T_align_x(p1, p2)
    T[:3, 0] *= L
    return Cyl(d, 1.0, 10), T


class Arm:
    """config: 'short' | 'medium' | 'long' (4 / 8 / 12 segments -> 5 / 9 / 13 joints)."""

    def __init__(self, config="medium", pose=(0.0, 0.0, 0.0), geom=G0, base=True, joystick=True):
        self.config = config
        self.n_seg = CONFIGS[config]
        self.n_joint = self.n_seg + 1
        self.geom = geom
        self.title = f"Continuum arm, {config} ({self.n_seg} segments)"
        self.slug = config
        self.id = 0
        self.with_base = base
        self.with_joystick = joystick
        self.pose_fn = None
        self.parts = self._build(*pose)
        self._assign()
        self._rest = {p.name: p.T.copy() for p in self.parts}

    # ------------------------------------------------------------------ placements
    def _build(self, theta, phi, grip, explode_seq=None):
        g = self.geom
        P: list[Part] = []
        add = P.append
        n = self.n_joint
        # ---------------- arm chain
        base_top = H(p=(0, 0, ADAPTER_TOP))
        frames, _ = segment_frames([theta / n] * n, [phi] * n, base_top, g)
        seg_frames, wrist = frames[:-1], frames[-1]
        add(cq_part("base_adapter", "", "pla", "base_adapter", T_translate(0, 0, Z_TOP), desc="Base adapter (fixed vertebra)",
                    category="arm", group="arm", step=3))
        lower_faces = [base_top] + [F @ H(p=(0, 0, g.t)) for F in seg_frames]       # face below each joint
        upper_faces = seg_frames + [wrist]                                            # face above each joint
        for k, F in enumerate(seg_frames):
            add(cq_part(f"segment{k + 1:02d}", "", "pla", "segment", F, desc="Triangular segment (vertebra)", category="segment",
                        group="arm", step=4 + k))
            add(cq_part(f"clip{k + 1:02d}", "", "pla", "socket_clip", F @ H(p=(0, 0, -4.0)), desc="Socket lock clip",
                        category="segment", group="arm", step=4 + k))
            for i, a in enumerate(PHI_T):
                c = np.array([g.r_t * math.cos(a), g.r_t * math.sin(a), 0.0])
                add(cq_part(f"guide{k + 1:02d}_{i}", "", "pla", "tendon_guide", F @ H(p=c), desc="Tendon guide bushing",
                            category="segment", group="arm", step=4 + k))
        add(cq_part("clip_wrist", "", "pla", "socket_clip", wrist @ H(p=(0, 0, -4.0)), desc="Socket lock clip", category="segment",
                    group="arm", step=4 + self.n_seg))
        for j, (Lf, Uf) in enumerate(zip(lower_faces, upper_faces)):      # spring seats + springs at every joint
            for i, a in enumerate(PHI_S):
                c = np.array([g.r_s * math.cos(a), g.r_s * math.sin(a), 0.0])
                lo = Lf @ H(p=c - (0, 0, g.pocket))
                up = Uf @ H(rot_axis((1, 0, 0), math.pi), p=c + (0, 0, g.pocket))
                add(cq_part(f"seat{j:02d}_{i}a", "", "pla", "spring_seat", lo, desc="Spring seat (backbone support)",
                            category="segment", group="arm", step=4 + j))
                add(cq_part(f"seat{j:02d}_{i}b", "", "pla", "spring_seat", up, desc="Spring seat (backbone support)",
                            category="segment", group="arm", step=4 + j))
                p1 = (lo @ np.array([0, 0, g.seat_t + 0.6, 1]))[:3]          # straight proxy of a curved spring
                p2 = (up @ np.array([0, 0, g.seat_t + 0.6, 1]))[:3]
                _, T = rod(p1, p2, 6.0)
                spec = CQ("tube_x", od=6.0, id_=4.3)
                P.append(Part(f"spring{j:02d}_{i}", "", "steel", spec, T, desc="Compression spring 6 OD x 21 mm, ~2 N/mm", category="spring",
                              group="arm", step=4 + j))
        add(cq_part("wrist", "", "pla", "wrist_adapter", wrist, desc="Tapered wrist adapter (tendon anchors)", category="wrist",
                    group="arm", step=5 + self.n_seg))
        # ---------------- tendons through the arm
        tend_pts = {i: [] for i in range(3)}
        for i, a in enumerate(PHI_T):
            c = np.array([g.r_t * math.cos(a), g.r_t * math.sin(a), 0.0, 1.0])
            tend_pts[i].append(np.array([g.r_t * math.cos(a), g.r_t * math.sin(a), Z_TENDON + 5.0]))  # idler tangent (vertical run)
            tend_pts[i].append((base_top @ c)[:3])
            for F in seg_frames:
                tend_pts[i].append((F @ c)[:3])
                tend_pts[i].append((F @ (c + (0, 0, g.t, 0)))[:3])
            tend_pts[i].append((wrist @ (c + (0, 0, 10.0, 0)))[:3])
        # ---------------- gripper
        palm_T = wrist @ H(p=(0, 0, PALM_Z0))
        add(cq_part("palm", "", "pla", "palm", palm_T, desc="Gripper palm", category="gripper", group="gripper", step=6 + self.n_seg))
        add(cq_part("yoke", "", "pla", "yoke", palm_T @ H(p=(0, 0, 8.0 - 4.0 * grip)), desc="Floating tri-yoke (force equaliser)",
                    category="gripper", group="gripper", step=6 + self.n_seg))
        q1 = math.radians(18 - 18 * grip)        # proximal: +18 deg open (outward) .. 0 closed on nothing
        q2 = math.radians(-22 * grip)            # distal relative: 0 .. -22 deg (pads just meet at the centre)
        for i, a in enumerate(PHI_T):
            Fb = palm_T @ H(rot_axis((0, 0, 1), a)) @ H(p=(FINGER_R, 0, FINGER_PIVOT_Z))
            F1 = Fb @ H(rot_axis((0, 1, 0), q1))
            F2 = F1 @ H(p=(0, 0, FINGER_L1)) @ H(rot_axis((0, 1, 0), q2))
            add(cq_part(f"prox{i}", "", "pla", "finger_proximal", F1, desc="Finger proximal link", category="gripper", group="gripper",
                        step=7 + self.n_seg))
            add(cq_part(f"dist{i}", "", "pla", "finger_distal", F2, desc="Finger distal link", category="gripper", group="gripper",
                        step=7 + self.n_seg))
            add(cq_part(f"padp{i}", "", "silicone", "finger_pad", F1 @ H(p=(-4.4, 0, FINGER_L1 / 2)), desc="Gripping pad (TPU / silicone)",
                        category="gripper", group="gripper", step=8 + self.n_seg, L=21.0, w=8.0))
            add(cq_part(f"padd{i}", "", "silicone", "finger_pad", F2 @ H(p=(-4.4, 0, FINGER_L2 / 2)), desc="Gripping pad, small",
                        category="gripper", group="gripper", step=8 + self.n_seg, L=13.0, w=3.6))
            for nm, Fp in (("pin_b", Fb), ("pin_m", F1 @ H(p=(0, 0, FINGER_L1)))):
                P.append(Part(f"{nm}{i}", "", "hardware", Cyl(3.0, 15.0, 12), Fp @ H(rot_axis((0, 0, 1), math.pi / 2)),
                              desc="Steel pin 3 x 16 mm", category="gripper", group="gripper", step=7 + self.n_seg))
            # finger tendon: yoke corner -> palm top -> inner channel -> distal anchor
            yc = (palm_T @ np.array([14 * math.cos(a), 14 * math.sin(a), 8.0 - 4.0 * grip + 4.0, 1]))[:3]
            pt = (palm_T @ np.array([14 * math.cos(a), 14 * math.sin(a), 22.5, 1]))[:3]
            c1 = (F1 @ np.array([-1.6, 0, 2.0, 1]))[:3]
            c2 = (F1 @ np.array([-1.6, 0, FINGER_L1 - 2, 1]))[:3]
            c3 = (F2 @ np.array([-1.6, 0, FINGER_L2 - 2, 1]))[:3]
            for k, (u, v) in enumerate(zip([yc, pt, c1, c2], [pt, c1, c2, c3])):
                spec, T = rod(u, v, 0.8)
                P.append(Part(f"ftendon{i}_{k}", "", "tendon", spec, T, desc="Finger tendon (braided PE 0.4 mm)", category="tendon",
                              group="gripper", step=8 + self.n_seg))
        # ---------------- base
        if self.with_base:
            P += self._base(tend_pts)
        else:
            for i in range(3):
                tend_pts[i] = tend_pts[i][1:]          # no base: start the tendons at the adapter
        for i in range(3):
            pts = tend_pts[i]
            for k in range(len(pts) - 1):
                spec, T = rod(pts[k], pts[k + 1], 0.8)
                P.append(Part(f"tendon{i}_{k:02d}", "", "tendon", spec, T, desc="Arm tendon (braided PE 0.5 mm)", category="tendon",
                              group="arm", step=9 + self.n_seg))
        # Bowden: centre line from the palm stop down the bores to below the top plate
        cl = [(palm_T @ np.array([0, 0, 2.0, 1]))[:3], (wrist @ np.array([0, 0, -g.g / 2, 1]))[:3]]
        for F in reversed(seg_frames):
            cl.append((F @ np.array([0, 0, -g.g / 2, 1]))[:3])
        cl += [np.array([0, 0, ADAPTER_TOP]), np.array([0, 0, Z_TOP - 12.0])]
        for k in range(len(cl) - 1):
            spec, T = rod(cl[k], cl[k + 1], 4.0)
            P.append(Part(f"bowden{k:02d}", "", "tendon", spec, T, desc="Gripper Bowden cable (4 mm PTFE + 0.5 mm braid)",
                          category="tendon", group="arm", step=9 + self.n_seg, color=(0.85, 0.85, 0.82)))
        if self.with_joystick:
            P += self._joystick()
        for p in P:
            p.explode = self._explode_vec(p)
        return P

    def _base(self, tend_pts):
        P = []
        add = P.append
        add(cq_part("base_tray", "", "pla", "base_tray", np.eye(4), desc="Base enclosure tray", category="base", group="base", step=1))
        add(cq_part("base_top", "", "pla", "base_top", T_translate(0, 0, TRAY_H), desc="Base top plate", category="base_top", group="base",
                    step=2))
        for sx in (-1, 1):
            add(cq_part(f"panel{sx:+d}", "", "pla", "maintenance_panel", T_translate(sx * 121.5, 0, 3 + 12 + 30),
                        desc="Removable maintenance panel", category="panel", group="base", step=2))
        for i, a in enumerate(PHI_T):
            r = np.array([math.cos(a), math.sin(a), 0.0])
            t = np.array([-math.sin(a), math.cos(a), 0.0])
            z = np.array([0, 0, 1.0])
            side = BODY_SIDE[i]
            ts = t * side                                   # unit vector from the spool toward the motor body
            # tensioner (local x = bearing axis = tangent, y = radial, z up)
            Tb = frame(-t, r, z, r * R_IDLER + (0, 0, 3.0))
            add(cq_part(f"tens_body{i}", "", "pla", "tensioner_body", Tb, desc="Tendon tensioner body (spring + tension switch)",
                        category="drive", group="base", step=1))
            add(cq_part(f"tens_slider{i}", "", "pla", "tensioner_slider", frame(-t, r, z, r * R_IDLER + (0, 0, Z_IDLER)),
                        desc="Tensioner slider (623 idler)", category="drive", group="base", step=1))
            add(Part(f"idler{i}", "", "bearing", ("cq", "bearing623", ()), frame(-t, r, z, r * R_IDLER + (0, 0, Z_IDLER)),
                     desc="623ZZ bearing idler", category="drive", group="base", step=1))
            # motor: face plate between the body and the spool; spool on the radial line
            # bracket local +x points from the plate to the motor body; shaft passes back through the plate to the spool
            add(cq_part(f"mount{i}", "", "pla", "motor_mount", frame(ts, np.cross(z, ts), z, r * R_SPOOL + ts * 21.5 + (0, 0, 3.0)),
                        desc="NEMA 17 motor bracket", category="drive", group="base", step=1))
            add(Part(f"motor{i}", "", "commercial", ("cq", "nema17", ()), frame(z, np.cross(-ts, z), -ts, r * R_SPOOL + ts * 24.0 + (0, 0, Z_SHAFT)),
                     desc="NEMA 17 stepper 42 x 42 x 40 mm, 0.40 N m", category="drive", group="base", step=1))
            add(cq_part(f"spool{i}", "", "pla", "spool", frame(z, np.cross(ts, z), ts, r * R_SPOOL - ts * 8.0 + (0, 0, Z_SHAFT)),
                        desc="Tendon spool (r 6 mm)", category="drive", group="base", step=1))
            # tendon in the base: spool top -> idler bottom -> (vertical) handled in tend_pts
            tend_pts[i].insert(0, r * (R_IDLER) + (0, 0, Z_TENDON))
            tend_pts[i].insert(0, r * R_SPOOL + (0, 0, Z_SHAFT + G0.r_spool))
        # gripper servo in the 150 deg sector, Bowden comes down the centre and over to its spool
        a = math.radians(128)
        r = np.array([math.cos(a), math.sin(a), 0.0]); t = np.array([-math.sin(a), math.cos(a), 0.0]); z = np.array([0, 0, 1.0])
        so = r * 82 + (0, 0, 3.0)
        add(cq_part("servo_mount", "", "pla", "servo_mount", frame(r, np.cross(z, r), z, so), desc="Gripper servo cradle",
                    category="drive", group="base", step=1))
        add(Part("servo", "", "commercial", ("cq", "mg996r", ()), frame(r, np.cross(z, r), z, so + (0, 0, 13.25)),
                 desc="MG996R-class servo (gripper)", category="drive", group="base", step=1))
        sp = so + r * 10 + (0, 0, 55.5)
        add(cq_part("servo_spool", "", "pla", "servo_spool", frame(r, np.cross(z, r), z, sp), desc="Gripper servo spool",
                    category="drive", group="base", step=1))
        bow = [np.array([0, 0, Z_TOP - 12.0]), np.array([0, 0, 70.0]), r * 30 + (0, 0, 64.0), sp + (0, 0, 5.0) - r * 10.0]
        for k in range(len(bow) - 1):
            spec, T = rod(bow[k], bow[k + 1], 4.0)
            P.append(Part(f"bowden_base{k}", "", "tendon", spec, T, desc="Gripper Bowden cable", category="tendon", group="base", step=2,
                          color=(0.85, 0.85, 0.82)))
        # electronics
        add(Part("uno", "", "electronics", ("cq", "uno_shield", ()), frame((0, 1, 0), (-1, 0, 0), (0, 0, 1), (0, -80.0, 8.0)),
                 desc="Arduino Uno + CNC shield V3 + 3 x TMC2209", category="electronics", group="base", step=1))
        add(Part("buck", "", "electronics", ("cq", "buck", ()), T_translate(-45, -90, 3.0) @ T_rot("z", 90),
                 desc="Buck converter 12 V -> 6 V (servo)", category="electronics", group="base", step=1))
        add(Part("estop", "", "commercial", ("cq", "estop", ()), T_translate(85, -85, TRAY_H + TOP_T), desc="22 mm latching E-stop (NC)",
                 category="base_top", group="base", step=2, color=(0.85, 0.1, 0.1)))
        add(Part("rocker", "", "commercial", ("cq", "rocker", ()), T_translate(45, -95, TRAY_H + TOP_T), desc="Rocker power switch",
                 category="electronics", group="base", step=2))
        for k, (x, y, ang, L) in enumerate(((75, -100, 0, 60.0), (-85, -95, 90, 40.0))):
            add(cq_part(f"duct{k}", "", "pla", "cable_duct", T_translate(x, y, 3.0) @ T_rot("z", ang), desc="Cable duct (wiring channel)",
                        category="base", group="base", step=1, L=L))
        return P

    def _joystick(self):
        P = []
        o = np.array([0, -215.0, 0.0])
        P.append(cq_part("joy_lid", "", "pla", "joystick_lid", T_translate(*o), desc="Joystick enclosure base plate", category="joystick",
                         group="joystick", step=1))
        P.append(cq_part("joy_box", "", "pla", "joystick_box", T_translate(*(o + (0, 0, 2.4))), desc="Joystick enclosure",
                         category="joystick", group="joystick", step=1))
        P.append(Part("thumbstick", "", "electronics", ("cq", "thumbstick", ()), T_translate(*(o + (-25, 0, 2.4 + 35 - 2.4 - 1.6 - 12))),
                      desc="Analog thumb joystick (KY-023 type)", category="joystick", group="joystick", step=1))
        P.append(Part("pot", "", "electronics", ("cq", "pot", ()), T_translate(*(o + (20, 12, 2.4 + 35 - 2.4))), desc="10 k potentiometer (gripper)",
                      category="joystick", group="joystick", step=1))
        return P

    def _explode_vec(self, p):
        c = p.mesh.center_mass
        if p.group == "gripper":
            return (0, 0, 160.0 + (25 if p.category == "tendon" else 0))
        if p.group == "arm":
            if p.name.startswith(("segment", "clip", "guide", "seat", "spring")):
                k = int("".join(ch for ch in p.name if ch.isdigit())[:2] or 0)
                return (0, 0, 14.0 * (k + 1))
            if p.name == "wrist":
                return (0, 0, 14.0 * (self.n_seg + 2))
            return (0, 0, 8.0)
        if p.group == "base":
            if p.name == "base_top" or p.name in ("estop", "rocker"):
                return (0, 0, 70.0)
            if p.name.startswith("panel"):
                return (60.0 * np.sign(c[0]), 0, 0)
            if p.name == "base_tray":
                return (0, 0, 0)
            return (0, 0, 30.0)
        return (0, 0, 0)

    def _assign(self):
        pre = {"pla": "P", "steel": "S", "commercial": "C", "electronics": "E", "hardware": "H", "tendon": "T", "silicone": "D",
               "bearing": "B"}
        seen, n = {}, {}
        for p in self.parts:
            k = (p.kind, p.spec if p.kind not in ("tendon", "steel") else p.desc)
            if k not in seen:
                n[p.kind] = n.get(p.kind, 0) + 1
                seen[k] = f"{pre[p.kind]}{n[p.kind]:02d}"
            p.pid = seen[k]

    # ------------------------------------------------------------------ posing
    def pose_parts(self, theta, phi, grip):
        new = {p.name: p for p in self._build(theta, phi, grip)}
        return [(p, new[p.name].T @ np.linalg.inv(p.T) if p.kind not in ("tendon", "steel") else None) for p in self.parts], new

    def parts_at(self, s):
        if self.pose_fn is None:
            return [(p, np.eye(4)) for p in self.parts]
        theta, phi, grip = self.pose_fn(s)
        new = {p.name: p for p in self._build(theta, phi, grip)}
        out = []
        for p in self.parts:
            q = new[p.name]
            if q.spec == p.spec:
                out.append((p, q.T @ np.linalg.inv(p.T)))
            else:
                out.append((q, np.eye(4)))
        return out
