# Design

## Context

See proposal.md for why. The decision this change builds is Boom's `a-macs-setup-runs-each-drive-the-person-picks@8005a3581577`. Five facts shape the approach.

- **What the module holds today.** `services.boomdrive-crew` (`nix/modules/host-options.nix`, `nix/modules/host.nix`) takes one drive: `drive`, its label, with its repositories in one of two forms, `repositories` or `cloud_id` with `blueprints`, and beside it `state`, `accounts` and `link_host`. From these it gives the runner one account named by the drive, holding one drive of that name; it writes the drive into crew's teams file (`services.crew.settings.drives.<drive>`, its console under `consoles.<drive>`); it checks that the drive's roles in one herdr session share one Claude account; it gives crew's revive the drive's herdr sessions; and it turns on Pending You and portless as crew's companions, and no Plannotator or plannotator-tui (crew-flake, *The flake gives no tool crew does not run*).
- **What already takes several drives.** The runner takes any number of accounts, each with its drives (`nix/modules/runner/options.nix`), and refuses a repository kept by two drives. crew's module takes any number of drives, keyed by label, and writes them as one list (`flake.2`). crew's runner module gives each drive crew's settings name its `machine` and `state` from its account (`nix/modules/runner/crew-drives.nix`), and Flume a stream for each drive (`nix/modules/runner/drives.nix`; Boom: `an-attached-drives-places-run-in-a-stream-of-the-drives-own`). deneb runs three drives this way. Only the host module and the setup skill hold a host to one.
- **Where the runner keeps views.** The runner keeps one repository root for a host, `services.boomdrive.settings.repository_root`, and each repository's view at `<root>/<owner>/<name>`, whatever drive keeps it (Boomdrive's `crates/boomdrive/src/config.rs`, `view_path`; README, *keeps a view of each repository*). It has no root of a drive's own. The host module sets the root to `~/Boomdrive/<drive>` (the archived change `a-drives-checkouts-live-in-the-boomdrive-folder`, whose Decision 1 chose a folder per drive so that a second drive's checkouts stand apart; the runner gives no way to keep that once one host runs two drives).
- **What the setup does.** crew's setup skill (`plugin/skills/setting-up-crew/SKILL.md`) attaches the Mac, takes the one drive the attach names, asking the person to pick one where it names several, and takes the drive's blueprints repository from the repositories the cloud registers to it: the one where it registers one; where it registers none, the first of the repositories the Boomdrive App reaches that the person picks and the cloud's MCP server adds (`pick` and `add`); where several, the first the person picked in this setup, else the one the person names, asked as which one the drive's main level works in; where the cloud has sent none within five minutes, it stops. An attached Mac's drives are the account's, and a drive made later on the page reaches the Mac's `host.toml` with no new attach (Boom: `flume-host-keeps-each-attachments-drives-the-same-as-its-accounts`).
- **What reads the flake and the skill.** A member's Mac will take each stable release by timber's daily apply, which sets the flake's crew input and switches with no person at hand (Boom: `a-members-mac-applies-stable-once-a-day`). Macs set up before this change hold `drive` and its repositories in their flake's `let`. No check reads the skill's words or README's (host-setup's first requirement; Boom: `no-task-reads-markdown`). The nix project's `test` pins crew's teams file byte for byte, and the logic tier loads the same pinned files (`flake.2`, `flake.3`, `tests.11`).

The rule pages this change touches: `core.md`; `flake.md` (`nix/`); `briefs.md` (`plugin/skills/`); `docs.md` (README, `openspec/`); `tests.md` (`tests/`). It edits none of them (`docs.7`).

## Goals / Non-Goals

**Goals:**
- One Mac runs each drive its person picks, its flake naming each one, crew's module giving each its runner account, its teams-file entry, its herdr session and its revive.
- A Mac's flake written for one drive keeps evaluating, unedited, on the release that takes this change.
- The setup asks a new member only about their own drives and their own repositories, in their words, never a term of crew's.

**Non-Goals:**
- More than one drive on a Mac with no attach at setup. Its setup still asks one drive's repositories and name; a second is added later through the person's agent, as on any Mac.
- A state repository, Claude accounts or review host of a drive's own. The setting stays one for the host, shared by every drive (the decision's Consequences: each drive's agents share the Mac's Claude accounts and its room). A host may still give a drive its own accounts in `services.crew.settings.drives.<label>.accounts`, as today.
- A way of its own to give a drive with no repository its repositories. Each drive picked with none takes the setup's offer of the repositories the Boomdrive App reaches, through the cloud's `pick` and `add`, as the one drive does.
- Removing the views a host already keeps under `~/Boomdrive/<drive>`. Those are the person's to remove.

## Decisions

**1. `services.boomdrive-crew.drives` names each drive by its label, each in one of the two forms of its repositories.** `drives` is an attribute set of a submodule with three options, `repositories`, `cloud_id` and `blueprints`, each of the types the one drive's options have today and each `null` where not given. `state`, `accounts` and `link_host` stay where they are, one each for the host. The module checks each drive's form as it checks the one drive's, with the same four assertions, each naming `services.boomdrive-crew.drives.<label>.<option>`. A label crew does not accept (`code.4`) fails evaluation, naming it; the module writes no runner account and no crew drive for such a label, so the failure is the module's own assertion and never an error from crew's module.

Not taken:
- A list of drives, each naming its label. crew's own settings and the runner's accounts are keyed by label, so an attribute set needs no check that two drives share a label.
- `state`, `accounts` and `link_host` inside each drive. The setup asks each once, and one Mac has one person's Claude sign-in and one review host. A drive of its own state repository is a later change of one option, cheap to make.

**2. The one drive, `drive` with its repositories beside it, is read as `drives.<drive>`.** The module computes the host's drives once: `cfg.drives` where the host gives `drives`, else `{ ${cfg.drive} = { inherit (cfg) repositories cloud_id blueprints; }; }` where it gives `drive`. Every part of the module reads that set and nothing else, so the one drive gives the runner, crew's teams file and the services exactly what the same drive under `drives` gives. Neither `drive` nor `drives` takes a default (`flake.2`'s practice): the module reads which the host gave by `options.services.boomdrive-crew.<option>.isDefined`. A host that gives both, or neither, or gives `repositories`, `cloud_id` or `blueprints` beside `drives`, fails evaluation, naming the options. The one-drive form's assertions keep the words they have today, so its four cases stand unchanged.

Not taken:
- Removing `drive`, with a message naming `drives`. Every Mac set up before this change would fail its next switch until a person edited its flake, and a member's Mac takes releases by a daily apply with nobody at hand (Boom: `a-members-mac-applies-stable-once-a-day`).
- `drive` and `drives` each with a default of `null` or `{ }`. A setting left out would then evaluate where it must fail, and the case "Each setting left out" reads `isDefined`.

**3. The runner gets one account for each drive, as it gets one for the one drive today.** For each label: `services.boomdrive.accounts.<label>` with `control_plane` `crew`, `state_repository` `state`, and `drives.<label>` keeping its repositories by owner, or, in the cloud form, `repositories = { }` and its `cloud_id`. crew's runner module then gives each drive its `machine` and `state`, and Flume a stream of its own, with no change there. Not taken: one account holding every drive. An account is the runner's unit of a control plane's enrolment, and the module names today's account by the drive; keeping that name keeps a one-drive Mac's runner file byte for byte.

**4. crew's teams file names each drive as it names the one drive today.** For each label, `services.crew.settings.drives.<label>` gets the keys the module writes today, each a leaf at `mkDefault`: `accounts`, `session` the label, `folder` the root, `review`, `runs`, and in the list form `blueprints` (its first repository) and `repos`, in the cloud form `blueprints`, `cloud_id`, `clones` and `views`; and `consoles.<label>` the root. `hosts.<host>` and `link_host` are written once. The one-account check runs for each drive, reading that drive's final settings, and its message names the drive. The read-only `sessions` option, which revive is given, is each drive's sessions in the order of their labels, each session once. Not taken: a session shared by every drive. Each drive's agents open in a session of the drive's own, as Flume's streams do, so a person can tell one drive's agents from another's.

**5. The runner's repository root is `~/Boomdrive`, one folder for every drive of the host.** The `mkDefault` of `services.boomdrive.settings.repository_root` in `host.nix` becomes `"${home}/Boomdrive"`. Each repository's checkout is `~/Boomdrive/<owner>/<name>`, and each drive's folder, console and cloud `views` are that root, all from `root` as today. A host's own root still wins. This is the runner's own layout: one root, views by owner, and, where a host turns on its code workspaces, `<root>/<drive>.code-workspace` for each drive. The commit that changes the module carries a `Host-move:` footer, so the release's notes list it under *Moving a host* (`code.10`): a host that runs `boomdrive-crew` with no root of its own keeps its drives' checkouts under `~/Boomdrive` from the switch that takes this release; the views under `~/Boomdrive/<drive>` are left where they stand, for the person to remove; and a host of one drive that would keep the old folder sets `services.boomdrive.settings.repository_root = "~/Boomdrive/<drive>";`.

Not taken:
- `~/Boomdrive/<drive>` where a host runs one drive and `~/Boomdrive` where it runs several. Adding a second drive would move the first drive's checkouts, and one module would have two roots for one thing.
- `~/Boomdrive/<first drive>` for every drive. The folder would name one drive and hold the others.
- A root of each drive's own. The runner keeps one root for a host (`roles.5`: the views are the runner's, and crew builds none).

**6. The template's `let` names `drives`.** It gives `drives = { elm = { repositories = [ "alice/notes" "alice/app" ]; }; };` and passes `drives` to `services.boomdrive-crew` in place of `drive`, `repositories`, `cloud_id` and `blueprints`. Its comment says each drive is named by its label, in one of the two forms, and that adding, removing or changing a drive is one edit of `drives`. As written it still writes `nix/tests/files/developer.json` byte for byte, since one drive under `drives` is the one drive (Decision 2).

**7. The setup picks the drives at the attach and each drive's repository in its message of choices.** Step 3 takes the one drive the attach names, or, where it names several, asks which of them this Mac runs, as one choice of one or more among their names. For each drive picked it reads the cloud's registered repositories, waiting on one background `flume host` for every picked drive as it waits for one today. One repository is the drive's `blueprints`. None, `[]`: the drive takes the offer of *A drive with no repository*, drive after drive, the cloud's MCP server added and signed in to once, and its `blueprints` is the first repository the person picked that the cloud added. Several: the first of them the person picked in this setup; where they picked none of them, step 6's one message asks which one the drive's agents work in, as one choice among them, proposing `<owner>/blueprints` where one stands and else the first the cloud lists, in words such as "Which repository do Oak's agents work in? They keep the drive's own plans and design there." Still `null` after five minutes: the setup stops, naming the drive (`read.1`). Step 8 writes each drive into `drives`; step 12 makes each drive's state, starts its main level and opens its console, drive by drive, then tells the person where each drive's console is and, in one line, where the drives' code is.

This holds `crews-setup-takes-an-attached-macs-repositories-from-its-drive@c9d44acb1572`: the drive and its repositories come from the account, and the flake holds no list of them. The one question the setup now asks is which of the account's repositories the drive's agents work in, a choice among the account's list that the newer decision asks for.

Not taken:
- Asking the drives in step 6's message with the other choices. Which drives the Mac runs decides which repositories step 3 reads, and the wait for them starts before the long first switch.
- Asking which repository with a free answer. The person picks among the repositories the cloud already registers, so a repository the drive does not have is never written.

**8. The person adds or removes a drive through their agent.** The skill's *Keeping the flake* gains two entries. **Add a drive**: on an attached Mac, the drives the account's `host.toml` names that the flake's `drives` does not; one is taken, several asked as step 3 asks, none said to the person with the page as where a drive is made; each is given its repository as steps 3 and 6 give it, added to `drives`, committed and switched, and started as step 12 starts a drive. On a Mac with no attach, the drive's repositories and name are asked as step 6 asks them. A flake that gives the one drive as `drive` has it moved into `drives`, as it stands, in the same commit. **Remove a drive**: `crew main down <drive>` and `crew console down <drive>`, then the drive taken out of `drives`, a commit and a switch. Its state branch and its views stay where they are, so adding it back later finds its plan. The other entries name a drive: adding or removing a repository, moving a drive's main level (its `blueprints`), attaching a Mac set up with no attach.

**9. Where the scenarios are proved.** The crew-flake scenarios are proved by the nix project's `test` (`flake.3`), each case named for its scenario, and those that load a pinned file also by the logic tier's `tests/py/test_module_file.py` and `tests/py/test_cloud_drives.py`. The host-setup scenarios about the template are proved by the nix project's `test` (`nix/tests/template.nix`). The host-setup scenarios about the skill are proved by no check, since no check reads the skill (host-setup's first requirement; Boom: `no-task-reads-markdown`). This departs from `openspec/config.yaml`'s rule that every scenario is a check's, as the setup changes before this one did. No task runs `tests/suite --affected`, which `openspec/config.yaml` asks of a last task: CLAUDE.md, on the user's word of 2026-12-03, has no agent run it by hand, and the verify stage runs the whole checks once.

## Risks / Trade-offs

- [A Mac set up before this release moves its drive's checkouts at its next switch.] → The old views stay, so nothing an agent or the person was reading disappears; the release's *Moving a host* line says how to keep the old folder or remove it. Standing agents started before that switch run in the old folder until crew restarts them at their next stop.
- [Two drives of one Mac that keep repositories of one name under two owners share no short name.] → Each checkout is at `<owner>/<name>`, so no two collide on disk; the runner refuses a repository kept by two drives, as it does today.
- [Each drive's agents share the Mac's Claude accounts and its room.] → The decision accepts it. A host that needs another account for a drive gives it in `services.crew.settings.drives.<label>.accounts`, which the one-account check then holds per drive.
- [The offer for a drive with no repository, `the-setup-offers-the-repositories-the-app-reaches`, is written for one drive.] → Step 3 takes it for each picked drive with none, one after another, so each offer names its drive and its picks never mix with another drive's.

## Migration Plan

A Mac whose flake gives `drive` needs no edit: the switch that takes this release reads its drive as `drives.<drive>` and moves its checkouts to `~/Boomdrive`. A host that gives its own `repository_root` moves nothing. The person's agent moves a flake's one drive into `drives` when the person first adds a drive. Rollback is the flake's previous commit or `darwin-rebuild --rollback`, which puts the old root and the one drive back; the views under `~/Boomdrive/<drive>` are still there.

## After deploy

None. Every behaviour of the module is held by the nix project's cases and the logic tier. The skill's steps are an agent's instructions, which no check reads, and a person's first run on their own Mac is what proves them.

## Task notes
**1.1** `nix/modules/host.nix`: `settings.repository_root = lib.mkDefault "${home}/Boomdrive";`, its comment saying every drive of the host keeps its checkouts in one Boomdrive folder, by owner, since the runner keeps one root, apart from the person's own code under `~/Code`.

The pinned files: in `nix/tests/files/developer.json` and `developer-cloud.json`, every `/Users/alice/Boomdrive/elm` becomes `/Users/alice/Boomdrive` (consoles, folder, each `checkout`, `views`). Each stays as `nix/modules/json.nix` renders it: one line, no final newline.

`nix/tests/host-darwin.nix`, "The host module keeps the drive's checkouts in the Boomdrive folder": the folder `/Users/alice/Boomdrive`, `alice/notes`'s checkout `/Users/alice/Boomdrive/alice/notes`; the header comment names the folder. `nix/tests/host-nixos.nix`, its folder checks: `/home/alice/Boomdrive`, each checkout under `/home/alice/Boomdrive/`, its header comment naming the folder.

README, the host-module bullet of *The flake*: the root is `~/Boomdrive`, each checkout at `~/Boomdrive/<owner>/<name>`, one folder for every drive of the host since the runner keeps one root.

The commit carries the `Host-move:` footer of Decision 5.

**1.2** `tests/py/test_module_file.py`:
- `test_crew_reads_the_file_the_host_module_writes`: `folder = "/Users/alice/Boomdrive"`.
- `test_crew_reads_the_file_the_attached_macs_module_writes`: the checkout and `kit_kept`'s `main` under `/Users/alice/Boomdrive`, its docstring's path likewise.
- The module docstring keeps naming the two pinned files with their folder.

`tests/py/test_cloud_drives.py`: `VIEWS = "/Users/alice/Boomdrive"`, the `views` of the pinned `developer-cloud.json`.

**2.1** `nix/modules/host-options.nix`:
- `drive` stays `crewName` with no default; its description says it names the host's one drive, read as `drives.<drive>`, given only where `drives` is not.
- `repositories`, `cloud_id` and `blueprints` keep their types and `null` defaults; each description says it belongs to the one drive `drive` and is refused beside `drives`.
- New `drives`: `types.attrsOf (types.submodule { options = { repositories; cloud_id; blueprints; }; })`, no default, the three options typed as the top-level ones and `null` by default, the description saying each attribute is a drive by its label, in one of the two forms.
- The header comment names the two ways a host gives its drives.

`nix/modules/host.nix`:
- `given = name: options.services.boomdrive-crew.${name}.isDefined;`, with `options` among the module's arguments.
- `hostDrives`: `cfg.drives` where `given "drives"`, else `{ ${cfg.drive} = { inherit (cfg) repositories cloud_id blueprints; }; }` where `given "drive"`, else `{ }`.
- `accepted = lib.filterAttrs (label: _: builtins.match "[a-z0-9][a-z0-9-]*" label != null) hostDrives;`. Every part below maps over `accepted`, so a label crew does not accept reaches neither the runner nor crew's module, and its failure is this module's assertion.
- `services.boomdrive.accounts.<label>`, with `control_plane`, `state_repository` and `drives.<label>` as today's one account: by owner in the list form, `repositories = { }` and `cloud_id` in the cloud form.
- `services.crew.settings.drives.<label>` with the keys of today, each at `mkDefault`, and `consoles.<label>`; `hosts` and `link_host` once.
- `sessionOf` and the one-account check take the drive's label, reading `crew.settings.drives.<label>`; the message begins "services.boomdrive-crew: the drive <label>'s …" as today and names `services.crew.settings.drives.<label>.roles.<role>.session`.
- `sessions` (read-only): each drive's sessions in the order of the labels, each once: `lib.unique (lib.concatMap (label: [ (written label).session ] ++ map (sessionOf label) checked) (builtins.attrNames accepted))`.
- Assertions: both `drive` and `drives` given; neither given, or `drives` given and empty, naming `services.boomdrive-crew.drives` and `services.boomdrive-crew.drive`; `repositories`, `cloud_id` or `blueprints` non-null beside `drives`, naming each given and `services.boomdrive-crew.drives`; each label not accepted, naming it and `services.boomdrive-crew.drives`; and for each drive the four form assertions of today, worded as today, each naming its option as `services.boomdrive-crew.<option>` for the one drive and `services.boomdrive-crew.drives.<label>.<option>` under `drives`.
- The header comment says the module runs each of the host's drives, and how the one drive is read.

`nix/tests/settings.nix`: `developerDrives`, the made-up developer's Mac of two drives: `developer` without `drive` and `repositories`, with `drives = { elm.repositories = [ "alice/notes" "alice/app" ]; oak = { cloud_id = "drv-b"; blueprints = "acme/blueprints"; }; }`; the header comment names it. `nix/tests/lib.nix` exports it enabled, as `developer`.

`nix/tests/host-darwin.nix`, a case for each scenario of the crew-flake requirements "The host module takes one or more drives" and "The host module's one drive is read as its only drive", by its scenario's name: "A Mac of two drives" (evaluates, no failure), "A drive of both forms", "A drive of neither form", "A drive half in the cloud form", "A label crew does not accept", "One drive either way" (the developer's `drive` form and the same drive under `drives` write the same file, `developer.json`, and give the same `services.boomdrive.accounts`), "Both ways", "Repositories beside the drives" and "No drive", each refusal through `refused` with the words its scenario names. The cases "Each setting left out", "Both forms", "Neither form", "A cloud drive with no blueprints repository" and "A setting of another form" stand unchanged. The file's header comment names the new cases.

README, the host-module bullets of *The flake*: the module runs each of the host's drives, `services.boomdrive-crew.drives`, each by its label in one of the two forms, or the one drive `drive` with its repositories beside it, read as that drive under `drives`; the runner gets an account for each drive; crew's teams file names each, each in a session of its label; `state`, `accounts` and `link_host` are one for the host; the one-account check holds each drive.

**2.2** `nix/tests/files/developer-drives.json`: the file the Mac of two drives writes, rendered by `nix/modules/json.nix` as the other pinned files are, one line and no final newline: drives `elm` (list form, as `developer.json`'s) and `oak` (`blueprints` `["acme/blueprints"]`, `cloud_id` `drv-b`, `clones` `/Users/alice/.local/share/boomdrive/repositories`, `views` `/Users/alice/Boomdrive`, no `repos`), both with session their label and folder `/Users/alice/Boomdrive`, consoles of both, host `host-a`, `link_host` `localhost`, and `repositories` naming `alice/notes` and `alice/app`.

`nix/tests/host-darwin.nix` cases, by their scenarios' names: "A made-up developer's Mac of two drives" (its file is `developer-drives.json` byte for byte); "The runner's accounts on a Mac of two drives"; "One state repository for two drives"; "Two accounts in one session of the second drive" (the Mac of two drives with `services.crew.settings.drives.oak.accounts.planner` and `.reviewer` `alice-review`: it fails naming `oak`, its planner and reviewer, `alice-review` and `services.crew.settings.drives.oak.roles.<role>.session`, and the failure names no `elm`); "crew's revive on a Mac of two drives" (`crew-revive`'s line ends with the sessions `elm` and `oak`, each once); and "The Boomdrive folder on a Mac of two drives" (the root `/Users/alice/Boomdrive`, and both drives' folders and consoles that root). The last two carry their requirement's words beside the scenario's, as the file already names its cases on nix-darwin, since both scenarios are named "On a Mac of two drives".

**2.3** `tests/py/test_module_file.py`, a new case, `test_crew_reads_the_file_of_a_mac_of_two_drives`: `developer-drives.json` on `host-a`, `acct-1/host.toml` naming `drv-b` (name `Oak`) and registering `acme/blueprints` and `acme/api`; the drives `elm` and `oak`; `elm`'s repos `alice/notes` and `alice/app`; `oak`'s repos `acme/api` and `acme/blueprints`, its checkout `/Users/alice/Boomdrive/acme/blueprints`; each drive's roles in a session of its label; the consoles of both on `host-a`, `/Users/alice/Boomdrive`. Its docstring reads as the scenario "crew reads the file of a Mac of two drives", and the file's module docstring names the third pinned file, `developer-drives.json`.

**2.4** `flake.nix` and every file under `nix/` as nixfmt formats them, and clean under statix and deadnix.

**3.1** `nix/templates/darwin/flake.nix`: the `let` gives `drives = { elm = { repositories = [ "alice/notes" "alice/app" ]; }; };` in place of `drive`, `repositories`, `cloud_id` and `blueprints`, and `services.boomdrive-crew` inherits `drives`, `state`, `accounts` and `link_host`. The comment over `drives`: each drive by its label (lower-case letters, digits and hyphens), which names its herdr session; on a Mac with no attach, `repositories`, the first where the drive's own agents work; on an attached Mac, `cloud_id`, the drive's id in the cloud, and `blueprints`, the repository its agents work in, the drive's other repositories those picked on the cloud's page; every drive's checkouts in `~/Boomdrive/<owner>/<name>`. The opening comment says the flake runs each drive its `let` names.

`nix/tests/template.nix`, "The template as written": `config.services.boomdrive-crew.drives` names `elm` alone, its `repositories` `alice/notes` and `alice/app`, its `cloud_id` and `blueprints` null; `options.services.boomdrive-crew.drive.isDefined` is false; the teams file is `developer.json` byte for byte. The file's header comment says so.

README, the `templates.darwin` bullet: the `let` names the host's name, its user, its drives and the three settings they share.

**4.1** `plugin/skills/setting-up-crew/SKILL.md`, as Decisions 7 and 8 have it:
- The frontmatter description: the setup runs each drive the person picks, takes each drive and the repository its agents work in from the account, makes each drive's state and starts each drive's agents; and, on a Mac it set up, adds or removes a drive among the asks it answers.
- The opening: the Mac runs one or more drives of crew's.
- *What you ask the person*: which drives the Mac runs, where the account holds several (step 3); the cloud's MCP sign-in and which of the repositories the Boomdrive App reaches to add, where a drive picked has none (step 3); which repository a drive's agents work in, where the cloud registers several and the person picked none of them at step 3 (step 6).
- Step 3, *The drives*, *Their repositories* and *A drive with no repository*, as Decision 7: the label rule for each drive as today; one background `flume host` for every drive picked; a drive with none takes the offer, drive after drive, the offer naming its drive; a drive of several takes the first the person picked; a drive still `null` after five minutes stops the setup, naming it.
- Step 6: on an attached Mac, for each drive picked with several repositories of which the person picked none at step 3, the question of Decision 7, with its proposal, in the one message; no blueprints repository named as a term.
- Step 8: `drives`, one entry per drive, in the form of its Mac; the commit names the drives.
- Step 12: `crew state init`, `crew main up` and `crew console up` for each drive; the root read once; the ending names each drive's console, the herdr session of its label, and in one line the one folder of every drive's code.
- *A Mac with its own nix-darwin flake*: `services.boomdrive-crew.drives`.
- *Keeping the flake*: **Add a drive** and **Remove a drive** as Decision 8; the entries for a repository, the main level and an attach name the drive they change.

**4.2** The change as main has it at `f88fc2ee`, taken into the bolt at `0fc005f5`:
- The crew-flake delta's *The host module turns on the runner with one account for the drive* turns on Pending You and portless, and its scenario *Crew's companions* holds `services.boomdrive.pendingyou.enable` and `services.boomdrive.portless.enable` alone, as main's crew-flake spec has them.
- `nix/modules/host-options.nix` and `nix/modules/host.nix`: the enable option's description and the header comment name Pending You and portless as crew's companions, and no Plannotator or plannotator-tui. `nix/tests/host-darwin.nix` and `nix/tests/host-nixos.nix`: the header comments name main's cases, "No option of Plannotator's" and "A host's own Plannotator", beside this change's.
- The host-setup delta: *An attached Mac's drive and blueprints repository come from its account* on main's text, asking for no repository where the cloud registers one, its scenario *A drive whose repository cannot be told* as main's, and a scenario *A picked drive with no repository*; *The person names the blueprints repository among several* modified for each drive, the first the person picked in this setup, else the question of Decision 7 in the message of choices; *The setup's choices are the person's own* asking a drive's repository only where the person picked none.
- `plugin/skills/setting-up-crew/SKILL.md`: step 3 takes main's *A drive with no repository* for each drive picked with none, and main's first pick for a drive of several; step 6 asks only where the person picked none; *What you ask the person* names main's sign-in and pick.
- README carries main's activation, companions and marketplace words beside this change's drives.

No `flake.nix` or `nix/packages/` file changes: main's own commits fix `t-word` there.
