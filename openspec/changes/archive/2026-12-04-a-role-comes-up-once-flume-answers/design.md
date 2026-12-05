# Design

## Context

**What happened.** On deneb at about 01:55Z on 2026-12-05, the switch to Boomdrive v0.43.2 installed crew 0.69.0 and restarted flume host. The new crew made afterthought-operator due a restart (`teams.19`). At the end of its turn, crew's Stop hook handed it to `crew _renew`, which stopped it and called `Agents.start(role, "resume")`. That typed `crew-role afterthought operator resume` into its pane and looked for the agent each second for a minute to give it its name (`give_name`). In the pane, `crew.py launch` built the brief and then read the host's Flume configuration, `flume_values`, one `flume status --json` bounded at 60 seconds. flume host was restarting, so the read timed out and was refused. `crew-role` exited 2 and left the pane a shell. `give_name` gave up at the same minute: "did not come up". `_renew` stopped, and nothing else starts a role that is not up: the Stop hook fires only for a running agent, and `crew revive` runs after a herdr restart. The operator was started by hand at 02:36Z.

**What Flume answers while flume host restarts.** Every flume command asks flume host on its socket (flume `served.rs`, "each-command-of-flume-asks-flume-host", read at boomdrivedev/flume main 3787404f). With no socket, flume refuses at once: "flume host answers on no socket at <socket> (<why>); the host's service manager runs flume host". With `--json`, flume 0.41.2 prints that as `{"refused":{"refusal":{"reason":…}}}` on standard output, says nothing on standard error, and exits 1 (read on deneb on 2026-12-04 with `FLUME_USER_SCRATCH` naming a folder with no socket). With a socket whose host is still starting, the client waits up to its own 60 seconds (`WITHIN`) for a hello. crew's 60-second bound on the call ends first. That is what happened at 01:55Z.

**How the family asks again.** Boom's accepted `an-unreachable-control-plane-is-tried-again-on-a-bounded-backoff`: a tool tries an unreachable service again on a bounded backoff with jitter, from seconds up to its limit, and never with no pause. The runner asks Flume again at its next pass when Flume gives no answer (Boomdrive `flume.rs`, `Unrun`). flume host's socket to the cloud opens again on a doubling backoff from one second (flume `host/socket.rs`).

**Rules this change relies on:** `read.1` (a start crew can't read Flume for starts no agent, and an answer it can't read is refused), `read.2` (Flume's refusal read by its reason), `code.7` (the backoff and the naming wait are decisions of facts), `teams.2` and `teams.6` (crew starts roles through `crew-role`, never over a running agent), `teams.19` (an update's restart), `teams.9` (what `crew-role` evals is shell assignments; everything else it says goes to standard error), `tests.4` (the stub refuses as Flume does), `docs.2` and `docs.7`.

## Goals / Non-Goals

**Goals:**
- A role that crew starts or revives comes up once Flume answers again. A slow or restarting flume host at its start delays it and never leaves it down.
- The start comes up named, and greeted or told its restart, by the same act that started it.

**Non-Goals:**
- A watcher that starts a role found down for any other reason. A role the user ended, or one a crash took, stays `crew revive`'s, as `renew_exited` has it.
- Waiting at a compaction. `brief_back` gives the brief after one try of Flume, with a line saying why the host's instructions could not be given back, since a hook must answer.

## Decisions

### 1. Flume's silence is a refusal of its own, and a role's start waits it out

`flume_values` raises `FlumeSilent`, a kind of `Refusal`, where `flume status --json` does not answer within 60 seconds or exits non-zero. A host with no `flume`, and an answer with no `status.host.configuration.values`, stay plain refusals. `flume_values_waited`, which `launch_shell` calls for every role in `KIND_ROLES`, asks again while Flume is silent. Before each try it says on standard error, in the role's pane, Flume's words and how many seconds until it asks again (`flume_waited_said`), and waits that long. It gives the values once Flume answers. A plain refusal ends the start at once.

Every refusal of `flume status` counts as silence. The refusals that flume host's restart gives (no socket, no hello, a connection closed) are the ones this change is for, and crew can't tell them from the rest without reading Flume's words, which `read.2` rules out. A refusal that lasts, such as a broken host configuration, then keeps the role waiting in its pane, saying Flume's words at each try, and the role comes up once it is mended, with no hand.

Not taken: refusing only a timeout and starting nothing on a refusal, which leaves the no-socket case of a restart down; matching Flume's words for the restart's refusals.

### 2. The backoff is the family's, and the wait has no total bound

`flume_pause(tries, jitter)` gives the pause before the next try: a step of two seconds doubling at each try and never past thirty, of which the pause is half and up to the other half by the jitter. Each try is bounded at 60 seconds and each pause at 30. The wait as a whole has no bound. A total bound would end the start again with nothing to start the role, which is the case this change fixes. `crew-role` is the role's own process in its pane, not a command an agent's shell runs, so `code.9`'s bound on a command an agent runs does not reach it. A person sees the wait in the pane and ends it with Ctrl+C.

Not taken: a total bound followed by a retry from something else, such as the rail's read, which would need crew to tell a role down because of Flume from a role the user ended (`read.4`).

### 3. The brief is built after Flume answers

`launch_shell` reads Flume after `resolve` and before `brief`. A refusal that does not depend on Flume, such as a role off its main level's host, a role that runs as its kind or an unknown drive, still comes first. A start that waits ten minutes starts the role on its brief as it then stands. Its kits stay as `resolve` fetched them before the wait.

### 4. The start keeps looking for its agent while its crew-role runs

`Agents.start` names the words its `crew-role` command ends with, `<scope> <role> [stage]`, and `give_name` looks for the agent each second as before. Once its looks are spent, it reads the pane's foreground (`tab_holds` of herdr's `pane process-info`). `naming_left` gives it another minute while `crew-role` still runs there, as it does while it waits for Flume. It gives one minute more once `crew-role` runs no longer, since it has handed the pane to claude, whose agent herdr reads a moment later. Otherwise it gives none, and the start says the agent did not come up, as before. At the first such minute it says on standard error that the agent's start still runs in its pane. So `_renew` records the restart and tells the agent, and `crew revive`, `crew go` and `crew main up` greet it, as they do any start.

Not taken: a namer that `crew-role` hands off before it runs claude, which would be a second process that names an agent; reading Flume in the starter before it types `crew-role`, which still races the second read in the pane.

### Departures

`crew main up` and `crew revive` wait for as long as a role's start waits for Flume. While flume host restarts, that can be longer than the two minutes an agent's shell gives one command (`code.9`). The roles they start are the ones a deploy takes down. A command that returned first would leave the agent with no name, and Flume finds a standing role by its name (`teams.25`). An agent that runs `crew main up` while Flume is down asks its shell for a longer bound, or runs it again, which says each role that is already up.

## Risks / Trade-offs

- A host whose Flume refuses for good keeps each role's pane waiting. Its words are in the pane at each try, and the role comes up once Flume is mended.
- A starter whose `crew-role` hangs for another reason, such as a fetch, waits as long as it runs. Before this change it gave up after a minute and left the pane to `crew-role`.

## After deploy

Nothing: the logic tier and the end-to-end tests prove every scenario.

## Task notes

1.1: `FlumeSilent`, `flume_refusal_of`, `flume_pause`, `flume_waited_said`, `flume_values_waited` in `crew.py`; `launch_shell` reads Flume through it before `brief`. Cases in `tests/py/test_host_instructions.py`: `TestFlumeRefusal`, `TestFlumeBackoff`, `TestFlumeWaited`.

1.2: `NAMING`, `naming_left`, `Agents.start` passing its words, `Agents.give_name`. Cases in `TestNamingWaits`.

1.3: the stub `flume` prints its refusal as flume 0.41.2 does and takes `status-fails-for`. `t-roles` starts the planner while Flume refuses twice and then answers, and refuses an answer with no values. `t-hold` restarts the operator for an update through the Stop hook while Flume refuses twice: it comes up named and told, its pane saying Flume's words twice. That case failed before the change with "wldn-operator did not come up".
