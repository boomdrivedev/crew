# Tasks

Each check is a moon task run through `tests/suite`: `logic` and `contract` are the `tests` project's tiers, and `t-docs` and `t-specs` its end-to-end tests. Submit nothing: Flume submits the place once its last stage delivers.

## 1. A dropped bolt's branch holds no bolt

- [x] 1.1 A kit's read is asked with the bolts its plans hold open, reads a line only for those, gives no carries or head landing for any other bolt, says it can't tell for a kit read for no plan, and a kept answer serves only the same open bolts (design Decisions 1 to 4). Verify `tests/suite logic contract` ends with "0 failed".
- [x] 1.2 README, the crew skill and `crew`'s usage header say a dropped bolt's kept branch is no bolt's (`docs.2`). Verify `tests/suite t-docs` ends with "0 failed".
- [x] 1.3 The bolt-teams spec, with this change's delta applied by its archive, holds to `openspec validate --specs --strict`. Verify `tests/suite t-specs` ends with "0 failed".
