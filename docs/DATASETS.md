# Outside data

Nothing downloaded is ever committed. `vcb/data/registry.json` says, for each set: what it
is, where it comes from, its licence as far as it has been checked, each file's address,
SHA-256 and size, and its state.

    vcb datasets status            # what is in the cache, and whether it checks out
    vcb datasets fetch NAME        # download, then check; a wrong file is refused
    vcb datasets verify            # exit 1 if anything in the cache is wrong

## Where things go

| variable | default | holds |
|---|---|---|
| `VCB_DATA_DIR` | `~/.vcb/data` | downloaded files, by set, as they came |
| `VCB_CACHE_DIR` | `~/.cache/vcb` | things that can be made again (features, films) |
| `VCB_MODEL_DIR` | `~/.vcb/models` | weights of frozen encoders |
| `VCB_RESULTS_DIR` | `results` | rows written by runs |

Point these at a disk that outlives the machine. This was learned the hard way: a machine
reset once took everything outside git with it, some hours of made features among it. The
register says for each set how it is fetched or made again.

## Rules

- A set is used only within its licence. "Not checked" in the register means exactly that:
  check before redistributing anything, and before any commercial use. Most driving and
  drone video sets are for non-commercial research only.
- Sets holding records of people are fetched to a private cache and read as aggregates.
- A test that needs a set says so and is skipped, not failed, when the set is not there.
  Everything else runs with no network at all.
