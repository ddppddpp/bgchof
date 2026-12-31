"""CLI subprocess regression tests for bgchof."""

import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CLI_SCRIPT = REPO_ROOT / "src" / "bgchof.py"


def _run_cli(
    *args: str, env_extra: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(REPO_ROOT / "src")
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [sys.executable, str(CLI_SCRIPT), *args],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def test_cli_valid_date_prints_to_stdout_and_exits_zero(tmp_path) -> None:
    """Valid date prints fasting message to stdout and exits with status 0."""
    env_extra = {"BGCHOF_CFG_CFG_DATAFILE_PREFIX": str(tmp_path)}
    first = _run_cli("2023-01-01", env_extra=env_extra)

    assert first.returncode == 0
    assert "According to the Bulgarian Christian Orthodox norms" in first.stdout
    assert "According to the Bulgarian Christian Orthodox norms" not in first.stderr

    # With the year cache populated, stdout carries the message and stderr is clean.
    second = _run_cli("2023-01-01", env_extra=env_extra)

    assert second.returncode == 0
    assert "According to the Bulgarian Christian Orthodox norms" in second.stdout
    assert second.stderr == ""


def test_cli_invalid_date_prints_to_stderr_and_exits_nonzero(tmp_path) -> None:
    """Invalid date writes an error to stderr and exits with a non-zero status."""
    proc = _run_cli("not-a-date", env_extra={"BGCHOF_CFG_CFG_DATAFILE_PREFIX": str(tmp_path)})

    assert proc.returncode != 0
    assert proc.stdout == ""
    assert proc.stderr.strip() != ""


def test_cli_extra_argument_prints_usage_and_exits_nonzero(tmp_path) -> None:
    """Too many arguments write usage to stderr and exit with a non-zero status."""
    proc = _run_cli(
        "2023-01-01",
        "extra",
        env_extra={"BGCHOF_CFG_CFG_DATAFILE_PREFIX": str(tmp_path)},
    )

    assert proc.returncode != 0
    assert proc.stdout == ""
    assert "USAGE:" in proc.stderr


def test_cli_clear_cache_invalid_year_exits_nonzero(tmp_path) -> None:
    """Invalid --clear-cache year writes error to stderr and exits non-zero."""
    proc = _run_cli(
        "--clear-cache",
        "not-a-year",
        env_extra={"BGCHOF_CFG_CFG_DATAFILE_PREFIX": str(tmp_path)},
    )

    assert proc.returncode != 0
    assert proc.stdout == ""
    assert "valid integer" in proc.stderr
