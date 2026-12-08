# Golden test: locks FIJIDTAcc's numbers

FIJIDTAcc is deterministic, so its output on a fixed image set must not change when code is
refactored. `test_golden.py` runs the macro headless on each case and compares the results
table to the saved one.

## Layout

```
tests/golden/data/<case>/
  images/      premarked .tif files (point overlay on each EB)
  expected.csv the results table FIJIDTAcc saved for those images with the case's settings
  args.yaml    optional: config name and overrides, e.g. {config: tetrahymena_eb_40x}
```

Only commit images that are cleared for a public repo. For unpublished images, keep the
folder outside git and point `EBMN_GOLDEN_DIR` at it.

## Running

```
export FIJI_EXE=/path/to/Fiji.app/ImageJ-linux64   # or ImageJ-win64.exe
pytest tests/golden -v
```

The test is skipped when `FIJI_EXE` is unset or there are no cases.

## What is compared

Rows are matched on (Label, Mark). `Quality` must match exactly. `Area`, `Center X`,
`Center Y`, `Slice` and `EB Threshold` must match within `rtol=1e-6`.
If a change is meant to alter results, regenerate `expected.csv` in the same PR and say why.
