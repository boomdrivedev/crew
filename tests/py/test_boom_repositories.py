"""A repository that keeps its decisions in Boom (main-level "A repository keeps its decisions in Boom once its main
declares it"; crews-design-role-keeps-each-decision-in-boom): its main's .config/boom.toml read as the repository's
name, no file, or why it can't be read (plan.boom_declared)."""
import pathlib

import pytest

import plan


class TestDeclared:
    """plan.boom_declared, Decisions 1 and 3: the one key repository, a name crew takes (code.4); no file keeps the
    records in docs/adr/; anything else is refused naming why, read as neither (read.1)."""

    def test_a_repository_that_declares_itself_is_named(self):
        assert plan.boom_declared('repository = "sluice"\n') == {"name": "sluice"}

    def test_no_file_keeps_the_records_in_docs_adr(self):
        assert plan.boom_declared(None) == {}

    def test_a_file_that_is_not_toml_is_refused_naming_why(self):
        why = plan.boom_declared("repository = sluice\n")["why"]
        assert why.startswith("it is not TOML: "), why

    def test_a_file_with_no_repository_key_is_refused(self):
        assert plan.boom_declared('name = "sluice"\n') == {
            "why": "it holds no key repository, which names the repository as Boom does"}
        assert plan.boom_declared("") == {"why": "it holds no key repository, which names the repository as Boom does"}

    def test_another_key_beside_repository_is_refused(self):
        assert plan.boom_declared('repository = "sluice"\nowner = "agentplot"\n') == {
            "why": "it holds owner beside repository, its one key"}

    def test_a_name_with_a_capital_or_a_space_is_refused(self):
        for value, shown in (('"Sluice"', "'Sluice'"), ('"Sluice Tool"', "'Sluice Tool'"), ('"sluice tool"', "'sluice tool'"),
                             ("12", "12"), ('"-sluice"', "'-sluice'")):
            assert plan.boom_declared(f"repository = {value}\n") == {
                "why": f"its repository, {shown}, is not a name: lowercase letters, digits and dashes (code.4)"}, value

    def test_its_why_names_the_file_on_the_kits_main(self):
        assert plan.boom_declared_said("sluice", "it is not TOML: x") == (
            "crew can't read .config/boom.toml on sluice's main: it is not TOML: x")


class TestRecord:
    """crew record refuses a kit whose main declares it keeps its decisions in Boom (plan.record_declared_refusal,
    plan.record_boom_refusal; main-level "crew record refuses a repository that keeps its decisions in Boom", Decision
    9): naming Boom, the declaration, boom propose and crew claims; a declaration crew can't read is refused naming why;
    a kit with none keeps its records."""

    def test_record_words_name_boom_its_declaration_boom_propose_and_crew_claims(self):
        assert plan.record_boom_refusal("sluice", "sluice") == (
            "sluice keeps its decisions in Boom, as its main's .config/boom.toml declares (repository sluice): propose the "
            "decision to Boom with boom propose, and put its batch on the claims card with crew claims; crew records no "
            "decision record of sluice.")

    def test_record_of_a_declared_kit_is_refused_in_those_words(self):
        assert plan.record_declared_refusal("sluice", {"name": "sluice"}) == plan.record_boom_refusal("sluice", "sluice")

    def test_record_of_a_kit_with_no_declaration_is_not_refused(self):
        assert plan.record_declared_refusal("crew", {}) is None

    def test_record_of_a_kit_whose_declaration_cant_be_read_is_refused_naming_why(self):
        assert plan.record_declared_refusal("sluice", {"why": "it holds no key repository"}) == (
            "crew can't read .config/boom.toml on sluice's main: it holds no key repository, so crew records nothing.")


class TestQueued:
    """plan.queued_claims_refusal, Decision 10 (main-level "A unit queued in a Boom repository rests on a claim Boom
    holds accepted", "A unit of a Boom repository names no decision record of it"): a unit of a declared kit names at
    least one claim at a version, each held accepted, and no decision record of the kit."""
    SLUICE = {"name": "sluice", "repo": "agentplot/sluice"}
    DECLARED = {"name": "sluice"}
    CLAIM = "a-hold-is-read-once@0123456789ab"
    HEAD = ("crew refuses the unit: sluice keeps its decisions in Boom, as its main's .config/boom.toml declares "
            "(repository sluice), so a unit of sluice names the accepted claim it comes from as <name>@<version> and no "
            "decision record of sluice.")

    def said(self, sources, held=None, declared=DECLARED):
        return plan.queued_claims_refusal(self.SLUICE, declared, sources, held or {})

    def test_queued_with_no_claim_is_refused_saying_it_names_the_accepted_claim(self):
        assert self.said(["the person's words of 2026-12-14"]) == self.HEAD + "\n  its sources name no claim at a version"
        assert self.said([]) == self.HEAD + "\n  its sources name no claim at a version"

    def test_queued_naming_a_version_boom_holds_proposed_is_refused_naming_it(self):
        assert self.said([self.CLAIM], {self.CLAIM: {"status": "proposed"}}) == (
            self.HEAD + f"\n  {self.CLAIM}: Boom holds it proposed")

    def test_queued_naming_a_version_boom_holds_accepted_passes(self):
        assert self.said([f"Boom's decision `{self.CLAIM}`"], {self.CLAIM: {"status": "accepted"}}) is None

    def test_queued_where_boom_cannot_answer_is_refused_with_its_words(self):
        words = "boom: refused: the claim a-hold-is-read-once has no version 0123456789ab"
        assert self.said([self.CLAIM], {self.CLAIM: {"why": words}}) == self.HEAD + f"\n  {self.CLAIM}: Boom could not answer: {words}"

    def test_queued_naming_a_record_of_the_kit_is_refused_naming_it(self):
        said = self.said(["docs/adr/0071", self.CLAIM], {self.CLAIM: {"status": "accepted"}})
        assert said == self.HEAD + (
            "\n  docs/adr/0071 is a decision record of sluice: name the claim in Boom that holds its decision")
        assert "docs/adr/0071" in self.said(["agentplot/sluice:docs/adr/0071", self.CLAIM], {self.CLAIM: {"status": "accepted"}})

    def test_queued_naming_another_repositorys_record_beside_an_accepted_claim_passes(self):
        assert self.said(["agentplot/flume:docs/adr/0012", self.CLAIM], {self.CLAIM: {"status": "accepted"}}) is None

    def test_queued_names_each_version_not_accepted_once(self):
        other = "a-place-holds-one-branch@abcdef012345"
        said = self.said([f"{self.CLAIM}; {other}", self.CLAIM],
                         {self.CLAIM: {"status": "superseded"}, other: {"status": "accepted"}})
        assert said == self.HEAD + f"\n  {self.CLAIM}: Boom holds it superseded"

    def test_queued_in_a_kit_that_keeps_its_records_is_not_refused(self):
        assert self.said(["docs/adr/0071"], declared={}) is None

    def test_queued_in_a_kit_whose_declaration_cant_be_read_is_refused_naming_why(self):
        assert self.said([self.CLAIM], declared={"why": "it holds no key repository"}) == (
            "crew can't read .config/boom.toml on sluice's main: it holds no key repository, so crew queues nothing in it.")


def batch(claim, shape="ruling", repositories=("sluice",), command=True, refused=None, title=None):
    """One batch of boom accept --waiting --json's boom-waiting/1 answer, as boom gave them on deneb on 2026-12-14."""
    name, version = claim.split("@")
    return {"shape": shape, "claim": name, "version": version, "kind": "decision", "title": title or f"The {name}",
            "counts": {"claims": 1}, "proposer": "boomdrive-design", "repositories": list(repositories),
            "refused": refused, "versions": [version], "accepted": [], "closed": [], "notes": [],
            "command": f"boom accept {claim}" if command else None}


def waiting(*batches):
    return {"format": "boom-waiting/1", "batches": list(batches), "command": "boom accept --waiting", "left_out": [],
            "versions": []}


class TestGrouped:
    """plan.claims_grouped, Decision 7 (rail-cards "The claims card gives each batch's accept command grouped by
    subject"): by the repositories a batch binds, in Boom's order, a batch naming none under the whole system, a format
    other than boom-waiting/1 refused."""
    RULING = batch("a-hold-is-read-once@0123456789ab", "ruling", ["sluice"])
    NARRATIVE = batch("flume-runs-places@abcdef012345", "narrative", ["flume"])
    REVISION = batch("a-merge-is-one-commit@fedcba987654", "revision", ["sluice"])

    def test_grouped_two_subjects_interleaved_keep_boom_s_order(self):
        assert plan.claims_grouped(waiting(self.RULING, self.NARRATIVE, self.REVISION)) == [
            (("sluice",), [self.RULING, self.REVISION]), (("flume",), [self.NARRATIVE])]

    def test_grouped_a_batch_with_no_repository_is_the_whole_system(self):
        whole = batch("each-step-is-a-span@111111111111", repositories=())
        assert plan.claims_grouped(waiting(whole, self.RULING)) == [((), [whole]), (("sluice",), [self.RULING])]

    def test_grouped_a_batch_binding_two_repositories_is_their_subject(self):
        both = batch("a-bolt-meets-main@222222222222", repositories=("flume", "sluice"))
        assert plan.claims_grouped(waiting(both, self.RULING)) == [(("flume", "sluice"), [both]), (("sluice",), [self.RULING])]

    def test_grouped_a_refused_batch_keeps_its_words_and_no_command(self):
        words = ("weir-checks-and-publishes-each-schema-set@eb083fbcb6bb is superseded; its author proposes a new version "
                 "that names the current one")
        refused = batch("weir-checks-and-publishes-each-schema-set@eb083fbcb6bb", repositories=["weir"], command=False,
                        refused=words)
        assert plan.claims_grouped(waiting(refused)) == [(("weir",), [refused])]

    def test_grouped_nothing_waiting_is_no_group(self):
        assert plan.claims_grouped(waiting()) == []

    def test_grouped_a_bad_format_is_refused_naming_it(self):
        with pytest.raises(plan.Refusal) as e:
            plan.claims_grouped(dict(waiting(self.RULING), format="boom-waiting/2"))
        assert str(e.value) == "boom accept --waiting answered in boom-waiting/2, where crew reads boom-waiting/1"
        with pytest.raises(plan.Refusal) as e:
            plan.claims_grouped({"batches": []})
        assert str(e.value) == "boom accept --waiting answered in no format, where crew reads boom-waiting/1"

    def test_grouped_a_batch_missing_what_the_card_gives_is_refused_naming_it(self):
        bare = {k: v for k, v in self.RULING.items() if k not in ("title", "command")}
        with pytest.raises(plan.Refusal) as e:
            plan.claims_grouped(waiting(self.NARRATIVE, bare))
        assert str(e.value) == "boom accept --waiting's batch 2 (a-hold-is-read-once) has no title, command or refused"


class TestBrief:
    """The design agent's brief's {{BOOM_KITS}} (plan.boom_kits_said, crew.main_tokens; Decision 4, main-level "The
    design agent's brief names the repositories that keep their decisions in Boom"): each kept kit that keeps its
    decisions in Boom, each whose declaration can't be read with why, or none yet; built for the design role alone."""

    def test_brief_names_each_kit_that_keeps_its_decisions_in_boom(self):
        assert plan.boom_kits_said([("sluice", {"name": "sluice"}), ("crew", {}), ("flume", {"name": "flume"})]) == (
            "`sluice` (Boom's repository `sluice`), `flume` (Boom's repository `flume`); every other keeps its decision "
            "records in `docs/adr/`")

    def test_brief_says_none_yet_where_no_kit_declares_itself(self):
        assert plan.boom_kits_said([("crew", {}), ("sluice", {})]) == plan.boom_kits_said([]) == (
            "none yet: no repository of the drive keeps its decisions in Boom yet, so each keeps its decision records in "
            "`docs/adr/`")

    def test_brief_names_a_kit_whose_declaration_cant_be_read_with_why_and_still_builds(self):
        assert plan.boom_kits_said([("flume", {"why": "it holds no key repository, which names the repository as Boom does"}),
                                    ("sluice", {"name": "sluice"})]) == (
            "`sluice` (Boom's repository `sluice`); every other keeps its decision records in `docs/adr/`; read the "
            "declaration yourself, crew could not, of `flume`, whose `.config/boom.toml` crew can't read on its main (it "
            "holds no key repository, which names the repository as Boom does)")
        assert plan.boom_kits_said([("flume", {"why": "on deneb: git can't read refs/heads/main in /w/flume"})]).startswith(
            "none yet; every other keeps its decision records in `docs/adr/`; read the declaration yourself")

    def test_brief_token_is_built_for_the_design_role_alone(self, tmp_path, monkeypatch):
        """teams.10: a token a brief uses has data; only design.md names {{BOOM_KITS}}, so no other role's brief reads
        git for it."""
        import crew
        from test_teams import BOX, HOSTS, STANDING, every, loaded
        part = {"state": "WrenleyGroup/crew-state", "review": {"after_changes": 5, "after_hours": 4}, "runs": STANDING}
        teams = {"version": 6, "hosts": HOSTS, "drives": [
            dict(part, label="wrnl", blueprints=["WrenleyGroup/wrenley-blueprints"], machine=BOX, session="wrnl-3",
                 folder="/box/wrenley", repos=["WrenleyGroup/wrenley-blueprints", "agentplot/sluice"], accounts=every("ia"))]}
        fleet = loaded(tmp_path, monkeypatch, teams)
        monkeypatch.setattr(crew, "this_host", lambda: BOX)
        monkeypatch.setattr(plan, "kits_read", lambda fleet, label, fresh=True: ["agentplot/sluice"])
        asked = []

        def read(fleet, label, kept):
            asked.append((label, [k["name"] for k in kept]))
            return [(k["name"], {"name": k["name"]}) for k in kept]
        monkeypatch.setattr(plan, "boom_kits_read", read)
        for role in ("planner", "main-ops", "operator", "reviewer"):
            assert "BOOM_KITS" not in crew.main_tokens(fleet, crew.drive_of(fleet, "wrnl"), role, "")
        assert asked == []
        tok = crew.main_tokens(fleet, crew.drive_of(fleet, "wrnl"), "design", "")
        assert tok["BOOM_KITS"] == "`sluice` (Boom's repository `sluice`); every other keeps its decision records in `docs/adr/`"
        assert asked == [("wrnl", ["sluice"])]
        roles = pathlib.Path(plan.__file__).resolve().parents[1] / "roles"
        assert [f.stem for f in sorted(roles.glob("*.md")) if "{{BOOM_KITS}}" in f.read_text()] in ([], ["design"])
