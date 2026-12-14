# Design: an amendment never drops a live place

## Context

The accepted decision `a-changed-claim-reaches-work-in-flight-as-an-amendment@c86ebdebdab2` says three things. A change to a running unit is an amendment kept with the unit, which reaches its agent as a message at the end of its session. A split or a cancel is a card. A unit not yet started takes the newer version when it starts, with no message. Flume's side is `an-amendment-reaches-a-running-agent-as-a-message-at-the-end-of-its-session@e6c5d15a9924`, and Flume's `flume message` hands a place's agent its words once it waits (flume 53, 54).

crew did otherwise. `runner.amending` answered "again" for a launch the runner answered held or had not answered, and `plan.amend_place` then dropped the launch and launched it anew (`runner.reach`'s `again`). For a launch answered launched, it retried the place's own stage with the amendment's words, which starts that stage afresh.

A runner's answer lags its acts. deneb's runner launched boomdrive/4678 at 19:54:56Z and carried the answer at 20:28:46Z. Proposal 510's approval came at 20:14:02Z, read held, and dropped a place that was 4 of 14 tasks into apply. Proposal 500 did the same to boomdrive/4623. In both cases Flume refused the launch anew, because the dropped place kept its change's name, and the work survived only in the files Flume keeps.

boomdrive-design ruled on each unit of an amended proposal whose place is live. Decisions 1 to 4 below are that ruling, as crew builds it.

## Decisions

### Decision 1: words as they were change nothing

An amendment whose words equal the unit's `Intent` at the tip changes nothing. It appends no request, records no `Was` and sets no mark. It is not refused for a merged unit either, since it asks nothing of the unit.

### Decision 2: new words are recorded with the unit and told by a message

While a unit's launch stands and its work is not over, the approval does three things:

- It sets the unit's `Intent` to the new words and records the words they replace as `Was`, beside `Amended: proposal/<n>` (or `intent`, the user's own).
- It appends `Act: message`, `Of: <the launch>`, `Words: <runner.amendment_words>`. The words begin `[crew] This unit's words were amended by …` (`roles.4`), then give the new words and the words they were. They say the place keeps the brief it launched with, add the planner's case for a proposal, and say where the plan records the amendment (`roles.6`: the message names its record).
- It drops nothing and launches nothing.

The place keeps its launch's brief, because a launch fixes its input (`a-launch-fixes-what-its-place-runs`).

`plan.rec`'s `Unit` allows `Was` and `Cancel`, and `in_step` brings an older branch's descriptor in step on its next write.

### Decision 3: held, unanswered and unreadable are all "may stand"

crew treats a launch as possibly live unless it knows otherwise. Only two cases mean no place stands: no launch of the work standing, or the runner answering its newest launch refused. A held answer, no answer, or a launched answer with a live place all take the message (`runner.amending`) or the card (`runner.cancelling`). A runner crew cannot read refuses the amendment, as before. A drop held for its card also covers a runner crew cannot read, since crew removes nothing it cannot read (`read.1`).

Not taken: dropping a held launch "since no place exists yet". That is exactly what dropped boomdrive/4678's place, and no fact crew holds tells a held launch from one the runner has just launched.

### Decision 4: a unit with no place takes the new words when it starts

With no launch standing, the unit is launched with its plan's words when its bolt launches it. With its newest launch refused, the write drops that launch and launches the unit anew (`reach_places`, `again`), as before, unmarked and with no message.

### Decision 5: an amendment's retry goes

A retry starts a stage of the place afresh, which is a stop and a relaunch inside the place: the option the decision turned down. So `amend_place` asks no retry, and the machinery that asked a refused one again goes with it: `runner.retried_stage`, `amendment_retry`, `amendment_retries_due`, `LIVE_REFUSALS`, `plan.again_words`, `retries_change`, `retries_post`, `sweep_retries` and `retries_said`. An old amendment retry left in `requests.rec` is read as any retry and asked again by nobody.

### Decision 6: a proposal's drop of a live place is a card, and the user's answer is carried by the rail's sweep

A proposal's `unit drop` or `chore drop` of work whose launch may stand (Decision 3) does not remove it. The work stays in the plan marked `Cancel: proposal/<n>`, and its entry, `unit.drop`, carries `State: held` and a `Note` saying so (`runner.cancel_held_said`). The user's own drop, run at a shell, is their word already, and drops at once.

The card rides the rail's row machinery, as every card of crew's own does:

- **Its row.** `cancel_rows` makes one row for each marked work, in the new group `cancels` after proposals, keyed `cancel/<name>`. Its owner is the planner (`row_owner_name`), and it waits from the held drop's entry. Its object is `unit/<name>` (`cards.row_object`), a chore's too, since no unit shares a chore's name.
- **Its raise.** `RAISES["cancel"] = raise_cancel` posts `cards.cancel_card` in the planner's name, filed in the kit's checkout on the drive's main-level host (`main_kit`), through `row_card_change`. So the sweep posts a missing card and posts a lost one again, as it does any row's.
- **Its card.** One choice: `cancel`, "Cancel its place", or `keep`, "Keep it". The sweep records the user's answer as any row card's (`answer_seen`), in crew's words, `picked cancel` or `picked keep`.
- **The carry.** `sweep_cancels` takes the place of `sweep_retries` in the rail read, on the drive's main machine. It finds each marked work whose card was answered since its held drop (`cancel_answers`, `cancels_due`, over the run record and this read's sweep). It then carries the answers by one plan write in the planner's name (`cancels_post`, `cancels_change`), judged again at the tip:
  - **cancel** removes the work and its `After` references, and drops its place by the write's own request (`reach_places`). The entry, `unit.cancel`, carries `runner.drop_kept_said`'s note that Flume keeps the branch. A later launch of the name is the kept-branch rule's (`one-live-place-for-each-repository-kind-and-name@7a16cb6d46e2`).
  - **keep** lifts the mark (`unit.keep`).
  - A place merged or landed since is kept, since merged work is never dropped (`plan.6`).
  - An answer that picked neither carries nothing.
- **Its close.** The row is gone once the mark is, and the sweep closes the card with `row_gone`'s words: dropped on the user's word, kept on it, or dropped by their own hand.

A move or a split of launched work stays refused (`launched_refusal`), naming the drop and the add. The drop now raises the card, and the add of the same name waits until the card is carried, since the plan still holds the name.

Not taken: a box on the proposal's own card. The proposal's card is drawn before the approval, when crew may still read the launch held. A card raised after the approval asks about the place as it stands.

Not taken: a direct `crew unit cancel` and `crew unit keep`. The user's own `crew unit drop` cancels, and a keep needs the card.

### Decision 7: the runner's `message` act is boomdrive's to carry

crew asks a host's runner and never Flume directly (`roles.9`), so the message is a request on the drive's branch. `REQUESTS` gains `message` (`Of`, `Words`), allowed only of a unit's launch. Its doc says the runner hands its words to the place's agent once the place is launched and its agent waits, which is `flume message <place> <words>`. Flume refuses a message while no agent is live (flume 53), so the runner keeps it until one is.

boomdrive's runner at main 87f7f04a reads no `message` (`crates/boomdrive-crew/src/read.rs` `want`). It gives a request whose act it does not read nothing, saying so. Until boomdrive carries the act, the amendment is in the plan and on its request, no place is dropped, and no agent is told. That is boomdrive's change to make, and the family's rule puts one owner on each act: crew writes the request, the runner carries it.

## Risks

- **A cancel card's answer is carried only on the drive's main machine.** While that host is down, the work stays marked and its place goes on, which drops nothing.
- **A marked unit holds its bolt's landing until it merges or is cancelled.** That is the point: nothing the user has not answered lands or goes.
- **The rail gains a fifth group.** Its text prints `cancels` with `none` under it.
