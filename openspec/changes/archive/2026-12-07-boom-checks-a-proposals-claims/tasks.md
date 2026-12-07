# Tasks

Each check is a moon task run through `tests/suite`: `logic` is the `tests` project's logic tier, and `t-journey-plan`, `t-docs` and `t-specs` its end-to-end tests. Submit nothing: Flume submits the place once its last stage delivers.

## 1. Boom checks a proposal's claims

- [x] 1.1 A proposal whose new work names a claim at a version Boom does not hold accepted, or that Boom cannot answer for, is refused naming each version and its status or Boom's words; a claim without a version and work naming none ask Boom nothing; the record check is unchanged (design Decisions 1 to 6). Verify `tests/suite logic t-journey-plan` ends with "0 failed".
- [x] 1.2 README, the crew skill and `crew`'s usage header say a proposal is refused on a claim Boom does not hold accepted (`docs.2`). Verify `tests/suite t-docs` ends with "0 failed".
- [x] 1.3 The plan-proposals spec, with this change's delta applied by its archive, holds to `openspec validate --specs --strict`. Verify `tests/suite t-specs` ends with "0 failed".
