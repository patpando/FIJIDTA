# CLAUDE.md: context for AI assistants working in this repo

## What this is
A framework for measuring **extranuclear DNA bodies**: chromatin extrusion bodies (EBs) in
*Tetrahymena thermophila* and micronuclei (MN) in mammalian cells. They are structurally similar,
so they are one object type with two configs (`configs/tetrahymena_eb_40x.yaml`,
`configs/human_mn_63x.yaml`), not two tools. This is Patrick Pando's thesis work (WWU, Lee lab).

Pipeline: **detect** (CNN1 patch classifier) → **review** points → **measure** (FIJIDTAcc
macro) → **segment** (U-Net trained on FIJIDTAcc masks) → **stats**.

## Layout
- `fiji/20250511_FIJIDTAccV1A.ijm`: FIJIDTAcc, the deterministic measurement. Dialog-driven by
  default; with a `key=value;...` argument it runs headless (`ebmn/fiji_bridge.py`).
- `fiji/FIJIMacroCoordResults2Overlay.ijm`: puts CSV points on images as overlays for review.
- `ebmn/io.py`: the **one CSV format** (`ebmn-points v1`) every stage reads and writes, plus
  readers for older formats (CNN inference CSV, `TestMake.csv`, FIJIDTAcc results table).
- `ebmn/preprocess.py`, `ebmn/detect_cnn.py`: CNN1 ported from `CNN1EBClassifier.ipynb`.
- `configs/`: all parameters. Sizes are in **microns** so they carry across magnifications.
- `tests/golden/`: golden test that locks FIJIDTAcc output.

## Rules
1. **Never change FIJIDTAcc's numeric behaviour without a golden test.** Add code, don't edit the
   algorithm. `tests/test_fiji_bridge.py::test_headless_change_only_adds_lines` checks that every
   original macro line is still there. If results must change, regenerate the golden
   `expected.csv` in the same PR and explain why.
2. Coordinates are pixels with ImageJ's top-left origin. `slice` and `channel` are **1-based**
   like ImageJ. Convert at the edges (numpy is 0-based).
3. Preprocessing must match what the weights were trained on (it was checked pixel-for-pixel against the
   CNN1 notebook when ported). Note: uint16 is scaled by 65535, so 12-bit images look dark; keep it until retraining.
4. Never commit `.pth` weights or unpublished lab images. Weights go to GitHub Releases or
   Hugging Face; images only under `tests/golden/data/` and only if cleared for public release.
5. No hard-coded paths (the notebooks had `C:\Users\Patrick\...`); everything goes through configs or CLI args.
6. Keep notebooks thin: they import `ebmn` rather than defining the pipeline.

## Commands
```
pip install -e ".[dev]"
pytest                                  # unit tests
FIJI_EXE=/path/to/ImageJ-linux64 pytest tests/golden
ebmn detect images/ -w weights/x.pth -o points.csv --overlay-csv overlay.csv
ebmn measure images/ results/ --fiji /path/to/ImageJ-linux64
ebmn convert old.csv points.csv
```
