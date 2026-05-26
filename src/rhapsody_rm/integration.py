"""Integration adapter between rhapsody_rm and rhapsody execution backends.

This module is the *only* place in rhapsody_rm that is aware of rhapsody's
``resources["partition"]`` contract (see CONTRACT.md).  It intentionally does
NOT import rhapsody: the contract is a plain dict, so the adapter merely emits
a conforming structure.  rhapsody_rm therefore has no runtime dependency on
rhapsody -- the coupling is purely the documented dict shape.
"""

from __future__ import annotations

from .base import ResourceManager


def partition_spec(
    rm: ResourceManager,
    part_id: str,
    n_nodes: int,
    env: dict | None = None,
) -> dict:
    """Allocate a partition and return a rhapsody-conforming partition spec.

    The returned dict is meant to be placed at ``resources["partition"]`` when
    constructing a rhapsody execution backend.  See CONTRACT.md for the full
    contract definition.

    Args:
        rm:      An initialized ResourceManager instance.
        part_id: Identifier for the new partition.
        n_nodes: Number of nodes to allocate to the partition.
        env:     Environment dict to base env changes on (defaults to os.environ).

    Returns:
        ``{"nodelist": list[Node], "env": dict[str, str]}`` -- ``nodelist``
        holds ``rhapsody_rm.Node`` objects (the partition's nodes), ``env``
        holds the environment-variable changes external launchers need to see
        the partition.
    """
    node_list, env_changes = rm.get_partition(part_id, n_nodes, env)
    return {"nodelist": node_list, "env": env_changes}
