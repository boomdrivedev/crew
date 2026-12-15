# Design

## Context

**What happened.** sluice landed crew's #81 (e259d0da) beside the queue. Its commit carries `Sluice-Submission`, `Sluice-From` and a `Sluice-Result` that reads "passed (0 run, 0 replayed) beside the queue …; covered by the result at 84b0e848 …". It carries no `Sluice-Tested`: a landing beside was never in a tested combination, and sluice writes no `Sluice-Tested` line on one (`a-landing-beside-names-its-own-verdict-passed-with-nothing-run`). The job's step `landed` read the trailer, found none, and every later step was skipped (run 49439048057).

**What timber reads.** timber's publish asks its landing seam first and refuses a revision the seam has not landed (`publish-refuses-a-revision-that-has-not-landed`). Its sluice profile, at the timber crew's `flake.lock` pins through Boomdrive (v0.16.0, 794b6b38), `crates/timber/src/profiles/landing/sluice/mod.rs`: with a remote bound, every operation opens with `git ls-remote <remote> refs/sluice/*`, fetches each branch's log in one fetch, and answers over that copy (`landed_over`, and `log.rs`, `landings`). The job binds `[landing] branch = { remote = "origin" }`, so timber reads sluice's log of main on origin itself; the job's checkout needs no sluice ref.

boomdrive-ops read crew's `refs/sluice/state/main` on origin for #81. Its `log.jsonl` holds `{"event":"landing","ids":[81],"from":"84b0e848…","to":"e259d0da…"}` and `{"event":"landed","ids":[81],"to":"e259d0da…","beside":true}`, and `git rev-list --first-parent 84b0e848..e259d0da` holds e259d0da. So `landed_over` answers that e259d0da landed. `timber publish` itself was not run, since it publishes.

## Goals / Non-Goals

**Goals:**
- Each push to main runs `timber publish`, and timber alone says whether its head landed.
- A landing beside the queue publishes like any landing.
- `t-release` fails on a job that reads the trailer or keeps its publish from a push.

**Non-Goals:**
- timber-action's push mode (`timber-action-publishes-and-follows-a-push-of-the-default-branch`, proposed), which this job moves to once the user accepts it and the action is released. This change does not wait for it.
- Boomdrive's publish job, which takes the same fix in its own place.
- Anything else in the job.

## Decisions

### 1. No step reads a trailer, and no step holds a condition

The step `landed` goes, and so does `if: steps.landed.outputs.tested != ''` on the four steps after it. The moon steps, the login and the publish run on each push. A push to main is only ever sluice's (`state.3`), so each is a landing; where one is not, timber refuses it.

Not taken:
- A read of `Sluice-Result` or of "covered by" in the job. It is a second owner of timber's question, and it parses words sluice writes for people.
- A new trailer from sluice for a landing beside. The ruling turns it down: sluice's rule says what a landing beside names.
- A condition on another fact, such as a `paths` filter or the commit's subject. It would keep a landing from timber, which is the bug.

### 2. A head timber refuses ends the job red

Where the head is no landing, `timber publish` exits non-zero with its refusal in `published.json`; the step prints it and exits with timber's code, as it does for any failure. The job does not turn a refusal into a pass: absent, refused and unreadable are three answers, and the log shows timber's (`absent-refused-and-unreadable-are-three-answers`).

### Departures

None.

## Risks / Trade-offs

- **A push that is no landing reddens the run.** Before, such a push ended green with nothing done. A push to main is sluice's alone, so a red run is a fact worth seeing, not noise.
- **The moon steps and the login now run on every push.** They cost a minute of the runner's time, on pushes that were all landings anyway.

## After deploy

The job runs on GitHub at the next landing on main. What this change proves is the workflow's text, which `t-release` reads; what timber answers for a landing beside was read on origin's sluice log, as the Context says.

## Task notes

**1.1** `.github/workflows/release.yml`: the step `landed` and the four `if:` lines go; the workflow's opening comment and the job's comment say that timber judges the landing, and name `Sluice-Tested` only as what a landing beside does not carry.

**1.2** `tests/t-release.sh`: the publish case no longer looks for `Sluice-Tested`. `gated <workflow>` gives a line for each break: a trigger other than `push` to `branches: [main]` alone, a step of the job that names `Sluice-Tested`, and each `if:` in the job. It gives nothing for the workflow, and a line for each of four copies made in the test's scratch folder: with a step that reads the trailer, with an `if:` on a step, with an `if:` on the job, and with a `paths` filter. The opening comment names the case. The case fails on the job as it stood. `moonless` strips a step's leading `- ` from the line it quotes, since the moon step now opens a step.

**1.3** README's versioning section, and the crew-versioning spec with this change's delta applied by its archive.
