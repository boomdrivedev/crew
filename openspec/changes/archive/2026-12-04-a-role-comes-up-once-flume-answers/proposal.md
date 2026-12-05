# A role comes up once Flume answers

## Why

On deneb, at the switch to Boomdrive v0.43.2 (about 01:55Z on 2026-12-05), crew 0.69.0 restarted afterthought-operator for the update. At the role's start, `crew-role` read the host's Flume configuration for the host's instructions (record 0071). The read failed: "crew can't read this host's Flume configuration: flume status --json did not answer in 60 seconds". The same deploy was restarting flume host. `crew-role` exited, the restart said the operator did not come up, and nothing started it again. It stayed down about 40 minutes, until it was started by hand (`crew-role afterthought operator resume`, 02:36Z), when `flume status` answered in 4 seconds. A deploy restarts flume host on every host, so any role crew starts or restarts then can stay down the same way.

## What Changes

- A role's start asks Flume again while `flume status --json` gives no answer: it did not answer within 60 seconds, or it refused, as it does while flume host restarts (flume 0.41.2 refuses with "flume host answers on no socket at …"). It asks on a bounded backoff, two seconds doubling to thirty, with jitter. At each try it says Flume's words and when it asks again in the role's pane. It starts the role once Flume answers. An answer that gives no configuration values, or a host with no `flume`, still refuses the start at once.
- crew reads Flume's refusal by its reason, `refused.refusal.reason`, which flume 0.41.2 prints on standard output with `--json`.
- The role's brief is built after Flume answers, so a long wait starts the role on the brief as it then stands.
- Whatever starts a role, `crew main up`, `crew revive`, `crew go` or an update's restart, keeps waiting to give the agent its name for as long as the role's `crew-role` still runs in its pane, and one minute after. So a role whose start waited for Flume comes up named, greeted or told its restart, with no hand.
- The stub `flume` refuses as flume 0.41.2 does, and can refuse only its next few calls, as while flume host restarts.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `host-configuration`: a standing role's start waits for Flume to answer, asking again on a bounded backoff, and is refused only on an answer crew can't read.

## Impact

- `plugin/lib/crew.py`: `FlumeSilent`, `flume_refusal_of`, `flume_values` (raises `FlumeSilent` where Flume gives no answer), `FLUME_FIRST`, `FLUME_LIMIT`, `flume_pause`, `flume_waited_said`, `flume_values_waited`; `launch_shell` reads Flume through `flume_values_waited` before it builds the brief; `NAMING`, `naming_left`; `Agents.start` and `Agents.give_name`.
- `plugin/bin/crew-role`'s usage header, `README.md` and `plugin/skills/crew/SKILL.md` (`docs.2`).
- `tests/stubs/flume`; `tests/py/test_host_instructions.py`; `tests/t-roles.sh`; `tests/t-hold.sh`.
- Unchanged: `brief_back`, which gives a compaction its brief after one try of Flume, as before; `docs/architecture/` and `docs/adr/` (`docs.7`); `board.agent_views` and crew's mod (`code.8`), since nothing the views draw changes.
