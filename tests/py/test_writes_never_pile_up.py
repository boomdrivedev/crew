"""Crew calls never pile up (drive-state "Crew calls never pile up"; concurrent-crew-calls-never-pile-up): what a write's
check gives recfix, decided on the file's text and its text at the commit's parent, so a write checks only the records it
adds or changes, under its file's descriptors, and their keys across the file (plan.file_check, plan.1 as this fix departs
from it); and what a write waiting its turn on the host's lock of the branch sleeps and says (plan.turn_look,
plan.turn_refused, plan.holder_line); and that a chain of entries is checked once (plan.chained) and one push of the
host's entries carries fifty at most (record.reach_chain), so a delivered tell never loops on a check. Each on plain
text, no process started; the lock itself and recfix are the contract tier's (tests/contract/test_concurrent_writes.py)."""
import pytest

import plan
import record
import runner
from crew import Refusal

ENTRY = "Id: {n}\nAt: 2026-12-03T23:39:00Z\nHost: chuck-herdr-alpha\nBy: wldn-ops\nAct: tell\nOn: agent/wldn-planner\n"


def day(*ns):
    """A day file of the run record holding the entries numbered ns, as record.with_entries writes it."""
    return record.DESCRIPTOR + "\n".join(ENTRY.format(n=f"e{n:05d}") for n in ns)


class TestParagraphs:
    def test_a_blank_line_holding_spaces_parts_records_as_recutils_does(self):
        ps = plan.paras_of("%rec: X\n%mandatory: A B\n\nA: 1\n   \nB: 2\n")
        assert [(p.kind, p.at, p.lines) for p in ps] == [("descriptor", 1, ["%rec: X", "%mandatory: A B"]),
                                                         ("record", 4, ["A: 1"]), ("record", 6, ["B: 2"])]

    def test_a_comment_alone_is_no_record_and_one_inside_a_record_is_its(self):
        ps = plan.paras_of("# head\n\n%rec: X\n\n# c\nA: 1\n")
        assert [p.kind for p in ps] == ["comment", "descriptor", "record"]
        assert ps[2].under == 1 and ps[2].lines == ["# c", "A: 1"]

    def test_a_record_before_any_descriptor_is_under_none(self):
        assert [p.under for p in plan.paras_of("A: 1\n\n%rec: X\n\nA: 2\n")] == [None, None, 1]


class TestWhatAWriteChecks:
    def test_an_entry_added_to_a_day_of_thousands_is_checked_alone_under_the_descriptor(self):
        was, now = day(*range(3000)), day(*range(3001))
        why, parts = plan.file_check("runs/chuck-herdr-alpha/2026-12-03.rec", now, was)
        assert why is None and len(parts) == 1
        text, lines = parts[0]
        assert "%rec: Entry" in text and text.count("Id: ") == 1 and "Id: e03000" in text
        assert len(text) < 2000 < len(now) // 100
        assert lines[text.split("\n").index("Id: e03000")] == now.split("\n").index("Id: e03000") + 1

    def test_a_file_the_write_left_as_it_was_runs_no_recfix(self):
        assert plan.file_check("plan.rec", plan.HEADER + "\nBolt: b\nRepo: k\nGoal: g\n", plan.HEADER + "\nBolt: b\nRepo: k\nGoal: g\n") == (None, [])

    def test_records_moved_within_the_file_are_not_checked_again(self):
        a, b = "Bolt: a\nRepo: k\nGoal: ga\n", "Bolt: b\nRepo: k\nGoal: gb\n"
        assert plan.file_check("plan.rec", plan.HEADER + "\n" + b + "\n" + a, plan.HEADER + "\n" + a + "\n" + b) == (None, [])

    def test_a_changed_record_is_checked_and_its_neighbours_are_not(self):
        was = plan.HEADER + "\nBolt: a\nRepo: k\nGoal: ga\n\nBolt: b\nRepo: k\nGoal: gb\n"
        now = was.replace("Goal: gb", "Goal: gb, narrowed")
        (text, _), = plan.file_check("plan.rec", now, was)[1]
        assert "Goal: gb, narrowed" in text and "Bolt: a" not in text and "%rec: Unit" in text

    def test_a_record_written_twice_checks_the_second(self):
        was = day(1, 2)
        now = was + "\n" + ENTRY.format(n="e00002")
        why, _ = plan.file_check("runs/h/d.rec", now, was)
        assert why is not None and "duplicated key value in field 'Id'" in why
        assert why.startswith("runs/h/d.rec fails recfix --check: d.rec: ")

    def test_a_new_file_is_checked_whole_in_parts(self):
        why, parts = plan.file_check("runs/h/d.rec", day(*range(450)), None)
        assert why is None and [p[0].count("Id: ") for p in parts] == [200, 200, 50]
        assert all("%rec: Entry" in p[0] for p in parts)

    def test_a_descriptor_that_allows_a_field_more_keeps_the_records_it_passed(self):
        was = day(1, 2).replace(" Revision\n", "\n")
        assert " Revision" not in was
        now = day(1, 2, 3)
        (text, _), = plan.file_check("runs/h/d.rec", now, was)[1]
        assert text.count("Id: ") == 1 and "Id: e00003" in text

    def test_a_descriptor_that_narrows_a_type_checks_every_record(self):
        was = plan.HEADER + "\nBolt: a\nRepo: k\nGoal: ga\n"
        now = was.replace("%type: Path enum flume", "%type: Path enum other")
        (text, _), = plan.file_check("plan.rec", now, was)[1]
        assert "Bolt: a" in text

    def test_a_descriptor_that_asks_a_field_more_checks_every_record(self):
        was = plan.HEADER + "\nBolt: a\nRepo: k\nGoal: ga\n"
        now = was.replace("%mandatory: Repo Goal", "%mandatory: Repo Goal Source")
        assert "Bolt: a" in plan.file_check("plan.rec", now, was)[1][0][0]

    def test_a_descriptor_looking_across_records_checks_the_file_whole_in_one(self):
        was = "%rec: X\n%size: < 3\n\nA: 1\n"
        now = was + "\nA: 2\n"
        assert plan.file_check("x.rec", now, was) == (None, [(now, None)])

    def test_a_request_repeating_a_requests_number_is_refused_naming_its_line(self):
        rq = runner.REQUESTS + "\nRequest: 1\nAct: launch\nWork: unit/u\nDate: 2026-12-03T00:00:00Z\nBy: p\n"
        now = rq + "\nRequest: 1\nAct: drop\nWork: unit/u\nOf: 1\nDate: 2026-12-03T00:00:01Z\nBy: p\n"
        why, _ = plan.file_check("requests.rec", now, rq)
        line = now.split("\n").index("Act: drop")
        assert why == f"requests.rec fails recfix --check: requests.rec: {line}: error: duplicated key value in field 'Request' in record"

    def test_a_request_appended_to_thousands_is_checked_alone_under_the_descriptor(self):
        rq = runner.REQUESTS + "".join(f"\nRequest: {n}\nAct: launch\nWork: unit/u{n}\nDate: 2026-12-03T00:00:00Z\nBy: p\n"
                                       for n in range(1, 3001))
        now = rq + "\nRequest: 3001\nAct: drop\nWork: unit/u1\nOf: 1\nDate: 2026-12-03T00:00:01Z\nBy: p\n"
        why, ((text, _),) = plan.file_check("requests.rec", now, rq)
        assert why is None and text.count("Request: ") == 1 and "Request: 3001" in text and "%rec: Request" in text

    def test_a_signals_markdown_is_checked_by_its_frontmatter_where_it_changed(self):
        md = "---\nsignal: x\nkind: ask\n---\n\nWords.\n"
        assert plan.file_check("signals/x.md", md, md) == (None, [])
        assert plan.file_check("signals/x.md", md, None) == (None, [("#\nsignal: x\nkind: ask\n", None)])
        assert plan.file_check("signals/x.md", "no frontmatter\n", None) == ("signals/x.md has no frontmatter", [])


class TestAChainIsCheckedOnce:
    """plan.chained: a chain of commits each adding to its files, as record.reach's entries are, is checked by each
    file's last text, one check however long the chain."""

    def test_a_day_each_commit_adds_an_entry_to_is_checked_by_its_last_text(self):
        steps = [({"runs/h/d.rec": day(*range(n))}, f"runs(h): tell {n}") for n in (1, 2, 3)]
        assert plan.chained(steps) == {"runs/h/d.rec": day(0, 1, 2)}

    def test_a_file_one_commit_holds_is_checked_at_its_commit(self):
        assert plan.chained([({"plan.rec": plan.HEADER}, "plan: x")]) == {}
        assert plan.chained([({"runs/h/a.rec": day(1)}, "a"), ({"runs/h/b.rec": day(2)}, "b")]) == {}

    def test_a_chain_whose_file_shrinks_is_checked_at_each_commit(self):
        assert plan.chained([({"runs/h/d.rec": day(1, 2)}, "a"), ({"runs/h/d.rec": day(1)}, "b")]) == {}


class TestOnePushOfTheHostsEntries:
    """record.reach_chain: one push carries record.REACH_MOST entries at most, oldest first, and notes the newest it
    carried where some are left, so the next push starts from that entry's day."""

    def test_a_push_carries_fifty_at_most_and_notes_the_last_it_carried(self):
        chain = [(f"e{n:05d}", "lines", "runs/h/d.rec", "text") for n in range(120)]
        took, newest = record.reach_chain(chain, "e00119")
        assert record.REACH_MOST == 50 and len(took) == 50 and took[0][0] == "e00000" and newest == "e00049"

    def test_a_push_that_carries_every_entry_notes_the_newest_the_host_holds(self):
        chain = [(f"e{n:05d}", "lines", "runs/h/d.rec", "text") for n in range(3)]
        assert record.reach_chain(chain, "e00009") == (chain, "e00009")

    def test_a_push_looks_three_times_at_most(self):
        assert record.REACH_ROUNDS == 3


class TestRecfixWordsNameTheFilesLines:
    def test_a_parts_line_is_the_files(self):
        said = "runs/h/d.rec fails recfix --check: d.rec: 9: error: invalid enum value.\nd.rec:12: error: x"
        assert plan.relined(said, "runs/h/d.rec", list(range(100, 120))) == (
            "runs/h/d.rec fails recfix --check: d.rec: 108: error: invalid enum value.\nd.rec:111: error: x")


class TestATurn:
    def test_a_waiting_write_looks_again_at_once_then_at_most_four_times_a_second(self):
        looks = [plan.turn_look(n) for n in range(12)]
        assert looks[0] == 0.01 and all(a <= b for a, b in zip(looks, looks[1:])) and max(looks) == plan.WRITE_LOOK == 0.25

    def test_a_write_waits_its_turn_a_minute_at_most(self):
        assert plan.WRITE_WAIT == 60

    def test_the_holder_is_named_by_its_process_and_its_commands_first_words_alone(self):
        assert plan.holder_line(4242, "2026-12-03T23:39:00Z", ["tell", "wldn-planner", "the user's words"]) == \
            "4242 2026-12-03T23:39:00Z tell wldn-planner\n"
        assert plan.holder_line(7, "2026-12-03T23:39:00Z", ["unit", "--label"]) == "7 2026-12-03T23:39:00Z unit\n"
        assert plan.holder_line(7, "2026-12-03T23:39:00Z", []) == "7 2026-12-03T23:39:00Z ?\n"

    def test_a_write_refused_for_its_turn_names_the_holder_and_writes_nothing(self):
        said = plan.turn_refused("wldn/main", "WilldanGroup/crew-state", 60.2, "4242 2026-12-03T23:39:00Z unit add")
        assert said == ("another crew command on this host is writing wldn/main of WilldanGroup/crew-state, process 4242 "
                        "(crew unit add) writing since 2026-12-03T23:39:00Z, and this write waited 60 s for its turn, the "
                        "most a write waits: nothing was written")
        assert plan.turn_refused("wldn/main", "WilldanGroup/crew-state", 60, "") == (
            "another crew command on this host is writing wldn/main of WilldanGroup/crew-state, and this write waited 60 s "
            "for its turn, the most a write waits: nothing was written")

    def test_a_check_refusal_is_a_refusal(self):
        with pytest.raises(Refusal, match="has no frontmatter"):
            plan.check_file("signals/x.md", "none\n", None)
