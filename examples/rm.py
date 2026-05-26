#!/usr/bin/env python3
"""Discover resources with the FORK manager and carve out a partition."""

import pprint

import rhapsody_rm


def main():
    cfg = rhapsody_rm.RMConfig(requested_nodes=5, fake_resources=True)
    rm = rhapsody_rm.ResourceManager.get_instance(name="FORK", cfg=cfg)

    print(f"found {len(rm.node_list)} nodes:")
    for node in rm.node_list:
        print(f"  {node.name} [{node.index}]")

    # allocate a partition of 3 nodes and emit a rhapsody-conforming spec
    spec = rhapsody_rm.partition_spec(rm, part_id="test_part", n_nodes=3)
    assert len(spec["nodelist"]) == 3

    print(f"\npartition 'test_part' -> {len(spec['nodelist'])} nodes, "
          f"env keys: {list(spec['env'])}")
    pprint.pprint(spec["nodelist"][0])


if __name__ == "__main__":
    main()
