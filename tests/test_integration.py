"""End-to-end test of the rhapsody_rm -> rhapsody partition seam.

Requires the ``[integration]`` extra (rhapsody-py, which pulls radical.pilot).
Skipped cleanly when those are absent, so the core suite stays dependency-free.

These tests prove that a partition produced by ``rhapsody_rm.partition_spec()``
is consumable exactly the way rhapsody's ``radical_pilot`` backend consumes
``resources["partition"]`` (see CONTRACT.md): ``nodelist`` sizes the pilot and
``env`` becomes a ``prepare_env`` shell stanza. No pilot is launched.
"""

import pytest

import rhapsody_rm


def _consume(spec):
    """Apply the exact transformation rhapsody's radical_pilot backend applies.

    Mirrors RadicalExecutionBackend._initialize's partition handling, building a
    real ``rp.PilotDescription`` so the contract is checked against the genuine
    consumer type rather than a stand-in.
    """
    rp = pytest.importorskip("radical.pilot")

    nodelist = spec.get("nodelist", [])
    env = spec.get("env", {})

    pd = rp.PilotDescription({"resource": "local.localhost"})
    if nodelist:
        pd.nodes = len(nodelist)
    if env:
        pd.prepare_env = {
            "partition": {
                "type": "shell",
                "pre_exec": [f"export {k}={v}" for k, v in env.items()],
            }
        }
    return pd


def test_rhapsody_exposes_the_documented_consumer():
    """The contract names radical_pilot as the consumer; it must be present."""
    rhapsody = pytest.importorskip("rhapsody")
    assert "radical_pilot" in rhapsody.discover_backends()


def test_fork_partition_spec_sizes_a_real_pilot_description():
    """A FORK partition_spec drives a real rp.PilotDescription's node count."""
    pytest.importorskip("rhapsody")
    pytest.importorskip("radical.pilot")

    cfg = rhapsody_rm.RMConfig(requested_nodes=5, fake_resources=True)
    rm = rhapsody_rm.ResourceManager.get_instance(name="FORK", cfg=cfg)
    spec = rhapsody_rm.partition_spec(rm, part_id="p0", n_nodes=3)

    pd = _consume(spec)
    assert pd.nodes == 3


def test_partition_env_becomes_prepare_env(tmp_path, monkeypatch):
    """A non-empty partition env (file-based RM) becomes a prepare_env stanza.

    Drives partition_spec through PBSPro so the produced ``env`` is real (a
    rewritten nodefile path + node count), then checks the consumer turns it
    into a valid radical.pilot prepare_env.
    """
    pytest.importorskip("rhapsody")
    pytest.importorskip("radical.pilot")

    from unittest.mock import MagicMock

    from rhapsody_rm.base import Node
    from rhapsody_rm.pbspro import PBSPro

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PBS_NODEFILE", "/original/nodefile")
    monkeypatch.setenv("PBS_NUM_NODES", "5")

    # build a PBSPro instance with a known node list, bypassing scheduler probe
    rm = object.__new__(PBSPro)
    rm._rm_info = MagicMock()
    rm._rm_info.node_list = [
        Node(name="node001", index=0, cores=1, gpus=1),
        Node(name="node002", index=1, cores=1, gpus=1),
    ]

    spec = rhapsody_rm.partition_spec(rm, part_id="p1", n_nodes=2)

    # producer side: env carries the rewritten nodefile + node count
    assert spec["env"]["PBS_NODEFILE"] == str(tmp_path / "partition_p1.nodes")
    assert spec["env"]["PBS_NUM_NODES"] == "2"

    # consumer side: env turns into a valid prepare_env shell stanza
    pd = _consume(spec)
    assert pd.nodes == 2
    pre_exec = pd.prepare_env["partition"]["pre_exec"]
    assert f"export PBS_NODEFILE={tmp_path / 'partition_p1.nodes'}" in pre_exec
    assert "export PBS_NUM_NODES=2" in pre_exec
