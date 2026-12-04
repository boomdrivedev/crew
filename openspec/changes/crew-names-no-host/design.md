# Design

## Context

Record 0071 (accepted 2026-12-04) and `code.12` as it amends say crew names no fleet: a host's values are settings, its own steps are Flume's host instructions, review links open on the host's link host through crit, and a deploy offer comes only from a deployer the host's settings name. Read at this branch's base (9e5390e9):

- **Briefs.** `crew.main_tokens` fills `SWANCLOUD_CHECKOUT`, `SWANCLOUD_FOLDER`, `SWANCLOUD_FETCH` and `TEAMS_DOORS` from `kit_kept(..., "afterthought/swancloud")`, which only `plugin/roles/operator.md`'s *Changing the drives* uses, and `SHOWING` tells a box's operator it "can't open the dev.swancloud.net names". A standing role's brief reaches its agent as `--append-system-prompt` from `crew.launch`, and again as the session-start hook's context (`plugin/hooks/session-start`); `launch_digest` hashes it to judge a due restart (`teams.19`).
- **Flume's instructions.** Flume reads `[kinds.<kind>.agents] instructions`, `[agents.streams.<stream>] instructions` and `[agents] instructions` from the host's `config.toml` and `config.local.toml`, the first layer that gives the setting taking it whole (Flume clause 32), and appends them to a run's system prompt. A role a drive runs on demand is Flume's kind `crew-<role>` in the drive's stream, so Flume already gives it the host's instructions; a standing role is started by crew in a pane and gets none. Flume prints its resolved configuration in `flume status --json`, `.status.host.configuration.values[]`, each `{key, value, layer}` with the value a TOML literal (flume 0.41.0); the command takes about 3 s on a host with many places, and Flume has no lighter read.
- **Readings.** A card's reading is `plannotator annotate <files> --gate --json --result-file` in remote mode, refused when Plannotator gives a `localhost` link (`plan.session_open`), on crew's port range or the one `PLANNOTATOR_PORT` names. A landing's reading writes its page, its units' changes and its diff split into 2 MB files. The rail's batch row and `crew plan proposed <n> --open` open `plannotator-tui`.
- **crit 0.23.3** reviews files (`crit <file|dir>...`), a commit range (`crit --range <base>..<head>`) or a live page (`crit live <url>`), with `--no-open`, `-p <port>`, `--host <host>` (default 127.0.0.1, its link `http://localhost:<port>`), `--allow-unauthenticated-network` for any other host, and `-o <dir>` for its data root. The command starts a daemon, prints `Started crit daemon at <url> (session <key>, PID <pid>)` on stderr, and blocks until the reader clicks Finish Review, then prints `approved: true|false` on stderr and exits 0; approved means no unresolved comment, and the daemon stops on approval. `crit comments --json` and `crit status --json` read a folder's session, and `crit stop` ends it.
- **Fleet parts that already work alone.** The follower is whichever process holds the host's follower lock, a job's or a rail tab's (`board.lock_follower`), so a host with no job already runs it in the rail tab; only words name swancloud's job. `crew page` writes files and serves nothing. `gather.devurl` runs the fleet's `devurl` in every worktree, but no row shows its names: `sites.url_of` is called by nothing but its test. Nothing configures a deployer: whoever runs `crew ops offer` offers.

The change touches the areas of `core.md` (`code.12`, `code.5`, `code.7`), `plan.md` (`plugin/lib/plan.py`, `gather.py`), `teams.md` (`crew.py`, `plugin/bin/crew`), `briefs.md` (`plugin/roles/`, `plugin/skills/`), `tests.md` (`tests/`), `docs.md` (README) and `flake.md` (`nix/`).

## Goals / Non-Goals

**Goals:**

- crew's code, briefs, pages and output name no fleet, and a check keeps its code so (`code.12`, `roles.3`).
- The host's link host and its deployers are settings of the teams file, written by the module; with none named crew works as on a fresh host.
- A standing role gets the host's Flume instructions as a Flume run of its kind would.

**Non-Goals:**

- The `boomdrive-crew` host module and its settings: `crews-flake-sets-up-a-crew-host` builds it, and sets `link_host` from its link host setting.
- A reading of a live test site: no card links one today; one that does opens it with `crit live`.
- `crew drive set` flags for the new keys: it keeps every key it does not set as the file holds it (drive-setup, "The drive's facts are replaced and the rest of the file is kept"), and a host the quick start sets up writes its teams file through Nix.
- The tests' fixtures that use `swancloud` as a drive's label, and the dated provenance of rules and records under `docs/`.

## Decisions

### 1. The host's values are two optional keys of the teams file

The teams file gains `link_host`, a string, `localhost` or a host name, the name review links open on, and `deployers`, a list of repository addresses, `owner/name`, each a kit whose deployer offers its deploys on this host. Both are this host's, as `consoles` and `repositories` are, optional, with no default (`code.5`): absent, crew opens no reading and takes no offer. `crew.fleet_of` checks each before anything is used and refuses a malformed one naming the file and its writer (`read.1`); the version stays 6, since a file without them is read as before. `services.crew.settings` declares both, absent from the file where unset, and the pinned files carry them (`flake.2`).

Alternatives: a file of host words that crew reads (record 0071 option 3), a second place for what Flume's instructions carry; `link_host` defaulting to `localhost`, which `code.5` rules out; a setting for the follower job or the board's server, which crew does not need, since the follower lock already tells a job from a tab and crew serves no page.

### 2. A card's reading is a crit review on the host's link host

A batch's reading is `crit <files>` over the files crew writes into the batch's folder, in their order; a long proposal's is `crit <page>`; a landing's is `crit --range <base>..<head>` in the bolt head's folder, from where the bolt last met main, so crit shows the diff itself and the 2 MB parts, the page and the separate change files go. Each runs from its key's folder or the head's folder with `--no-open`, `-p` the first port of crew's range, 19432–19451, that no card session recorded on the host holds and that is free, and `-o` the key's folder, as its own process session (`start_new_session`), its stdout and stderr in the key's folder. Where `link_host` is `localhost` crit listens on loopback and its link is `http://localhost:<port>`, never refused; where it names another host crit listens on that name with `--allow-unauthenticated-network` and its link is `http://<link_host>:<port>`; where the teams file names none, no reading starts and the card is raised without it, saying this host names no link host for review links, as a card whose reading could not open is raised today.

The user's decision is read from crit's own ending: the command's stderr holding `approved: true` is `approved`, `approved: false` is `annotated`, its comments read with `crit comments --json` in the session's folder when the owner runs `crew card read`; a command that ended with neither is `dismissed`. The three outcomes keep the meaning the reading's owner already acts on (card-sessions, "A batch's or a long proposal's read gives its session's decision beside the card's answer"). crew keeps the pid of the command it starts and the pid crit names for its review, the command's child, which crit makes the leader of a session of its own: a reading serves while both still lead their own sessions, and crew ends a reading by those pids, each with its process group, SIGTERM then SIGKILL after five seconds, whatever crit lists, so no review outlives its card, as boomdrive-design ruled on 2026-12-04 from a reading on deneb, where Plannotator's review server stayed up after each landing, orphaned to launchd, and crew's end found no session to end; a recorded pid that no longer runs, or no longer leads the session it was started as, is left alone (`read.4`).

Alternatives: keeping Plannotator, which the `boomdrive-crew` flake does not install (Boom, `a-host-that-runs-crew-takes-the-boomdrive-crew-flake`); `tailscale serve` per session for a Tailscale link host, which crit's skill advises but which is a host step and root on Linux, where binding to the tailnet name keeps the reading on the tailnet as Plannotator's remote mode did; a finish hook in crit's global configuration, a file of the user's crew would have to write.

### 3. A standing role gets the host's Flume instructions after its brief

`crew.host_instructions(values, label, role)` is a decision over the values `flume status --json` gives: for kind `crew-<role>`, `role` among `KIND_ROLES`, the value of `kinds.crew-<role>.agents.instructions`, else `agents.streams.<label>.instructions`, else `agents.instructions`, each decoded from its TOML literal with `tomllib` (`code.1`), else none (Flume clause 32's order for a run with no repository). The read, `crew.flume_values()`, runs `flume status --json` once a process and is refused, naming what Flume said, when it fails or its answer lacks the values (`read.2`). `crew.launch` gives claude the brief, then a fixed separator line, then the instructions, as one `--append-system-prompt`; the session-start hook gives the same back; a start whose Flume configuration cannot be read is refused, crew starting no agent, naming why (`read.1`).

`launch_digest` hashes the brief alone, so judging a due restart (`due_of`, the follower's renewals) runs no Flume read: a change of the host's instructions reaches a standing agent at its next start. Alternatives: a `{{HOST_STEPS}}` token in each brief, which puts a 3 s Flume read into every due check; crew reading Flume's two TOML files and layering them itself, a mechanism that is Flume's (`roles.5`).

### 4. The briefs name no fleet

`main_tokens` loses `SWANCLOUD_CHECKOUT`, `SWANCLOUD_FOLDER`, `SWANCLOUD_FETCH` and `TEAMS_DOORS`, and `SHOWING` tells a host that is no Mac to give the user the URL `crew sites` shows. `operator.md`'s *Changing the drives* says: where the teams file is no link into the Nix store, Boomdrive's setup gives crew the drive's entry with `crew drive set`, as now; where it is one, the drives are changed in this host's configuration as the host's instructions after the brief say, and where those say nothing of it the operator tells the user it has no steps for this host and asks for them. The deployer, the timer and swancloud's rail go from it, and `main-ops.md`, `design.md` and the skill say each host's folder follows main as that host updates it. No check reads a brief's words (the family's principle 16); `tests/t-briefs.sh` proves every brief still fills every token (`teams.10`).

### 5. crew runs no devurl, and a worktree's names are portless's

`gather.kit` stops running `devurl` in each worktree, and its `sites` answer carries no per-worktree names; the host's portless routes, read at the follower's tick, stay. `sites.url_of` and its `tailnet` key go, and `crew sites` lists bolts as it does. crew shows no worktree's URL until the runner reports a place's addresses, and then it is the place's portless name where the host runs portless, else its local one.

### 6. A deploy offer needs the kit's deployer named

`ops.offer` finds the offer's kit as `kit_range` does, the kept checkout on the main level's host that holds `--to`, and `ops.offer_refusal(deployers, kit)` refuses, before anything is recorded or raised, a kit whose repository the teams file's `deployers` does not list, naming the repository and the key, or an offer whose kit crew cannot place, naming why (`read.1`). A kit with no deployer gets no offer; its main is deployed by main-level ops on the user's word, as `plan.14` has it.

### 7. crew's code says no fleet's words, and a check holds it

The words crew's output, help and code say become the host's own: a landing's close says every host's folder follows main as that host updates it (`plan.landed_words` and the landings close); the board's and rail's "no frame yet" words, `crew _follow`'s usage and `board.py`'s docstrings say a job of the host's; `need_recutils` says the host's configuration; a card says its reading "could not be opened", never "on the tailnet". Comments citing a fleet's record cite crew's own record that carries it, or the reading itself. `tests/t-word.sh` gains a second check, built as its first: crew's command, plugin and module, no Markdown file and not `plugin/tests/`, hold neither `swancloud` nor `devurl` nor `plannotator` in any case, proved first on a scratch file.

### Rules relied on and departed from

Relied on: `code.12`, `code.5`, `code.7` (each decision above takes plain facts), `code.1`, `read.1`, `read.2`, `roles.3`, `roles.5`, `teams.10`, `teams.19`, `plan.12` (one fork fewer per worktree on each gather), `plan.14`, `state.4`, `flake.2`, `docs.2`, `docs.7`, `tests.4` (the stub behaves as crit does), `tests.10`, `tests.11`.

Departed from, on record 0071, each the design agent's to amend after the landing (`docs.7`): `briefs.9`, which names a Plannotator session, where the reading is crit's; `tests.1`, which has the runner shadow `plannotator`, where it shadows `crit` and `flume`.

## Risks / Trade-offs

- [A fleet host takes the release before its configuration names `link_host` and `deployers`] → Its cards are raised without readings, saying why, and its deployer's offers are refused naming the key: nothing is lost, and the offer is made again once the host names it. *After deploy* names the step.
- [crit listens unauthenticated on a Tailscale name] → Only where the host's settings name one; the tailnet is the boundary Plannotator's remote sessions already had.
- [crit's output or flags change] → The stub pins crit 0.23.3 as read (`tests.4`), and a reading crit gives no link for is refused naming crit's words, as a Plannotator start that did not list in time is.
- [`flume status --json` is slow on a busy host] → It runs only at a standing role's start and its session's return, never in a refresh or a due check.

## After deploy

One step, not crew's code, because a fleet's configuration is not crew's (`code.12`): before a fleet's host takes a crew release carrying this change, its configuration names `link_host` (its Tailscale name, where Plannotator's links named it) and `deployers` (each kit its deployer offers) in `services.crew.settings`, and moves its own steps, such as editing the fleet's flake to change the drives, into Flume's `[kinds.crew-operator.agents] instructions`. Environments: every host whose configuration is the fleet's. Doer: the fleet's own agents on the user's word, in the fleet's repository.

## Task notes

**1.1** `plugin/lib/crew.py`: `link_host_of(data)` gives the teams file's `link_host`, None when absent, refusing anything but `localhost` or a host name (letters, digits, dots and dashes) in the words `consoles_of` uses; `deployers_of(data)` gives `deployers` as a list, [] when absent, refusing a non-list or an entry that is no `owner/name` (`ADDRESS`). `fleet_of` returns both as `link_host` and `deployers`. Cases in a new `tests/py/test_host_settings.py`: absent, `localhost`, a Tailscale name, a URL refused, a number refused; a deployers list, a bad address refused; a file without either loads as before.

**1.2** `nix/modules/options.nix`: `link_host = unset (types.strMatching "[A-Za-z0-9.-]+") "…"`, `deployers = unset (types.listOf repository) "…"`, each saying what it holds and that the file has no such key where unset; the made-up fleet's runner host settings in `nix/tests/` name `link_host` and `deployers`, `nix/tests/files/runner.json` is written again from the module and `fleet.json` stays as it is (`flake.2`); evaluation cases for a URL and an address with no owner. `tests/py/test_module_file.py` loads `runner.json` and finds both.

**1.3** `tests/py/test_drive_set.py`: a `crew drive set` of one drive over a file naming `link_host` and `deployers` keeps both as they were (`teams_set`'s "every other key the file holds kept").

**2.1** `plugin/lib/plan.py`: `reading_link(link_host, port)` and `reading_listen(link_host)` give the link and crit's listen flags (none for `localhost`; `--host <name> --allow-unauthenticated-network` otherwise); `session_refusal` gains the refusal for no link host, "this host's teams file names no link host for review links (link_host)"; `local_link` and its refusal go. `tests/py/test_cards.py`: `test_a_link_only_its_host_could_open_is_refused` becomes a case that a `localhost` link host opens with `http://localhost:<port>`; a Tailscale name gives `http://<name>:<port>`; no link host refuses with those words and starts nothing.

**2.2** `plan.session_open`: starts `crit <files> --no-open -p <port> -o <key folder> [listen flags]` from the key's folder, its own process session, stdout to `out` and stderr to `err` there, `session_env` carrying no Plannotator variable and adding `CRIT_NO_UPDATE_CHECK=1` and `CRIT_NO_INTEGRATION_CHECK=1`; it waits up to `CARD_START` for `Started crit daemon at <url> (session <key>, PID <pid>)` on `err`, refusing with crit's last line when the command ends first or nothing comes in time, and records `{pid, port, url, document, started}` in `session.json`. `card_port(recorded, free)` is the decision: the first port of `CARD_PORTS` no recorded session holds and `free` takes; `CARD_PORTS` is crew's own and `PLANNOTATOR_PORT` is read nowhere. `reading_open` gives batch and proposal readings their files as now. `tests/py/test_card_commands.py`: the `session_env` cases become crit's; port cases for a range with two held.

**2.3** `plan.landing_write` writes no diff or page files: `reading_open` for `land/<bolt>` starts `crit --range <base>..<head>` in the head's folder, `<base>` where the bolt last met main as the diff's base is found today, the session's `document` that range; `PLANNOTATOR_MOST`, the diff's parts and the left-out file's lines go, with their cases in `tests/py/test_landing.py`; a case that the landing's command names the range from the merge-base, so main's later landings are not in it.

**2.4** `plan.card_result(d)` reads the recorded command's end from `err`: `approved: true` → approved, `approved: false` → annotated, ended with neither → dismissed, still running → None; `crit_comments(text)` turns `crit comments --json`'s answer into the feedback and its count, run by `batch_card_read`, `land_reading_read` and `card_read`; `readings_sent` finds a reading decided by its command's end, and `gather.readings_stamp` stamps `err` so the follower sees it. `tests/py/test_cards.py` `TestResult` and `tests/py/test_card_commands.py` `TestSweptReading` on crit's words, `tests/py/test_batch_answer.py`'s wording of the reading's process, and `tests/contract/test_gather.py`'s readings stamp.

**2.5** `plan.reading_processes(s, sid_of)`: a reading's processes, the command crew started and crit's review, by the pids recorded at their start, each while it still leads the session it was started as; `plan.end_reading` ends them, each process group sent SIGTERM and then SIGKILL after `READING_GRACE`, whatever crit lists; `end_session`, `reading_decided` and `session_open` end a reading so, and `serving` is both still crew's. `tests/py/test_cards.py` for `reading_processes`; `tests/py/test_card_commands.py` `TestSessionEnd`, one case of a review left serving after its command ended, ended with its card by the pid crew recorded; `tests/py/test_rail.py`'s cases of sessions ended and its link constants, and `tests/py/test_board.py`'s sweep after a host's readings moved; `tests/py/conftest.py` refuses a logic case's signal to a process group.

**2.6** `plugin/lib/cards.py` `landing_card` and `plan.unopened`, `landing_opened`, `card_built`: "Its reading could not be opened: …" with no "on the tailnet"; the reasons crit's and the link host's. A long proposal's card says it links the proposal's crit reading, and a batch card's its one crit reading. `tests/py/test_cards.py`, `tests/py/test_proposal_card.py` `Unopened`, `tests/py/test_batches.py`, and the link constants in `tests/py/test_made.py`.

**2.7** `plan.opener(fleet, host, here, path)` gives `crit <path>` where the file is on the rail's host and no command elsewhere; `plan_proposed --open` writes the page and runs `crit <file>` in the caller's terminal, refused naming the file when crit is not on the path; `open_refusal` says crit. The help in `plan.py`'s usage, `plugin/bin/crew`'s header, README and `plugin/skills/crew/SKILL.md` say crit (`docs.2`). `tests/py/test_crew_on.py` for `opener`; `tests/py/test_cards.py` for `open_refusal` and the refusal where crit is not on the path.

**2.8** `tests/stubs/crit` replaces `tests/stubs/plannotator` and `tests/stubs/plannotator-tui`: as crit 0.23.3 does, a review prints its `Started crit daemon at <url> (session <key>, PID <pid>)` line with `localhost` for loopback and the `--host` name otherwise, refuses a non-loopback `--host` without `--allow-unauthenticated-network`, keeps a registry under `$HOME/.stub-crit/`, blocks until a test writes `<pid>.decision` (`approved` or comments as crit's JSON), then prints `approved: true|false` and exits 0; `status --json`, `comments --json` and `stop` answer from the registry; a start can be refused on demand as the Plannotator stub's `refuse-starts` did. `tests/stubs/flume` answers `status --json` with `$HOME/.stub-flume/status.json`, or with no values. `tests/run` refuses unless crit's and flume's stubs shadow the real ones; `tests/lib.sh` and `tests/slot` end crit sessions as they ended Plannotator's. `tests/moon-tasks` writes `tests/moon.yml` again.

**2.9** `tests/t-cards.sh`: its teams fixture names `link_host` with the host's Tailscale name, its links match `http://<name>:194xx`; the localhost case becomes a host naming `localhost` whose reading opens on `http://localhost:194xx`; a host naming none raises the card without its reading.

**2.10** `tests/t-journey-review.sh` and `tests/t-journey-board.sh` on crit's stub: a first start refused and the second opening, a decision written triggering the sweep, a dead session ended.

**3.1** `crew.host_instructions(values, label, role)` and `crew.flume_values()` as Decision 3; `tomllib.loads("v = " + value)["v"]`, a value that does not decode refused naming its key. New `tests/py/test_host_instructions.py`: kind given, stream only, every agent only, kind over stream over every agent, none, a value with quotes and newlines, an undecodable value, an answer with no values.

**3.2** `crew.launch` appends `HOST_SAID` (a fixed separator line) and the instructions to the brief for a standing role; `launch_digest` takes the brief alone at `launch` and `launch_now`; `plugin/hooks/session-start` gives the brief and instructions back, and says the instructions could not be read where Flume's status fails; a start refused when Flume cannot be read. `tests/py/test_teams.py` for the args and a start refused; `tests/py/test_hold.py`: an agent whose host's instructions changed is not due; `tests/t-roles.sh` with the flume stub naming `kinds.crew-operator.agents.instructions` and `agents.instructions`, the operator's claude given the first after its brief and the planner's the second; `tests/t-session-hook.sh`, the hook's context holding the brief and the instructions.

**3.3** `crew.main_tokens` without the four fleet tokens and with `SHOWING`'s box words; `plugin/roles/operator.md`'s *Changing the drives* as Decision 4; `main-ops.md`, `design.md` and `plugin/skills/crew/SKILL.md` lose the fleet's timer and job. `tests/py/test_teams.py`'s `TEAMS_DOORS` case goes and a case finds no `SWANCLOUD_` key among the tokens; `tests/t-briefs.sh`'s swancloud checkout cases go, its every-token case stays.

**4.1** `plugin/lib/gather.py`: `devurl` goes, and `kit`'s `sites` gathers no names; `plugin/lib/sites.py`: `url_of` and its docstring's naming go; `tests/stubs-sites/devurl` goes and `tests/stubs-sites/portless` reads no `.devurl-label`; `tests/py/test_page.py`'s `url_of` cases go; `tests/contract/test_gather.py` where it reads `sites`.

**5.1** `plugin/lib/ops.py`: `offer_refusal(deployers, kit)` and its call at the top of `offer`, the kit from the kept checkout that holds `--to`. `tests/py/test_ops.py`: a named kit offered, an unnamed kit refused with nothing recorded, an offer whose commit no kept checkout holds refused; `tests/t-journey-ops.sh`'s teams fixture names its kit in `deployers`.

**6.1** `plan.landed_words` and the landings close: "landed on GitHub's main at <sha>; each host's folder follows as that host updates it". `tests/py/test_landing.py` lines 114 and 124.

**6.2** `board.no_frame` and `rail_frame_text` ("a job of the host's or the console's rail tab"), `plugin/bin/crew`'s `_follow` usage, `plan.need_recutils`, `page.py`'s and `page.html`'s comments, `status.js`'s first comment. `tests/py/test_board.py` line 353.

**6.3** Every other `swancloud`, `devurl` and `plannotator` in `plugin/` code and `nix/modules/`, `nix/packages/`, `flake.nix`: `crew.py` 336, 1339, 3057; `plan.py`'s usage example signal id, 8664, 10138, 12952 and the session machinery's words; `cards.py` 208, 1207, 2007; `ops.py` 154, 259, 282, 288, 580, 662 (record 0059 carries swancloud's record 0038); `source.py` 11; `sites.py`; `gather.py`. `tests/t-word.sh` gains the fleet's check as Decision 7, its `# Reads:` line unchanged.

**6.4** README's host settings (the module's `link_host` and `deployers`), the readings, `crew sites`, and the tools crew needs (crit and portless, no devurl and no Plannotator); `plugin/bin/crew`'s header and `plugin/skills/crew/SKILL.md` with them (`docs.2`).
