# Design

## Context

**What happened.** crew's job `publish` sends `timber publish`'s stdout, its JSON answer, to `published.json`. GitHub runs a `run:` step as `bash -e {0}`, so a non-zero exit ends the step at that line, and the answer, a refusal among them, is never printed. Boomdrive's job lost its refusal the same way (Boomdrive run 49353156690, attempt 2, at aa31c5be) and was fixed by 3fa3d43d.

**One design, Boomdrive's.** Boomdrive's publish job and crew's run one step, written twice: the same `~/.config/timber/config.toml` (`[store] registry = "$TIMBER_REGISTRY"`, `[landing] branch = { remote = "origin" }`, `[signing] signer = "main"`, `workflow = "github-actions"`), the same environment (`TIMBER_DRIVE`, `TIMBER_REGISTRY`, `GH_TOKEN`), and the same timber. crew runs `nix run --inputs-from . boomdrive#timber`, which is Boomdrive's `packages.timber`, `inputs.timber.packages.${system}.default`, at crew's `flake.lock` pin of Boomdrive v0.55.12 (d37cabbf), whose own timber input crew's lock holds at v0.16.0 (794b6b38). Boomdrive's fix was checked at that same timber pin. So crew takes Boomdrive's lines as they stand, the file's path aside, and owns no design of its own here (`roles.5`: timber owns the answer, crew prints it).

**What the printed answer can hold.** Boomdrive's 3fa3d43d lists what was checked at timber v0.16.0 for a token or secret in the answer: the JSON is timber's `answer_json`, the value or the refusal with its source's own words; the workflow signer sends the ID token request token only in a header, and its errors, sigstore's and Fulcio's, Rekor's and the TSA's, repeat no token; the registry store keeps no credential in an answer; the drive store asks for no sync token on a runner, which has no `host.toml`; the landing pushes through the checkout's persisted credential, which git does not print; the `github_release` target hands `GH_TOKEN` to `gh` in its environment alone. crew's job runs that timber with that signer and those stores, and its policy's one target is `github_release` (`.config/timber.toml`), so the list holds for crew too. GitHub also masks `github.token` in the log, and the JSON is pretty-printed, so no line of it can start with `::` and be read as a workflow command.

**Area pages this change touches:** `core.md` (`read.1`, `roles.5`, `code.8`), `tests.md` (`tests.2`, `tests.10`), `docs.md` (`docs.7`). No rule page is edited (`docs.7`).

## Goals / Non-Goals

**Goals:**
- A failed publish shows timber's answer in the job's log and ends with timber's own exit code (`absent-refused-and-unreadable-are-three-answers`: 1 refused, 3 unreadable, 4 absent).

**Non-Goals:**
- Anything else in the job: its permissions, signer, concurrency, the `Sluice-Tested` check and the steps after the publish.
- `timber follow`, which without `--json` writes its text answer to stdout, which reaches the log, and whose failure already ends the step with its exit code.
- stderr, which the step never redirected, so nix's and timber's reach the log already.

## Decisions

### 1. The step keeps the exit code and prints the answer as timber wrote it

```bash
published=0
timber publish "$GITHUB_SHA" --json > published.json || published=$?
if [ "$published" -ne 0 ]; then
  cat published.json
  exit "$published"
fi
```

The `||` keeps `bash -e` from ending the step, and `$?` there is timber's exit code. The step adds no line of its own, so the log holds timber's words alone.

Not taken:
- `set +e` around the line, which changes the shell's mode for the lines after it.
- `tee published.json`, which prints a successful answer too and, in a pipe, takes `tee`'s exit code unless `pipefail` is set.
- A line of crew's own before the answer, which Boomdrive's step does not print, so the two jobs would differ.

### Departures

None.

## Risks / Trade-offs

- **A later timber could print a secret in its answer.** The check above holds at timber v0.16.0. A bump of Boomdrive's timber pin reaches crew through `flake.lock`, and Boomdrive's step, which prints the same answer, is the one to check it again; crew's job follows Boomdrive's.

## After deploy

None. The job runs on GitHub on the next push to main; what this change can prove is the workflow's text, which `t-release` reads, and the step's behaviour, which is `bash`'s.

## Task notes

**1.1** `.github/workflows/release.yml`, job `publish`, the step that writes timber's configuration: the publish line and the four lines after it, as Decision 1; the job's comment above `publish:` says what a failed publish prints and ends with.

**1.2** `tests/t-release.sh`, after the publish job's case: the line before `timber publish` is `published=0`; the publish line is `timber publish "$GITHUB_SHA" --json > published.json || published=$?`; the four lines after it are the `if` that prints `published.json` and exits with `$published`, and nothing else. The opening comment names the case. The case fails on the job as it stood before this change.

**1.3** The crew-versioning spec, with this change's delta applied by its archive.
