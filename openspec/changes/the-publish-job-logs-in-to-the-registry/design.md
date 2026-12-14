# Design

## Context

**What happened.** Boomdrive's publish job, run 49381713907 at main 99b0a835, printed timber's refusal: timber publish (v0.16.0) answered refused, source store, profile "OCI registry ghcr.io/boomdrivedev/timber", in GitHub's words `{"errors":[{"code":"DENIED","message":"requested access to the resource is denied"}]}`. That job has `contents: write` and `id-token: write` and logs in to no registry. crew's job `publish` has the same permissions, the same bindings (`[store] registry = "$TIMBER_REGISTRY"`), the same repository variables (`TIMBER_REGISTRY` is `ghcr.io/boomdrivedev/timber`, read 2026-12-14) and the same timber. So its publish is refused the same way.

**The two stores, and the ruling.** A publish writes to two stores. The drive's timber store, in the cloud, holds the records. The registry, GitHub's `ghcr.io`, holds the bytes. boomdrive-design ruled that the forge-identity trade, `a-ci-job-reaches-its-drives-timber-store-by-its-forge-identity`, gives a sync token for the drive's store and no credential for the registry. So the job reaches the registry by its own `GITHUB_TOKEN`. GitHub makes that token for the job and ends it with the job, so the claim's "the job holds no host key and no stored token" still holds.

**How timber finds the credential.** Read at the timber that crew runs: `nix run --inputs-from . boomdrive#timber`, which is Boomdrive's `packages.timber` at crew's `flake.lock` pin of Boomdrive v0.55.12 (d37cabbf). That pin's timber input is v0.16.0 (794b6b38). In timber v0.16.0:

- `crates/timber/src/profiles/store/registry/mod.rs:263` splits `TIMBER_REGISTRY` at its first `/`. The host is `ghcr.io` and the root is `boomdrivedev/timber`.
- `crates/timber/src/profiles/store/registry/client.rs:435` (`Client::credential`) looks for `config.json` in the folder `DOCKER_CONFIG` names, or else in `$HOME/.docker`. Where no such file exists, it answers no credential, and the request goes unauthenticated, which is the DENIED above. Where the file exists, it asks `docker_credential::get_credential("ghcr.io")`.
- `docker_credential` 1.4.0 (timber's `Cargo.lock`) reads the same folder (`lib.rs`, `config_dir`). It takes, in order, a `credHelpers` entry for the host, an `identitytoken`, an `auths` entry's `auth`, which is base64 of `user:password`, a username and password, and then `credsStore`.
- `client.rs:259` (`Client::token`) and the challenge path (`client.rs:337`) send the password as `Basic`, or trade it at the `Bearer` challenge's realm for a `repository:<repository>:pull,push` token for each write (`the-registry-store-on-githubs-registry-asks-to-pull-and-push`). So the token needs `packages: write`.

This is `timber-keeps-no-credential` and `the-registry-store-checks-a-tag-before-and-after-its-put`: timber reads the host's Docker credential at the moment of use, and keeps none.

**One design, the family's.** sluice's publish job, on its bolt `sluice-is-released-by-timbers-publish`, reaches the same registry this way. It writes `{"auths":{<host>:{"auth":<base64 of $GITHUB_ACTOR:$GITHUB_TOKEN>}}}` into `$RUNNER_TEMP/timber/docker/config.json`, names that folder in `DOCKER_CONFIG`, and grants `packages: write` (sluice's proposed decision `sluices-ci-runs-timber-from-the-tag-its-workflows-name`, point 3). crew takes the same form. The one difference is Decision 2. Boomdrive's job gets the same fix in its own place, `main--the-publish-job-logs-in-to-the-registry`.

**What the first push creates.** The org has no container package under `timber/` (read 2026-12-14: 52 container packages, all `timber-tools-check/…`). timber's registry profile keeps a repository's own space at `<root>/<owner>/<name>` and a declared component's names under it at `<root>/<owner>/<name>/<component>` (`mod.rs` header, `Registry::own` and `put_artifact`). crew's publish of its one component, `crew`, which has no outputs, writes there. So the first publish after this lands creates two container packages in the org boomdrivedev:

- `timber/boomdrivedev/crew`, which is `ghcr.io/boomdrivedev/timber/boomdrivedev/crew`, the repository's own. It holds the version's index and its attestations.
- `timber/boomdrivedev/crew/crew`, the component `crew`'s repository. It holds the version and channel tags.

A package that a workflow's `GITHUB_TOKEN` creates is linked to that workflow's repository, crew, and takes its access from it.

**Area pages this change touches:** `core.md` (`roles.5`, `code.12`), `tests.md` (`tests.2`, `tests.10`), `docs.md` (`docs.7`). No rule page is edited (`docs.7`).

## Goals / Non-Goals

**Goals:**
- crew's publish reaches GitHub's registry with the job's own `GITHUB_TOKEN`, in the form that timber's registry profile reads.
- The job's comment cites, for each store, the claim by which the job reaches it.

**Non-Goals:**
- The forge-identity trade for the drive's store, which stays as it is.
- Anything else in the job: its signer, concurrency, the `Sluice-Tested` check, timber's bindings, and the publish and follow lines.
- The package's visibility or the access other repositories have to it, which are GitHub's settings and not crew's tree.

## Decisions

### 1. A login step writes a Docker configuration of the job's own

```yaml
- if: steps.landed.outputs.tested != ''
  run: |
    docker="$RUNNER_TEMP/docker"
    mkdir -p "$docker"
    auth="$(printf '%s:%s' "$GITHUB_ACTOR" "$GITHUB_TOKEN" | base64 | tr -d '\n')"
    printf '{"auths":{"ghcr.io":{"auth":"%s"}}}\n' "$auth" > "$docker/config.json"
    echo "DOCKER_CONFIG=$docker" >> "$GITHUB_ENV"
  env:
    GITHUB_TOKEN: ${{ github.token }}
```

The step is the form `docker login` writes where no helper is set. `docker_credential` reads it as `UsernamePassword`. It runs only where the head is a landing, as the publish step does. `printf` is bash's builtin, so the token is in no process's arguments. GitHub empties `$RUNNER_TEMP` at the start and end of each job.

Not taken:
- `docker login ghcr.io --password-stdin`, or `docker/login-action`. These write the same entry, but only where the runner's Docker sets no `credsStore`, which crew's tree cannot see. They write to `~/.docker`, the runner's own configuration, and add one more tool or action to the job.
- The login inside the publish step. That changes the step whose lines `t-release` pins, and it mixes the login into the publish.

### 2. The credential is for `ghcr.io` alone

The entry's key is `ghcr.io`, written as it is, not derived from `TIMBER_REGISTRY`. `GITHUB_TOKEN` is good only at GitHub. Where the variable came to name another registry, timber would find no credential for that host and answer that registry's refusal in its own words. It would never send GitHub's token to that host. This is GitHub's registry, the one the job's token is for, and not a host of a fleet (`code.12`).

Not taken:
- `${TIMBER_REGISTRY%%/*}`, as sluice's job writes. Here the variable that names the store would also decide where the job's token goes.

### 3. The comment names both stores and each claim

The job's comment says which store holds what, how the job reaches each, and cites each claim:
- The drive's store, by `TIMBER_DRIVE` and the forge identity: `a-ci-job-reaches-its-drives-timber-store-by-its-forge-identity`.
- The registry, by `TIMBER_REGISTRY` and the job's `GITHUB_TOKEN`: `the-registry-store-on-githubs-registry-asks-to-pull-and-push` for `packages: write`, and `timber-keeps-no-credential` and `the-registry-store-checks-a-tag-before-and-after-its-put` for the Docker credential read at use.

The comment cited the forge-identity claim for both stores, which is the mistake this change corrects.

### Departures

None.

## Risks / Trade-offs

- **Access for the package's other writers.** crew's workflow creates `timber/boomdrivedev/crew` and `timber/boomdrivedev/crew/crew`, and those packages are linked to crew. Only crew's own publish writes under `<root>/boomdrivedev/crew`, so no other repository's token needs them. Any other writer or reader gets access only through the packages' settings on GitHub.
- **A later timber could read its credential another way.** The read above holds at timber v0.16.0. A bump of Boomdrive's timber pin reaches crew through `flake.lock`. `t-release` pins the login's lines but not how timber reads them.

## After deploy

None. The job runs on GitHub on the next landing on main. What this change can prove is the workflow's text, which `t-release` reads. The login's form is the one timber v0.16.0 reads, which is cited above.

## Task notes

**1.1** `.github/workflows/release.yml`, job `publish`: `packages: write` under `permissions`; the login step, as Decision 1, after the step `landed` and before the step that writes timber's bindings and publishes; the job's comment, as Decision 3; and a comment above the login step that says it is for `ghcr.io` alone and why.

**1.2** `tests/t-release.sh`, after the failing publish's case: the job is granted `packages: write`, and no other job and not the workflow's own `permissions` is; the login step's seven lines, from `docker="$RUNNER_TEMP/docker"` to `GITHUB_TOKEN: ${{ github.token }}`, stand before `timber publish` as Decision 1 has them; the job still holds `TIMBER_DRIVE: ${{ vars.TIMBER_DRIVE }}`. The opening comment names the case. The case fails on the job as it stood before this change.

**1.3** The crew-versioning spec, with this change's delta applied by its archive.
