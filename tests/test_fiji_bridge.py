import re
import subprocess

from ebmn.config import load_config
from ebmn.fiji_bridge import MACRO, build_args


def test_build_args_uses_macro_names(tmp_path):
    args = build_args(load_config("tetrahymena_eb_40x"), tmp_path, tmp_path / "out")
    pairs = dict(p.split("=", 1) for p in args.split(";"))
    assert pairs["boxmicrons"] == "8.5"
    assert pairs["zVol_um"] == "9"
    assert pairs["channel"] == "2"
    assert pairs["gray"] == "true"
    assert pairs["imgDir"].endswith(("/", "\\"))


def test_every_arg_is_read_by_the_macro():
    src = MACRO.read_text(encoding="utf-8")
    read = set(re.findall(r'argValue\(headlessArgs, "(\w+)"', src)) | set(re.findall(r'argBool\(headlessArgs, "(\w+)"', src))
    args = build_args(load_config("tetrahymena_eb_40x"), "/a", "/b")
    sent = {p.split("=", 1)[0] for p in args.split(";")}
    assert sent <= read, sent - read


def test_headless_change_only_adds_lines():
    """The headless mode must not change any original macro line (whitespace aside)."""
    try:
        orig = subprocess.run(["git", "show", "ed20c1d:20250511_FIJIDTAccV1A.ijm"], capture_output=True,
                              text=True, check=True, cwd=MACRO.parent).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        import pytest
        pytest.skip("original macro not in git history (shallow clone)")
    new = [l.strip() for l in MACRO.read_text(encoding="utf-8").splitlines()]
    it = iter(new)
    for line in (l.strip() for l in orig.splitlines()):
        assert any(line == n for n in it), f"original line changed or reordered: {line!r}"
