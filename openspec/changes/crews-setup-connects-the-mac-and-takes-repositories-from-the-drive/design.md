# Design

## Context

See proposal.md for why. Four facts shape the approach.

- **The attach.** `flume host attach --cloud <address> <code> --json` answers `{"attached":{"host","account","cloud","drives":[{"id","name"}],"file"}}` and exits 0. It writes the account's `host.toml` and nothing else. A refusal answers `refused` with the cloud's words or flume's own, exits 1, and writes nothing (flume's host-attachment spec). A code lapses in ten minutes.
- **The registered repositories.** `host.toml` holds them in `registered_repositories`, one key for each drive's id and an array of `<owner>/<name>` under it, sorted. Only `flume host`, the resident, writes them, at each `v3.DriveRepositories` on the account's socket (flume's registered-repositories spec). An attach alone writes drives and no repositories.
- **The runner's side.** The runner already keeps each registered repository of a drive whose `cloud_id` names the cloud drive, with no repository of its own configured (boomdrive's registered-repositories spec). Its clone is at `<dataDir>/repositories/<owner>/<name>` and its view at `<repository_root>/<owner>/<name>` (`nix/modules/runner/clone-dir.nix`, `view-dir.nix`).
- **crew's side.** crew's teams file needs a drive's `blueprints` and `repos` when the flake is evaluated. `fleet_of` refuses a drive whose first blueprints repository is neither among its `repos` nor in `repositories` (`code.5`). On an attached Mac the repositories arrive only at run time, so the file cannot hold them.

The design's answer of 2026-12-07 (option (a)) settles the shape: the flake names the drive's `cloud_id` and one blueprints repository, which the setup takes without asking. crew reads the drive's other repositories at each load from `host.toml`. Nothing changes in boomdrive-cloud or flume.

Each task names the narrowest check that proves it. None runs `tests/suite --affected`, which `openspec/config.yaml` asks of a last task: CLAUDE.md, on the user's word of 2026-12-03, has no agent run it by hand, and the verify stage runs the whole checks once.

The rule pages this change touches: `core.md`; `flake.md` (`nix/`); `briefs.md` (`plugin/skills/`); `docs.md` (README, `openspec/`); `teams.md` (`plugin/bin/crew`, `plugin/lib/crew.py`); `tests.md` (`tests/`).

## Goals / Non-Goals

**Goals:**
- One list of a drive's repositories, the page's. The flake of an attached Mac holds the drive's `cloud_id` and its one blueprints repository, and nothing more of its repositories.
- A repository registered later reaches crew at its next load, and the runner's clone of it, with no switch.
- The setup uses the line's code within its ten minutes.

**Non-Goals:**
- How the main level works. It still has one blueprints repository and starts in its checkout; signals, the board and records read it as before.
- A cloud drive whose machine is another host. crew reads a cloud drive's repositories only from the `host.toml` files on its own machine, and refuses such a drive elsewhere (Decision 6).
- Marking a main repository in the cloud, or any change to flume or boomdrive-cloud.
- The NixOS path of the setup, which the skill does not cover today.

## Decisions

**1. The setup attaches with the line's own command, with `--json`, right after the install.** Step 2 of the skill installs Nix and the set. The attach runs at once after it, or at once where the set already stands, with the profile's `flume`, which the install puts on the path through `nix-daemon.sh`. It reads `attached.drives` from the answer. An answer of `refused` whose words are the cloud's refusal of the code (lapsed, spent, unknown) leads the agent to ask the person for a new code; the page's `New code` and `Take a code` take one. Any other refusal is flume's words about the host or the call, and the agent stops and says them. The rule this follows is `briefs.6`: the agent never asks the person to do what it can do itself. Not taken: passing `--cloud` and `--code` to `install.sh`, which runs the same attach. It gives no JSON, it ties the attach's exit to the install's, and it runs nothing where the install is skipped because the set already stands.

**2. The drive is the one the attach names, labelled as the runner labels it.** Where the answer names one drive, the setup takes it. Where it names several, the setup asks which one this Mac runs, as a choice among their names; that is the person's plan, not a name to type. Where it names none, the setup stops. The label is the drive's name in lower case, each space and each `_` read as `-`, where that is a name crew accepts (`code.4`). Otherwise it is `drive-` followed by the first eight letters and digits of its id, in lower case. This is the runner's reading of a drive that only the attachments give (boomdrive's registered-repositories spec), so the page, the runner and crew use one name. Not taken: asking for the name, which `crews-setup-takes-an-attached-macs-repositories-from-its-drive` rules out; and the id as the label, which no person reads.

**3. The blueprints repository is the one repository `host.toml` registers to the drive, read once `flume host` has written it.** The attach writes no repositories, and the resident writes them only once it holds the account's socket. So where the account's `host.toml` gives the drive no key in `registered_repositories`, the setup runs the install's `flume host` in the background. It waits up to five minutes for the file to give the drive its key, then ends the process, before the switch, whose service then holds the socket. Where the key lists one repository, that is the blueprints repository: a new account's first run registers exactly one. Where it lists none or several, or nothing arrives within five minutes, the setup stops, names the drive and what it read, and writes no guess (`read.1`). Not taken: a first switch without the drive and a second switch once the repositories arrive. That needs a host module that names a drive with no blueprints repository, and it costs the person a second password.

**4. The template's `let` names all three keys: `repositories`, `cloud_id` and `blueprints`.** As written, it gives the example's repositories and `cloud_id = null; blueprints = null;`, and passes all three. On an attached Mac the setup sets `repositories = null;` and fills in the other two. One shape of the `let` serves both forms, and the setup's edit is two values.

**5. The host module takes two forms, held by an assertion.** `services.boomdrive-crew.repositories`, `cloud_id` and `blueprints` become `nullOr` their types, where `null` means not given. An assertion requires `repositories` alone, or `cloud_id` with `blueprints`. It names the options where a form is given twice, not at all, or half. So a setting left out still fails evaluation (`flake.2`'s practice, which the existing requirement states), through the assertion rather than the option's missing value. In the cloud form:
- the runner's drive gets `cloud_id = cfg.cloud_id` and `repositories = { }`;
- crew's drive gets `blueprints = [ cfg.blueprints ]`, `cloud_id`, `clones = "${config.services.boomdrive.dataDir}/repositories"`, `views = root`, and no `repos`.

`views` is the runner's repository root, the same value as `folder`, written apart so that a host's own `folder` does not move the views. Each key stays at `mkDefault`, as the host module writes every key today. `clones` is the base of `clone-dir.nix`'s rule, the runner's `container`, which crew's module already carries from Boomdrive. Not taken: writing the blueprints repository's kept entry under `services.crew.settings.repositories`. That covers only the one repository, while each registered repository needs a folder and a checkout.

**6. A cloud drive in crew's teams file names `cloud_id`, `clones` and `views`, and no `repos`.** `fleet_of` takes these three keys on a drive. It refuses:
- a drive that gives both `repos` and `cloud_id`, or neither;
- a `clones` or `views` that is missing or not absolute;
- a cloud drive whose machine is not the host crew runs on.

crew reads a drive's registered repositories only from its own machine's `host.toml` files, and refusing beats guessing another host's (`read.1`, `read.3`). The drive's `repos` in the fleet crew loads is the registered list, so every reader downstream (`kept`, `kit_kept`, `kits_kept`, the briefs' kit folders) sees a drive as before. Not taken: putting `clones` and `views` at the top of the file beside `repositories`. They are this host's runner's folders, but a cloud drive is the one thing that needs them, and a drive's keys are checked together.

**7. crew reads the `host.toml` files itself, at each load, as the runner reads them.** A thin reader in `crew.py` lists `accounts/*/host.toml` in flume's configuration folder, `$XDG_CONFIG_HOME/flume` or else `~/.config/flume`, and parses each with `tomllib` from the standard library (`code.1`). It answers each file's data or why it does not read. A decision function of plain facts (`code.7`) takes the drive's id and the parsed files. It answers the repositories, each `<owner>/<name>` once in order of address, from the files whose `drives` names the id, passing over any other entry. Or it answers why it cannot, naming the file and the id. The reader runs only where a drive of the file names a `cloud_id`, so a host with no cloud drive reads no `host.toml`. It is passed to `fleet_of` as `here` is, a function called only when needed, and `crew drive set`'s checks pass it too. `load()` is cached for one process only. The follower clears the cache at each read (`board.Follower.fleet`), so a repository picked on the page reaches its next read. The reading matches boomdrive's spec of the same table: the union across files, and a key of a drive that the file does not name passed over. The runner and crew therefore keep the same list (CLAUDE.md, *The family*). Not taken: reading the runner's `repositories.rec` report. That is a read of the drive's branch that `load()` does not make today, and it lags the file it is made from.

**8. What crew cannot read refuses the load, and the blueprints repository must be registered.** No file names the id; files name it but none gives it a key; a file does not read; a value is not a list of strings: each refuses the whole load, naming the drive, the id and the file (`read.1`, `code.2`). This matches today, where any drive's fault refuses the file. A first blueprints repository that is not among the registered repositories is refused, naming it, the drive and the id, as the design's answer asked. A non-address entry is passed over, as the runner passes it over, so the two keep one list.

**9. A cloud drive's repository is kept at `<clones>/<owner>/<name>`, with its checkout at `<views>/<owner>/<name>`.** `kept_at` gives these where the drive names a `cloud_id` and the teams file's `repositories` names no entry for the repository. An entry wins, as it does today. The drive's `checkout` is its first blueprints repository's, so the main level starts in the runner's view of it.

**10. `crew drive set` takes `--cloud-id`, `--clones` and `--views`.** The drive-setup spec has it take every key crew's module writes for a drive. The three flags are given together or not at all. With them, `--repos` is not required and is refused, as is `--repositories`. The file it would write is checked by `fleet_of`, which reads `host.toml` for the drive as a load does.

**11. The docs follow `docs.2`.** The usage header of `plugin/bin/crew`, README's `crew drive set` paragraph and teams-file paragraph, and `plugin/skills/crew/SKILL.md`'s table and teams-file paragraph each name the three keys and flags. `docs/architecture/` and `docs/adr/` are the design agent's alone (`docs.7`). `code.5` lists the teams file's keys in words that a cloud drive now reads past (a drive's `repos`). That rule's amendment is the design agent's, and this change edits no rule page.

## Risks / Trade-offs

- [The install's `flume host`, run by hand before the switch, may not open the account's socket on a fresh Mac, for want of a configuration that only the switch writes.] → The setup waits at most five minutes, ends the process, and stops naming what it read, so a person is never left with a guessed blueprints repository. If that happens, the follow-up is a second switch with the drive, for the design agent to rule on; the specs do not change.
- [Any fault in a cloud drive's `host.toml` refuses every crew command on the host, other drives' among them.] → This is how crew treats any fault of the teams file today (`read.1`), and the decision asked for it. The follower keeps the drives it had and says why (`board.Follower.fleet`).
- [A person removes the blueprints repository on the page.] → crew refuses the load, naming it. The way on is the flake's `blueprints`, one line, which the skill's *Keeping the flake* section names.
- [Two accounts on one Mac name one drive and disagree on its repositories.] → crew takes the union of both, as the runner does.

## Migration Plan

None for a host that names `repositories`: its flake, the module's file and crew's load are unchanged, and `developer.json` stays byte for byte. A Mac set up before this change keeps its form. Moving it to the cloud form is an edit of its `let` and a switch, which the skill's *Keeping the flake* section describes.

## After deploy

None: every behaviour here is held by the nix project's cases and the logic tier. The skill's steps are an agent's instructions, which no check reads (`no-task-reads-markdown`), and a person's first run proves them on their own Mac.

## Task notes

**1.1** `nix/modules/options.nix`, the drive submodule: `cloud_id`, `clones` and `views` declared with `unset` (`nonEmptyStr`, `absolute`, `absolute`); `repos` changed from `required` to `unset`. In the module's `config`, an assertion for each drive that gives both `repos` and `cloud_id`, and for each that gives neither, naming `services.crew.settings.drives.<label>.repos` and `.cloud_id`. Update the file's header comment and `repos`'s description. Cases go in `nix/tests/settings.nix` or `nix/tests/file.nix`, beside "A drive with no folder, repos or accounts": a cloud drive's three keys in the file with no `repos`; a relative `clones`; both keys; neither key.

**1.2** `nix/modules/host-options.nix`: `repositories` becomes `types.nullOr (types.nonEmptyListOf repository)`, with `cloud_id` as `nullOr nonEmptyStr` and `blueprints` as `nullOr repository`, each `default = null`, each description saying which form it belongs to. In `nix/modules/host.nix`, the assertion of Decision 5 sits beside the one for mixed accounts. Cases in `nix/tests/host-darwin.nix`: both forms, neither, and each half.

**1.3** `nix/modules/host.nix`: `byOwner` only where `cfg.repositories != null`; the runner's drive gets `cloud_id` and `repositories = { }` in the cloud form. crew's drive in the cloud form gets `blueprints = mkDefault [ cfg.blueprints ]`, and `cloud_id`, `clones` and `views` at `mkDefault`, with no `repos`. The repositories form is unchanged. `nix/tests/files/developer-cloud.json` is the developer's settings with `cloud_id = "drv-a"`, `blueprints = "alice/notes"` and no `repositories`, written as `json.nix` renders it. Add `developerCloud` beside `developer` in `nix/tests/lib.nix` and `nix/tests/settings.nix`, and the case "A made-up developer's attached Mac" in `nix/tests/host-darwin.nix`, which pins the file and the runner's account.

**1.4** `nix/templates/darwin/flake.nix`: `cloud_id = null;` and `blueprints = null;` in the `let` with comments on the two forms, and `inherit … cloud_id blueprints` in `services.boomdrive-crew`. `nix/tests/template.nix`: "The template as written" also checks the system's `services.boomdrive-crew.cloud_id` and `blueprints` are null and its `repositories` the example's.

**2.1** `plugin/lib/crew.py`: `flume_accounts()`, the folder (`XDG_CONFIG_HOME`, else `~/.config`, then `flume/accounts`); `host_tomls()`, each `*/host.toml` there in path order, as `(path, data, None)` or `(path, None, why)`, reading with `tomllib`. This is the one reader, with no decision in it.

**2.2** `plugin/lib/crew.py`: `registered(drive_id, files)`, a pure decision over `host_tomls()`'s answer. It returns `(sorted list, None)` or `(None, why)` as Decision 8 has it, with why naming the files, the id and the folder. Cases in a new `tests/py/test_cloud_drives.py`, on plain tuples with no file read: one file; two files; a later pick (two calls); a key of a drive the file does not name; an entry that is no address; no file naming the id; no key; a file that does not read; a value that is a string.

**2.3** `plugin/lib/crew.py` `fleet_of(data, here, tomls=host_tomls)`. For a drive with `cloud_id`: check `clones` and `views` are absolute, `repos` absent, and its machine is `here`. Set `repos` from `registered`. Refuse a first blueprints repository outside the list. A drive with neither `repos` nor `cloud_id` is refused naming both. `tomls` is called at most once for each `fleet_of`, and only where a drive names a `cloud_id`. `load()` passes `host_tomls`; `crew drive set`'s three calls (around lines 700 to 741) pass it too. Cases in `tests/py/test_cloud_drives.py`, through `fleet_of` with a `tomls` that returns plain tuples, one for each scenario of the cloud-drives spec's second, third and fourth requirements, and one that a file with no cloud drive never calls `tomls`.

**2.4** `plugin/lib/crew.py` `kept_at`: where `drive.get("cloud_id")` is set and `named_on` gives no entry, the result is `{"dir": f"{clones}/{repo}", "main": f"{views}/{repo}"}`. `fleet_of`'s `drive["checkout"]` then follows. Cases in `tests/py/test_cloud_drives.py`: the main level's checkout; a kit of the cloud drive found by `kit_kept` by name and by address; an entry in `repositories` that wins.

**2.5** `tests/py/test_module_file.py`: a case "crew reads the file the attached Mac's module writes". It loads `nix/tests/files/developer-cloud.json` through `crew.load`, with `TEAMS` and `flume_accounts` monkeypatched to a scratch folder holding `acct-1/host.toml` that names `drv-a` and registers `alice/notes` and `alice/app`.

**3.1** `plugin/lib/crew.py` `drive_given` and its parser: `--cloud-id <id>`, `--clones <path>` and `--views <path>`, each given once at most. `--repos` is required only without `--cloud-id`. The refusals of the drive-setup spec's second requirement go with the others before anything is read. The drive written carries the three keys and no `repos`. Cases in `tests/py/test_drive_set.py`: the attached Mac, with a monkeypatched accounts folder; a missing `--views`; `--repos` with `--cloud-id`; `--repositories` with `--cloud-id`.

**3.2** `plugin/bin/crew`'s usage header (line 61 and its neighbours); README's `crew drive set` block and paragraph (around lines 135 and 156); `plugin/skills/crew/SKILL.md`'s table row (line 66). Each gains `[--cloud-id <id> --clones <path> --views <path>]` and `--repos` shown as required without them.

**3.3** README's teams-file paragraph (line 7) and `plugin/skills/crew/SKILL.md`'s (line 91): a drive names `repos` or, as a cloud drive, `cloud_id`, `clones` and `views`. Its repositories are then read at each load from flume's `host.toml` files, kept at `<clones>/<owner>/<name>` with the checkout `<views>/<owner>/<name>`, and its first blueprints repository must be among them.

**4.1** `plugin/skills/setting-up-crew/SKILL.md`:
- the frontmatter's description names the attach;
- *What you ask the person* names a new attach code, and drops the repositories and the drive's name on an attached Mac;
- a new step after *Nix and the set*, *The account*, holds Decisions 1 to 3, the five-minute wait for `flume host` and the `--json` answer's fields;
- *The choices* names the repositories and the drive's name only for a Mac with no attach;
- *The choices into the flake* names both forms of the `let`;
- *Keeping the flake* says that on an attached Mac a repository is picked or removed on the page with no edit, and the `blueprints` line is the one edit should the person move the main level.
