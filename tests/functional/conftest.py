import subprocess

import pytest


@pytest.fixture(scope="session", autouse=True)
def install_tempest_snap():
    subprocess.check_call("sudo snap install --dangerous ./tempest_*.snap", shell=True)
    # Not auto-connected for a dangerous install; tests need it to run ping.
    subprocess.check_call(["sudo", "snap", "connect", "tempest:network-observe"])

    yield

    subprocess.run(["sudo", "snap", "remove", "--purge", "tempest"])
