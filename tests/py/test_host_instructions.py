"""A standing role gets the host's own steps after its brief (host-configuration; record 0071; design Decision 3):
crew.host_instructions picks the instructions the host's Flume configuration gives the role's kind, crew-<role>, its
kind's over its drive's stream's over every agent's, from the values `flume status --json` gives (flume 0.41.0, each
{key, value, layer}, the value a TOML literal); crew.flume_values reads them, refused where Flume's answer can't be read;
crew.standing_text puts them after the brief."""
import json

import pytest

import crew

KIND = "kinds.crew-planner.agents.instructions"
STREAM = "agents.streams.pat.instructions"
EVERY = "agents.instructions"


def values(**given):
    """flume status --json's values, each key given its TOML literal, as Flume prints a string."""
    keys = {"kind": KIND, "stream": STREAM, "every": EVERY}
    return ([{"key": "host.multiplexer", "value": '"herdr"', "layer": "managed"}]
            + [{"key": keys.get(k, k), "value": json.dumps(v), "layer": "managed"} for k, v in given.items()])


class TestHostInstructions:
    """host-configuration, A standing role's agent gets the host's Flume instructions for its kind."""

    def test_the_kinds_instructions(self):
        """The kind's instructions: crew-planner's, over every agent's."""
        assert crew.host_instructions(values(kind="Edit the flake.", every="Be brief."), "pat", "planner") == "Edit the flake."

    def test_the_streams_alone(self):
        assert crew.host_instructions(values(stream="The pat stream's steps."), "pat", "planner") == "The pat stream's steps."

    def test_every_agents_alone(self):
        """Every agent's instructions: the operator, whose kind names none, gets them."""
        assert crew.host_instructions(values(kind="Planner's.", every="Be brief."), "pat", "operator") == "Be brief."

    def test_the_kind_over_the_stream_over_every_agent(self):
        given = values(kind="K", stream="S", every="E")
        assert crew.host_instructions(given, "pat", "planner") == "K"
        assert crew.host_instructions(given, "pat", "design") == "S"
        assert crew.host_instructions(given, "other", "design") == "E"

    def test_none_given(self):
        """None given: the design agent gets its brief alone."""
        assert crew.host_instructions(values(), "pat", "design") is None
        assert crew.host_instructions([], "pat", "design") is None

    def test_a_value_with_quotes_and_newlines_reads_as_written(self):
        words = 'Change the drives in "~/fleet/flake.nix".\nThen run `nix run .#switch`.\n'
        assert crew.host_instructions(values(kind=words), "pat", "planner") == words
        literal = [{"key": KIND, "value": "'''\nOne.\nTwo.'''", "layer": "local"}]
        assert crew.host_instructions(literal, "pat", "planner") == "One.\nTwo."

    @pytest.mark.parametrize("value", ['"unclosed', "42", "[1, 2]"])
    def test_a_value_that_reads_as_no_string_is_refused_naming_its_key(self, value):
        with pytest.raises(crew.Refusal, match=f"^crew can't read this host's Flume configuration: {KIND} "):
            crew.host_instructions([{"key": KIND, "value": value, "layer": "managed"}], "pat", "planner")

    @pytest.mark.parametrize("answer", ["no json", "{}", '{"status": {"host": {"configuration": {}}}}',
                                        '{"status": {"host": {"configuration": {"values": {}}}}}'])
    def test_an_answer_with_no_values_is_refused(self, answer):
        """host-configuration, A standing role is not started where Flume's configuration cannot be read."""
        with pytest.raises(crew.Refusal, match="^crew can't read this host's Flume configuration: flume status --json gives no "
                                               "status.host.configuration.values"):
            crew.flume_values_of(answer)

    def test_an_answer_gives_its_values(self):
        answer = json.dumps({"status": {"places": [], "host": {"configuration": {"local": {"state": "no-file"}, "values": values(every="E")}}}})
        assert crew.flume_values_of(answer) == values(every="E")


def test_the_instructions_follow_the_brief_after_crews_line():
    assert crew.standing_text("The brief.", None) == "The brief."
    assert crew.standing_text("The brief.", "Edit the flake.") == f"The brief.\n\n{crew.HOST_SAID}\n\nEdit the flake."
