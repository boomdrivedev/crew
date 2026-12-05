# Tasks

Each check is a moon task run through `tests/suite`: `logic` is the `tests` project's logic tier, and `t-briefs` and `t-specs` are its end-to-end tests that read the briefs and `openspec/specs/`. Submit nothing: Flume submits the place once its last stage delivers.

## 1. The operator gives the link

- [x] 1.1 The operator's `SHOWING` gives the site the user picks as its whole URL, as `crew sites` shows it, in one line, and on a box says it opens from the user's Mac (proposal, What Changes). Verify `tests/suite logic` ends with "0 failed".
- [x] 1.2 The operator's brief gives the lineage page as the whole `file://` URL of the file `crew page` writes, in one line, on a box its path, and no brief names terminal-browser; `tests/t-briefs.sh` pins the link's wording on a Mac and on a box (proposal, What Changes). Verify `tests/suite t-briefs` ends with "0 failed".
- [ ] 1.3 The operator-agent spec, with this change's delta applied by its archive, holds to `openspec validate --specs --strict`. Verify `tests/suite t-specs` ends with "0 failed".
