import os
import subprocess

import pytest

PING_GROUP_RANGE = "net.ipv4.ping_group_range"


@pytest.fixture
def restore_ping_setup():
    """Restore ping_group_range and the network-observe connection after the test."""
    original = subprocess.check_output(["sysctl", "-n", PING_GROUP_RANGE], text=True).split()
    yield
    subprocess.check_call(["sudo", "sysctl", "-w", f"{PING_GROUP_RANGE}={' '.join(original)}"])
    subprocess.check_call(["sudo", "snap", "connect", "tempest:network-observe"])


@pytest.mark.parametrize(
    "connected, group_range, expected_fix",
    [
        (True, "1 0", "sudo sysctl -w net.ipv4.ping_group_range"),
        (False, f"{os.getgid()} {os.getgid()}", "sudo snap connect tempest:network-observe"),
        (True, f"{os.getgid()} {os.getgid()}", None),
    ],
)
def test_tempest_run_warns_when_ping_is_denied(
    restore_ping_setup, connected, group_range, expected_fix
):
    """Test `tempest run` warns, with the matching fix, only when the snap cannot ping."""
    subprocess.check_call(["sudo", "sysctl", "-w", f"{PING_GROUP_RANGE}={group_range}"])
    subprocess.check_call(
        ["sudo", "snap", "connect" if connected else "disconnect", "tempest:network-observe"]
    )
    result = subprocess.run(["tempest", "run", "--help"], capture_output=True, text=True)
    assert result.returncode == 0
    if expected_fix:
        assert "WARNING: ping does not work" in result.stderr
        assert expected_fix in result.stderr
    else:
        assert "WARNING" not in result.stderr


def test_tempest_help_string():
    """Test tempest prints the help string."""
    output = subprocess.check_output(["tempest", "--help"])
    assert b"usage: tempest" in output


def test_tempestconf_help():
    """Test python-tempestconf prints the help."""
    output = subprocess.check_output(["tempest.discover", "--help"])
    assert b"usage:" in output
