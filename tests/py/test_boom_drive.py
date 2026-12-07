"""The drive a main-level role starts with (crews-main-level-agents-read-boom-from-their-drive, Decision 3): BOOM_DRIVE,
from the facts of the runner on the drive's machine alone, runner.rec and drive.rec at the tip of its branch as the
start's fetch brought it (runner.boom_drive): local where no runner on the machine carries the drive or its runner
reports none, the drive it reports otherwise, and a refusal, naming the branch at its tip, for a runner crew can't read
or a drive that is no name (read.1, code.4). The read around it is plan.start_drive's, proved in the contract tier
(tests/contract/test_recfix.py)."""
import pytest

from crew import Refusal
import plan
import runner

TIP = "5e1f0c2a" + "0" * 32
CLOUD = "32eaa027-ca86-8bc8-aaa8-f77481c0a7c1"
RUN = "\nHost: deneb\nVersion: 0.1.0\nSince: 2026-10-31T11:00:00Z\n"


def files(run=RUN, drive=None):
    """runner.rec and drive.rec parsed as plan.start_drive parses them, each given as the records after its descriptor;
    drive.rec only where given, run None for a branch with no runner.rec."""
    return {"runner.rec": plan.Plan(runner.RUNNER + run) if run is not None else None,
            "drive.rec": plan.Plan(runner.DRIVE + drive) if drive is not None else None}


def target(drive, label="boomdrive"):
    return f"\nDrive: {label}\nTarget: {drive}\n"


class TestBoomDrive:
    def test_the_runner_reports_a_cloud_drive(self):
        """main-level "The runner reports a cloud drive", and "A resumed role", whose start reads it the same way."""
        assert runner.boom_drive("boomdrive", "deneb", TIP, files(drive=target(CLOUD)), {}) == CLOUD

    def test_the_runner_reports_local(self):
        """main-level "The runner reports local"."""
        assert runner.boom_drive("madswan", "deneb", TIP, files(drive=target("local", "madswan")), {}) == "local"

    @pytest.mark.parametrize("drive", [None, ""], ids=["no-drive-rec", "descriptor-alone"])
    def test_the_runner_reports_no_drive(self, drive):
        """main-level "The runner reports no drive": a branch with no drive.rec, or one whose drive.rec names no drive."""
        assert runner.boom_drive("boomdrive", "deneb", TIP, files(drive=drive), {}) == "local"

    def test_no_runner_on_the_machine_carries_the_drive(self):
        """main-level "No runner on the machine carries the drive": the machine has no branch, whatever another host's
        runner reports, which the decision is never handed."""
        assert runner.boom_drive("wldn", "chuck-herdr-alpha", None, {}, {}) == "local"

    @pytest.mark.parametrize("given, refused, why", [
        (files(run=RUN + RUN.replace("deneb", "deneb")), {}, "runner.rec holds 2 Runner records, and names one"),
        (files(run=None, drive=target(CLOUD)), {}, "it holds no runner.rec"),
        (files(drive=target(CLOUD) + target("local")), {}, "drive.rec holds 2 Drive records, and names one at most"),
        (files(drive=target(CLOUD, "madswan")), {}, "drive.rec names drive madswan, not boomdrive"),
        (dict(files(), **{"drive.rec": None}), {"drive.rec": "drive.rec fails recfix --check: drive.rec: 7: error: mandatory field 'Target' not found"},
         "drive.rec fails recfix --check: drive.rec: 7: error: mandatory field 'Target' not found")],
        ids=["two-runner-records", "no-runner-rec", "two-drive-records", "another-drive", "recfix-refused"])
    def test_a_runner_crew_cant_read_is_refused_naming_the_branch_at_its_tip(self, given, refused, why):
        """main-level "A runner.rec that can't be read" and "A drive.rec that can't be read"."""
        with pytest.raises(Refusal) as e:
            runner.boom_drive("boomdrive", "deneb", TIP, given, refused)
        assert str(e.value) == ("no main-level role of boomdrive starts here, since crew can't tell which drive its runner reports: "
                                f"deneb's runner can't be read: boomdrive/runner/deneb at 5e1f0c2: {why}")

    def test_a_drive_that_is_no_name_is_refused_naming_the_runner_and_the_value(self):
        """main-level "A drive that is no name"."""
        with pytest.raises(Refusal) as e:
            runner.boom_drive("boomdrive", "deneb", TIP, files(drive=target("Boom Drive")), {})
        assert str(e.value) == ("no main-level role of boomdrive starts here: deneb's runner reports drive 'Boom Drive' on "
                                "boomdrive/runner/deneb at 5e1f0c2, which is no name: a drive is lowercase letters, digits and "
                                "dashes, beginning with a letter or digit")

    def test_the_other_files_of_the_branch_are_never_read(self):
        """A start depends on runner.rec and drive.rec alone (Decision 2): a places.rec it is handed counts for nothing."""
        given = dict(files(drive=target(CLOUD)), **{"places.rec": plan.Plan("Request: x\n")})
        assert runner.boom_drive("boomdrive", "deneb", TIP, given, {"places.rec": "places.rec fails recfix --check"}) == CLOUD
