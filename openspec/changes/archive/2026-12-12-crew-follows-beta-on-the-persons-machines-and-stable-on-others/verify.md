# Verify: crew-follows-beta-on-the-persons-machines-and-stable-on-others

Read on `change/crew-follows-beta-on-the-persons-machines-and-stable-on-others` at 2a99cc5b, cut from
`bolt/crew-is-released-by-timbers-publish` at f88fc2ee, on 2026-12-12.

**Outcome: archived.** sluice's checks pass, OpenSpec validates the change with every task done, and the work meets
every requirement and scenario of its specs.

## The checks

`sluice exec bolt/crew-is-released-by-timbers-publish`, run once, with no command after it:

```
running the checks the worktree's own changes affect since f88fc2e on bolt/crew-is-released-by-timbers-publish
passed: 0 tasks
recorded already under their keys for 2a99cc5
```

Exit 0. The change touches no file a `check-static` task reads (`nix/moon.yml`'s `format`, `lint` and `typecheck` of
the project `nix`), so the required tag affects no task, and nothing ran (sluice ADR 0044).

## The change's proof

Its own cases, run once each, as tasks 1.1 to 1.4 name them:

| Proof | Outcome |
|---|---|
| `devenv shell -- moon run tests:test-files -- tests/contract/test_release_policy.py` | 10 passed |
| `devenv shell -- tests/moon-tasks --check` | exit 0 |

## OpenSpec

- `openspec instructions apply --change crew-follows-beta-on-the-persons-machines-and-stable-on-others --json`: state
  `all_done`, 7 of 7 tasks complete.
- `openspec validate crew-follows-beta-on-the-persons-machines-and-stable-on-others --strict`: "Change
  'crew-follows-beta-on-the-persons-machines-and-stable-on-others' is valid".
- Each requirement's text above its first scenario is under 500 characters (268 to 406), so the archived specs hold to
  `openspec validate --specs --strict`.

## Requirements and scenarios

### crew-channels (new)

| Requirement | Scenario | Met by |
|---|---|---|
| crew's GitHub release follows crew's stable | crew's policy | `.config/timber.toml`'s `[installations.crew.github]`, `channel = "stable"`, `runs = { ci = "github-actions" }`, `target.github_release` `{ credential = "crew-releases", assets = [] }`, the one `github_release`; `test_github_release_crews_policy_has_none_wrong`, `test_crews_policy_has_no_finding` |
| | A second GitHub release, of beta | `findings` walks every table under `installations`; `test_github_release_a_second_of_beta_is_named` |
| | The GitHub release follows beta | `test_github_release_following_beta_is_named`: a finding names `github` and `stable` |
| No host key moves crew's stable | crew's policy | the policy lists no signer and no `channels` table, so stable is timber's given; `test_stable_crews_policy_has_none_wrong` |
| | A host key that may promote | `test_stable_a_host_key_that_may_promote_is_named` |
| | A stable that moves on each publish | `test_stable_that_moves_on_each_publish_is_named`; `findings` reads `channels.stable` and `channels.crew.stable` |
| | A member's passkey that may promote | `test_stable_a_members_passkey_may_promote`: no finding names `alice` |
| crew's policy names none of the person's machines | crew's policy | `installations.crew` holds `github` alone; `test_machines_crews_policy_names_none` |
| | A host's installation | `test_machines_a_hosts_installation_is_named`: a finding names `host-b` |

### host-setup (added requirement)

| Requirement | Scenario | Met by |
|---|---|---|
| Setup pins crew at crew's stable | A new Mac | `plugin/skills/setting-up-crew/SKILL.md` step 4 reads the tag from `/releases/latest`, never the tags, and runs `nix flake init -t "github:boomdrivedev/crew/$tag#darwin"`; the template's crew input names the tag its release commit writes (`set-version.sh`) |
| | Taking a new release | "Take a new release of crew" reads the same tag, sets the crew input's tag to it, runs `nix flake update crew`, commits and switches; it never takes main, a branch or a tag GitHub's latest is not |
| | Already on crew's stable | the same item, where the input already names the tag, tells the person the Mac runs crew's stable and changes nothing |

The skill's description says "at crew's stable" (task 2.1). No check reads the skill's words (the family's principle
16), as the design's Decision 5 says.

## Beside the requirements

- README's The flake ends with the paragraph task 3.1 asks for, before Needs.
- `tests/moon-tasks` names `/.config/timber.toml` among the contract tier's inputs, and `tests/moon.yml` is written from
  it (`tests.10`).
- The policy carries this change's installation alone: the component `crew`, its signers and acceptance are
  `crew-is-versioned-by-timbers-publish`'s, beside it in the bolt (design, Decision 6), so timber reads the file only
  once the bolt lands both.
- The change departs from `plan.19` for the person's machines (design, Decision 1), and edits no rule page: the design
  agent amends it on main (`docs.7`).
