import math

import numpy as np
import pytest

from armlib.kinematics import (CONFIGS, G0, cc_tip_position, joint_length, joystick_to_bend, motor_steps, tendon_displacements,
                               theta_limit, tip_frame)


def test_straight_arm_has_no_displacement():
    assert np.allclose(tendon_displacements(0.0, 0.3, 9), 0.0)


def test_joint_length_straight_equals_gap():
    for a in (-26, 0, 13, 26):
        assert joint_length(0.0, a, G0.g) == pytest.approx(G0.g)


@pytest.mark.parametrize("phi", np.radians([0, 37, 90, 200, 300]))
def test_small_angle_matches_linear_form(phi):
    ex = tendon_displacements(0.05, phi, 9)
    li = tendon_displacements(0.05, phi, 9, exact=False)
    assert np.allclose(ex, li, atol=0.02)


def test_bending_toward_tendon_shortens_it_most():
    dL = tendon_displacements(1.0, math.radians(90), 9)       # tendon A is at 90 deg
    assert dL[0] < 0 and dL[1] > 0 and dL[2] > 0
    assert dL[1] == pytest.approx(dL[2], rel=1e-6)


def test_linear_sum_is_zero_exact_sum_negative():
    assert abs(tendon_displacements(1.2, 0.4, 9, exact=False).sum()) < 1e-9
    assert tendon_displacements(1.2, 0.4, 9).sum() < 0


def test_steps_sign_and_scale():
    s = motor_steps([-2 * math.pi * G0.r_spool])                # one spool turn wound in
    assert s[0] == G0.steps_rev


def test_joystick_deadzone_and_limit():
    assert joystick_to_bend(0.05, 0.0, 1.0) == (0.0, 0.0)
    th, ph = joystick_to_bend(1.0, 1.0, 2.0)
    assert th == pytest.approx(2.0) and ph == pytest.approx(math.pi / 4)


def test_theta_limits():
    assert theta_limit(4) == pytest.approx(0.95 * 5 * G0.alpha_max)
    assert math.degrees(theta_limit(12)) == pytest.approx(160.0)


def test_chain_tip_close_to_constant_curvature():
    n = CONFIGS["medium"] + 1
    for th in (0.3, 1.0, 2.0):
        T = tip_frame(th, 0.0, n)
        cc = cc_tip_position(th, 0.0, n)
        assert np.linalg.norm(T[:3, 3] - cc) < 0.03 * n * G0.pitch
