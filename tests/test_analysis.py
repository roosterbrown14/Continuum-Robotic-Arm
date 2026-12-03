import math

import numpy as np
import pytest

from armlib import analysis as A
from armlib.build import masses


@pytest.fixture(scope="module", autouse=True)
def _masses():
    masses()


def test_straight_unloaded_tensions_equal_pretension():
    T, _ = A.joint_tensions(0.0, 0.0, 9, 0.0)
    assert np.allclose(T, A.P0.T_pre, atol=1e-6)


def test_tension_rises_with_payload_and_bend():
    a = A.motor_tensions(1.0, math.radians(90), 9, 0.0).max()
    b = A.motor_tensions(1.0, math.radians(90), 9, 0.1).max()
    c = A.motor_tensions(2.0, math.radians(90), 9, 0.1).max()
    assert b > a and c > b


def test_payload_decreases_with_length():
    p = [A.payload_capacity(n, None, A.G0, A.P0, 6) for n in (5, 9, 13)]
    assert p[0] > p[1] > p[2] >= 0


def test_allowable_tension_positive():
    T, parts = A.allowable_tension()
    assert 10 < T < 60 and T == min(parts.values())


def test_gripper_force_drops_with_bend():
    assert A.gripper_force(0.0)["T_palm"] > A.gripper_force(2.0)["T_palm"] > 0
