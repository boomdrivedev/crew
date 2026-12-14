"""A repository that keeps its decisions in Boom (main-level "A repository keeps its decisions in Boom once its main
declares it"; crews-design-role-keeps-each-decision-in-boom): its main's .config/boom.toml read as the repository's
name, no file, or why it can't be read (plan.boom_declared)."""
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
