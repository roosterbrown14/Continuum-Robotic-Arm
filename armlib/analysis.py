"""Engineering analysis (analytical / numerical models, NOT physical tests and NOT FEA).

Statics of the joint chain:
  * every joint is a frictionless ball pivot with three restoring springs (k_theta = 1.5 k r_s^2);
  * tendon forces are computed from the exact disc-hole geometry (moment about each pivot);
  * gravity of every distal part and the payload acts at its centre of mass;
  * three pull-only tendons: the 2 moment equations leave one free parameter (equal tension in all three),
    chosen so the slackest tendon keeps the pretension T_pre (minimum max-tension solution);
  * friction along the arm: capstan law T_base = T_joint * exp(mu * wrap), wrap = bend accumulated below that joint.
Inputs tagged ASSUMED are typical values to be replaced by measurements (docs/testing-guide.md).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from .kinematics import CONFIGS, G0, PHI_T, Geom, H, segment_frames

G = 9.81


@dataclass(frozen=True)
class Params:
    T_pre: float = 8.0          # N, tendon pretension (balances the 3 x 8 N spring preload: joints near zero axial load)
    mu_guide: float = 0.15      # tendon-on-guide friction (PE braid on PETG/PTFE)          ASSUMED
    mu_bowden: float = 0.15     # gripper cable in PTFE                                     ASSUMED
    EA_tendon: float = 5000.0   # N, braided UHMWPE 0.5 mm (~4 % elongation at ~220 N break) ASSUMED
    tendon_break: float = 220.0 # N, 50 lb braid                                            ASSUMED (typical listing)
    knot_eff: float = 0.6       # knot / crimp efficiency
    sf_tendon: float = 4.0
    stepper_hold: float = 0.40  # N m, NEMA 17 40 mm (17HS4401 class)                      ASSUMED typical
    stepper_usable: float = 0.55    # fraction of holding torque usable at low speed with 1/16 microstepping
    sf_motor: float = 1.5
    spool_eff: float = 0.95
    servo_stall: float = 1.0    # N m at 6 V, MG996R-class                                 ASSUMED typical
    servo_usable: float = 0.5
    servo_spool_r: float = 10.0 # mm
    base_mass_ballast: float = 0.0  # kg extra ballast in the pocket
    clearance: float = 0.10     # mm radial ball-socket clearance (TOL)
    l_base_path: float = 110.0  # mm tendon length inside the base (spool -> idler -> plate -> adapter)


P0 = Params()

# Masses (kg) from the CAD volumes x density x effective fill (see build: data/masses.csv).  Filled in by set_masses().
MASS = dict(segment=0.0, joint_hw=0.0, wrist=0.0, gripper=0.0, base=0.0, bowden_per_mm=0.021e-3)


def set_masses(m):
    MASS.update(m)


# ------------------------------------------------------------------ geometry helpers
def frames(theta, phi, n_joint, geom=G0):
    base_top = H(p=(0, 0, 0.0))
    F, _ = segment_frames([theta / n_joint] * n_joint, [phi] * n_joint, base_top, geom)
    lower = [base_top] + [f @ H(p=(0, 0, geom.t)) for f in F[:-1]]
    return F, lower


def mass_points(theta, phi, n_joint, payload, geom=G0):
    """List of (mass kg, position mm) for everything above the base adapter."""
    F, _ = frames(theta, phi, n_joint, geom)
    pts = []
    for f in F[:-1]:                                           # segments (CoM ~ mid-disc incl. ball / socket)
        pts.append((MASS["segment"] + MASS["joint_hw"] + MASS["bowden_per_mm"] * geom.pitch, (f @ np.array([0, 0, geom.t / 2, 1]))[:3]))
    W = F[-1]
    pts.append((MASS["wrist"] + MASS["joint_hw"], (W @ np.array([0, 0, 14.0, 1]))[:3]))
    pts.append((MASS["gripper"], (W @ np.array([0, 0, 30.0 + 30.0, 1]))[:3]))
    pts.append((payload, (W @ np.array([0, 0, 30.0 + 75.0, 1]))[:3]))   # object held between the fingertips
    return pts


def tendon_moment_matrix(f_lower, f_upper, pivot, geom=G0):
    """3 x 3: columns = moment about the pivot per newton of tendon i (world frame)."""
    A = np.zeros((3, 3))
    for i, a in enumerate(PHI_T):
        c = np.array([geom.r_t * math.cos(a), geom.r_t * math.sin(a), 0.0, 1.0])
        Pl = (f_lower @ c)[:3]                     # hole exit on the lower disc's top face
        Qu = (f_upper @ c)[:3]                     # hole entry on the upper disc's bottom face
        d = (Pl - Qu) / np.linalg.norm(Pl - Qu)    # force on the upper (distal) body points toward the lower hole
        A[:, i] = np.cross(Qu - pivot, d)
    return A


def joint_tensions(theta, phi, n_joint, payload=0.0, geom=G0, prm=P0):
    """Tendon tensions needed at every joint (N), shape (n_joint, 3), and the gravity moments (N mm)."""
    F, lower = frames(theta, phi, n_joint, geom)
    pts = mass_points(theta, phi, n_joint, payload, geom)
    alpha = theta / n_joint
    out, Mg_list = [], []
    for j in range(n_joint):
        fl, fu = lower[j], F[j]
        pivot = (fl @ np.array([0, 0, geom.g / 2, 1]))[:3]
        # distal masses: everything carried by joint j (segments j.. , wrist, gripper, payload)
        Mg = np.zeros(3)
        for k, (m, p) in enumerate(pts):
            if k >= j:
                Mg += np.cross(p - pivot, np.array([0, 0, -m * G]))
        bend_axis = fl[:3, :3] @ np.array([-math.sin(phi), math.cos(phi), 0.0])
        Ms = -geom.k_theta * alpha * bend_axis                     # spring moment on the distal body (restoring)
        A = tendon_moment_matrix(fl, fu, pivot, geom)
        b = -(Mg + Ms)                                             # tendons must supply this moment
        # project onto the joint's bending plane (torsion about the local z is carried by the springs in shear)
        zl = fl[:3, :3] @ np.array([0, 0, 1.0])
        Pp = np.eye(3) - np.outer(zl, zl)
        A2, b2 = Pp @ A, Pp @ b
        T0, *_ = np.linalg.lstsq(A2, b2, rcond=None)
        nvec = np.ones(3)                                          # equal tension adds (almost) no bending moment
        T = T0 + (prm.T_pre - T0.min()) * nvec
        out.append(T)
        Mg_list.append(np.linalg.norm(Pp @ Mg))
    return np.array(out), np.array(Mg_list)


def motor_tensions(theta, phi, n_joint, payload=0.0, geom=G0, prm=P0):
    """Tension each motor must hold (N) including capstan friction to the most demanding joint."""
    T, _ = joint_tensions(theta, phi, n_joint, payload, geom, prm)
    alpha = abs(theta) / n_joint
    wrap = np.arange(n_joint) * alpha                              # bend accumulated below joint j
    return (T * np.exp(prm.mu_guide * wrap)[:, None]).max(axis=0)


def allowable_tension(prm=P0, geom=G0):
    motor = prm.stepper_hold * prm.stepper_usable * prm.spool_eff / (geom.r_spool / 1000) / prm.sf_motor
    tendon = prm.tendon_break * prm.knot_eff / prm.sf_tendon
    return min(motor, tendon), dict(motor=motor, tendon=tendon)


# ------------------------------------------------------------------ workspace
Z_BASE_TOP = 0.0                    # analysis frame: base adapter disc top at z = 0; base plate 11 mm below


def theta_limits(n_joint, geom=G0, half_base=120.0, margin=15.0):
    """Mechanical max bend and the max bend before the gripper reaches the base enclosure (all directions)."""
    th_mech = n_joint * geom.alpha_max
    safe = th_mech
    for th in np.linspace(0, th_mech, 200):
        for phi in (0.0, math.radians(45)):
            pts = [p for _, p in mass_points(th, phi, n_joint, 0.0, geom)]
            F, _ = frames(th, phi, n_joint, geom)
            tip = (F[-1] @ np.array([0, 0, 30.0 + 75.0, 1]))[:3]
            for p in pts + [tip]:
                lim_r = half_base / max(abs(math.cos(phi)), abs(math.sin(phi))) + margin
                if p[2] < -11.0 + margin and math.hypot(p[0], p[1]) < lim_r:
                    return th_mech, th - (th_mech / 200)
    return th_mech, safe


def tip_position(theta, phi, n_joint, geom=G0, alphas=None):
    al = alphas if alphas is not None else [theta / n_joint] * n_joint
    F, _ = segment_frames(al, [phi] * n_joint, H(), geom)
    return (F[-1] @ np.array([0, 0, 30.0 + 75.0, 1]))[:3]


# ------------------------------------------------------------------ payload
@lru_cache(maxsize=None)
def payload_capacity(n_joint, theta_max=None, geom=G0, prm=P0, n_theta=16):
    """Largest payload (kg) for which every motor tension stays below the allowable over 0..theta_max, all directions."""
    T_allow, _ = allowable_tension(prm, geom)
    th_max = theta_max if theta_max is not None else theta_limits(n_joint, geom)[1]

    def ok(m):
        for th in np.linspace(0, th_max, n_theta):
            for phi in np.radians([90, 120, 150, 180, 210, 240, 270]):        # bend toward / between tendons
                if motor_tensions(th, phi, n_joint, m, geom, prm).max() > T_allow:
                    return False
        return True

    if not ok(0.0):
        return 0.0
    lo, hi = 0.0, 3.0
    for _ in range(18):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    return lo


# ------------------------------------------------------------------ deformation / accuracy
def gravity_redistribution(theta, phi, n_joint, payload, geom=G0):
    """With the tendon lengths fixed, the joint angles redistribute under gravity (springs are the only
    distribution mechanism): alpha_j = theta/n + (M_j - mean M)/k_theta.  Returns tip error (mm)."""
    _, Mg = joint_tensions(theta, phi, n_joint, payload, geom)
    al = np.full(n_joint, theta / n_joint) + (Mg - Mg.mean()) / geom.k_theta
    am = geom.alpha_max
    for _ in range(50):                       # project onto sum(alpha) = theta with the mechanical stops
        al = np.clip(al, -am, am)
        free = np.abs(al) < am - 1e-9
        r = theta - al.sum()
        if abs(r) < 1e-9 or not free.any():
            break
        al[free] += r / free.sum()
    return float(np.linalg.norm(tip_position(theta, phi, n_joint, geom, al) - tip_position(theta, phi, n_joint, geom)))


def accuracy_budget(n_joint, payload=0.0, theta=None, geom=G0, prm=P0):
    """Tip error contributions (mm, 1-sigma-ish estimates)."""
    th = theta if theta is not None else 0.6 * theta_limits(n_joint, geom)[1]
    phi = math.radians(90)
    L_lever = np.linalg.norm(tip_position(th, phi, n_joint, geom) - np.array([0, 0, 0.0]))
    L_t = prm.l_base_path + n_joint * geom.pitch
    T = motor_tensions(th, phi, n_joint, payload, geom, prm)
    # 1 quantisation: one microstep of tendon -> bend change dl / r_t
    dl_step = 2 * math.pi * geom.r_spool / geom.steps_rev
    e_step = L_lever * dl_step / geom.r_t
    # 2 tendon stretch (uncompensated): load change from unloaded straight to this pose
    dT = T.max() - prm.T_pre
    e_stretch = L_lever * (dT * L_t / prm.EA_tendon) / geom.r_t
    # 3 friction hysteresis: on reversal the tension must change by 2 * T * (e^(mu wrap) - 1) before the tip moves
    wrap = th
    dT_h = 2 * T.mean() * (math.exp(prm.mu_guide * wrap) - 1)
    e_hyst = L_lever * (dT_h * L_t / prm.EA_tendon) / geom.r_t
    # 4 joint clearance: lateral play at each ball, accumulated (random walk)
    e_clear = math.sqrt(n_joint) * prm.clearance * 2
    # 5 model error: gravity redistribution vs the constant-curvature assumption
    e_model = gravity_redistribution(th, phi, n_joint, payload, geom)
    rep = math.sqrt(e_step ** 2 + e_hyst ** 2 + e_clear ** 2)
    acc = math.sqrt(rep ** 2 + e_stretch ** 2 + e_model ** 2)
    return dict(quantisation=e_step, stretch=e_stretch, hysteresis=e_hyst, clearance=e_clear, model=e_model,
                repeatability=rep, accuracy=acc, theta=th)


# ------------------------------------------------------------------ base stability
def base_stability(n_joint, payload, base_mass, half_base=120.0, dyn=1.5, geom=G0):
    """Tipping safety factor about the base edge the arm leans toward (x = +half_base), worst pose over the safe
    bend range.  SF = restoring moment of the base / (dyn x overturning moment of arm + payload beyond the edge)."""
    th_safe = theta_limits(n_joint, geom)[1]
    worst, worst_th = math.inf, 0.0
    for th in np.linspace(0, th_safe, 40):
        pts = mass_points(th, 0.0, n_joint, payload, geom)
        M_o = sum(m * G * (p[0] - half_base) for m, p in pts) / 1000      # N m (negative = arm CoM inside the footprint)
        M_r = base_mass * G * half_base / 1000
        sf = math.inf if M_o <= 0 else M_r / (dyn * M_o)
        if sf < worst:
            worst, worst_th = sf, th
    # also the arm's own moment about the base centre (for the report)
    return worst, worst_th


# ------------------------------------------------------------------ gripper
FINGER_D1, FINGER_D2 = 6.0, 3.0      # mm tendon moment arms at the base and middle finger joints (from the CAD routing)
FINGER_L1C, FINGER_L2C = 18.0, 14.0  # mm contact points on proximal / distal pads
RETURN_TORQUE = 15.0                 # N mm elastic-return torque per joint at closure (ASSUMED rubber band)


def gripper_force(theta_arm, prm=P0):
    T_servo = prm.servo_stall * prm.servo_usable / (prm.servo_spool_r / 1000)            # N at the servo spool
    wrap = abs(theta_arm) + math.pi / 2 + math.radians(60)                               # arm bend + base routing bends
    T_palm = T_servo * math.exp(-prm.mu_bowden * wrap)
    T_f = T_palm / 3
    F_tip = max((T_f * FINGER_D2 - RETURN_TORQUE) / FINGER_L2C, 0.0)                     # distal (pinch) contact force
    tau1 = T_f * FINGER_D1 - RETURN_TORQUE
    return dict(T_servo=T_servo, T_palm=T_palm, T_finger=T_f, F_tip=F_tip, tau1=tau1,
                hold_mass_kg=3 * F_tip * 0.8 / G)                                         # mu 0.8 silicone on dry objects
