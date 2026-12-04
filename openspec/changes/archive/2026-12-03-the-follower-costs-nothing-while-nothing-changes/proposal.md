# The follower costs nothing while nothing changes

## Why

crew's follower costs about a third of a core on deneb when nothing changes. On 2026-12-03, `board.py _rail boomdrive` (crew 0.68.1) used 51.8 s of CPU in its first 164 s, in bursts up to 95%. The same process held about 30% on chuck-herdr-alpha. Sampled with py-spy on deneb that night, it ran at 99% CPU with no child process, and each refresh of its four drives took 76 to 95 s. deneb's runner branch moves every 30 to 60 s, so the follower never rested.

Read on deneb's own data, one refresh of afterthought, boomdrive, madswan and wldn cost about 120 s of CPU:

- About 70% went to `landing_phases`. For each of 728 bolts it scanned the whole run record (33,000 to 80,000 entries a drive over 60 days) through `stops`, `sent_back`, `last_submits` and `landing_pending`. `landings_sent`, `send_spent`, `stopped_lands` and `told_on` did the same for each card and kit.
- Every refresh parsed every day of every drive's run record again, and again for each kit a sweep raised (`drive_entries`). It also re-read and re-parsed this host's own run record files (21 MB for afterthought) for each card the sweeps judged (`cards.host_entries`, `ops.entries`).
- Every refresh read and parsed each runner's files again, `places.rec` included (19.5 MB on `boomdrive/runner/deneb`), and decoded every place's status. It checked each moved file against a base it read from git again (`read_checked`).
- The sweeps gathered kits the board survey had just read (`stages_for`), 190 git processes forked from a 1.5 GB process at each refresh.

boomdrive-design ruled it a fix, the read side of `concurrent-crew-calls-never-pile-up`. That fix landed on main (#19) and checks only a write's changed records. This change builds on its checks (`file_check`, `read_checked`).

## What Changes

- **A refresh whose sources have not moved reads no file and checks nothing.** The drive's branch and each runner's branch are its sources. Standing at the commits it last read, the plan, the run record and the runners' readings are served as the follower read them, and so is what it worked out from them.
- **A refresh after a change parses and checks only the records that changed.** A moved runner's file is checked by the records it adds or changes against the text that last passed, which the follower holds and does not read again. It is parsed by those records alone, and only their statuses are decoded. A moved drive branch parses only the run record's new records. This host's own day files are read from the end of their last whole record.
- **What is worked out from the run record is worked out once.** The decisions over a drive's entries (`record.once_over`) are worked out once for each kept list, which stands while its branch's commit does: each bolt's landing, each card's sends, each kit's told bolts, the batches, the open cards, the frames' scans. `requests.rec` is indexed once (`runner.indexed`).
- **The sweeps gather no kit the read already gathered.** `survey` serves a sweep's kits from the board survey of the same refresh. `main_holds` asks git of no commit twice at the same tip.

On deneb's data, with every act stubbed out, a refresh after one runner report costs about 0.7 s of CPU for the four drives, against about 120 s before. A refresh with nothing moved costs about 0.2 s and starts no process.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `crew-board`: a refresh whose sources have not moved reads no file and checks nothing; a refresh after a change parses and checks only the records that changed.

## Impact

- `plugin/lib/record.py`: `parse`, `records_of`, `entry_of`, `at`, `on_branch`, `gather`, `once_each`, `Gathered`, `once_over`, `day_entries`, `host_days`.
- `plugin/lib/plan.py`: `Plan` (records held), `Kept` (`entries`, `gathered`, `runner_files`, `runner_reads`, `requests`, `settle`), `gathered_at`, `kept_entries`, `runners`, `runner_read`, `runner_file`, `read_checked` (`was`), `read` (`blob`), `requests_at`, `runner_facts`, `rail_runs`, `record_reading`, `kept_reading`, `frozen`, `acts_on`, `ops_lane`, `bolt_submits`, `record_acts`, `delivered_changes`, `batched_heads`, `batch_parts`, `last_posts`, `unread_acts`, `with_host`, `main_holds` (`HOLDS`), `survey`, `strict_parser`, `local_entries`, and `once_over` on each decision over the entries.
- `plugin/lib/runner.py`: `indexed`, `host_read` (`decoded`), and `standing`, `lands_of`, `hold_requests`, `after_work` and `launch_of` read through the index.
- `plugin/lib/board.py`: `records_open`, `card_acts`, `lane_environments`. `plugin/lib/cards.py`: `host_entries`. `plugin/lib/ops.py`: `entries`.
- `tests/py/test_follower_reads.py` (logic): the regression cases.
- No brief, view or band changes (`code.8`). `docs/architecture/` and `docs/adr/` are not edited (`docs.7`).
