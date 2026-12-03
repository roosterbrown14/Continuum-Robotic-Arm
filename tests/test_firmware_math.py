"""Compile firmware/continuum_arm/arm_math.h on the host and compare it with the Python model."""
import math
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from armlib.kinematics import G0, joystick_to_bend, motor_steps, tendon_displacements

ROOT = Path(__file__).resolve().parents[1]
CASES = [(0.0, 0.0, 9), (0.5, 0.2, 9), (1.0, -1.0, 9), (-0.7, 0.4, 5), (0.05, 0.02, 13), (0.0, -1.0, 13)]


@pytest.fixture(scope="module")
def host_bin(tmp_path_factory):
    if not shutil.which("g++"):
        pytest.skip("g++ not available")
    d = tmp_path_factory.mktemp("fw")
    src = d / "t.cpp"
    src.write_text('#include <cstdio>\n#include <cstdlib>\n#include "arm_math.h"\nint main(int c, char**v){\n'
                   ' float jx=atof(v[1]), jy=atof(v[2]); int n=atoi(v[3]); float lim=atof(v[4]);\n'
                   ' arm::Bend b=arm::joystickToBend(jx,jy,lim); float dL[3]; arm::tendonDisplacements(b.theta,b.phi,n,dL);\n'
                   ' printf("%.6f %.6f %.6f %.6f %.6f %ld %ld %ld\\n", b.theta,b.phi,dL[0],dL[1],dL[2],'
                   ' arm::stepsFor(dL[0]),arm::stepsFor(dL[1]),arm::stepsFor(dL[2])); }\n')
    exe = d / "t"
    subprocess.run(["g++", "-O1", "-I", str(ROOT / "firmware" / "continuum_arm"), str(src), "-o", str(exe), "-lm"], check=True)
    return exe


@pytest.mark.parametrize("jx,jy,n", CASES)
def test_firmware_matches_python(host_bin, jx, jy, n):
    lim = 0.95 * n * G0.alpha_max
    out = subprocess.run([str(host_bin), str(jx), str(jy), str(n), str(lim)], capture_output=True, text=True, check=True).stdout.split()
    th_c, ph_c = float(out[0]), float(out[1])
    dL_c = np.array([float(x) for x in out[2:5]])
    st_c = np.array([int(x) for x in out[5:8]])
    th, ph = joystick_to_bend(jx, jy, lim)
    dL = tendon_displacements(th, ph, n)
    assert th_c == pytest.approx(th, abs=1e-4)
    if th > 0:
        assert ph_c == pytest.approx(ph, abs=1e-4)
    assert np.allclose(dL_c, dL, atol=2e-3)
    assert np.all(np.abs(st_c - motor_steps(dL)) <= 1)
