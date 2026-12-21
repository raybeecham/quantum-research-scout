"""Exercise the Linux release gate's failure and hang boundaries."""

import os
import shlex
import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(os.name == "nt", reason="Deployment uses Linux GNU timeout")
SCRIPT = Path(__file__).resolve().parents[1] / "scripts/run_release_gate.sh"


@pytest.mark.parametrize(
    ("command", "expected"),
    [("printf passed", 0), ("bash -c 'echo rejected; exit 7'", 7), ("sleep 30", 124)],
)
def test_gate_keeps_logs_and_stops_publication_on_failure_or_hang(tmp_path, command, expected):
    result = subprocess.run(
        [
            "bash",
            "-c",
            f"source {shlex.quote(str(SCRIPT))}; run_check probe 1s {command}; echo PUBLISH",
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert result.returncode == expected, result.stdout + result.stderr
    assert ("PUBLISH" in result.stdout) == (expected == 0)
    assert (tmp_path / "site/verification/gate/probe.log").exists()
    if expected:
        assert "Publication blocked" in result.stdout


@pytest.mark.parametrize(
    ("first", "second", "expected", "attempts"),
    [
        ("sleep 30", "printf passed", 0, 2),
        ("sleep 30", "sleep 30", 124, 2),
        ("exit 7", "printf passed", 7, 1),
        ("printf passed", "exit 7", 0, 1),
    ],
)
def test_only_a_hang_gets_one_retry(tmp_path, first, second, expected, attempts):
    probe = tmp_path / "probe.sh"
    probe.write_text(
        "n=$(cat count 2>/dev/null || echo 0); n=$((n+1)); echo $n > count\n"
        f'if [ "$n" = 1 ]; then {first}; else {second}; fi\n'
    )
    result = subprocess.run(
        [
            "bash",
            "-c",
            f"source {shlex.quote(str(SCRIPT))}; "
            f"run_check_retry_hang probe 1s bash {shlex.quote(str(probe))}; echo PUBLISH",
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == expected, result.stdout + result.stderr
    assert ("PUBLISH" in result.stdout) == (expected == 0)
    assert (tmp_path / "count").read_text().strip() == str(attempts)
    assert (tmp_path / "site/verification/gate/probe-hang.log").exists() == (attempts == 2)


STALL = (
    "echo 'Traceback (most recent call last):'; "
    "echo 'playwright._impl._errors.TimeoutError: Locator.fill: Timeout 30000ms exceeded.'; "
    "echo '  - waiting for element to be visible, enabled and editable'; exit 1"
)
FINDING = (
    "echo 'playwright._impl._errors.TimeoutError: Locator.click: Timeout 30000ms exceeded.'; "
    "echo 'AssertionError: Comparison content exceeds its container'; exit 1"
)


@pytest.mark.parametrize(
    ("first", "second", "expected", "attempts", "stall_log"),
    [
        (STALL, "printf passed", 0, 2, True),
        (STALL, STALL, 1, 2, True),
        (STALL, "exit 7", 7, 2, True),
        (FINDING, "printf passed", 1, 1, False),
        ("echo 'AssertionError: Locator expected to be visible'; exit 1", "true", 1, 1, False),
    ],
)
def test_a_browser_timeout_without_a_finding_gets_one_retry(
    tmp_path, first, second, expected, attempts, stall_log
):
    probe = tmp_path / "probe.sh"
    probe.write_text(
        "n=$(cat count 2>/dev/null || echo 0); n=$((n+1)); echo $n > count\n"
        f'if [ "$n" = 1 ]; then {first}; else {second}; fi\n'
    )
    result = subprocess.run(
        [
            "bash",
            "-c",
            f"source {shlex.quote(str(SCRIPT))}; "
            f"run_check_retry_hang probe 10s bash {shlex.quote(str(probe))}; echo PUBLISH",
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == expected, result.stdout + result.stderr
    assert ("PUBLISH" in result.stdout) == (expected == 0)
    assert (tmp_path / "count").read_text().strip() == str(attempts)
    assert (tmp_path / "site/verification/gate/probe-stall.log").exists() == stall_log
    assert not (tmp_path / "site/verification/gate/probe-hang.log").exists()


def test_every_browser_check_gets_the_hang_retry():
    main = SCRIPT.read_text().split("main() {", 1)[1]
    loop = next(line for line in main.splitlines() if line.strip().startswith("for check in"))
    checks = loop.split(" in ", 1)[1].split(";", 1)[0].split()
    assert {"frontier_round2", "accessibility"} <= set(checks)
    for check in checks:
        assert (SCRIPT.parent / f"verify_{check}_browser.py").exists()
    assert 'run_check_retry_hang "$check" 5m' in main
    assert "run_check publication 10m" in main
