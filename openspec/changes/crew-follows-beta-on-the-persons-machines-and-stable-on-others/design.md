# Design

## Context

See proposal.md, Why. The decision `the-persons-machines-take-beta-and-other-peoples-take-stable@cabd789af1b9` names three parts:

1. The person's machines follow their repository's beta. The box names `after = ["deneb"]`, and srv is `manual` with the person as approver.
2. Another person's host pins crew's stable.
3. A machine's deployer reads only its own channel.

Its narrative, `a-release-reaches-the-machines-through-each-gate@ec9ea5e96393`, puts each part in a repository:

| Repository | beta | stable | Pins |
|---|---|---|---|
| crew | `auto` | `manual`, the person | the flake, from beta |
| the machines' repository | each machine `auto`; srv `manual` | none | crew, from beta |
| another person's host | | | crew, from stable |

What stands in crew today:

- crew has no `.config/timber.toml` and no channel. `.github/workflows/release.yml` tags each release and publishes it as GitHub's latest release.
- The setup skill, `plugin/skills/setting-up-crew/SKILL.md`, starts a Mac's flake from crew's template at the tag of GitHub's latest release. "Take a new release of crew" sets the crew input's tag to a release read on GitHub's releases page.
- `crew-is-versioned-by-timbers-publish` is beside this change in the bolt `crew-is-released-by-timbers-publish`. It gives crew's versions through timber's publish (`no-file-of-a-tree-carries-a-version@05cb6ae7f0ac`, `a-version-is-timbers-name-for-a-landing-and-beta-and-stable-share-it@d130dd4a3ec3`). Both changes were cut from the same base, and neither is after the other.

What timber reads, from its policy file's own words (`crates/timber/src/profiles/policy/file/mod.rs`, timber main `75d7c033`):

- `beta` moves on each accepted publish. `stable` is bound to `beta` and moves by a promotion alone. Both are givens.
- An installation is `[installations.<component>.<name>]` with `channel`, `policy`, `after`, `target`, `runs`, `address`, and `approvers` where it is manual.
- A member is listed as `passkey = "<member id>@<root>"`, under a `[roots.<root>]` table that names a trusted-root file the repository commits.
- A `person` move counts through the channel's approvers, or through the signers that may claim a promotion where it names none. A person's move never comes from a CI job.

Rules this design relies on: `code.12` (crew names no fleet and no host), `roles.2` (a deploy or a move of main runs on the user's word, never an agent's), `state.3`, `tests.10` and `tests.11` (the tiers, and a task's inputs), `docs.6` and `docs.7`. It departs from `plan.19` (Decision 1). The pages whose areas it touches are `tests.md` (`tests/`, `.config/`), `briefs.md` (`plugin/skills/`) and `docs.md` (`README.md`).

## Goals / Non-Goals

**Goals:**

- GitHub's latest release of crew is a version that crew's stable held.
- No key that an agent on a host can use moves crew's stable.
- crew's policy names none of the person's machines.
- Another person's Mac pins crew at crew's stable, and takes a later version only from it.

**Non-Goals:**

- The component `crew`, its signers, its acceptance, timber's publish and CI's jobs. These are `crew-is-versioned-by-timbers-publish`'s.
- Naming the person as stable's approver. No repository can name them yet (Decision 3), and the change that names them is its own.
- The machines' repository's pin of crew's beta and its installations deneb, box and srv. That repository makes its own change.
- timber's daily apply of stable on a member's Mac (`a-members-mac-applies-stable-once-a-day@069ca13b3687`). It needs a nix-darwin adapter and a timer that timber does not have yet.
- The template's crew input and its comment. They carry a version today, and `crew-is-versioned-by-timbers-publish` changes them.

## Decisions

### 1. The person's machines take crew's beta through their own repository, and crew names none of them

The machines' repository pins crew from crew's beta through headwater. Its own installations order the machines: deneb first, the box `after = ["deneb"]`, and srv `manual` with the person as approver. crew's policy declares no installation that follows beta or names `after`, and the release policy's check holds this.

- Not taken: `[installations.crew.deneb]` and `[installations.crew.box]` in crew's policy. They would name the person's hosts in crew, which `code.12` rules out. crew's binding would also apply them, while the machines' repository already switches those machines.

This departs from `plan.19`, which says "crew's plugin reaches every host released, pinned by swancloud from crew's release tags and moved only by a bump the user asks for". By the accepted decision, the person's machines take each version that crew's gate landed, with no bump asked. The person's yes stays where a version reaches another person. The design agent amends `plan.19` on main (`docs.7`), and this change edits no rule page.

### 2. crew's GitHub release follows crew's stable

crew's policy holds:

```toml
[installations.crew.github]
channel = "stable"
runs = { ci = "github-actions" }

[installations.crew.github.target.github_release]
credential = "crew-releases"
assets = []
```

The setup skill is how another person installs crew, and it reads GitHub's latest release. With the GitHub release following stable, that person takes only versions that crew's stable held, and stable moves on the person's yes alone. The flake does the same for `install.sh` (`the-flakes-github-release-follows-its-stable@aa79911b223d`).

- `assets = []`: a Mac takes crew through its flake at the tag, so the release is its notes alone, which timber's target allows.
- `credential = "crew-releases"` names the credential that the job holds, as sluice names `sluice-releases`.
- `runs = { ci = "github-actions" }`: the cloud starts the job that timber's setup writes, with `boomdrivedev/timber-action` (`timber-runs-in-a-ci-job-by-its-own-action`). Neither is built, so no GitHub release is made until they are. The releases that CI made stay, and GitHub's latest stays the last of them until stable first moves.

Not taken:

- The GitHub release following beta, as sluice's does. Another person would take every landing with no approval. sluice can do it because the set takes sluice's stable by its channel, not by GitHub's latest.
- The skill reading crew's stable from timber's store. Another person's Mac does not read the person's drive's store, and the nix-darwin adapter is not built.

Where the merge of the two changes meets a GitHub release of crew that follows beta, it keeps this installation.

### 3. No host key moves crew's stable, and stable names no approver yet

Each signer whose `kinds` hold `promotion` is named by `workflow` (main's CI job) or `passkey` (a member), and never by `ssh`. crew's stable stays timber's given: it has no `on_each_publish` and is bound to `beta` alone.

Every agent on a host runs as the person's user and can sign with the host's key (`every-agent-on-a-host-runs-as-its-persons-user@c6c894cece54`). A move that waits on a person is signed only by that person (`offering-is-never-trusting@54abecb2a71c`), with a key the ledger holds for them (`every-approval-is-signed-with-its-approvers-passkey@8ba47b4df9b2`). A CI job never makes a person's move (`a-policys-move-counts-only-from-mains-workflow-for-a-version-it-built@4ea4899cf05d`). So stable moves only by a member's passkey.

No repository can name the person yet. timber reads a member by a member id under a trusted-root file the repository commits, and the decided form names approvers as principals of a trust domain the policy pins (`a-yes-that-moves-a-channel-is-the-members-signed-ask@7023970a0092`). Neither exists in any repository of the drive. boomdrive-cloud's policy names no approver for the same reason. Until a change of its own names the person, crew's policy names no signer that may make a person's move, so stable does not move. Another person's Mac keeps the release it has (`a-host-takes-a-release-only-through-each-pin-that-gated-it@672712b6dffe`).

Not taken:

- deneb's host key as stable's approver. Any agent on deneb could then move stable.
- Holding this change until the person can be named. The GitHub release and the guard stand on their own, and nothing moves meanwhile.

### 4. A contract test holds crew's policy

`tests/contract/test_release_policy.py` reads `.config/timber.toml` with `tomllib`. One function, `findings(policy)`, gives a line for each break of the three requirements of `crew-channels`, each naming its table. The cases run it on crew's file and on copies that each case changes. `test_toolchain.py` holds crew's `.config/sluice.toml` in the same tier.

The contract task takes `/.config/timber.toml` as an input in `tests/moon-tasks`' `TIERS`, so moon replays no stale pass (`tests.10`'s practice). `tests/moon.yml` is written again.

Not taken:

- `timber policy`. It reads the policy only at a branch's landed head, never from a checkout (`the-policy-is-read-from-a-landed-revision`), so it cannot read a worktree's edit.
- The logic tier. It holds crew's decisions on plain facts (`tests.11`), and this file is no decision of crew's.

### 5. The setup skill takes crew's stable, and only from GitHub's latest release

Step 4 calls the release it starts from crew's stable: GitHub's latest release of crew, which moves on the person's yes alone. "Take a new release of crew" reads the tag with step 4's own command and sets the crew input to that tag alone. Where the input already names it, the skill says the Mac runs crew's stable and changes nothing. The skill's description says "crew's stable" where it says "crew's newest release".

No check reads the skill's words (the family's principle 16: no check reads Markdown). As with the earlier changes to the skill, its task's check is `nix:test`, whose case "The package holds the skill" finds the skill in each system's package.

### 6. Two changes of the bolt write the same files

This change and `crew-is-versioned-by-timbers-publish` may both write `.config/timber.toml`, `tests/moon-tasks`, `tests/moon.yml` and `README.md`.

- This change adds tables and lines and rewrites none of the other's.
- Where this change finds no `.config/timber.toml`, it writes the file with a header and its own tables. Until the other change's component `crew` joins it, timber cannot read the file. Nothing reads it before the bolt lands, and the bolt lands both changes.
- `tests/moon.yml` is written by `tests/moon-tasks` after the merge, never merged by hand.

## Risks / Trade-offs

- [stable cannot move until the person is named] → Another person's Mac keeps its release, which is what the decision wants of a version the person has not approved. The change that names the person is the planner's to order.
- [This change lands with no component `crew` in the policy] → timber would refuse the file at main's head. The two changes are in one bolt, which lands only with both.
- [The skill's scenarios have no check that reads them] → This is the family's principle 16. The writers and reviewers of the skill keep its words.
- [A later need for an installation of crew on beta, such as a preview] → It is a change to `crew-channels`, which says why crew names no host.

## Migration Plan

Nothing on a host moves with this change. timber reads crew's policy at main's landed head once the bolt lands.

These must stand before crew's stable or its GitHub release moves. Each is its own work, which the planner orders:

1. crew's versions come from timber's publish (`crew-is-versioned-by-timbers-publish`).
2. timber's setup writes crew's apply job, and `boomdrivedev/timber-action` exists, for the GitHub release.
3. A change names the person as crew's stable's one approver, once their key can be named under the trust domain the policy pins.
4. The machines' repository pins crew from crew's beta, with deneb, the box after deneb, and srv `manual`.

Rollback: revert the change. No channel has moved, so there is nothing to move back.

## After deploy

None. crew's policy is read by timber at main's landed head, and no step on a host follows this change.

## Task notes

**1.1** Where `.config/timber.toml` stands, add the installation of Decision 2 below what it holds. Where it does not stand, write it with a header comment saying it is timber's policy for crew, read at a landed revision of main, and naming `the-persons-machines-take-beta-and-other-peoples-take-stable` for the installation. Code comments name a rule only as a Boom claim (`a-code-comment-says-its-point-or-names-a-claim`). Write `tests/contract/test_release_policy.py`:

- Its opening docstring says what it holds: the `crew-channels` spec, and Decisions 2 to 4.
- `ROOT` is the tree's top, and `policy()` reads `.config/timber.toml` with `tomllib`.
- `findings(policy) -> list[str]` gives the breaks of requirement 1:
  - no `installations.crew.github`;
  - its `channel` is not `stable`, a line naming `github` and `stable`;
  - its `runs` is not `{ci = "github-actions"}`;
  - its target is not `github_release` with exactly `credential = "crew-releases"` and `assets = []`;
  - another installation, at any depth of `installations`, gives a target `github_release`, a line naming it.
- Cases:
  - `test_github_release_crews_policy_has_none_wrong`: `findings(policy())` gives no line about `github_release` or an installation's target;
  - `test_github_release_a_second_of_beta_is_named`: a deep copy adds `installations.crew.preview` following beta with `target.github_release`, and a finding names `preview`;
  - `test_github_release_following_beta_is_named`: a copy sets `installations.crew.github.channel` to `beta`, and a finding names `github` and `stable`.

**1.2** Extend `findings` with the breaks of requirement 2:

- each `signers.<name>` whose `kinds` hold `promotion` and that gives neither `workflow` nor `passkey`, a line naming `<name>`;
- `channels.stable` or `channels.crew.stable` giving `on_each_publish`, or a `bound_to` other than `beta`, a line naming `stable`.

Cases:

- `test_stable_crews_policy_has_none_wrong`: no finding names a signer or stable;
- `test_stable_a_host_key_that_may_promote_is_named`: `signers.host-a` with `ssh = "ssh-ed25519 AAAA host-a"` and `kinds = ["promotion"]`, named;
- `test_stable_that_moves_on_each_publish_is_named`: `channels.crew.stable.on_each_publish = true`, named;
- `test_stable_a_members_passkey_may_promote`: `signers.alice` with `passkey = "mbr_7Q2@acme"` and `kinds = ["promotion"]`, and no finding names `alice`.

**1.3** Extend `findings` with requirement 3: each installation of crew whose `channel` is `beta` or that gives `after`, a line naming it. Cases:

- `test_machines_crews_policy_names_none`: no finding names an installation for beta or `after`;
- `test_machines_a_hosts_installation_is_named`: `installations.crew.host-b` with `channel = "beta"` and `after = ["host-a"]`, named `host-b`.

Then `test_crews_policy_has_no_finding` asserts that `findings(policy())` is empty.

**1.4** In `tests/moon-tasks`:

- add `"/.config/timber.toml"` to the contract tier's list in `TIERS`;
- in the docstring's sentence on the contract tier, name crew's release policy, `.config/timber.toml`, which its cases read;
- in the comment above `TIERS`, add that the contract tier reads crew's timber policy.

Run `devenv shell -- tests/moon-tasks` and commit `tests/moon.yml`.

**2.1** In `plugin/skills/setting-up-crew/SKILL.md`:

- In step 4, the sentence before the `curl` says crew's stable is GitHub's latest release of `boomdrivedev/crew`, which follows crew's stable and moves only on the person's approval. The commands stay as they stand.
- The frontmatter `description` says "at crew's stable" for "at crew's newest release".

**2.2** In Keeping the flake, "Take a new release of crew":

- reads the tag of GitHub's latest release with step 4's `curl` and `sed`, stopping where it is empty;
- where the crew input already names that tag, says the Mac runs crew's stable and changes nothing;
- otherwise reads that release's notes at `https://github.com/boomdrivedev/crew/releases/tag/<tag>`, sets the crew input's tag in `inputs` to it, runs `nix flake update crew`, commits and switches, with its drain sentence as it stands;
- says never to take main, a branch, or a tag that GitHub's latest release is not.

**3.1** README, at the end of The flake and before Needs, gets one paragraph that says which crew each host takes:

- crew's policy, `.config/timber.toml`, gives crew timber's two channels: beta, on each accepted publish, and stable, moved by a promotion alone.
- The person's own machines take crew's beta through the repository that keeps them, which pins crew from beta and orders its own installations. crew's policy names none of them (`code.12`).
- Another person's Mac takes crew's stable. crew's GitHub release follows stable (the installation `github`), and the setup skill starts a Mac at GitHub's latest release and takes each later one from it.
- No host key may move stable: each signer that may claim a promotion is a GitHub workflow's identity or a member's passkey, which `tests/contract/test_release_policy.py` holds.
- Until the policy names the person as stable's approver, stable does not move.
