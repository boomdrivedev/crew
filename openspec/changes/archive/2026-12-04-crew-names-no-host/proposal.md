# Proposal

## Why

Another developer runs a drive of their own on their own Mac, set up by their agent, and crew still assumes our fleet there: the operator edits swancloud's Nix files, briefs carry swancloud's checkout in `SWANCLOUD_` tokens, a card's reading is refused unless Plannotator opens it on the tailnet, every worktree is asked for the fleet's `devurl` names, and a landing's close says every host follows by swancloud's timer. Record 0071, accepted by the user on 2026-12-04, amends `code.12`: crew's words are the same on every host, a host's values are settings, and a host's own steps are Flume's host instructions.

## What Changes

- crew's teams file gains two optional keys of this host's, written by `services.crew.settings`: `link_host`, the name review links open on, `localhost` or the host's Tailscale name, and `deployers`, the repositories whose deployer offers deploys here. With neither named crew works as on a fresh host.
- **BREAKING** A card's reading is a crit review, not a Plannotator session: a batch's documents and a long proposal's page as files, a landing's code as the bolt's range against main, each on the host's link host. A reading on `localhost` is never refused; a host naming no link host raises the card without its reading, saying why. `crew plan proposed <n> --open` and the rail's open command use crit. crew runs no `plannotator` or `plannotator-tui`.
- **BREAKING** No brief carries a `SWANCLOUD_` token or names swancloud's checkout, timer, jobs or deployer. The operator changes the drives in this host's configuration, as the host's instructions say.
- A standing role's agent gets the host's Flume instructions for its kind, `crew-<role>`, after its brief, read from Flume's own status as a Flume run of that kind gets them.
- crew runs no `devurl`; a worktree's names are portless's, and `crew sites` shows no `dev.swancloud.net` name.
- **BREAKING** `crew ops offer` is refused for a kit whose repository the teams file's `deployers` does not list.
- crew's output says no fleet's word: a landing's close says each host's folder follows as that host updates it, and the follower's words name a job of the host's.
- A check refuses `swancloud`, `devurl` and `plannotator` in crew's command, plugin code and module.

## Capabilities

### New Capabilities

- `host-configuration`: what crew takes from the host's own configuration: its link host and deployers from the teams file, its steps from Flume's host instructions, and that crew's code and briefs name no fleet.

### Modified Capabilities

- `card-sessions`: a card's reading is a crit review on the host's link host, never refused on `localhost`, with none started where the host names no link host; a landing's reading is the bolt's range against main.
- `main-level`: the operator's brief names no swancloud checkout; a deploy offer comes only from a deployer the host names.
- `operator-agent`: the operator changes the drives in this host's configuration as its instructions say, sends no teams change to a fleet's drive, and opens a site by the URL `crew sites` gives.
- `crew-sites`: crew gives no fleet's URL for a worktree and runs no `devurl`.
- `crew-rail`: the open commands open in crit.
- `plan-proposals`: `--open` opens a proposal in crit, and a long proposal's card links its crit reading.
- `review-batches`: a batch card links one crit reading.
- `rail-cards`: a landing's close names no fleet's timer; a record card's close ends no reading.
- `bolt-teams`: a landed bolt's close names no fleet's timer.
- `crew-board`: a reading sent back is crit's.
- `crew-flake`: the module declares `link_host` and `deployers`.
- `test-suite`: a card's crit session ends with its test.

## Impact

- Code: `plugin/lib/crew.py` (teams file, briefs' tokens, Flume instructions, launch), `plugin/lib/plan.py` (card readings, open commands, words), `plugin/lib/cards.py`, `plugin/lib/gather.py`, `plugin/lib/sites.py`, `plugin/lib/board.py`, `plugin/lib/page.py`, `plugin/lib/page.html`, `plugin/lib/ops.py`, `plugin/lib/source.py`, `plugin/hooks/session-start`, `plugin/hooks/status.js`, `plugin/bin/crew`; briefs `operator.md`, `main-ops.md`, `design.md`; `plugin/skills/crew/SKILL.md`; README.
- Module: `nix/modules/options.nix`, `nix/tests/` and its pinned files.
- Tests: `tests/stubs/crit` and `tests/stubs/flume` in place of the Plannotator stubs; `tests/run`, `tests/lib.sh`, `tests/slot`; `tests/stubs-sites/devurl` goes; cases across `tests/py/`, `t-cards`, `t-journey-review`, `t-journey-board`, `t-journey-ops`, `t-roles`, `t-briefs`, `t-word`.
- Hosts: a fleet's host names `link_host` and `deployers` in its configuration, and moves its own steps into its Flume instructions, before it takes a release carrying this change. `crews-flake-sets-up-a-crew-host` sets `link_host` from its host module's link host.
