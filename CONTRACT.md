# The `partition` contract between `rhapsody_rm` and `rhapsody`

`rhapsody_rm` sits *on top of* `rhapsody`: it discovers and partitions HPC
resources, then hands a partition to a `rhapsody` execution backend. The two
projects live in separate repositories and are coupled by exactly one thing —
the shape of the `partition` entry in a backend's `resources` dict.

This document is the canonical definition of that contract. `rhapsody` is the
**consumer** (its backends read `resources["partition"]`); `rhapsody_rm` is the
**producer** (`rhapsody_rm.partition_spec()` emits a conforming dict). The
contract is a plain dict, so `rhapsody_rm` needs no import of `rhapsody`.

## Schema

```python
resources["partition"] = {
    "nodelist": list[Node],     # the partition's nodes (rhapsody_rm.Node objects)
    "env":      dict[str, str], # env-var changes external launchers must see
}
```

### `nodelist` — `list[Node]`

A list of `rhapsody_rm.Node` objects, one per node in the partition. Consumers
may rely on these attributes (all others are advisory):

| attribute | type        | meaning                              |
|-----------|-------------|--------------------------------------|
| `name`    | `str`       | hostname of the node                 |
| `index`   | `int`       | index of the node in the node list   |
| `cores`   | `int\|None` | cores available on the node          |
| `gpus`    | `int\|None` | gpus available on the node           |

A consumer that only needs the partition size uses `len(nodelist)`; one that
needs to pin work to hosts reads `node.name`. Consumers should **duck-type**
these attributes and must not import `rhapsody_rm` to inspect them.

### `env` — `dict[str, str]`

Environment-variable changes that external launchers (e.g. RADICAL-Pilot,
`srun`, `jsrun`) need in order to recognize the partition's nodes — for
file-based resource managers this typically includes the path to a generated
nodefile (e.g. `PBS_NODEFILE`, `LSB_DJOB_HOSTFILE`) and a node-count variable.
May be empty (`{}`) when no changes are required (e.g. the `FORK` manager).

## Producer side (`rhapsody_rm`)

```python
import rhapsody_rm

rm   = rhapsody_rm.ResourceManager.get_instance(name="SLURM")
spec = rhapsody_rm.partition_spec(rm, part_id="p0", n_nodes=4)
# spec == {"nodelist": [Node, ...], "env": {...}}
```

`partition_spec()` is a thin wrapper over `ResourceManager.get_partition()`,
which returns `(node_list, env_changes)`.

## Consumer side (`rhapsody`)

A backend pops `partition` out of its `resources` and uses it, e.g.
`RadicalExecutionBackend`:

```python
partition = resources.pop("partition", {})
nodelist  = partition.get("nodelist", [])
env       = partition.get("env", {})

if nodelist:
    pilot_description.nodes = len(nodelist)
if env:
    pilot_description.prepare_env = {
        "partition": {"type": "shell",
                      "pre_exec": [f"export {k}={v}" for k, v in env.items()]},
    }
```

## Compatibility / versioning

- Adding new **advisory** `Node` attributes or new `env` keys is backward
  compatible.
- Renaming/removing a guaranteed `Node` attribute, or renaming the `nodelist` /
  `env` keys, is a **breaking** change and requires a coordinated release of
  both `rhapsody` and `rhapsody_rm`.
- The integration tests in `tests/` (extra `integration`) exercise this seam
  end-to-end against an installed `rhapsody-py`.
