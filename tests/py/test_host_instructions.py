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


GONE = ("flume host answers on no socket at /tmp/flume-501/host-0123456789.sock (No such file or directory (os error 2)); "
        "the host's service manager runs flume host")


class TestFlumeRefusal:
    """Flume's words for a `flume status --json` that failed (crew.flume_refusal_of): its refused answer's reason, on
    standard output with nothing on standard error, as flume 0.41.2 refuses with --json (read on deneb 2026-12-04 with
    no flume host on its socket)."""

    def test_the_refused_answers_reason(self):
        out = json.dumps({"refused": {"refusal": {"reason": GONE}}}) + "\n"
        assert crew.flume_refusal_of(1, out, "") == GONE

    def test_else_the_last_line_said(self):
        assert crew.flume_refusal_of(1, "", "warming up\nflume: config.toml: expected '=' at line 3\n") == \
            "flume: config.toml: expected '=' at line 3"
        assert crew.flume_refusal_of(1, '{"refused": {}}', "") == '{"refused": {}}'

    def test_else_its_exit(self):
        assert crew.flume_refusal_of(101, "", "") == "exit 101"


class TestFlumeBackoff:
    """host-configuration, A standing role is not started where Flume's configuration cannot be read: a start asks
    Flume again on a bounded backoff (crew.flume_pause), as the family tries an unreachable service again, from seconds
    up to its limit and never with no pause."""

    def test_it_doubles_from_seconds(self):
        assert [crew.flume_pause(n, 0.999) for n in range(1, 6)] == [2, 4, 8, 16, 30]

    def test_never_past_the_limit(self):
        assert crew.flume_pause(6, 0.999) == crew.flume_pause(400, 0.999) == crew.FLUME_LIMIT

    def test_its_jitter_takes_up_to_half_the_step(self):
        assert crew.flume_pause(4, 0) == 8 and crew.flume_pause(4, 0.5) == 12
        assert crew.flume_pause(400, 0) == crew.FLUME_LIMIT // 2

    def test_never_with_no_pause(self):
        assert crew.flume_pause(1, 0) == 1


class TestFlumeWaited:
    """host-configuration, Flume does not answer at a role's start: crew.flume_values_waited asks Flume again while it
    gives no answer (crew.FlumeSilent), saying each time Flume's words and when it asks again, and gives its values once
    it answers; an answer crew can't read is refused at once."""

    def waited(self, monkeypatch, capsys, answers):
        naps, left = [], list(answers)

        def read():
            got = left.pop(0)
            if isinstance(got, Exception):
                raise got
            return got
        monkeypatch.setattr(crew, "flume_values", read)
        monkeypatch.setattr(crew, "nap", naps.append)
        try:
            return crew.flume_values_waited("wldn-operator"), naps, capsys.readouterr().err
        finally:
            assert not left, "Flume was asked again after it answered"

    def test_a_restarting_flume_delays_the_start_until_it_answers(self, monkeypatch, capsys):
        silent = crew.FlumeSilent(f"crew can't read this host's Flume configuration: flume status --json: {GONE}")
        slow = crew.FlumeSilent("crew can't read this host's Flume configuration: flume status --json did not answer in "
                                "60 seconds")
        got, naps, said = self.waited(monkeypatch, capsys, [silent, slow, values(every="E")])
        assert got == values(every="E")
        assert len(naps) == 2 and all(1 <= n <= crew.FLUME_LIMIT for n in naps)
        assert said.splitlines() == [crew.flume_waited_said("wldn-operator", silent, naps[0]),
                                     crew.flume_waited_said("wldn-operator", slow, naps[1])]
        assert said.splitlines()[0] == (f"[crew] crew can't read this host's Flume configuration: flume status --json: "
                                        f"{GONE}; crew asks again in {naps[0]} seconds, and starts wldn-operator once "
                                        "Flume answers")

    def test_an_answer_it_cant_read_is_refused_at_once(self, monkeypatch, capsys):
        no_values = crew.Refusal("crew can't read this host's Flume configuration: flume status --json gives no "
                                 "status.host.configuration.values")
        with pytest.raises(crew.Refusal, match="gives no status.host.configuration.values$") as e:
            self.waited(monkeypatch, capsys, [no_values])
        assert not isinstance(e.value, crew.FlumeSilent)


class TestNamingWaits:
    """A start gives its agent its name once it is up (crew.Agents.give_name), looking a minute and then, by
    crew.naming_left, for as long as its crew-role still runs in its pane, as one waiting for Flume does, and a minute
    more once it hands the pane to claude."""

    def test_another_minute_while_its_start_runs(self):
        assert crew.naming_left(True, False) == crew.naming_left(True, True) == crew.NAMING

    def test_a_minute_more_once_its_start_hands_the_pane_to_claude(self):
        assert crew.naming_left(False, True) == crew.NAMING

    def test_none_when_its_start_runs_no_longer(self):
        assert crew.naming_left(False, False) == 0
