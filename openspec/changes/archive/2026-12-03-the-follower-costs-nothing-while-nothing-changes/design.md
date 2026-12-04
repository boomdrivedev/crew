# Design: the follower costs nothing while nothing changes

## Context

The host's follower (`board.Follower`) looks each second at this host's caches. It refreshes on its clock's tick, once a minute, and whenever a look sees a source move. A refresh with nothing moved renders the frames again from its last read. A refresh after a move runs `rail_read` whole, the sweeps among it. `plan.Kept` already held each tip's listing and blobs and each kit's answer. Everything worked out from them was worked out again: every day of the run record parsed, every decision over it scanned, every runner file parsed and checked.

Sampled with py-spy on deneb on 2026-12-03 (crew 0.68.1, four drives), the follower ran at 99% CPU with no child process. Each refresh took 76 to 95 s. deneb's runner branch moves every 30 to 60 s, so a refresh after a move was always due. A harness on deneb's real caches, every act stubbed and frames written to a scratch folder, measured one refresh's CPU at each step:

| Refresh | Before | After |
|---|---|---|
| Cold, nothing kept | about 120 s | 8 to 11 s |
| After one runner report, the drives' branches still | about 120 s | 0.7 s |
| Nothing moved (render) | about 1 s | 0.2 s, no process |

The sweeps add about 1.2 s to a read in the harness. Most of that is the raises its stubbed acts refuse, which a live follower makes once and then leaves.

This builds on `concurrent-crew-calls-never-pile-up` (main, #19): `file_check` decides what recfix is given, and `read_checked` checks a blob once per host.

## Decisions

### 1. A branch's entries at a commit are one list, kept while the commit stands

`record.on_branch` gives a branch's entries from a day on, each once and sorted, as a `record.Gathered` list. That is one list for each commit read: kept for the command in `plan.READ`, and by the follower in `Kept.gathered` across its refreshes while it reads that commit (`plan.gathered_at`). `gather` hands a single drive's list on as it stands. No caller changes it, as the audit of every caller found. Because the list is keyed by its commit, nothing is served once the branch moves (`read.1`, `plan.12`).

A day's file at a new commit is parsed by its records: `Kept.entries` parses a blob it has not parsed, serving each paragraph a held blob already parsed (`record.records_of`, `record.entry_of`). A day that gained one entry parses that entry. `settle` keeps what the refresh read and drops the rest.

### 2. What is worked out from a kept list is worked out once

`record.once_over` marks a decision over a run record's entries that reads nothing but plain words after them. Asked again of the same kept list, at the same length, with the same words, it answers as it did. It works only over `Gathered` lists. Any other list, one a caller built or may change, is worked out each time, as before. A test that changed an entry in place found that edge. A kept list among the words is keyed the same way. `settle` drops every answer over a list no longer kept.

It marks `bolt_submits` (one index of each bolt's submits, in place of a scan for each bolt), `landing_pending`, `landing_phase`, `landing_phases`, `sent_back`, `last_submits`, `stops`, `stopped_lands`, `refusals`, `landings_sent`, `told_on`, `since_start`, the batch facts (`batches`, `batch_posts`, `batch_closed`, `batch_settled`, `batch_parts`, `batched_heads`, `delivered_changes`, `pane_answered`), `record_acts`, `last_posts`, `unread_acts`, and the lane's lists (`acts_on`, `ops_lane`, `records_open`, `card_acts`, `lane_environments`). `record_reading` is kept by its entries, the plan's blob and what could not be read (`kept_reading`), and works out only the due and unanswered units again, which rest on the crossed units' changes a runner report can move. This departs from no rule: each is a decision of facts alone (`code.7`), worked out once rather than once a bolt.

### 3. A runner's file is checked and parsed by the records that changed

Each host's runner reading is kept by its tip (`Kept.runner_reads`). A host whose tip has not moved is not read. For a moved host, `plan.runner_file` takes each file whose blob it read before as it was. A changed file is checked by `read_checked` against the text that last passed, which the follower holds (`was`), so the old blob is not read again from git. It is parsed with `Plan(text, held)`, which serves each record it parsed before by its text and parses only new ones. `runner.host_read` decodes a place's status only where its text is new (`decoded`). A file that fails its check leaves the last text that passed, to check the next blob against. The runner's files are crew's to read, never to write (`state.5`), so their records are shared without copies.

### 4. This host's own run record is read by what was appended

`record.day_entries` keeps each of this host's day files by size and time. Unchanged, the file is not opened. Grown, as `record.4` has a host's file grow by whole entries, only the bytes after its last whole record are read, and only their records are parsed. Shrunk, the file is read whole again. `record.host_days` gives the same `Gathered` list while no day's file has moved. `cards.host_entries`, `ops.entries` and `plan.local_entries` read through it. `with_host` keeps the branch's entries with this host's after them as one list, so the landings raise works its decisions out once.

### 5. The sweeps gather no kit the read gathered

The board survey of a refresh keeps each kit's answer in `Kept.used`. A sweep's survey (`stages_for`) asked again for the same kits under a request with no sites, which matched nothing kept, and gathered each kit again. `survey` now serves a sweep of the follower's read every kit the board survey read for every bolt asked. `main_holds` keeps git's answer for a commit at a tip, which never changes, so a render runs no git.

### 6. requests.rec is indexed once

`runner.indexed` builds one index of a requests list: each record by number, each act's records by the launch they name, the dropped launches and the standing ones. `standing`, `lands_of`, `hold_requests`, `after_work` and `launch_of` read it rather than scanning the list for each launch. The follower keeps the parsed list by its blob (`plan.requests_at`, used by `rail_runs` and `runner_facts`), so the index stands across refreshes. `do_args` parses every proposal's `Do` with one strict parser for the process (`strict_parser`), not one built per line.

### 7. What stays as it is

The check before a refresh stays: the look's read of refs each second, and each kit's stamp on this host. That is `plan.12`'s check that nothing moved, not a read of a state file. A kit that moved is gathered again, as the crew-board spec has it. The frames are written at every refresh from the kept read, so they say the time of the refresh.

## Risks

- **A sweep that writes at every read loops faster.** On deneb, crew 0.68.1 records a refused `card.update` of `deploy/chuck-herdr-alpha` at most reads, 47 times between 00:00Z and 02:17Z on 2026-12-04. Each entry moves the drive's branch and starts the next read. `a-refused-card-change-ends-in-a-new-card` (main, #8, not in 0.68.1) ends that loop, and this branch carries it. A sweep that wrote at every read would now repeat in seconds rather than minutes.
- **A kept answer is only as fresh as its key.** Every key is a commit, a blob, a file's size and time, or a kept list's identity and length. `once_over` serves no plain list, so a list a caller changes is never answered stale.
- **Memory.** The follower holds the run record's parsed entries and paragraphs for the commits it read, and one copy of each runner file's records. `settle` drops what the refresh did not read.

## Rules

Cites `plan.12` (a refresh after a change costs one read of what moved; what a follower keeps is a derived cache keyed by the commits it read), `state.4`, `read.1`, `read.5`, `code.7`, `record.4` and `state.5`. Departs from none.
