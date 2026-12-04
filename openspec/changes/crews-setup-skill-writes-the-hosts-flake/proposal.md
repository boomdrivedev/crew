# Proposal

## Why

A developer who wants a drive of crew's on their own Mac today follows the family's step pages by hand: a `nix profile add`, GitHub's sign-in, a state repository, the host's settings and the drive. The user ruled that this is too much (Boom: `the-quick-start-is-one-line-a-person-gives-their-agent@73fd25b94c40`): the person gives their coding agent one line, and the agent does the bulk of it, writing and keeping the host's own flake, which takes `boomdrive-crew`, the crew host's module crew's flake now gives (Boom: `a-host-that-runs-crew-takes-the-boomdrive-crew-flake@4f8e489fa0ba`). crew has the module but no skill that has an agent set a host up with it, and no flake for the agent to start from.

## What Changes

- crew's plugin gains its setup skill, `setting-up-crew`, the one file the line names and Boomdrive's site publishes: it has the agent install Nix through Boomdrive's one install, `install.sh`, start the host's nix-darwin flake from crew's template at crew's newest release, fill in the host's choices, make the drive's state repository through GitHub's API, switch the Mac to the flake, take the install's profile copy of the set out so the flake is the host's one source, and start the drive's agents; and, from then on, keep that flake: add a repository, change a role's account, take a new release, each by an edit, a commit and a switch.
- The agent asks the person only to sign in (GitHub, Pending You, and the Mac's administrator password for each switch, typed in macOS's own dialog), to pay, or to choose (the repositories, the drive's name, the state repository, the Claude account's name and the host review links name), each as one action.
- crew's flake gains `templates.darwin`: an Apple silicon Mac's own flake, `nix/templates/darwin/flake.nix`, whose crew input names a release, whose nix-darwin and nixpkgs follow crew's, and whose one system imports `darwinModules.boomdrive-crew` with the host's choices in one place, Boomdrive's cache trusted, flakes on, and git and GitHub's command line installed. A nix case evaluates it as written.
- crew's release commit pins the template's crew input to the release's tag, as it writes the version into the release file and the manifest; main's template names crew with no tag.
- README's flake section names the template and the skill.

## Capabilities

### New Capabilities

- `host-setup`: how a person's coding agent sets a Mac up to run a drive of crew's and keeps it: crew's setup skill, where crew's plugin carries it, and the host flake template the skill starts from, with what that template's system holds.

### Modified Capabilities

- `crew-release`: the release commit also pins the host template's crew input to the release's tag; main's tree names crew there with no tag; the release job commits the template beside the release file and the manifest.

## Impact

- New: `plugin/skills/setting-up-crew/SKILL.md`; `nix/templates/darwin/flake.nix`; `nix/tests/template.nix`.
- Changed: `flake.nix` (`templates.darwin`); `nix/tests/default.nix`; `set-version.sh`; `.github/workflows/release.yml`; `tests/t-release.sh` and `tests/moon.yml`; README.
- No change to crew's command, its teams file, `services.crew` or `services.boomdrive-crew`; no change to Boomdrive, whose site publishes the skill's file and whose `install.sh` the skill runs as it stands.
- The rule `code.10` lists the files the release commit writes; this change adds the template to them, which the design agent amends after the landing (`docs.7`).
