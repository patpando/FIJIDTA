"""Golden test for FIJIDTAcc. See README.md in this folder."""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pytest
import yaml

from ebmn.config import load_config
from ebmn.fiji_bridge import run_fijidtacc
from ebmn.io import read_fijidtacc_table

ROOT = Path(os.environ.get("EBMN_GOLDEN_DIR", Path(__file__).parent / "data"))
CASES = sorted(p for p in ROOT.glob("*") if (p / "expected.csv").exists()) if ROOT.exists() else []
NUMERIC = ["Area", "Center X", "Center Y", "Slice", "EB Threshold"]


@pytest.mark.skipif(not os.environ.get("FIJI_EXE"), reason="FIJI_EXE not set")
@pytest.mark.skipif(not CASES, reason="no golden cases (see tests/golden/README.md)")
@pytest.mark.parametrize("case", CASES, ids=[c.name for c in CASES])
def test_fijidtacc_matches_golden(case: Path, tmp_path: Path):
    spec = yaml.safe_load((case / "args.yaml").read_text()) if (case / "args.yaml").exists() else {}
    cfg = load_config(spec.get("config", "tetrahymena_eb_40x"))
    cfg.setdefault("fijidtacc", {}).update(spec.get("fijidtacc", {}))

    r = run_fijidtacc(cfg, case / "images", tmp_path)
    tables = sorted(tmp_path.glob("*.csv"))
    assert tables, f"FIJIDTAcc wrote no results table.\nstdout:\n{r.stdout}\nstderr:\n{r.stderr}"

    got = read_fijidtacc_table(tables[0]).set_index(["Label", "Mark"]).sort_index()
    exp = read_fijidtacc_table(case / "expected.csv").set_index(["Label", "Mark"]).sort_index()
    assert list(got.index) == list(exp.index), "different EBs measured"
    assert (got["Quality"].astype(str) == exp["Quality"].astype(str)).all(), "quality calls changed"
    for col in NUMERIC:
        if col in exp:
            np.testing.assert_allclose(got[col].astype(float), exp[col].astype(float), rtol=1e-6, err_msg=col)
