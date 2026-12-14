#!/usr/bin/env python3
"""transcript.py: what crew reads of a Claude Code transcript, to check the excerpt a signal quotes and find the one
record that holds it.

Claude Code keeps each session's transcript at ~/.claude*/projects/<folder>/<session id>.jsonl (each account keeps
its own directory, ~/.claude-sub-<name>/), one JSON value per line, in a format it does not document and may change.
crew leans on it as little as it can: it parses each line as JSON and walks every string in it, knowing no field
name. It knows three facts of the format: a top-level type of user marks a record the session received, one of
assistant a record the agent wrote itself, and one of api-request-blob Claude Code's copy of a message it sent the
model, the agent's own among them, read from Claude Code 2.1.303's transcript of session
f965a6bb-1725-4522-8d49-576f4bb1fc50, a chore's verify of 2026-10-20, on deneb on 2026-10-22. When any stops holding, a
grade falls; nothing that is not a paraphrase is refused, and no capture is stopped: when the copy's type changes, a
quote of the agent's own earlier words grades found again.

Who asserted the words is read from the mark crew puts on what it sends; anything unmarked is the user's. The mark
opens what was sent, and that is not always the record's string: where the account's features turn them on, Claude
Code wraps pasted text in tags of its own, <pasted_content id="fad0"> before the paste and </pasted_content id="fad0">
after it, the id four lowercase hex digits, newlines around them, and a pane's send is a paste, so a tell herdr types
reaches the transcript inside them with its mark at the paste's start. So the mark is read at the start of the paste
that holds the words, and of the string only for words outside every paste. Read from Claude Code 2.1.318's
transcripts on deneb of agentplot-operator's session 055802a2 at 2026-11-06T22:55Z and agentplot-planner's fae160b6 at
2026-11-07T04:49Z, each a tell crew signal had read as the user's; flume's agent profile reads the same tags (its
PASTE_TAG, flume record 0016). When the tags change, a pasted tell reads as the user's again.

Claude Code writes a tool call's record only once the tool returns, so the running crew signal is never in the
transcript it reads. What shows crew it is reading the live session is the record before it, the user's message or
the last tool's output, written moments earlier: a transcript whose last record is older than FRESH may be another
session's, such as the one before a /clear, and is not searched.

  verified    the excerpt is in a record the session received; who asserted it is read as far as crew can
  found       it is in the transcript, in a record crew cannot classify
  unverified  crew could not read the transcript, or it is not the live session's, with the reason
  refused     the transcript is the live session's, and the excerpt is nowhere in it but in crew signal commands, in
              what the agent wrote itself, or Claude Code's copies of what it sent the model: a paraphrase

A restart's wait, and a hold's, read the same transcript for the work the agent started in the background and is still
waiting on, with each task's command (Background). They know two more facts of the format, read from Claude Code
2.1.286's transcript of session f9b10eee-83e1-4c51-991f-820f7a2fe367, a coder that ran suites in the background on
2026-10-08: a Bash call run in the background is answered by a record whose toolUseResult holds
"backgroundTaskId": "<id>"; and when that work ends, the session receives a string holding <task-notification> with
<task-id><id></task-id> in it, recorded as a queue-operation and again as an attachment. When these stop holding, a
quiet agent waiting on its own work reads as waiting on nothing; never as finished. Background parses only the lines
holding those words as Claude Code writes them, unescaped, which its answers on the forty largest transcripts on deneb
on 2026-11-19 matched those of a parse of every line.

It reads there too whether the session's turn is over (turn_over), by two facts read from Claude Code 2.1.307's
transcripts of 80 sessions on deneb of 2026-10-22 and 23: every record the model writes, of type assistant, carries
message.stop_reason, tool_use while its turn goes on and end_turn on the message that ends it (237 turns ended so, no
other value seen); and a record of type user follows it only once the session is sent something, its next prompt or a
background task's notice. A record of a subagent's, isSidechain true, is neither. When these stop holding, no turn
reads as over, and a verify whose agent has finished with no report is reported stuck at crew's limit instead.

When crew sends an agent a prompt, a stage's or a greeting, it reads here whether Claude received
it (teams.15). Run on the agent's host, sent there as questions.py is, it answers one JSON object and writes nothing:

  python3 - end <session>                      where the session's transcript ends: {"path": <path>, "size": <bytes>},
                                               {"path": null, "size": 0} when it has none yet, or {"unread": "<what>"}
  python3 - received <session> <offset> <text> whether a complete line past that many bytes is the prompt as Claude
                                               received it: {"received": true|false}, or {"unread": "<what>"}

It knows four more facts of the format, read from Claude Code 2.1.292's transcripts of a construct's session 0bd4a771
of 2026-10-10 and swc-2-conductor's session e78bbab4 of 2026-10-08: a fresh session's transcript does not exist until
its first prompt, its SessionStart hook's record written with the prompt's; a plain prompt is a record of type user
whose message.content is the text as sent, crew's mark included; a slash command is a user record holding
<command-name>/<command></command-name> and <command-args>, the arguments as typed; and a prompt sent while the agent
works is recorded at once as {"type": "queue-operation", "operation": "enqueue", "content": "<text>"}, then as a user
record when Claude submits it. When these stop holding, no prompt reads as received: crew sends each twice and reports
its stage as never started, loudly, never as a stage that began."""

import datetime, json, os, pathlib, re, sys

# A crew signal command line that carries an excerpt, the agent's own or an echo of it: from `crew signal` to the end of
# its line, a backslash-newline running it on, when a word after it starts --excerpt.
COMMAND = re.compile(r"crew signal(?:\\\n|.)*?(?<!\S)--excerpt(?:\\\n|.)*")
TELL = re.compile(r"^\[crew tell from ([^\]\s]+)\]")
# One paste as Claude Code records it, its words the group named words (see the module's opening).
PASTE = re.compile(r'<pasted_content id="(?P<id>[0-9a-f]{4})">(?P<words>.*?)</pasted_content id="(?P=id)">', re.S)
# How a tell's sender ends when it carries the user's word from the board, crew tell --board's <user>@board (record
# 0038 §3): the user's words, which answer nothing.
BOARD = "@board"
ARGS = re.compile(r"<command-args>(.*?)</command-args>", re.S)
FRESH = datetime.timedelta(minutes=15)
# The types of the lines that hold the agent's own writing: its records, and api-request-blob, Claude Code's copy of
# each message it sends the model (2.1.303, session f965a6bb).
WROTE = {"assistant", "api-request-blob"}
NOTICE = "<task-notification>"
TASK_ID = re.compile(r"<task-id>(.*?)</task-id>", re.S)
SESSION = re.compile(r"[A-Za-z0-9._:-]+")
# A prompt that is a slash command: the command, then its arguments.
COMMAND_LINE = re.compile(r"/(\S+)(?:\s+(.*))?", re.S)


def collapse(s):
    """A string with every run of whitespace one space, so a quotation matches across line breaks and indents."""
    return " ".join(s.split())


def find(session):
    """A session's transcript: the first of ~/.claude*/projects/*/<session id>.jsonl, or None."""
    if not session or not SESSION.fullmatch(session):
        return None
    found = sorted(pathlib.Path.home().glob(f".claude*/projects/*/{session}.jsonl"))
    return found[0] if found else None


def searched(s):
    """The pieces of a string the search reads: all of it but the crew signal command lines in it that carry an
    excerpt, whose --excerpt holds the words too. A message or an output that only mentions crew signal is read whole."""
    return COMMAND.split(s)


def strings(v):
    """Every string of a JSON value, keys aside, in the order written."""
    if isinstance(v, str):
        yield v
    elif isinstance(v, (list, dict)):
        for x in v.values() if isinstance(v, dict) else v:
            yield from strings(x)


def stamp(at):
    """A record's timestamp as a UTC time, or None when it has none crew can read."""
    try:
        t = datetime.datetime.fromisoformat(at.replace("Z", "+00:00")) if isinstance(at, str) and at else None
    except ValueError:
        return None
    return (t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)).astimezone(datetime.timezone.utc) if t else None


def last_written(path, found):
    """When the session last wrote its transcript: the time of its last complete line that carries a timestamp, else
    the file's modification time."""
    for _, _, v in reversed(found):
        t = stamp(v.get("timestamp")) if isinstance(v, dict) else None
        if t:
            return t
    return datetime.datetime.fromtimestamp(path.stat().st_mtime, datetime.timezone.utc)


def kind(value):
    """A record's top-level type, or None for a line that has none."""
    return value.get("type") if isinstance(value, dict) else None


class Verdict:
    """What the check found: the grade, its reason when unverified, and for verified and found the source record:
    its line as written, its number, its uuid and time when it has them, who asserted the excerpt, and whether the
    record is the user's word from the board, a tell from <user>@board."""

    def __init__(self, grade, reason=None, raw=None, n=None, value=None, asserted_by="unknown", board=False):
        self.grade, self.reason, self.raw, self.n, self.asserted_by, self.board = (
            grade,
            reason,
            raw,
            n,
            asserted_by,
            board,
        )
        v = value if isinstance(value, dict) else {}
        self.uuid = v["uuid"] if isinstance(v.get("uuid"), str) and v["uuid"] else None
        self.at = v["timestamp"] if isinstance(v.get("timestamp"), str) and v["timestamp"] else None

    def line_hash(self):
        """The source line's sha256, in hex: a record's name where it has no uuid."""
        import hashlib

        return hashlib.sha256(self.raw).hexdigest()


def unverified(reason):
    return Verdict("unverified", reason)


def lines(path, start=0):
    """The transcript's complete lines, as (number, the line's bytes, its JSON value), a trailing partial line left
    out, since Claude Code may be writing it; or the reason it can't be read. With start, only the lines that begin at
    that many bytes in or later, numbered from there."""
    try:
        data = path.read_bytes()
    except OSError as e:
        return f"the transcript {path} can't be read: {e.strerror or e}"
    if start:  # a line that began before start is not read, though it ends after it
        data = data[start:] if data[start - 1 : start] == b"\n" else data[start:].partition(b"\n")[2]
    out = []
    parts = data.split(b"\n")
    for n, raw in enumerate(parts[:-1], 1):  # the last part is empty, or a line not yet finished
        if not raw.strip():
            continue
        try:
            out.append((n, raw, json.loads(raw.decode("utf-8"))))
        except (UnicodeDecodeError, ValueError):
            return "the transcript is not JSON lines"
    return out


def marked(hit, needle):
    """The words a received string's excerpt was sent in, whose start carries crew's mark when crew sent them
    (signals.5): the paste that holds the excerpt, needle being the excerpt with its whitespace collapsed, since each
    paste was sent on its own and a tell typed into a pane is one; else the string itself, the excerpt being in what was
    typed around its pastes."""
    for m in PASTE.finditer(hit):
        if any(needle in collapse(p) for p in searched(m.group("words"))):
            return m.group("words")
    return hit


def asserter(value, hit):
    """Who asserted a received record's excerpt, from the record and the words that hold it (marked): a tool, for a
    record holding a tool_result block; the agent crew tell names, or the user when that names <user>@<host>; crew, for
    crew's own message; otherwise the user."""
    if holds_tool_result(value):
        return "tool"
    text = hit.lstrip()
    m = TELL.match(text)
    if m:
        return "user" if "@" in m.group(1) else f"agent:{m.group(1)}"
    if text.startswith("[crew]"):
        return "crew"
    return "user"


def from_board(hit):
    """Whether the words that hold an excerpt (marked) are a tell from the board, its sender <user>@board."""
    m = TELL.match(hit.lstrip())
    return bool(m) and m.group(1).endswith(BOARD)


def holds_tool_result(v):
    """Whether a JSON value holds a tool_result block anywhere: a record of a tool's output."""
    if isinstance(v, dict):
        return v.get("type") == "tool_result" or any(holds_tool_result(x) for x in v.values())
    if isinstance(v, list):
        return any(holds_tool_result(x) for x in v)
    return False


def check(session, excerpt, skip=(), want=None):
    """Look for the excerpt in the session's transcript, whitespace aside, once it shows it is the live session's: its
    last record written within FRESH. The crew signal command lines that carry an excerpt are crew's commands and their
    echoes, lines of type assistant what the agent wrote and lines of type api-request-blob Claude Code's copies of
    what it sent the model, the agent's own among them, and lines that name a path in skip the writing of the excerpt's
    file: none of them is searched, and the rest of a string that holds such a command line is. The source is the last
    received record that holds the excerpt; with want="user", the last one the user
    asserted, so that a later echo of the user's words in a tool's output or a tell does not hide them, one not from the
    board before one that is, so the same words typed in the pane count however the board's word fell beside them, and
    the last received record only when the user asserted none. Returns a Verdict; refused is one too."""
    if not session:
        return unverified("herdr names no session")
    path = find(session)
    if path is None:
        return unverified(f"no transcript for session {session}")
    found = lines(path)
    if isinstance(found, str):
        return unverified(found)
    try:
        age = datetime.datetime.now(datetime.timezone.utc) - last_written(path, found)
    except OSError as e:
        return unverified(f"the transcript {path} can't be read: {e.strerror or e}")
    if age > FRESH:
        return unverified(
            f"session {session}'s transcript has not been written for {int(age.total_seconds() // 60)} "
            "minutes: crew may be reading another session's"
        )
    needle = collapse(excerpt)
    received = received_user = received_board = other = None
    for n, raw, v in found:
        if kind(v) in WROTE:
            continue
        every = list(strings(v))
        if any(p in s for s in every for p in skip):
            continue
        hits = [s for s in every if any(needle in collapse(p) for p in searched(s))]
        if not hits:
            continue
        if kind(v) == "user":
            said = marked(hits[-1], needle)
            received = (n, raw, v, said)
            if asserter(v, said) == "user":
                if from_board(said):
                    received_board = received
                else:
                    received_user = received
        else:
            other = (n, raw, v, hits)
    if want == "user" and (received_user or received_board):
        received = received_user or received_board
    if received:
        n, raw, v, said = received
        by = asserter(v, said)
        return Verdict("verified", raw=raw, n=n, value=v, asserted_by=by, board=by == "user" and from_board(said))
    if other:
        n, raw, v, _ = other
        return Verdict("found", raw=raw, n=n, value=v)
    return Verdict("refused")


class Background:
    """The background work one session started and has not been told is over, each task with its command, read from
    the session's transcript as Claude Code appends to it, for a wait that looks again and again (host-holds-and-updates
    "A restart's wait reads only what its readiness needs"). A task is a toolUseResult's backgroundTaskId; it is over
    once a string holding <task-notification> names it in <task-id>; its command is the Bash call's whose id its
    tool_result's tool_use_id names, None when crew finds no such call or it ran no command. Each look reads only the
    complete lines written since the last, parses only those holding MARKS, and finds a task's command once, so a look
    at a long session costs a read of what it wrote since."""

    # The bytes a line holds when it starts a background task or tells of one's end. Claude Code writes each line
    # with JSON.stringify, which escapes no letter or dash, so a line whose strings or keys hold either holds it as is.
    MARKS = (b"backgroundTaskId", b"task-notification")

    def __init__(self, path):
        self.path, self.at = path, 0
        self.started = {}  # each task's id, in the order started: the tool_use ids its line's tool_results name
        self.told, self.commands = set(), {}

    def look(self):
        """{each task started and not told over: its command, or None}, in the order started; or why the transcript
        can't be read. A line that holds a mark and is not JSON is read again at every look, so it stays unread."""
        try:
            with open(self.path, "rb") as f:
                if os.fstat(f.fileno()).st_size < self.at:  # written anew, shorter: read from its start
                    self.__init__(self.path)
                f.seek(self.at)
                for raw in f:
                    if not raw.endswith(b"\n"):  # a line Claude Code is still writing
                        break
                    if any(m in raw for m in self.MARKS) and not self.read(raw):
                        return f"the transcript {self.path} is not JSON lines"
                    self.at += len(raw)
        except OSError as e:
            return f"the transcript {self.path} can't be read: {e.strerror or e}"
        pending = [t for t in self.started if t not in self.told]
        unfound = [t for t in pending if t not in self.commands]
        if unfound:
            calls = self.calls({u for t in unfound for u in self.started[t]})
            if isinstance(calls, str):
                return calls
            for t in unfound:
                self.commands[t] = next((calls[u] for u in self.started[t] if u in calls), None)
        return {t: self.commands[t] for t in pending}

    def read(self, raw):
        """A line holding a mark taken in: the task it starts, the tasks it tells are over. False when it is not JSON."""
        try:
            v = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return False
        r = v.get("toolUseResult") if isinstance(v, dict) else None
        tid = r.get("backgroundTaskId") if isinstance(r, dict) else None
        if isinstance(tid, str) and tid and tid not in self.started:
            m = v.get("message")
            content = m.get("content") if isinstance(m, dict) else None
            self.started[tid] = [
                c["tool_use_id"]
                for c in (content if isinstance(content, list) else [])
                if isinstance(c, dict) and c.get("type") == "tool_result" and isinstance(c.get("tool_use_id"), str)
            ]
        for x in strings(v):
            if NOTICE in x:
                self.told.update(TASK_ID.findall(x))
        return True

    def calls(self, ids):
        """The command of each tool call of ids in the lines read so far, by its id, None for one that ran no command,
        the lines that name none of them left unparsed; or why the transcript can't be read."""
        needles = [json.dumps(u).encode() for u in ids]
        out, at = {}, 0
        try:
            with open(self.path, "rb") as f:
                for raw in f:
                    at += len(raw)
                    if at > self.at or len(out) == len(ids):
                        break
                    if not any(n in raw for n in needles):
                        continue
                    try:
                        v = json.loads(raw.decode("utf-8"))
                    except (UnicodeDecodeError, ValueError):
                        continue
                    m = v.get("message") if isinstance(v, dict) else None
                    content = m.get("content") if isinstance(m, dict) else None
                    for c in content if isinstance(content, list) else []:
                        if isinstance(c, dict) and c.get("type") == "tool_use" and c.get("id") in ids:
                            given = c.get("input")
                            command = given.get("command") if isinstance(given, dict) else None
                            out[c["id"]] = command if isinstance(command, str) else None
        except OSError as e:
            return f"the transcript {self.path} can't be read: {e.strerror or e}"
        return out


def unnamed(session):
    """What crew can't read of a session it is not given an id it reads, or None."""
    return None if session and SESSION.fullmatch(session) else f"session id {json.dumps(session)} is not one crew reads"


def end(session):
    """Where a session's transcript ends, noted before crew sends it a prompt: its path and length in bytes, no path
    and 0 when it has none yet, or what could not be read."""
    if unnamed(session):
        return {"unread": unnamed(session)}
    path = find(session)
    if path is None:
        return {"path": None, "size": 0}
    try:
        return {"path": str(path), "size": path.stat().st_size}
    except OSError as e:
        return {"unread": f"the transcript {path} can't be read: {e.strerror or e}"}


def received(session, offset, text):
    """Whether the session received the prompt crew sent as text, in a complete line of its transcript that begins
    offset bytes in or later: a record of type user any of whose strings holds the text, whitespace collapsed; for a
    text that is a slash command, a user record holding <command-name>/<command></command-name> whose <command-args>
    are the text's arguments, whitespace collapsed; or a queue-operation enqueue whose content holds the text. A record
    of type assistant never counts, and a session with no transcript yet has received nothing."""
    if unnamed(session):
        return {"unread": unnamed(session)}
    path = find(session)
    if path is None:
        return {"received": False}
    found = lines(path, offset)
    if isinstance(found, str):
        return {"unread": found}
    needle = collapse(text)
    m = COMMAND_LINE.fullmatch(text.strip())
    name, args = (f"<command-name>/{m.group(1)}</command-name>", collapse(m.group(2) or "")) if m else (None, None)
    for _, _, v in found:
        if kind(v) == "user":
            for s in strings(v):
                if needle in collapse(s):
                    return {"received": True}
                a = ARGS.search(s) if name and s.lstrip().startswith("<command-") and name in s else None
                if a and collapse(a.group(1)) == args:
                    return {"received": True}
        elif (
            kind(v) == "queue-operation"
            and v.get("operation") == "enqueue"
            and isinstance(v.get("content"), str)
            and needle in collapse(v["content"])
        ):
            return {"received": True}
    return {"received": False}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["end"] and len(a) == 2:
        print(json.dumps(end(a[1])))
    elif a[:1] == ["received"] and len(a) == 4 and a[2].isdigit():
        print(json.dumps(received(a[1], int(a[2]), a[3])))
    else:
        sys.exit("usage: transcript.py end <session> | received <session> <offset> <text>")
