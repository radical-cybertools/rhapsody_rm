"""Executable check of the rhapsody_rm -> rhapsody partition contract.

See CONTRACT.md. These tests need neither a scheduler nor rhapsody: they use
the FORK manager with fake_resources and assert the emitted spec conforms.
"""

import rhapsody_rm
from rhapsody_rm.base import Node


def _fork_rm(n):
    cfg = rhapsody_rm.RMConfig(requested_nodes=n, fake_resources=True)
    return rhapsody_rm.ResourceManager.get_instance(name="FORK", cfg=cfg)


def test_partition_spec_shape():
    rm = _fork_rm(5)
    spec = rhapsody_rm.partition_spec(rm, part_id="p0", n_nodes=3)

    assert set(spec) == {"nodelist", "env"}
    assert isinstance(spec["nodelist"], list)
    assert isinstance(spec["env"], dict)


def test_partition_spec_nodelist_holds_node_objects():
    rm = _fork_rm(5)
    spec = rhapsody_rm.partition_spec(rm, part_id="p0", n_nodes=3)

    assert len(spec["nodelist"]) == 3
    for node in spec["nodelist"]:
        assert isinstance(node, Node)
        # attributes the contract guarantees to consumers
        assert isinstance(node.name, str)
        assert isinstance(node.index, int)


def test_partition_spec_env_is_str_to_str():
    rm = _fork_rm(2)
    spec = rhapsody_rm.partition_spec(rm, part_id="p0", n_nodes=2)

    for k, v in spec["env"].items():
        assert isinstance(k, str)
        assert isinstance(v, str)
