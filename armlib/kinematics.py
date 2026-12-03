"""Kinematics of the tendon-driven segmented continuum arm.

Every joint is a ball pivot midway between the top face of one triangular disc and the bottom face of the next
(gap g).  Three tendons pass through every disc at radius r_t, 120 deg apart (angles PHI_T).  A bend of the whole arm
is described by (theta, phi): total bend angle theta, distributed equally over N joints (alpha = theta / N, the
constant-curvature assumption, valid when the joint springs are equal and gravity / friction are small), bending
toward the direction phi (measured from +x in the base plane).

Exact tendon length across one joint (derived in docs/math.md and implemented identically in the firmware):
    a = r_t cos(phi_i - phi)       (tendon's radial offset along the bend direction)
    dx = a (cos(alpha) - 1) + (g/2) sin(alpha)
    dz = -a sin(alpha) + (g/2)(1 + cos(alpha))
    l  = sqrt(dx^2 + b^2 * 0 + dz^2)    (the component perpendicular to the bend plane is unchanged)
Small-angle form: l - g ~= -a alpha  ->  whole arm  dL_i ~= -r_t theta cos(phi_i - phi).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

PHI_T = np.radians([90.0, 210.0, 330.0])     # tendon A, B, C angular positions
PHI_S = np.radians([30.0, 150.0, 270.0])     # restoring springs, between the tendons


@dataclass(frozen=True)
class Geom:
    R_disc: float = 34.0      # mm, corner-tip radius of the rounded-triangle disc (sharp triangle R 42, corner fillet 8)
    t: float = 6.0            # mm, disc thickness
    g: float = 14.0           # mm, gap between discs (ball pivot in the middle)
    r_t: float = 26.0         # mm, tendon channel radius
    r_s: float = 15.0         # mm, spring radius
    alpha_max_deg: float = 15.0   # mechanical stop per joint (conical socket rim)
    d_ball: float = 14.0      # mm
    bore: float = 4.6         # mm, central bore (gripper Bowden cable, 4 mm PTFE tube)
    spring_k: float = 2.0     # N/mm per spring (ASSUMED rate: 6 mm OD x 0.8-0.9 mm wire x 21 mm free; measure yours)
    spring_free: float = 21.0 # mm
    pocket: float = 3.0       # mm, spring pocket depth each side
    seat_t: float = 1.5       # mm, printed spring-seat washer in each pocket
    r_spool: float = 6.0      # mm, effective tendon spool radius
    steps_rev: int = 200 * 16 # full steps x microsteps

    @property
    def pitch(self):
        return self.t + self.g

    @property
    def k_theta(self):
        """Joint bending stiffness from the 3 springs, N mm / rad (M = 1.5 k r_s^2 alpha, isotropic)."""
        return 1.5 * self.spring_k * self.r_s ** 2

    @property
    def spring_preload(self):
        return self.spring_k * (self.spring_free - self.spring_installed)

    @property
    def spring_installed(self):
        return self.g + 2 * (self.pocket - self.seat_t)

    @property
    def alpha_max(self):
        return math.radians(self.alpha_max_deg)


G0 = Geom()

CONFIGS = {"short": 4, "medium": 8, "long": 12}


def joint_length(alpha, a, g):
    """Exact tendon chord length across one joint for radial offset a along the bend direction."""
    dx = a * (math.cos(alpha) - 1.0) + 0.5 * g * math.sin(alpha)
    dz = -a * math.sin(alpha) + 0.5 * g * (1.0 + math.cos(alpha))
    return math.hypot(dx, dz)


def tendon_displacements(theta, phi, n, geom: Geom = G0, exact=True):
    """Change in tendon length dL_i (mm, negative = shorter = pulled in) for a bend (theta, phi) over n joints."""
    alpha = theta / n
    out = []
    for p in PHI_T:
        a = geom.r_t * math.cos(p - phi)
        if exact:
            out.append(n * (joint_length(alpha, a, geom.g) - geom.g))
        else:
            out.append(-geom.r_t * theta * math.cos(p - phi))
    return np.array(out)


def motor_steps(dL, geom: Geom = G0):
    """Spool steps for tendon length changes (positive steps wind the tendon in, i.e. dL < 0)."""
    return np.round(-np.asarray(dL) / (2 * math.pi * geom.r_spool) * geom.steps_rev).astype(int)


def theta_limit(n_seg, geom: Geom = G0):
    """Commanded bend limit (rad), identical to THETA_LIMIT in the firmware: 95 % of the mechanical stop limit and,
    for the long (12-segment) arm, 160 deg so the gripper cannot reach the base enclosure (analysis.theta_limits)."""
    lim = 0.95 * (n_seg + 1) * geom.alpha_max
    return min(lim, math.radians(160.0)) if n_seg >= 12 else lim


def joystick_to_bend(jx, jy, theta_max, dead=0.08, expo=0.3):
    """Joystick (-1..1, -1..1) -> (theta, phi).  Radial deadzone, expo curve, magnitude clipped to 1."""
    m = math.hypot(jx, jy)
    if m < dead:
        return 0.0, 0.0
    m = min(1.0, (m - dead) / (1.0 - dead))
    m = (1 - expo) * m + expo * m ** 3
    return theta_max * m, math.atan2(jy, jx)


# ------------------------------------------------------------------ forward kinematics (frames)
def rot_axis(u, ang):
    u = np.asarray(u, float)
    u = u / np.linalg.norm(u)
    K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K


def H(R=None, p=(0, 0, 0)):
    T = np.eye(4)
    if R is not None:
        T[:3, :3] = R
    T[:3, 3] = p
    return T


def joint_T(alpha, phi, geom: Geom = G0):
    """Transform from the top face of a disc to the bottom face of the next disc."""
    u = (-math.sin(phi), math.cos(phi), 0.0)              # rotation axis: bending toward +phi
    half = H(p=(0, 0, geom.g / 2))
    return half @ H(rot_axis(u, alpha)) @ half


def segment_frames(alphas, phis, base_top=np.eye(4), geom: Geom = G0):
    """Bottom-face frames of every segment for per-joint angles (alphas[j], phis[j]), j = 0..n-1.
    Joint 0 is between the base adapter's top face (base_top) and segment 1."""
    frames = []
    T = base_top.copy()
    for a, p in zip(alphas, phis):
        T = T @ joint_T(a, p, geom)
        frames.append(T.copy())
        T = T @ H(p=(0, 0, geom.t))                       # through the disc to its top face
    return frames, T                                      # T = top face of the last segment


def tip_frame(theta, phi, n, base_top=np.eye(4), geom: Geom = G0, alphas=None):
    al = alphas if alphas is not None else [theta / n] * n
    _, T = segment_frames(al, [phi] * n, base_top, geom)
    return T


def cc_tip_position(theta, phi, n, geom: Geom = G0):
    """Constant-curvature closed form for comparison: arc of length n*pitch (approximate)."""
    L = n * geom.pitch
    if abs(theta) < 1e-9:
        return np.array([0, 0, L])
    r = L / theta
    return np.array([r * (1 - math.cos(theta)) * math.cos(phi), r * (1 - math.cos(theta)) * math.sin(phi), r * math.sin(theta)])
