import json
from pathlib import Path

import pytest

from armlib.build import PRINTABLE
from armlib.geometry import CQ, mesh_of

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("name,b,kw", [(p[0], p[1], p[2]) for p in PRINTABLE], ids=[p[0] for p in PRINTABLE])
def test_printable_watertight_and_fits(name, b, kw):
    m = mesh_of(CQ(b, **kw))
    assert m.is_watertight, name
    assert m.extents.max() <= 245.0, (name, m.extents)


def test_interference_record_clean():
    f = ROOT / "data" / "interference.json"
    if not f.exists():
        pytest.skip("run tools/validate.py")
    for k, r in json.loads(f.read_text()).items():
        assert r["interferences"] == [], k
