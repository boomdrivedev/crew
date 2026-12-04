# Design

## Context

See proposal.md, Why. What stands at the bolt's base:

- crew's flake gives `darwinModules.boomdrive-crew`, which imports Boomdrive's set (at `v0.42.3`) and crew's `services.crew`, turns on the runner with one account for the drive, Pending You and portless, installs recutils and crit, runs crew's follower and revive as the primary user's launchd agents, and takes the host's choices as five settings with no default: `drive`, `repositories`, `state`, `accounts`, `link_host` (the crew-flake spec; Boom: `a-host-that-runs-crew-takes-the-boomdrive-crew-flake@4f8e489fa0ba`). `nix/tests/settings.nix`'s `developer` and `nix/tests/files/developer.json` pin a made-up developer's Mac: alice at `/Users/alice`, `host-a`, the drive `elm` keeping `alice/notes` and `alice/app`, its state `alice/crew-state`, every role on `alice-work`, links on `localhost`.
- Boomdrive's `install.sh`, served at `https://github.com/boomdrivedev/boomdrive/releases/latest/download/install.sh`, installs Nix where the host has none (Nix's own installer at a pinned digest, multi-user, flakes on, the family's cache trusted), adds the set to the person's Nix profile, and with `--uninstall` takes out of the profile only what it added, keeping Nix and the cache's lines; it calls `sudo` itself, and `--yes` answers its own asks (Boom: `the-one-install-is-a-script-that-adds-the-set-from-the-flake@fa00a7d45d77`). Boomdrive's bolt `boomdrives-set-leaves-crew-to-crews-flake` takes crew out of the set and the install, and has the site's quick start give the one line naming this skill.
- `boomdrive setup` and `crew drive set` set up a drive on a Mac Nix does not manage, `crew drive set` writing the teams file where Nix does not link it (`code.5`; the drive-setup spec). A Mac this skill sets up is managed by Nix, so neither is run on it.
- crew's release commit writes the version into `plugin/release.json` and the manifest (`set-version.sh`, `code.10`); `tests/t-release.sh` holds main's files at `0.0.0` and the release job's commit by path.
- No crew skill sets a host up today; crew's plugin carries `crew` and `constitution`. The family's setup skills are named `setting-up-<tool>` (Flume's `setting-up-flume`, sluice's `setting-up-sluice`).

Pages of `docs/architecture/` whose areas this change touches: `flake.md` (`flake.nix`, `nix/`), `briefs.md` (`plugin/skills/`), `tests.md` (`tests/`), `docs.md` (README, `openspec/`), and `core.md`'s `code.10`.

## Goals / Non-Goals

**Goals:**

- One skill an agent follows from the line to a Mac running the drive's agents, asking the person only to sign in, pay or choose, each as one action, and safe to run again.
- A host flake the agent starts from rather than writes from memory, which a nix case evaluates as written.
- The agent keeps the host's flake after: every later change to the host's crew is an edit of it, a commit and a switch.

**Non-Goals:**

- A NixOS machine, a Mac on Intel, or a Linux host Nix does not manage: the skill stops on each, saying why. A NixOS template and its steps are a later change.
- Any change to `services.crew`, `services.boomdrive-crew`, crew's command or its teams file; to Boomdrive's `install.sh`, set or site; to `boomdrive setup` or `crew drive set`, whose retirement is not this change's.
- A test of the skill's words: it is Markdown no check reads (Boom: `no-task-reads-markdown@a25dda6425d7`). Each command it runs is tested where it lives, and the template it starts from is evaluated here.

## Decisions

### Decision 1: One skill, `setting-up-crew`, readable before crew is installed

The skill is `plugin/skills/setting-up-crew/SKILL.md`, named as the family names a tool's setup skill. It is the one copy: Boomdrive's site publishes this file from crew's tree, and Boomdrive's set installs crew's plugin, so a later session on the Mac has it as a plugin skill for keeping the flake (Boom: `the-quick-start-is-one-line-a-person-gives-their-agent`, "the repository holds the skill once"). An agent first reaches it by the site's address, before Nix or crew is on the Mac, so the skill is self-contained: it names no other file of crew's tree and no command of crew's before the switch that installs crew. It names no fleet, host or private path (`code.12`), and no devenv wrap (`tests.7`).

Alternative: the skill in Boomdrive's plugin, beside the site. Not taken: the unit's sources put crew's setup in crew, the template it uses is crew's flake's, and a change to crew's host module and the skill that writes its settings is one change in one repository.

### Decision 2: The host's flake starts from crew's template, `templates.darwin`

crew's flake gives `templates.darwin`, `nix/templates/darwin/flake.nix` (under `nix/`, `flake.3`). The agent runs `nix flake init -t github:boomdrivedev/crew/<tag>#darwin` in `~/.config/nix-darwin` and edits only the choices. The template:

- takes `crew` at a release (Decision 3), `nix-darwin.follows = "crew/nix-darwin"` and `nixpkgs.follows = "crew/nixpkgs"`, so the host is built from the nixpkgs whose paths the family's cache holds, and `nix run --inputs-from ~/.config/nix-darwin nixpkgs#gh` and `nix-darwin#darwin-rebuild` run from the host's own lock before the first switch;
- holds the host's choices in one `let` at the top of `outputs`: the host's name (`hostname -s`, which keys `darwinConfigurations` and gives `services.crew.host`, as crew's teams file names hosts, `flake.2`), the primary user, and the five settings of `services.boomdrive-crew`; as written they are the made-up developer's, so a nix case pins its system to `developer.json` byte for byte;
- gives one system, `nixpkgs.hostPlatform = "aarch64-darwin"`, `system.primaryUser`, `users.users.<user>.home = "/Users/<user>"`, `system.stateVersion = 6`, `darwinModules.boomdrive-crew` on;
- sets `nix.settings`: `experimental-features = [ "nix-command" "flakes" ]` and the family's cache as `extra-substituters` and `extra-trusted-public-keys`, since nix-darwin replaces the `/etc/nix/nix.conf` the install wrote, and the host would otherwise lose flakes and the cache at its first switch; the values are Boomdrive's flake's `nixConfig`, which the case compares against the Boomdrive flake crew's lock holds;
- installs `pkgs.git` and `pkgs.gh`, which the host keeps once the install's profile copy goes (Decision 5), and which the skill and crew's state need.

The folder is a git repository of its own on the Mac, each change a commit, so the agent can show and undo a change; it is pushed nowhere unless the person asks, since it names their repositories and accounts.

Alternatives: the flake's text in the skill. Not taken: an example a test checks is a file of its own (Boom: `an-example-a-test-checks-is-a-file-of-its-own`), and text an agent copies from Markdown is checked by nothing. A `crew` command that writes the flake from flags. Not taken: the agent keeps the flake by editing it, and a writer run again would overwrite the agent's edits.

### Decision 3: The release commit pins the template's crew to its tag

On main the template's input is `crew.url = "github:boomdrivedev/crew";`, with no tag (code.10: no version but 0.0.0 on main). `set-version.sh <x.y.z>` rewrites that one line to `"github:boomdrivedev/crew/v<x.y.z>"`, refusing a template it finds no such line in, and the release job commits the template with the release file and the manifest. So `nix flake init -t github:boomdrivedev/crew/v<x.y.z>#darwin` gives a flake on that release, and `nix flake update` never moves a host onto main.

This departs from `code.10`'s statement, which names the release file and the manifest as what the release commit writes: the template's crew input is a third. Why: a host's flake names the release it runs, written by the release that made it, as Flume's release commit writes its version into every file that carries it, the family's form `code.10` cites. A unit never edits `docs/architecture/` (`docs.7`); the design agent amends `code.10` after the landing.

Alternative: the template names crew with no tag and the skill has the agent write the tag. Not taken: a template used without the skill would follow main, and no check holds the agent's edit.

### Decision 4: The steps, in order, each reading what stands first

The skill's steps, each skipped where what it makes stands, so a run again changes nothing (`read.1`: where it cannot read what a step depends on, it stops and says what):

1. **The Mac.** `uname -sm` is `Darwin arm64`, or it stops, saying the skill sets up an Apple silicon Mac and nixpkgs builds nothing for an Intel Mac.
2. **Nix and the set**, where the Mac does not run nix-darwin yet: the install, `install.sh --yes` from Boomdrive's latest release, after telling the person what it installs. It installs Nix where none runs and trusts the family's cache where Nix does not, so the first switch takes the set from the cache.
3. **The host's flake.** crew's newest release is GitHub's latest release of `boomdrivedev/crew`, read from GitHub's API. Where the Mac runs nix-darwin already, Decision 6. Otherwise `nix flake init -t github:boomdrivedev/crew/<tag>#darwin` in `~/.config/nix-darwin`, `git init`, `nix flake lock`, and a first commit.
4. **GitHub's sign-in**, where `gh auth status` says none: `gh auth login --web --git-protocol https`, run from the host's lock (`nix run --inputs-from`), the person entering the one-time code gh prints in their browser.
5. **The choices**, asked once, each with the agent's proposal: the repositories, from `gh repo list`, the first the drive's blueprints repository, where its main level works; the drive's name, a name crew accepts (`code.4`), proposed from the first repository's; the state repository, proposed `<login>/crew-state`, private; the Claude account's name, proposed the GitHub login, every role on it; the link host, `localhost`, or the Mac's Tailscale name where Tailscale runs.
6. **The state repository**, where `gh repo view` finds none: `gh repo create <state> --private`, empty, which crew reads as a repository with no branch (the drive-setup spec).
7. **The choices into the flake**: the `let`'s values, `hostname -s` and `id -un` for the host and user; committed.
8. **The switch**: `sudo nix run --inputs-from ~/.config/nix-darwin nix-darwin#darwin-rebuild -- switch --flake ~/.config/nix-darwin#<host>`. Where nix-darwin refuses files under `/etc` it would manage, it names them; each is moved to `<file>.before-nix-darwin`, as nix-darwin's own words say, and the switch runs again. Later switches run the system's `darwin-rebuild`.
9. **The profile copy goes**: `install.sh --uninstall --yes`, which takes out of the profile only what the install added, so the set the flake installs is the only one on the PATH (Decision 5); then `gh auth setup-git` from the system's `gh`.
10. **The other sign-ins**: Pending You's, where `pendingyou status`'s `Sign-in:` line says none, by the login it names; Claude Code's, where `claude auth status` says none, by `claude auth login`. These are the sign-ins `boomdrive setup` checks, so the family asks for one list.
11. **The drive**: `crew state init <drive>`, then `crew main up <drive>` and `crew console up <drive>`; the skill ends by telling the person where the console is and what each agent does, in two or three lines.

### Decision 5: The install's profile copy of the set is taken out after the switch

`install.sh` is the family's one install, and the decision has the skill run it for Nix. It also adds the set to the person's profile, and a profile's `bin` comes before the system's on nix-darwin's PATH, so the profile's flume, sluice and runner would shadow the ones the host's flake installs, and a release the agent takes later would never reach the PATH. The skill takes them out with the install's own `--uninstall`, which keeps Nix and the cache's lines, once the system holds the set. Boomdrive's own steps stay Boomdrive's (`roles.5`): crew runs the install as Boomdrive serves it and adds no installer of its own.

Alternative: a flag of `install.sh` that installs Nix and trusts the cache alone. It drops step 9, and it is Boomdrive's to add; until it is, the uninstall is the install's own command for what this needs.

### Decision 6: A Mac that runs nix-darwin keeps its own flake

Where `/run/current-system/darwin-version` stands, the Mac already has a nix-darwin flake, the person's. The skill asks where it is (a choice), adds crew's input, `darwinModules.boomdrive-crew`, the five settings and `services.crew.host` to it, with the template as its model, and makes no second flake: the host's flake is the one place its choices live. The skill skips step 2's install and step 9's uninstall, and its first switch, run as root, passes the family's cache as `--option extra-substituters` and `--option extra-trusted-public-keys`, which Nix takes from root, so the set comes from the cache before the flake's `nix.settings` are written. Where Determinate's Nix runs the Mac (`/usr/local/bin/determinate-nixd` stands), nix-darwin must leave Nix alone: the flake sets `nix.enable = false` and no `nix.settings`, the cache staying in Determinate's `nix.custom.conf`, where the install wrote it.

### Decision 7: What the person is asked, and how

Only a sign-in, a payment or a choice, each as one action (`briefs.6`):

- **The Mac's password** for each command that runs as root: the install's, the switch's and an `/etc` file's move. The agent's shell has no terminal, so `sudo` reads the password through `SUDO_ASKPASS` where no terminal is (sudo's manual). The agent writes a helper in a temporary folder that shows macOS's own password dialog with `osascript`, sets `SUDO_ASKPASS` to it for the command, and tells the person a dialog will ask. Where no dialog can show, as over ssh, the agent gives the person the one line to run in their own terminal, and reads its outcome after. The helper is never kept, and no password is written or logged.
- **The sign-ins** of steps 4 and 10.
- **The choices** of step 5, and the flake's folder in Decision 6. A payment is Claude's plan where Claude Code is not signed in.

### Decision 8: Keeping the flake

The skill's last section is for later sessions on the Mac: the host's flake is where every change to its crew is made, and no tool's file is written by hand (crew's teams file is Nix's link, `code.5`). To add or remove a repository, change a role's account or the link host: edit the `let`, commit, switch. Roles in one herdr session share one account, which the host module checks. To take a new release of crew: read its notes on GitHub, set the crew input's tag, `nix flake update crew`, commit, switch; where the notes say a release of flume or sluice starts with no state, drain the drive first as they say (Boom: `an-upgrade-of-flume-or-sluice-starts-with-no-state`). To undo: revert the commit and switch, or `darwin-rebuild --rollback`. Each switch is the person's password, Decision 7.

## Risks / Trade-offs

- [The skill's words are checked by nothing] → It runs only commands that are tested where they live, the template it starts from is evaluated here, and each step reads what stands before it acts and stops on what it cannot read.
- [GitHub's latest crew release predates `templates.darwin`] → `nix flake init` refuses, naming the template; the skill stops and says so. The quick start's line goes live with Boomdrive's unit, after this lands and is released.
- [A person's own nix-darwin flake uses a nix-darwin too old for the host module's options] → The switch fails in nix-darwin's words; the skill reports them and changes nothing else.
- [nix-darwin's `/etc` files differ by release] → The skill moves only the files nix-darwin names, as its own message says.
- [The askpass dialog cannot show] → The person runs the one line in their terminal (Decision 7).
- [The install's profile copy runs between steps 2 and 9] → It is the same release of the set, used only to make the switch; step 9 takes it out.

## After deploy

None. The skill is instructions no check reads, by design (Boom: `no-task-reads-markdown`); each command it runs is tested in its own tool, and the template's system is evaluated by `nix:test` here. A person's first run of the line is the quick start in use, which Boomdrive's site unit publishes once a crew release carries the template.

## Task notes

**1.1** `nix/templates/darwin/flake.nix`, the template of Decision 2, its `description` saying it is this Mac's nix-darwin flake with crew's host module, its inputs `crew.url = "github:boomdrivedev/crew";` (that exact line, which `set-version.sh` rewrites), `nix-darwin.follows = "crew/nix-darwin";`, `nixpkgs.follows = "crew/nixpkgs";`, its outputs `{ crew, nix-darwin, ... }:`, the choices in one `let` with a comment over each saying what it is and where the agent reads it, as written alice, `host-a` and the developer's settings of `nix/tests/settings.nix`. `flake.nix` gives `templates.darwin = { path = ./nix/templates/darwin; description = "…"; }` and no `templates.default`. `nix/tests/template.nix`, wired into `nix/tests/default.nix`'s `test`, holds the cases "The flake's templates" (`t.outputs.templates`'s names are `[ "darwin" ]`, its `path` is the folder, `builtins.pathExists` of its `flake.nix`, its `description` holding `nix-darwin` and `boomdrive-crew`) and "The template's inputs" (`(import ../templates/darwin/flake.nix).inputs`: its names `[ "crew" "nix-darwin" "nixpkgs" ]`, `crew.url` starting `github:boomdrivedev/crew`, the two follows).

**1.2** In `nix/tests/template.nix`, the case "The template as written": the template's `outputs` called with `{ self = …; crew = t.self; nix-darwin = t.inputs.nix-darwin; nixpkgs = t.inputs.nixpkgs; }`, `darwinConfigurations`' names `[ "host-a" ]`, its `system.drvPath` evaluating under `builtins.tryEval`, no failed assertion (`t.failures`, as `host-darwin.nix` reads them), `system.primaryUser` `alice`, `users.users.alice.home` `/Users/alice`, `services.crew.host` `host-a`, and `services.crew.settings` rendered by `nix/modules/json.nix` equal to `nix/tests/files/developer.json`.

**1.3** In `nix/tests/template.nix`, the case "The cache and flakes": the system's `nix.settings.experimental-features` holds `nix-command` and `flakes` (as a list or the string nix-darwin keeps), and its `extra-substituters` and `extra-trusted-public-keys` equal `(import "${t.inputs.boomdrive}/flake.nix").nixConfig`'s (the Boomdrive node's source path, as `nix/inputs.nix` gives it).

**1.4** In `nix/tests/template.nix`, the case "The host's own tools": `environment.systemPackages` holds a package `lib.getName` calls `git` and one it calls `gh`.

**1.5** `nixfmt`, `statix` and `deadnix` pass over the template and the new case file, the template's unused inputs taken by `...`.

**2.1** `set-version.sh`: a third `put`, `nix/templates/darwin/flake.nix`, rewriting the first line matching `crew.url = "github:boomdrivedev/crew";` to `crew.url = "github:boomdrivedev/crew/v<v>";`, refused naming the file where none matches; its header comment names the template. `tests/t-release.sh`: `files` gains the template where the cases read each file; main's case checks its crew input is `github:boomdrivedev/crew` with no tag; the version case checks `github:boomdrivedev/crew/v98.76.54` and that the diff changes that line alone; the not-a-version case checks no file changed; a new case removes the crew input line from the copy's template and expects a refusal naming `nix/templates/darwin/flake.nix`. Its `# Reads:` line gains `nix/templates/darwin/flake.nix`; run `tests/moon-tasks` and commit `tests/moon.yml` (`tests.10`).

**2.2** `.github/workflows/release.yml`: the release step commits `plugin/release.json plugin/.claude-plugin/plugin.json nix/templates/darwin/flake.nix` by path, and its comment says so; `tests/t-release.sh`'s workflow case expects that line and its `ok` says three files.

**3.1** `plugin/skills/setting-up-crew/SKILL.md`, frontmatter `name: setting-up-crew` and a `description` saying it sets crew up on an Apple silicon Mac from the quick start's line and keeps that Mac's flake after, used when a person asks to set up crew or Boomdrive on their Mac, gives the quick start's line, or asks to add a repository, change a role's account or take a new crew release on a Mac it set up. Its body, in plain English, in this order: what the person is asked, Decision 7, as a short list; the Mac's check; the steps of Decision 4 each with its exact commands and what it reads first; a Mac on nix-darwin already and a Mac on Determinate's Nix, Decision 6; the password helper, Decision 7, its few lines given; keeping the flake, Decision 8; and what never to do: write a tool's file by hand, run `crew drive set` or `boomdrive setup` on this Mac, push the host's flake unasked, or ask the person to run what the agent can. It names no other file of crew's tree, no fleet and no devenv wrap. `nix/tests/package.nix` gains the case "The package holds the skill": `builtins.pathExists` of `skills/setting-up-crew/SKILL.md` under each system's crew package's `src`, reading no file; `nix/moon.yml`'s `test` task takes `/plugin/skills/setting-up-crew/SKILL.md` as an input, since the case's outcome rests on it (`tests.10`). README's line 3 says the quick start's line has the agent follow crew's setup skill, `setting-up-crew`, and The flake section names `templates.darwin`, what it gives and that a release pins its crew.
