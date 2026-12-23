"""cards.py: crew's Pending You cards. The six of crew's own, built from the facts of their events (record 0031, briefs.13):
the proposal's, the batch's, the landing's, the deploy's, the step's and the record's, in the words rule's forms, each
following the card its thing follows when its own owner posted that card, and read by its owner through crew card read
(briefs.16). plan.py's act,
row_card_post, row_card_change and row_card_close, sends them; an agent's own question goes through Pending You's own
tools in its session, and crew's card hook records it.

crew speaks to Pending You as the asking assistant through the fleet's `pendingyou mcp --app claude-code`, a stdio MCP
server that passes each line on to Pending You under the host's sign-in: one JSON-RPC message a line each way, with the
token, its refresh and the MCP session kept inside it. Each crew command opens one session, introduces the agent with
`whoami`, does its act and ends, so a session that failed leaves nothing for the next. A reply is read as Pending You's
own CLI reads it (its dist/bridge.js, 0.28.0): structuredContent, else the first text block that is a JSON object; a
refusal is a result marked isError, whose first text block is Pending You's words.

Everything here but Bridge and the reads named so is a decision: a function of plain facts that starts no process
(code.7)."""

import json, os, re, select, struct, subprocess, time

import picture
from crew import fail
from picture import cut, wrap

BRIDGE = ("pendingyou", "mcp", "--app", "claude-code")
PROTOCOL = "2025-06-18"  # the MCP revision Pending You's CLI opens its sessions with
CALL = 60  # seconds a call waits for its reply: what Claude Code's own transport waited on 2026-10-09
AGENT = "crew"  # the User-Agent a picture is put with (put)
IMAGE_BYTES = 5_000_000  # the most an image put to a card may weigh: "up to 5 MB", Pending You's guide, read 2026-10-23
IMAGE_PIXELS = 8_000_000  # and its most pixels, "and 8 megapixels": a proposal of 20 rows or so is past it
CLOSE = 5  # seconds the bridge is given to end once its input is closed
SIGNED_OUT = -32001  # the bridge's code when this computer has no sign-in, or its sign-in has ended
WORDS = 300  # the most of Pending You's words a refusal carries, as its CLI cuts them
REQUEST_ID = re.compile(r"^req_[A-Za-z0-9-]{1,40}$")
AREA_ID = re.compile(r"^prj_[A-Za-z0-9_-]{1,80}$")
TINTS = ("peri", "sage", "peach", "sun", "lilac", "sky", "mint", "rose")
DAYS = 30  # how far back the run record is read for a key's card, as the card hook reads a close's post


def remote_of(url):
    """A git remote's address as Pending You files an area by it, github.com/<owner>/<repo>, as its CLI's remoteOf
    makes it; None for one that names no repository."""
    plain = re.sub(r"^[a-z][a-z0-9+.-]*://", "", (url or "").strip(), flags=re.I)
    plain = re.sub(r"^[^@/]+@", "", plain)
    plain = re.sub(r"^([^/:]+):\d+/", r"\1/", plain)
    plain = re.sub(r"^([^/:]+):", r"\1/", plain)
    plain = re.sub(r"/{2,}", "/", plain)
    plain = re.sub(r"/+$", "", plain)
    plain = re.sub(r"\.git$", "", plain)
    return plain if re.fullmatch(r"[\w.-]+/[\w./-]+", plain) else None


def kit_of(remote):
    """The kit a remote names, <owner>/<repo>, as an area's key names it."""
    return remote.split("/", 1)[1]


def post_args(card, key, name, machine, cwd, area):
    """post_request's arguments: the agent's card, with crew's key, session and area."""
    return dict(card, idempotencyKey=key, areaId=area, session={"label": name, "machine": machine, "cwd": cwd})


def area_of(matched):
    """The area match_area chose for the card, or None when one is to be made: its first suggestion's, unless its
    decision is create, as Pending You's CLI reads it."""
    suggestions = (
        [s for s in matched.get("suggestions") or [] if isinstance(s, dict)] if isinstance(matched, dict) else []
    )
    top = suggestions[0].get("areaId") if suggestions else None
    if matched.get("decision") != "create" and isinstance(top, str) and AREA_ID.match(top):
        return top
    return None


def create_area_args(remote, label, matched):
    """create_area's arguments for the kit's area: under create-area:<owner>/<kit> (briefs.11), named for the kit, in
    the drive's group, with match_area's proposed tint, and the remote linked so later posts match it."""
    repo = remote.rsplit("/", 1)[1]
    tint = matched.get("proposedTint") if isinstance(matched, dict) else None
    return {
        "idempotencyKey": f"create-area:{kit_of(remote)}",
        "name": repo,
        "description": f"What crew's agents ask about {repo}.",
        "tint": tint if tint in TINTS else "sky",
        "group": label,
        "repo": {"remote": remote},
    }


def reply_object(result):
    """A tool's result as an object: its structuredContent, else its first text block that parses as a JSON object;
    None when it holds neither."""
    if not isinstance(result, dict):
        return None
    if isinstance(result.get("structuredContent"), dict):
        return result["structuredContent"]
    for block in result.get("content") or []:
        if isinstance(block, dict) and isinstance(block.get("text"), str):
            try:
                parsed = json.loads(block["text"])
            except ValueError:
                continue
            if isinstance(parsed, dict):
                return parsed
    return None


def refused_by(result):
    """Pending You's words refusing a call, or None when the result is no refusal."""
    if not isinstance(result, dict) or result.get("isError") is not True:
        return None
    for block in result.get("content") or []:
        if isinstance(block, dict) and isinstance(block.get("text"), str) and block["text"].strip():
            return block["text"].strip()[:WORDS]
    return "Pending You refused it, and said nothing more"


def bridge_said(error):
    """What crew says of the bridge's own error, a JSON-RPC error object: its words up to any `Run:`, since the fleet's
    pendingyou is never run from npm (ADR 0005), and for a missing sign-in, whose it is to redo."""
    code = error.get("code") if isinstance(error, dict) else None
    words = error.get("message") if isinstance(error, dict) and isinstance(error.get("message"), str) else ""
    words = re.split(r"\s+Run:", words, maxsplit=1)[0].strip().rstrip(".")
    if code == SIGNED_OUT:
        return (
            f"this host can't ask through Pending You: {words or 'it is not signed in'}. The user signs it in with "
            "pendingyou-signin"
        )
    return f"crew could not reach Pending You: {words or 'its bridge gave no reason'}"


def card_under(entries, key, by):
    """The card the agent `by` holds under a key: its newest card.post under the key, done and naming a card, that no
    later card.close of that card closes; None when there is none. entries are in the order they were written."""
    held = None
    for e in entries:
        act, card = e.get("Act"), e.get("Card")
        if act == "card.post" and not e.get("Refused") and e.get("Key") == key and e.get("By") == by and card:
            held = card
        elif act == "card.close" and not e.get("Refused") and card == held:
            held = None
    return held


def posted_keys(entries, by):
    """The cards crew raised in the agent `by`'s name and has not closed, each by its card's id to the key it holds it
    under: a card.post done and naming a card that no later card.close of it closes. entries are in written order."""
    held = {}
    for e in entries:
        act, card = e.get("Act"), e.get("Card")
        if act == "card.post" and not e.get("Refused") and e.get("By") == by and card and e.get("Key"):
            held[card] = e["Key"]
        elif act == "card.close" and not e.get("Refused"):
            held.pop(card, None)
    return held


def run_cards(listed):
    """The cards a role's run reads at its start (design Decision 7 of roles-run-as-flume-kinds): those of list_pending's
    reply on the agent's turn, the user having answered, each (its id, its title or None), in the reply's order. Read as
    Pending You's own wake mod reads list_pending (pendingyou 0.39.0, mod/hooks/wake.js handedOf): `requests`, each with
    its card's `id`, `title` and whose `turn` it is; a request of any other shape is left out (read.2)."""
    requests = listed.get("requests") if isinstance(listed, dict) else None
    return (
        [
            (r["id"], r["title"] if isinstance(r.get("title"), str) and r["title"].strip() else None)
            for r in requests
            if isinstance(r, dict)
            and isinstance(r.get("id"), str)
            and REQUEST_ID.match(r["id"])
            and r.get("turn") == "agent"
        ]
        if isinstance(requests, list)
        else []
    )


def pending_turns(listed):
    """Each card list_pending's reply holds in the name asked, by its id, to whose turn it is, read as run_cards reads
    the reply (Pending You's wake mod's reading of list_pending): every card the list holds, not only those on the
    agent's turn, so a card the list no longer holds can be told (design Decision 2 of
    a-wait-on-the-user-is-one-open-card-the-rail-agrees-with); a request of any other shape left out; None when the reply
    holds no list, which says nothing of what is missing from it (read.2)."""
    requests = listed.get("requests") if isinstance(listed, dict) else None
    if not isinstance(requests, list):
        return None
    return {
        r["id"]: r.get("turn")
        for r in requests
        if isinstance(r, dict) and isinstance(r.get("id"), str) and REQUEST_ID.match(r["id"])
    }


def stranded(entries, key, owner, here):
    """The owner's newest card under a key when this host (here) can't reach it: one posted from another host, done and
    naming a card, that no later card.close of it closes, or one whose last close was as lost to its owner, on any
    host; None for a card posted here and still open, which its owner asks Pending You after, one closed any other
    way, a post that names no host, and none. A refused post or close changes nothing, as in card_under. entries are in
    the order they were written."""
    card, host, state = None, None, None
    for e in entries:
        if e.get("Refused") or not e.get("Card"):
            continue
        if e.get("Act") == "card.post" and e.get("Key") == key and e.get("By") == owner:
            card, host, state = e["Card"], e.get("Host"), None
        elif e.get("Act") == "card.close" and e["Card"] == card:
            state = e.get("State") or "closed"
    return card if state == "lost" or (card and state is None and host not in (None, here)) else None


def followed_open(entries, card, by):
    """The key under which the run record still holds open the agent `by`'s card a new post follows: the key of its
    newest card.post of that card, done, that no later card.close of the card closes, a close naming no key among
    them; None when it holds none. entries are in the order they were written."""
    key = None
    for e in entries:
        if e.get("Card") != card or e.get("Refused"):
            continue
        if e.get("Act") == "card.post" and e.get("By") == by:
            key = e.get("Key")
        elif e.get("Act") == "card.close":
            key = None
    return key


HOLDER = re.compile(r"This is (\S+?)'s card\b")  # Pending You's refusal of a card to any name but its holder's


def held_elsewhere(words, owner):
    """Whether Pending You's refusal of a read, change or close made in the name of the card's recorded owner says
    another assistant holds it: "This is <name>'s card", <name> not the owner (design Decision 6 of
    a-wait-on-the-user-is-one-open-card-the-rail-agrees-with), as one drive's batch cards 16 to 31, posted under another
    drive's planner's name, were refused to its own planner on every close from 2026-10-25."""
    m = HOLDER.match(words) if isinstance(words, str) and owner else None
    return bool(m) and m.group(1) != owner


def lost(words, owner=None):
    """Whether Pending You's refusal says the card is lost to its owner: that it no longer finds the card, what a card
    posted under another sign-in reads as to its owner once the host has signed in again (ADR 0005 as amended
    2026-10-11); or, given the owner the refused call was made in the name of, that another assistant holds it
    (held_elsewhere). crew's own asks in its own name, which Pending You refuses as the holder's card by design, give
    no owner."""
    return isinstance(words, str) and (words.lower().startswith("not found") or held_elsewhere(words, owner))


def lost_said(key, card, words):
    """The refusal of a read of a lost card: the card is still the user's to see, but no longer its owner's to reach. A
    row's card, while its row still waits, the rail's next read posts again under the key, the summary saying the older
    copy is dead; a question its asker asks again, if it still matters. A card held in another assistant's name is said
    so, naming that assistant."""
    again = (
        "While the row still waits, the rail's next read posts it again under its key, its summary saying an older "
        "copy is dead and to dismiss it in the app"
        if row_object(key)
        else "Ask it again if it still matters, saying in it that an older copy is dead and to dismiss it in the app"
    )
    m = HOLDER.match(words) if isinstance(words, str) else None
    how = (
        f"Pending You holds it in {m.group(1)}'s name, not its owner's"
        if m
        else "it was posted under another sign-in than this host's"
    )
    return (
        f'card {card} under {key} is lost to its owner (Pending You: "{words}"): {how}, and the user may still '
        f"see it and answer it, to nobody. {again}"
    )


# A name crew raises its own cards in: a drive's planner, main-level ops or design agent (plan.row_owner, the
# design agent's records), its label read up to the last dash before the role.
ROLE_NAME = re.compile(r"([a-z0-9][a-z0-9-]*)-(planner|ops|design)")


def role_left(owner, labels):
    """Whether a card's owner is a role that left the fleet: a name crew raises its cards in (ROLE_NAME) whose label no
    drive of the teams file has now (labels), its drive removed or its label changed, which is a drive
    removed and another added, since a drive is never renamed (record 0055, rejected; record 0058's decision 6 and
    plan.22, proposed). Any other name, a conductor's, an asker's of its own or the user's, is no drive's role and
    is not judged here; nothing maps a former name."""
    m = ROLE_NAME.fullmatch(owner or "")
    return bool(m) and m.group(1) not in labels


def left_said(owner, key, stands=False):
    """The words a card whose owner left the fleet (role_left) is withdrawn with: that an answer on it reaches nobody,
    and how whoever holds the work now raises it again, by the key's kind, naming no drive, since crew takes none
    as another's successor; a deploy whose word stands (stands, ops.word_stands) goes on, its word read by its
    environment and not its card."""
    kind, _, rest = (key or "").partition("/")
    parts = rest.split("/")
    again = {
        "deploy": (
            f"Your word on {parts[0]}'s deploy stands, and the deploy goes on."
            if stands
            else f"The deploy is offered again in the name of the ops of the drive that holds {parts[0]} now."
        ),
        "op": f"The step on {parts[0]} is recorded again by the drive that holds it now, its card in its ops's name.",
        "land": "Its landings are carded by the ops of the drive that holds them now.",
        "proposal": f"Proposal {parts[0]} is carded by the planner of the drive that holds it now.",
        "batch": f"Batch {parts[0]} is carded by the planner of the drive that holds it now.",
        "record": (
            f"Record {parts[1] if len(parts) > 1 else ''} of {parts[0]} is carded again with crew record by the design "
            "agent of the drive that holds it now."
        ),
        "claims": "Boom's waiting batches are carded again with crew claims by the design agent of the drive that holds them now.",
    }.get(kind, "Whoever holds its work now asks it again.")
    return f"{owner} left the fleet, so an answer here reaches nobody. {again}"


def version_of(got, card):
    """A card's version, as get_request gives it; refused when it gives none, since a change or an ack needs it."""
    v = got.get("version") if isinstance(got, dict) else None
    isinstance(v, int) and not isinstance(v, bool) or fail(
        f"Pending You gave no version for {card}, so crew can't change it"
    )
    return v


def request_id(got, tool):
    """The card's id in a reply, refused as unread when it is missing or not a card's."""
    card = got.get("requestId") if isinstance(got, dict) else None
    isinstance(card, str) and REQUEST_ID.match(card) or fail(
        f"Pending You's answer to {tool} names no card: crew can't tell what it did"
    )
    return card


def text_of(v):
    """A field's words, or None for anything else: a note may come as words or as an object holding them."""
    if isinstance(v, dict):
        v = v.get("text")
    return v.strip() if isinstance(v, str) and v.strip() else None


def answer_lines(key, card, got):
    """What `crew card read` prints of a card get_request gave: its status and whose turn it is, then, on the agent's
    turn, the answer and the user's words, and every message after; what the reply leaves out is left out."""
    status, turn = got.get("status"), got.get("turn")
    head = f"card {key}: {card}"
    if isinstance(status, str):
        head += f", {status}"
    if turn == "agent":
        head += ", your turn: the user has answered"
    elif turn == "you":
        head += ", waiting on the user"
    lines = [head]
    answer = got.get("answer") if turn == "agent" and isinstance(got.get("answer"), dict) else {}
    picked = [c for c in answer.get("choiceIds") or [] if isinstance(c, str)]
    if picked:
        lines.append(f"  picked: {', '.join(picked)}")
    if isinstance(answer.get("approved"), bool):
        lines.append(f"  approved: {'yes' if answer['approved'] else 'no'}")
    for q, a in (answer.get("answers") or {}).items() if isinstance(answer.get("answers"), dict) else []:
        said = (
            a
            if isinstance(a, str)
            else ", ".join(c for c in a.get("choiceIds") or [] if isinstance(c, str))
            if isinstance(a, dict)
            else ""
        )
        if isinstance(a, dict) and isinstance(a.get("approved"), bool):
            said = "approved" if a["approved"] else "declined"
        if said:
            lines.append(f"  {q}: {said}")
    if answer.get("done") is True:
        lines.append("  done")
    if isinstance(answer.get("failedStep"), int):
        lines.append(f"  step {answer['failedStep']} did not work")
    if answer.get("handled") is True:
        lines.append("  the user will handle it themselves")
    for label, v in (("words", answer.get("text")), ("note", answer.get("note"))):
        if text_of(v):
            lines.append(f"  {label}: {text_of(v)}")
    for m in got.get("messages") or []:
        said = text_of(m.get("body")) or text_of(m.get("text")) if isinstance(m, dict) else None
        if said:
            who = m.get("from") or m.get("by")
            lines.append(f"  {who if isinstance(who, str) else 'message'}: {said}")
    if isinstance(got.get("url"), str):
        lines.append(f"  {got['url']}")
    return lines


BOX = re.compile(r"^(?:land|add):([a-z0-9][a-z0-9-]*)$")  # a box crew minted, named by the bolt or unit it names


def answer_said(got, offered=()):
    """What the user answered on a card, in crew's own words made from names alone, as a card's close keeps it for the
    card that follows (rail-cards "An answered card's close records what the user answered from names alone"; record.3): from get_request's
    reply, read as answer_lines reads it, off the user's turn: approved or declined; the boxes they ticked, each of
    crew's named by the bolt or unit it names (land:<bolt>, add:<unit>), and those of offered, the ids the card
    offered, they left; a lone unit's unticked as left it out, and any other option picked as it is; done, a failed
    step, or that they will handle it themselves; and "with a note" when they wrote one, never its words. None when
    the reply holds no answer."""
    answer = got.get("answer") if isinstance(got, dict) and got.get("turn") != "you" else None
    if not isinstance(answer, dict):
        return None
    said, picked, lists = [], [], isinstance(answer.get("choiceIds"), list)
    wrote = bool(text_of(answer.get("note")) or text_of(answer.get("text")))
    if isinstance(answer.get("approved"), bool):
        said.append("approved" if answer["approved"] else "declined")
    picked += [c for c in answer.get("choiceIds") or [] if isinstance(c, str)]
    for a in (answer.get("answers") or {}).values() if isinstance(answer.get("answers"), dict) else []:
        if isinstance(a, dict):
            lists = lists or isinstance(a.get("choiceIds"), list)
            picked += [c for c in a.get("choiceIds") or [] if isinstance(c, str)]
            if isinstance(a.get("approved"), bool) and ("approved" if a["approved"] else "declined") not in said:
                said.append("approved" if a["approved"] else "declined")
        wrote = wrote or bool(text_of(a))
    ticked = [BOX.match(c).group(1) for c in picked if BOX.match(c)]
    boxes = [BOX.match(c).group(1) for c in offered if BOX.match(c)]
    if ticked or lists and not [c for c in picked if not BOX.match(c)]:
        left = [b for b in boxes if b not in ticked]
        said.append(f"ticked {joined(ticked) if ticked else 'none'}" + (f", left {joined(left)}" if left else ""))
    said += ["left it out" if c == "unticked" else f"picked {c}" for c in picked if not BOX.match(c)]
    if answer.get("done") is True:
        said.append("done")
    if isinstance(answer.get("failedStep"), int) and not isinstance(answer.get("failedStep"), bool):
        said.append(f"said step {answer['failedStep']} did not work")
    if answer.get("handled") is True:
        said.append("said you will handle it yourself")
    if not said:
        return "answered with a note" if wrote else None
    return ", ".join(said) + (", with a note" if wrote else "")


# ------------------------------------------------------------------------------- a proposal's change, drawn

TEXT, SAYS = 40, 33  # the card's text, monospace lines of at most forty characters; what a block says, indented seven
COUNTS = (("dropped", "dropped"), ("amended", "amended"), ("new", "new"), ("moved", "moved"), ("split", "amended"))
CAPTION = "Struck and dashed: dropped, with its reason. Gold: amended, old intent struck above the new. Mint: new."


def plural(k, word):
    return f"{k} {word}" + ("" if k == 1 else "s")


def joined(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def by_words(text, width):
    """text cut by whole words to at most width characters, ending with … when it was cut."""
    text = " ".join(text.split())
    if len(text) <= width:
        return text
    head = text[: width - 1]
    return (head.rsplit(" ", 1)[0] if " " in head else head).rstrip(" ,;:") + "…"


def new_units(argvs):
    """The units and chores a proposal makes new to a bolt, in its order and once each: every one a `unit add` or
    `chore add` names, to a bolt or to the queue, which is the first the user hears of it, and every one a `unit move`
    or `chore move` puts into a bolt. Each is the user's to keep or leave out, row by row (plan.3, signals.7)."""
    return list(
        dict.fromkeys(
            a.unit
            for a in argvs
            if a.cmd in ("unit", "chore") and (a.sub == "add" or (a.sub == "move" and a.bolt != "queue"))
        )
    )


def new_row_words(kind, unit, bolt, repo, came_from, running, starts, after):
    """What a proposal's card says of one unit or chore it makes new, from plain facts (plan-proposals "Each new unit's
    choice says what happens to it" and "Leaving a new unit out says where it stays"): kind, add or move, a chore's
    command the unit's; the bolt it goes into, None for its queue; repo, the queue's repository, for an add to a queue
    or a move from one; came_from, the bolt a move leaves, None for its queue; running, whether its bolt is started at
    the tip; starts, whether the proposal starts it; after, the units it comes after once applied. {go, went, leave,
    left}: the label for going ahead and the sentence of what then happens, the label for leaving it out and the clause
    of what then happens, lower-case to follow "Left out, ". went never names where a move comes from, which left
    names, so a box's two outcomes fit one consequence."""
    moved = kind == "move"
    if bolt is None:
        go, went = f"Queue {unit} for later", f"It waits in the {repo} queue until a bolt takes it."
    else:
        joins = f"It moves into bolt {bolt}" if moved else f"It joins bolt {bolt}"
        if running or starts:
            which = "which is running" if running else "which this change starts"
            if after:
                go = f"Start {unit} after the work it needs"
                went = f"{joins}, {which}, and is built once {joined(list(after))} {'has' if len(after) == 1 else 'have'} landed on it."
            else:
                go, went = f"Start {unit} now", f"{joins}, {which}, and is built now."
        else:
            go = f"Move {unit} in for later" if moved else f"Add {unit} for later"
            went = f"{joins}, which has not started, and is built once {bolt} starts."
    if not moved:
        leave, left = f"Leave {unit} out", "it is not added to the plan."
    else:
        leave = f"Leave {unit} out for now"
        left = f"it stays in the {repo} queue." if came_from is None else f"it stays in bolt {came_from}."
    return {"go": go, "went": went, "leave": leave, "left": left}


def chore_words(words):
    """A chore's words as a proposal's card says them beside its name, where a unit's intent goes: marked a chore's."""
    return f"Chore: {words}" if words else words


def put_back(now, was):
    """The units a group holds once approved, each it held before and no longer does put back where it stood: after
    the unit it followed, or first."""
    out = list(now)
    for i, u in enumerate(was):
        if u not in out:
            prev = next((was[j] for j in range(i - 1, -1, -1) if was[j] in out), None)
            out.insert(out.index(prev) + 1 if prev else 0, u)
    return out


def block(head, name, says):
    """One change in the card's text: its heading padded to seven and the unit or bolt, a heading longer than six on
    its own line with the name under it, then what it says, indented seven."""
    names = wrap(name, SAYS)
    if len(head) > 6:
        return [head] + ["       " + x for x in names] + ["       " + x for x in says]
    return [f"{head:<7}{names[0]}"] + ["       " + x for x in names[1:] + says]


def renamed_drawn(a, before, kits, repo, where, renamed):
    """A repository's rename as a proposal's card draws it (Decision 7 of a-repository-is-renamed-by-one-explicit-command;
    plan-proposals "A kit's rename is drawn on a proposal's card as a block of its own"): its RENAME KIT block, the old name and the new, saying the
    repository's work is finished and its launches, landings and decision-record sources are renamed. A rename stands
    with no bolt or unit of the repository (plan.22), so it names none and returns no section, the picture drawing
    nothing for it; it makes nothing new, so it asks no question of its own. Called as drawn calls every command, with
    what the card has read of the plan so far (kits, repo, where, renamed), none of which it changes."""
    says = ["its work is finished; its launches, landings and record sources are renamed"]
    return [], block("RENAME KIT", f"{a.old} → {a.new}", [x for l in says for x in wrap(l, SAYS)])


STAYS = "stays unlanded until you say to land it"  # what a proposal's card says of a bolt its command marks to stay (record 0067)


def stays_of(a):
    """Whether a proposal's command, parsed, marks its bolt to stay: a bolt new or bolt start holding --stays (record
    0067; plan-proposals "A bolt planned to stay")."""
    return (a.cmd, a.sub) in (("bolt", "new"), ("bolt", "start")) and bool(getattr(a, "stays", False))


def drawn(before, after, argvs):
    """A proposal's change, from the plan at the tip, the plan its commands leave and its commands, parsed: each bolt
    they touch and each kit's queue a unit goes to, before and after, as the picture's sections; the change as the
    card's text, lines of at most forty characters, a change drawn in no section, a repository's rename, after the
    sections; the counts; what the card says of each unit, its intent, why it is dropped, the intent an amendment
    replaces, the bolt a unit moved in comes from, the parts of a split; and each rename, (old, new). A function of
    those facts alone, no kit read (plan.12), shared by every proposal card crew builds."""
    where = {u.name(): u.get("Bolt") for u in before.work()}
    repo = {u.name(): u.get("Repo") for u in before.work()}
    # A chore's words are said as its intent, marked as a chore's, on the picture and in its option (plan.11).
    intent = {
        u.name(): chore_words(u.get("Intent")) if u.get("Kind") == "chore" else u.get("Intent") for u in before.work()
    }
    kits = {b.name(): b.get("Repo") for b in before.bolts()}
    goals = {b.name(): b.get("Goal") for b in before.bolts()}
    dropped, out, came_from, amended, split, parts, ordered, queued = {}, {}, {}, {}, {}, {}, set(), set()
    counts, bolt_moves, touched, order, blocks, renamed = dict.fromkeys(dict(COUNTS), 0), {}, set(), [], [], {}

    def group(u):
        return ("bolt", where[u]) if where.get(u) else ("queue", repo[u])

    for a in argvs:
        key = ("unit" if a.cmd == "chore" else a.cmd, a.sub)  # a chore's command draws as the unit's
        if a.cmd in ("unit", "chore"):
            touched.add(a.unit)
        if key == ("bolt", "new"):
            kits[a.bolt], goals[a.bolt] = a.repo, a.goal
            secs, b = (
                [("bolt", a.bolt)],
                block("NEW BOLT", a.bolt, wrap(a.goal, SAYS, 3) + (wrap(STAYS, SAYS) if stays_of(a) else [])),
            )
        elif key == ("bolt", "start"):
            secs, b = (
                [("bolt", a.bolt)],
                block(
                    "START",
                    a.bolt,
                    wrap("its work launched through Flume", SAYS) + (wrap(STAYS, SAYS) if stays_of(a) else []),
                ),
            )
        elif key == ("bolt", "unstay"):
            secs, b = (
                [("bolt", a.bolt)],
                block("UNSTAY", a.bolt, wrap("its mark to stay lifted: it lands on its next proof", SAYS)),
            )
        elif key == ("bolt", "order"):
            counts["moved"] += 1
            bolt_moves[a.bolt] = bolt_moves.get(a.bolt, 0) + 1
            secs, b = (
                [("bolt", a.bolt)],
                block(
                    "ORDER BOLT",
                    a.bolt,
                    wrap(f"before {a.before}" if a.before else "first" if a.first else "last", SAYS),
                ),
            )
        elif key == ("bolt", "drop"):
            units = [u for u, x in where.items() if x == a.bolt]
            secs = [("bolt", a.bolt)] + ([("queue", kits[a.bolt])] if a.requeue and units else [])
            for u in units:
                touched.add(u)
                if a.requeue:
                    out[u], where[u] = "to the queue", None
                    queued.add(u)
                    counts["moved"] += 1
                else:
                    dropped[u] = a.reason
                    counts["dropped"] += 1
            b = block("DROP BOLT", a.bolt, wrap(a.reason, SAYS, 3) + (["its units to the queue"] if a.requeue else []))
        elif key == ("unit", "add"):
            where[a.unit], repo[a.unit] = a.bolt, a.repo or kits.get(a.bolt)
            intent[a.unit] = chore_words(a.intent) if a.cmd == "chore" else a.intent
            counts["new"] += 1
            secs, b = [group(a.unit)], block("CHORE" if a.cmd == "chore" else "ADD", a.unit, wrap(a.intent, SAYS, 2))
        elif key == ("unit", "move"):
            src, to = where.get(a.unit), None if a.bolt == "queue" else a.bolt
            secs = ([("bolt", src)] if src else []) + [("bolt", to) if to else ("queue", repo[a.unit])]
            if src:
                out[a.unit] = f"to {to}" if to else "to the queue"
                counts["moved"] += 1
            if to:
                came_from.setdefault(a.unit, src)
                counts["new"] += 1
            else:
                queued.add(a.unit)
            where[a.unit] = to
            b = block("MOVE", a.unit, wrap(f"from {src or 'the queue'} to {to or 'the queue'}", SAYS))
        elif key == ("unit", "split"):
            counts["split"] += 1
            split.setdefault(a.unit, intent[a.unit])
            intent[a.unit] = a.intent
            for m, i in a.into:
                parts[m], where[m], repo[m], intent[m] = a.unit, where[a.unit], repo[a.unit], i
                touched.add(m)
            secs, b = (
                [group(a.unit)],
                block(
                    "SPLIT",
                    a.unit,
                    wrap(a.intent, SAYS, 2)
                    + list(dict.fromkeys(x for m, _ in a.into for x in wrap(f"into {m}", SAYS))),
                ),
            )
        elif key == ("unit", "amend"):
            counts["amended"] += 1
            amended.setdefault(a.unit, intent[a.unit])
            intent[a.unit] = a.intent
            secs, b = [group(a.unit)], block("AMEND", a.unit, wrap(a.intent, SAYS, 3))
        elif key == ("kit", "rename"):
            secs, b = renamed_drawn(a, before, kits, repo, where, renamed)
        elif key in (("unit", "order"), ("unit", "after")):
            counts["moved"] += 1
            ordered.add(a.unit)
            said = (
                ("after " + ", ".join(a.deps) if a.deps else "after nothing")
                if a.sub == "after"
                else f"before {a.before}"
                if a.before
                else "first"
                if a.first
                else "last"
            )
            secs, b = [group(a.unit)], block(a.sub.upper(), a.unit, wrap(said, SAYS))
        else:  # unit drop
            counts["dropped"] += 1
            dropped[a.unit] = a.reason
            secs, b = [group(a.unit)], block("DROP", a.unit, wrap(a.reason, SAYS, 3))
        order += [s for s in secs if s not in order]
        blocks.append((secs[0] if secs else None, b))

    sections, lines = [], []
    for kind, name in order:
        if kind == "bolt":
            was = [u.name() for u in before.work_of(name)] if before.bolt(name) else []
            now = numbered = [u.name() for u in after.work_of(name)] if after.bolt(name) else []
            heading = name
            said = (
                f"a new bolt → {len(now)}"
                if not before.bolt(name)
                else f"{plural(len(was), 'unit')} → " + (str(len(now)) if after.bolt(name) else "dropped")
            )
            line = (
                f"A new bolt; {plural(len(now), 'unit')} once approved"
                if not before.bolt(name)
                else f"{plural(len(was), 'unit')} now; "
                + (f"{len(now)} once approved" if after.bolt(name) else "dropped once approved")
            )
        else:
            moved_in = (renamed.get((kind, name)) or (None, None, []))[2]
            was_all, numbered = [u.name() for u in before.queue(name)] + moved_in, [u.name() for u in after.queue(name)]
            was, now = (
                [u for u in was_all if u in touched | set(moved_in)],
                [u for u in numbered if u in touched | set(moved_in)],
            )
            heading, said = f"the {name} queue", f"{len(was_all)} queued → {len(numbered)}"
            line = f"{len(was_all)} queued now; {len(numbered)} once approved"
        if (kind, name) in renamed:
            line = f"In {renamed[(kind, name)][1]}, renamed from {renamed[(kind, name)][0]}. {line}"
        rows = []
        for u in put_back(now, was):
            r = {"n": str(numbered.index(u) + 1) if u in now else "–", "name": u, "tag": None, "intent": intent.get(u)}
            if u not in now and u in dropped:
                r.update(tag="drop", under=f"Why: {dropped[u]}", struck=True, outline="dashed", colour="dropped")
            elif u not in now:
                r.update(tag="out", under=out.get(u, ""), struck=True, outline="dashed", colour="moved")
            elif u not in was and u in parts:
                r.update(tag="split", colour="amended", mark="+")
            elif u not in was and kind == "queue" and u in queued:
                r.update(tag="moved", colour="moved", mark="↕")
            elif u not in was:
                r.update(tag="new", outline="solid", colour="new", mark="+")
            elif u in amended or u in split:
                r.update(
                    tag="amend" if u in amended else "split",
                    old=amended.get(u, split.get(u)),
                    colour="amended",
                    mark="~",
                )
            elif u in ordered:
                r.update(tag="moved", colour="moved", mark="↕")
            rows.append(r)
        tags = [r["tag"] for r in rows]
        mine = {
            "dropped": tags.count("drop"),
            "amended": tags.count("amend"),
            "new": tags.count("new"),
            "moved": tags.count("moved") + tags.count("out") + bolt_moves.get(name, 0) * (kind == "bolt"),
            "split": sum(1 for r in rows if r["tag"] == "split" and r["name"] not in parts),
        }
        sections.append(
            {
                "kind": kind,
                "name": name,
                "heading": heading,
                "said": said,
                "line": line,
                "rows": rows,
                "counts": [(f"{mine[c]} {c}", colour) for c, colour in COUNTS if mine[c]],
            }
        )
        lines += ([""] if lines else []) + wrap(heading, TEXT) + [said, ""]
        for sec, b in blocks:
            if sec == (kind, name):
                lines += b + [""]
        lines.append("ONCE APPROVED")
        for r in rows:
            if r["n"] != "–":
                first, *rest = wrap(r["name"], TEXT - 5)
                lines += [f"{r['n']:>2} {r.get('mark', ' ')} {first}"] + ["     " + x for x in rest]
        if kind == "bolt" and not after.bolt(name):
            lines.append("   the bolt is dropped")
    for sec, b in blocks:  # a change drawn in no section, a repository's rename, after them all
        if sec is None:
            lines += ([""] if lines else []) + b
    renames = [(a.old, a.new) for a in argvs if (a.cmd, a.sub) == ("kit", "rename")]

    return {
        "sections": sections,
        "lines": lines,
        "counts": counts,
        "intent": intent,
        "dropped": dropped,
        "amended": amended,
        "came_from": came_from,
        "parts": parts,
        "goals": goals,
        "renames": renames,
    }


# --------------------------------------------------------------------------------- the words rule (briefs.13)

TITLE, SUMMARY, DETAIL, LABEL = (
    140,
    400,
    200,
    80,
)  # Pending You's budgets: a title, a summary, a detail, consequence or rationale, an option's label
STEP = 299  # an action step's words: post_request's refusal "Keep each step’s words under 300 characters." (deneb, 2026-11-06); its schema states none
ABOUT, NOTE = 120, 120  # a card's about title, when it asks questions; update_request's changeNote
OUTCOME = 200  # Pending You's budget for a close's words: ack_answer's outcome and cancel_request's reason
ARTIFACTS = 8  # Pending You's most artifacts on a card: post_request's artifacts maxItems (read 2026-10-19)
LINE = 40  # the most characters a line of a list on a card's face holds: the phone shows it in monospace
CARD_NEW = 15  # the most units new to a bolt a proposal's card takes as boxes; more link its reading session (briefs.9)
BOXES = 5  # Pending You's most options in a list, a card's or a question's: post_request's and update_request's options
# (tools/list, pendingyou 0.41.0, read 2026-11-12); a card holds four questions, so a proposal's CARD_NEW fit in three
SENTENCE = re.compile(r"(?<=[.!?…])\s+(?=\S)")
MARKS = re.compile(r"\*\*|__|`")


def prose(text, budget=SUMMARY):
    """A document's own words as prose the phone wraps (briefs.13): its paragraphs kept, each run of spaces one, the
    Markdown marks a reader would see as marks left out, and cut at whole sentences to budget; a first sentence longer
    than the budget is cut at whole words, ending with …."""
    out = ""
    for p in re.split(r"\n\s*\n", text or ""):
        p = " ".join(MARKS.sub("", re.sub(r"^#+\s+", "", p.strip(), flags=re.M)).split())
        for i, s in enumerate(SENTENCE.split(p) if p else []):
            more = out + (" " if i else "\n\n" if out else "") + s
            if len(more) > budget:
                return out or by_words(s, budget)
            out = more
    return out


def lines_of(things, width=LINE):
    """A list the user scans as lines of at most width characters, one thing a line: a thing longer than a line
    wrapped at its words, and a name at its hyphens, its later lines indented two; a thing given as a tuple, its line
    and what is said under it, each line under it indented three."""
    out = []
    for t in things:
        head, *under = (t,) if isinstance(t, str) else t
        if len(head) <= width:
            out.append(head)
        else:
            first, *rest = wrap(head, width - 2)
            out += [first] + ["  " + x for x in rest]
        out += ["   " + x for u in under for x in wrap(u, width - 3)]
    return out


def text_list(title, ref, things):
    """A list the user scans, as a text artifact on the card's face, one thing a line (briefs.13)."""
    return {"kind": "code", "lang": "text", "title": title, "ref": ref, "lines": lines_of(things)}


def markdown(title, ref, text):
    """A document's substance as inline Markdown, an artifact of kind code with lang markdown and the text as its
    lines: the one form Pending You renders."""
    return {"kind": "code", "lang": "markdown", "title": title, "ref": ref, "lines": text.rstrip("\n").split("\n")}


def link(title, url):
    """A link as a url artifact."""
    return {"kind": "url", "title": title, "ref": url}


def context(background="", links=()):
    """A card's details: what the user reads only when its face is not enough, and its links as (label, url)."""
    return {
        "background": background,
        "trace": [],
        "filesTouched": [],
        "tried": [],
        "links": [{"label": label, "url": url} for label, url in links],
    }


def unfit(png):
    """Why a card's PNG is past what Pending You takes for an image put to a card, in the words its card says; None
    when it fits."""
    w, h = struct.unpack(">II", png[16:24])
    if w * h > IMAGE_PIXELS:
        return f"at {w} by {h} pixels it is past the {IMAGE_PIXELS // 10**6} megapixels Pending You takes for an image"
    if len(png) > IMAGE_BYTES:
        return f"at {len(png) / 10**6:.1f} MB it is past the {IMAGE_BYTES // 10**6} MB Pending You takes for an image"
    return None


def built(
    key,
    title,
    summary,
    background="",
    links=(),
    artifacts=(),
    follows=None,
    urgency="today",
    picture=None,
    head=None,
    **form,
):
    """A card of crew's as a builder hands it to the act: its row's key, post_request's arguments but the area and the
    session, which the act sets, the picture's PNG when it has one, and the head it asks about, a landing's or a
    deploy's, which the act records with each post and change of it (head_anew). Its title cut to Pending You's
    budget, its summary prose cut at whole sentences, never blocking, following the card its thing follows. A picture
    past what Pending You takes (unfit) is left off with the artifact it was to be put to, and why said once, at the
    end of its background."""
    why = unfit(picture) if picture else None
    if why:
        artifacts, picture = [a for a in artifacts if not a.get("upload")], None
        background = "\n\n".join(x for x in (background, f"Its picture is left off the card: {why}.") if x)
    card = {
        "title": cut(title, TITLE),
        "summary": prose(summary),
        "context": context(background, links),
        "blocking": False,
        "urgency": urgency,
        **form,
    }
    if artifacts:
        card["artifacts"] = list(artifacts)
    if follows:
        card["follows"] = follows
    return dict({"key": key, "card": card, "picture": picture}, **({"head": head} if head else {}))


def high(action):
    """The approve block of a card that is not undone, a landing's or a deploy's: risk high, with why, so it is
    approved only by holding the button in the app, never with a key in Herdr's popup, and never highStakes, which
    Pending You refuses on an approval."""
    return {"action": action, "risk": "high", "reversible": False, "because": "irreversible"}


# ---------------------------------------------------------------------------------------- the six builders


def preview_said(p):
    """What a landing card says of a preview of the bolt's head (rail-cards, record 0043; Decision 4 of
    a-cards-preview-is-asked-of-the-runner): the paragraph its details hold after the reading's, and the addresses it
    lists, [(label, address)] in the order sluice gives them. p is what brings one up, {branch, head, state: "ask"},
    which says to write on the card to bring it up, and that it is not held while the card waits, with released, the
    revision of one put away before, as the head moved or not; or the runner's report of crew's ask of it
    (runner.preview_report): asked of the runner on its host and not there yet, {head, host, state: "asked"}; waiting
    for room there, {head, host, state: "held"}; as sluice named it, {head, name, addresses, state}, waiting, starting or
    up; or not there, failed as sluice lists it, refused in the runner's or sluice's words, no longer listed, or crew
    unable to read it ({head, why}, or state unread); None says nothing. One that waits or starts lists its addresses
    for once it is up, one up lists them as up, each saying it lands nothing and how to put it away; every other one
    says that nothing waits on it, and lists none."""
    if not p:
        return "", []
    h, host, state = p["head"][:7], p.get("host"), p.get("state")
    was = p.get("released")
    gone = (
        f" Its preview of {was[:7]} was released as the head moved."
        if was and was != p["head"]
        else f" Its preview of {h} was put away."
        if was
        else ""
    )
    if state == "ask":
        return (
            f"Try it running from {p['branch']} at {h}: write on this card to bring it up, and that you are done to "
            f"put it away. It is not held while the card waits.{gone}\n\n"
        ), []
    if state == "asked":
        return (
            f"A preview of {h} is asked of the runner on {host}, which brings it up at its next pass; it is not there "
            "yet. Nothing waits on it.\n\n"
        ), []
    if state == "held":
        return (
            f"A preview of {h} waits for room on {host}; its runner asks for it again at its next pass. Nothing waits "
            "on it.\n\n"
        ), []
    if state in ("waiting", "starting", "up"):
        shown = list(p["addresses"].items())
        where = (
            f"a preview of {h}, up at these addresses"
            if state == "up"
            else (f"a preview of {h} sluice brings up, at these addresses once it is up")
        )
        return (
            f"Try it running: {where}. It lands nothing; approving this card is the word to land. Write on this card "
            "that you are done with it to put it away.\n" + "".join(f"{label}: {url}\n" for label, url in shown) + "\n"
        ), shown
    return (
        f"A preview of {h} was asked for and is not there: {preview_gone(p).rstrip('.')}. Nothing waits on it.\n\n",
        [],
    )


def preview_gone(p):
    """Why a preview asked for is not there, in a card's words (preview_said, made_said): it did not come up, as sluice
    on its host lists it; it could not be brought up, in the runner's or sluice's words; sluice on its host no longer
    lists it; or why crew can't read it."""
    state, host = p.get("state"), p.get("host")
    if state == "failed":
        return f"it did not come up, as sluice on {host} lists it"
    if state == "refused":
        return f"it could not be brought up on {host}: {(p.get('words') or 'the runner gave no words').rstrip('.')}"
    if state == "unlisted":
        return f"sluice on {host} no longer lists it"
    return p.get("why") or "crew can't read it"


def last_lines(text, budget):
    """The last lines of a command's output that fit budget characters together, joined by " / ", the blank ones left
    out; a last line longer than the budget cut by whole words."""
    out = []
    for line in reversed([l.strip() for l in (text or "").splitlines() if l.strip()]):
        if len(" / ".join([line] + out)) > budget:
            break
        out.insert(0, line)
    if not out and (text or "").strip():
        return by_words([l for l in text.splitlines() if l.strip()][-1].strip(), budget)
    return " / ".join(out)


def landing_card(f):
    """A bolt's landing card (record 0031 §5, briefs.9): an approval of risk high, the units and chores that land as a
    list on its face, the counts, the batches, sluice's verdict and how far main moved in its summary, what follows as
    its rationale; its details opening with the one link to the landing's reading session, which lands nothing, then
    the batches; the reading linked first, then sluice's pull request when the submission has one. f: bolt, kit,
    units, chores, batches ({unit: the batch it was read in}), head, at (sluice's time), moved (landings on main since
    the bolt was cut), pr ({number, url}) or None, offers (the environments whose deploy will be offered on a card),
    link (the reading session's) or None, preview (a preview of the head as preview_said takes it) or None, follows,
    and approved, on a card that follows
    one the user answered at another head, the head they approved, "" when crew holds no record of it (head_anew).
    A preview's addresses follow the reading in its details and links, each on its face as a link after the reading's
    and before the pull request, as many as the card's artifacts leave room for (record 0031 §3).
    As the one row of its kit's landings card (landings_card), f also holds key, land/<kit>; forecast and
    forecast_why, as forecast_said takes them; held, [{bolt, why}], the bolts held on the card with no box; left,
    whether the user left this bolt, cleared on a send or stopped in ops's pane, which lands only on their send at the
    head it shows; and stopped, its last landing at its head stopped by the
    runner or Flume, nothing of the bolt's, which its summary says with the send it spent (stopped_said)."""
    if f.get("fix"):
        return fix_card(f)
    units, chores, batches = list(f["units"]), list(f.get("chores") or []), f.get("batches") or {}
    parts = ([plural(len(units), "unit")] if units else []) + ([plural(len(chores), "chore")] if chores else [])
    what = joined(parts) if parts else "nothing"
    read = sorted({batches[u] for u in units if u in batches})
    approved, head = f.get("approved"), f["head"][:7]
    said = (
        []
        if approved is None
        else [  # the head moved after the user's answer and before the landing (plan.16)
            f"Its head moved since your approval, from {approved[:7]} to {head}: approving this lands {head}."
            if approved
            else f"Its head is now {head}, and crew holds no record of the head you approved: approving this lands {head}."
        ]
    )
    if f.get("stopped"):  # its last landing at its head stopped by the runner or Flume, which holds nothing
        said.append(stopped_said(f))
    said.append(
        f"{what[0].upper()}{what[1:]} {'lands' if len(units) + len(chores) == 1 else 'land'}, every one merged"
        + (f" and every unit read in a batch ({joined([str(b) for b in read])})." if read else ".")
    )
    pr = f.get("pr")
    said.append(
        f"sluice is green at {f['head'][:7]}"
        + (f" since {f['at']}" if f.get("at") else "")
        + (f", its pull request #{pr['number']} linked below." if pr else ".")
    )
    moved = f.get("moved") or 0
    said.append(
        f"main has moved {plural(moved, 'landing')} since the bolt was cut."
        if moved
        else "main has not moved since the bolt was cut."
    )
    if (
        "forecast" in f
    ):  # a row of its kit's landings card (rail-cards "Each landings row carries its forecast conflicts, or why none could be made")
        said.append(forecast_said(f["forecast"], f.get("forecast_why"), f.get("would_main")))
    offers = list(f.get("offers") or [])
    then = (
        "After you approve: crew asks the runner to land it, Flume submits it through the merge queue, and every host "
        "takes it once it lands" + (f"; {joined(offers)}'s deploy will be offered on a card." if offers else ".")
    )
    lands = text_list(
        f"What lands: {plural(len(units), 'unit') if units else 'no units'}, "
        f"{plural(len(chores), 'chore') if chores else 'no chores'}",
        f"land-{f['bolt']}.txt",
        units + [f"{c} (chore)" for c in chores],
    )
    counted = [f"batch {b}: {plural(sum(1 for u in units if batches.get(u) == b), 'unit')}" for b in read]
    reading = (
        (
            f"Read the bolt in one crit reading: {f['link']}\n\n"
            "It lands nothing: approving this card is the word to land.\n\n"
        )
        if f.get("link")
        else ""
    )
    tried, addresses = preview_said(f.get("preview"))
    held = list(f.get("held") or [])
    if held:
        said.append(f"Held, with no box: {joined([h['bolt'] for h in held])}.")
    if f.get("left"):  # a bolt the user left lands only on their send at the head it has then (plan.left_work)
        said.insert(0, "Left by you: only your send lands it.")
    if f.get("told"):  # bolts of its kit landed on proof, told first on its face and in its opening (Decision 4)
        said.insert(0, told_opening(f["told"]))
    if "key" in f and f.get("unread") and not f.get("link"):
        said.insert(
            1,
            f"Its reading could not be opened: crew tries it again when the rail is read, and "
            f"main-level ops starts it with crew card session land/{f['bolt']}; this card "
            "then carries its link.",
        )
    defect = (
        "A note naming a defect holds the landing: crew withdraws this card, and raises it again, following this "
        "one, once the bolt is green again."
        if "key" not in f
        else f"A note naming a defect in {f['bolt']} goes to main-level ops, and holds it on "
        "this card with no box until its fix merges."
    )
    unread = (
        f"The reading could not be opened: {f['unread']}\n\n"
        if "key" in f and f.get("unread") and not f.get("link")
        else ""
    )
    background = (
        unread + reading + tried + ("Read in its batches:\n" + "\n".join(counted) + "\n\n" if counted else "") + defect
    )
    pr_title = f"Pull request #{pr['number']} on GitHub, opened by sluice" if pr else None
    read = [(f"Read bolt {f['bolt']}", f["link"])] if f.get("link") else []
    pulled = [(pr_title, pr["url"])] if pr else []
    previews = [(f"Preview: {label}", url) for label, url in addresses]
    landed = (
        [
            text_list(
                f"Landed on {f['kit']}'s main on proof since your last look",
                f"landed-{f['kit']}.txt",
                [
                    (t["bolt"], f"main at {t['commit'][:7]}" + (f", {landed_when(t['at'])}" if t.get("at") else ""))
                    for t in f["told"]
                ],
            )
        ]
        if f.get("told")
        else []
    )
    shown = landed + [lands] + held_shown(f["kit"], held)
    room = ARTIFACTS - len(shown) - len(read) - len(pulled)  # the face's lists, the reading and the pull request kept
    return built(
        f.get("key") or f"land/{f['bolt']}",
        f"Land the bolt {f['bolt']} on {f['kit']}'s main",
        " ".join(said),
        background,
        read + previews + pulled,
        shown + [link(title, url) for title, url in read + previews[:room] + pulled],
        f.get("follows"),
        head=f["head"],
        kind="approve",
        intent="approve",
        approve=high(f"Land {f['bolt']} on {f['kit']}'s main"),
        recommendedIds=["approve"],
        rationale=by_words(then, DETAIL),
    )


def fix_said(f):
    """What a fix of main's row of its kit's landings card says (crew-lands-each-bolt-through-flumes-base-place,
    Decision 5): the failure it fixes, in the first line of its brief, that its code delivered at its head and its
    submission waits held, and that the user's send of it is carried to the runner, which lands it; after what stopped
    its last landing at its head, where the runner or Flume stopped it (stopped_said; rail-cards "A fix of main's land
    that did not land comes back on its kit's card")."""
    if f.get("stopped"):
        return (
            f"It fixes main's red: {(f.get('brief') or 'no words').rstrip('.')}. {stopped_said(f)} Your send is carried to "
            "the runner, which lands it through the merge queue."
        )
    return (
        f"It fixes main's red: {(f.get('brief') or 'no words').rstrip('.')}. Its code delivered at {f['head'][:7]} and its "
        "submission waits held: your send of it is carried to the runner, which lands it through the merge queue."
    )


def held_shown(kit, held):
    """The rows held with no box beside a landings card's one row, each with why, as its one artifact; [] for none."""
    if not held:
        return []
    return [
        markdown(
            f"Held on {kit}'s main, with no box",
            f"held-{kit}.md",
            "\n\n".join(f"**{h['bolt']}**: {h['why']}" for h in held),
        )
    ]


def fix_card(f):
    """A kit's landings card whose one row is a fix of main (landings_card's approve form; Decision 5): an approval of
    risk high, the fix's words on its face, its send the word to land it."""
    held = list(f.get("held") or [])
    said = [fix_said(f)] + ([f"Held, with no box: {joined([h['bolt'] for h in held])}."] if held else [])
    background = "A note on this card goes to main-level ops; it holds nothing of the fix."
    shown = [
        text_list(f"What lands: fix {f['bolt']}", f"land-{f['bolt']}.txt", [f"{f['bolt']}: {f.get('brief') or ''}"])
    ] + held_shown(f["kit"], held)
    return built(
        f.get("key") or f"land/{f['kit']}",
        f"Land the fix {f['bolt']} on {f['kit']}'s main",
        " ".join(said),
        background,
        [],
        shown,
        f.get("follows"),
        head=f["head"],
        kind="approve",
        intent="approve",
        approve=high(f"Land {f['bolt']} on {f['kit']}'s main"),
        recommendedIds=["approve"],
        rationale=by_words(
            "After it lands: crew asks the runner to land what you approved, and every host takes it.", DETAIL
        ),
    )


def forecast_said(forecast, why=None, would=None):
    """What a row of a kit's landings card says of its forecast (rail-cards "Each landings row carries its forecast
    conflicts, or why none could be made"): forecast, [(with, paths)] as plan.row_forecasts gives it, "main" or a bolt above it, paths None for one
    not made, with why. No conflict forecast; the files and the bolt or main each is with; or that its forecast could
    not be made and why, which holds nothing. With would, (main's short sha, [paths]) for a row the user left that a
    conflict with main would hold once ticked (plan.landing_rows' would_main), that first, and nothing more of main
    (rail-cards "A row the user left keeps its box and says whether it would take main first")."""
    if would:
        forecast = [(w, p) for w, p in forecast if w != "main"]
    hits = [(w, p) for w, p in forecast if p]
    unmade = [w for w, p in forecast if p is None]
    said = (
        ["It is forecast to conflict with " + "; and with ".join(f"{w} on {joined(list(p))}" for w, p in hits) + "."]
        if hits
        else []
        if unmade
        else ["No conflict is forecast."]
    )
    if unmade:
        said.append(
            f"Its forecast against {joined(unmade)} could not be made: {(why or 'git could not tell').rstrip('.')}."
        )
    if would:
        said = [
            f"It would take main first if you tick it: forecast to conflict with main on {joined(list(would[1]))} at "
            f"{would[0][:7]}. Ticked, it takes main in first, then is asked again."
        ] + ([] if said == ["No conflict is forecast."] else said)
    return " ".join(said)


# What a tick on a row taking main first does (rail-cards "A ticked bolt taking main in lands on its send once it reads proven at a new head"): the send
# stands through its take-main fix, and crew asks the runner to land it once it reads proven at its new head.
TAKING_TICKED = (
    "Ticked, it lands once a fix on it has taken main in and it reads proven at its new head, your send standing "
    "through it."
)


def taking_said(r):
    """What a row of a kit's landings card taking main first says in place of its forecast (rail-cards "A row taking
    main first stays on the card"): r's taking, why it takes main first as plan.landing_rows words it, and what a tick
    on it does, which its send stands through (plan.send_stands)."""
    return f"It {r['taking'].rstrip('.')}. {TAKING_TICKED}"


def row_said(r):
    """What a row of a kit's landings card says of where it stands against main and the rows above it: taking main
    first (taking_said), else its forecast (forecast_said)."""
    return (
        taking_said(r)
        if r.get("taking")
        else forecast_said(r.get("forecast") or [], r.get("forecast_why"), r.get("would_main"))
    )


def landings_form(n, told=()):
    """The form of a kit's landings card by how many rows it shows, those that can land and those taking main first
    beside them (plan.card_rows; rail-cards, record 0031 as amended 2026-10-23): "approve", a hold-to-approve of risk
    high, for one; "multi", one list of boxes carrying highStakes on the card, for any more, its boxes at most BOXES
    (landings_boxed). A landings card asks no questions: a landing cannot be undone, so its card carries highStakes
    (record 0031 §5), and Pending You refuses a card of questions carrying highStakes, on the card or on its questions,
    as it refused boomdrive's on deneb from 2026-11-11T23:09Z, while one list carrying it on the card has posted many
    times. Pending You changes neither a card's kind nor its questions, and takes no list of fewer than two options
    (update_request and post_request, pendingyou 0.39.0, read 2026-11-06), so a change from one form to the other is
    followed rather than changed; a row coming to take main first or coming back from it, or coming to a box or losing
    one, keeps the card's form, so it changes the card in place. With no row and a bolt landed on proof to tell (told),
    "tell", a one-tap notice that asks nothing (a-proven-bolt-lands-on-proof, Decision 4)."""
    if not n and told:
        return "tell"
    return "approve" if n <= 1 else "multi"


def landed_when(at):
    """When a bolt landed, as a landings card says it: an entry's At, 2026-11-13T03:12:40Z, as 2026-11-13 03:12Z."""
    return f"{at[:10]} {at[11:16]}Z" if len(at or "") >= 16 and at[10:11] == "T" else (at or "")


def told_said(told):
    """The bolts landed on proof a kit's landings card tells (Decision 4 of a-proven-bolt-lands-on-proof), as words: each
    with the commit its kit's main holds after it and when, `y at 9f1c2ab (2026-11-13 03:12Z)`."""
    return joined(
        [f"{t['bolt']} at {t['commit'][:7]}" + (f" ({landed_when(t['at'])})" if t.get("at") else "") for t in told]
    )


def told_opening(told):
    """The sentence an asking landings card opens its summary and its face with while it tells bolts landed on proof."""
    return f"Landed on proof since your last look: {told_said(told)}." if told else ""


def told_heads(told):
    """Each bolt a landings card tells as its post or change records it, <bolt>@<commit>:landed (plan.heads_landed)."""
    return [f"{t['bolt']}@{t['commit'][:7]}:landed" for t in told]


def landings_notice(f):
    """A kit's landings card in its tell form (landings_form; Decision 4 of a-proven-bolt-lands-on-proof): a one-tap notice
    in main-level ops's name, kind fyi, intent tell, urgency whenever, as a batch's card is, titled `Landed on <kit>'s
    main: <bolts>`, naming each bolt that landed on proof with the commit its kit's main holds after it and when, asking
    nothing. f: kit, told ([{bolt, commit, at}]), ops, follows. Also handed back: heads, each told bolt marked :landed,
    and linked, since it has no reading."""
    kit, told = f["kit"], list(f["told"])
    bolts = joined([t["bolt"] for t in told])
    said = (
        f"{told_said(told)} landed on {kit}'s main on proof, each proven and its forecast clear of main, with nothing "
        "asked of you. Nothing waits on this card: tap it to clear it."
    )
    lines = [
        (t["bolt"], f"main at {t['commit'][:7]}" + (f", {landed_when(t['at'])}" if t.get("at") else "")) for t in told
    ]
    shown = [text_list(f"Landed on {kit}'s main on proof", f"landed-{kit}.txt", lines)]
    background = (
        "A proven bolt not marked to stay lands on proof, at any hour; a bolt marked to stay waits for your send "
        "on this card, and a hold on the drive or the kit stops both."
    )
    out = built(
        f"land/{kit}",
        f"Landed on {kit}'s main: {bolts}",
        said,
        background,
        (),
        shown,
        f.get("follows"),
        urgency="whenever",
        kind="fyi",
        intent="tell",
    )
    out.update(heads=told_heads(told), linked=True)
    return out


def subject_said(subject):
    """A subject of Boom's waiting batches as the claims card names it: the repositories a batch binds, or the whole
    system where it binds none (Decision 7 of crews-design-role-keeps-each-decision-in-boom)."""
    return joined(list(subject)) if subject else "the whole system"


def batches_said(n):
    return f"{n} batch" if n == 1 else f"{n} batches"


def claims_card(f):
    """The design agent's one card of what waits on the user in Boom (rail-cards "crew claims puts Boom's waiting
    batches on the design agent's one card", "The claims card asks nothing and accepts nothing"; Decision 5), keyed
    claims/waiting: a one-tap notice, kind fyi, intent tell, urgency whenever, as a kit's landings notice is. Its title
    counts the batches and their subjects; its summary says that the user's key signs each accept in a terminal and that
    boom page shows each batch, and counts each subject; its details that an answer here accepts nothing, and when crew
    read Boom; and its one text list, boom-waiting.txt, gives each subject headed by its repositories, each batch under
    it as its shape, title and counts, then its accept command as Boom gave it, or Boom's words where Boom refuses it,
    crew building none (Boom's 982ccd0a94c5, outcome 6). f: groups, as plan.claims_grouped gives them, at, when crew
    read Boom, and follows."""
    groups = list(f["groups"])
    n = sum(len(bs) for _, bs in groups)
    title = f"{batches_said(n)} {'waits' if n == 1 else 'wait'} on you in Boom, on {plural(len(groups), 'subject')}"
    said = (
        f"{batches_said(n)} of proposals {'waits' if n == 1 else 'wait'} on your accept in Boom. Your key signs each "
        "accept, run in a terminal on a machine that holds it: each batch's command is below, and boom page shows each "
        "batch to read. By subject: " + "; ".join(f"{len(bs)} on {subject_said(s)}" for s, bs in groups) + "."
    )
    background = (
        "An answer on this card accepts nothing in Boom: it tells you what waits there, and only your key accepts. "
        f"crew read Boom at {f['at']}; boom accept --waiting lists what waits now."
    )
    lines = []
    for subject, bs in groups:
        lines += lines_of([f"{subject_said(subject)}:"])
        for b in bs:
            counts = b["counts"] if isinstance(b["counts"], str) else json.dumps(b["counts"])
            lines += lines_of([(f"{b['shape']}: {by_words(b['title'], DETAIL)}", counts)])
            # A command is given whole on its line, never wrapped, so it is copied into a terminal as Boom gave it.
            then = [b["command"]] if b.get("command") else wrap(f"Boom refuses it: {b['refused']}", LINE - 3)
            lines += ["   " + x for x in then]
    shown = [dict(text_list("Waiting on you in Boom", "boom-waiting.txt", []), lines=lines)]
    return built(
        "claims/waiting",
        title,
        said,
        background,
        (),
        shown,
        f.get("follows"),
        urgency="whenever",
        kind="fyi",
        intent="tell",
    )


def landings_boxed(rows):
    """The bolts of a kit's landings card that have a box, in the card's order (rail-cards "A landings card holds five
    boxes and the rest of its rows wait on its face"): rows, the card's rows in order, each with bolt, left and taking.
    Every row has one when there are BOXES or fewer; past that, BOXES of them: first the rows crew ticks, neither left
    nor taking main first, then the left and taking ones, each in the rows' order, so a row ready to land never waits
    for a box behind one no one means to tick. The card and its raise (plan.landings_step) both read it, so they agree
    on which rows have boxes."""
    if len(rows) <= BOXES:
        return [r["bolt"] for r in rows]
    ticks = [r["bolt"] for r in rows if not r.get("left") and not r.get("taking")]
    boxed = set((ticks + [r["bolt"] for r in rows if r.get("left") or r.get("taking")])[:BOXES])
    return [r["bolt"] for r in rows if r["bolt"] in boxed]


def row_bits(r):
    """A landings row's counts, the batches its units were read in (None when none was), and sluice's verdict and when;
    it names no team or conductor (the-team-machinery-leaves)."""
    if r.get("fix"):
        return ("a fix of main", None, f"delivered at {r['head'][:7]}, its submission held")
    units, chores, batches = list(r["units"]), list(r.get("chores") or []), r.get("batches") or {}
    parts = ([plural(len(units), "unit")] if units else []) + ([plural(len(chores), "chore")] if chores else [])
    read = sorted({batches[u] for u in units if u in batches})
    return (
        joined(parts) if parts else "nothing to land",
        f"read in batch{'' if len(read) == 1 else 'es'} {joined([str(b) for b in read])}" if read else None,
        f"green at {r['head'][:7]}" + (f" since {r['at']}" if r.get("at") else ""),
    )


def stopped_said(r):
    """What a landings row says of its last landing at its head when the runner or Flume stopped it, nothing of the
    bolt's (rail-cards "A landing the runner or Flume stopped keeps its box";
    crew-lands-each-bolt-through-flumes-base-place, Decision 7): r's stopped, (head, words), as plan.landing_rows gives
    it, and that the send that ticked it is spent, so it lands again only on the user's next send, or, for a land crew
    posted on proof (stopped_on "proof"), that their send lands it; "" when none was stopped."""
    if not r.get("stopped"):
        return ""
    head, words = r["stopped"]
    if r.get("fix"):  # a fix of main's land, posted on a send alone (state.3); its head "" where crew can't tell it
        return (
            f"Its last landing{f' at {head[:7]}' if head else ''} was stopped, nothing of the fix's: {words.rstrip('.')}. "
            "Your send of it is spent: ticked again, it lands on this send."
        )
    if (
        r.get("stopped_on") == "proof"
    ):  # crew's land on proof, which no send of the user's made (a-proven-bolt-lands-on-proof)
        return (
            f"Its land on proof at {head[:7]} was stopped, nothing of the bolt's: {words.rstrip('.')}. "
            "Ticked, it lands on this send."
        )
    return (
        f"Its last landing at {head[:7]} was stopped, nothing of the bolt's: {words.rstrip('.')}. "
        "Your send of it is spent: ticked again, it lands on this send."
    )


def row_counts(r):
    """A landings row's counts, batches and verdict, the detail of its box, after what stopped its last
    landing at its head (stopped_said), first so a detail's budget keeps it."""
    return " ".join(x for x in (stopped_said(r), "; ".join(x for x in row_bits(r) if x)) if x)


WAITS = " · *waits for a box*"  # the mark of a landings row with no box on its card's face (landings_boxed)


def row_paragraph(n, r, boxed=True):
    """A landings row on the card's face, as Markdown: its place and bolt, marked when it takes main first, or was left
    by the user, landing only on their send at the head it shows, or has no box on the card (boxed False, landings_boxed), its units and chores one a line,
    its batches, sluice's verdict and when, how far main moved, its forecast, what stopped its last landing at its
    head (stopped_said), and its reading, preview and pull request as links."""
    waits = "" if boxed else WAITS
    if r.get("fix"):
        return f"**{n}. fix {r['bolt']}**{waits}\n\n{fix_said(r)}"
    units, chores = list(r["units"]), list(r.get("chores") or [])
    moved = r.get("moved") or 0
    lines = [
        f"**{n}. {r['bolt']}**"
        + (
            " · *takes main first*"
            if r.get("taking")
            else f" · *left by you: lands only on your send, at {r['head'][:7]}*"
            if r.get("left")
            else ""
        )
        + waits,
        "",
    ]
    lines += [f"- {u}" for u in units] + [f"- {c} (chore)" for c in chores] + [""]
    _, read, green = row_bits(r)
    said = (
        ([stopped_said(r)] if r.get("stopped") else [])
        + ([f"Read in {read[8:]}."] if read else [])
        + [f"sluice is {green}."]
    )
    said.append(
        f"main has moved {plural(moved, 'landing')} since it was cut."
        if moved
        else "main has not moved since it was cut."
    )
    said.append(row_said(r))
    lines.append(" ".join(said))
    links = (
        [f"[Read {r['bolt']}]({r['link']})"]
        if r.get("link")
        else [
            f"Its reading could not be opened: {r['unread']}; crew tries it again when the rail is read, and "
            f"main-level ops starts it with crew card session land/{r['bolt']}"
        ]
        if r.get("unread")
        else []
    )
    _, addresses = preview_said(r.get("preview"))
    links += [f"[Preview {label}]({url})" for label, url in addresses]
    if r.get("preview") and not addresses:
        links.append(preview_said(r["preview"])[0].strip())
    if r.get("pr"):
        links.append(f"[Pull request #{r['pr']['number']}]({r['pr']['url']})")
    return "\n".join(lines + ([""] + [" · ".join(links)] if links else []))


def landings_card(f):
    """A kit's landings card (rail-cards, record 0031 as amended 2026-10-23, briefs.13), keyed land/<kit>, main-level
    ops's: every bolt of the kit that can land, and each beside them taking main first (plan.card_rows), a row each in
    the plan's order, one send the word for every row the user leaves ticked, in the order shown. One row is the
    landing card of today (landing_card), an approve of risk high that never carries highStakes; more, one list of
    boxes carrying highStakes and what follows a yes, its rationale, on the card, asking no questions, which Pending
    You refuses carrying highStakes (landings_form). The list holds BOXES at most (landings_boxed): first the rows
    crew ticks, then the others, each in the rows' order, each box `<n>. <bolt>` by its row's place among all the rows,
    its detail the row's counts, batches and verdict, its consequence its forecast, each ticked as crew proposes but
    one the user cleared on their last send and one taking main first, whose detail and consequence say why and what
    a tick on it does (taking_said). A row with no box stays on the face in its place, marked as waiting for one, and
    the summary says how many wait and that the card that follows the user's send asks for them. On its face, one
    Markdown artifact, a paragraph a row (row_paragraph), then the rows held with no box and why; in its details,
    every row's reading first, then its previews and pull request, as many as the card's artifacts leave room for.
    f: kit, rows (each the facts landing_card takes, with forecast, forecast_why, link or unread and preview, stopped
    when sluice or its host stopped its last landing at its head, which its paragraph and its box's detail say,
    stopped_said, and taking, why, for a row taking main first), held ([{bolt, why}]), left (the bolts the user
    cleared on their last send), ops (the main-level ops whose card it is), follows. Also handed back: heads, each row
    as <bolt>@<head>, :main for one taking main first and :left for one the user cleared, then :next for one with no
    box, which the run record keeps on the card's post and change for the next raise to read (plan.landings_step), and
    linked, since each row's reading was opened with it and the card has no reading of its own."""
    kit, rows, held, left = f["kit"], [dict(r) for r in f["rows"]], list(f.get("held") or []), set(f.get("left") or [])
    told = list(f.get("told") or [])
    key, form = f"land/{kit}", landings_form(len(rows), told)
    if form == "tell":
        return landings_notice(f)
    rows or fail(f"{key} has no bolt that can land, so it has no card")
    for r in rows:
        r["left"], r["ops"] = r["bolt"] in left, f.get("ops")
    boxed = set(landings_boxed(rows))
    heads = [
        f"{r['bolt']}@{r['head'][:7]}"
        + (":main" if r.get("taking") else ":left" if r["left"] else "")
        + ("" if r["bolt"] in boxed else ":next")
        for r in rows
    ] + told_heads(told)
    unread = [(r["bolt"], r["unread"]) for r in rows if r.get("unread")]
    why = unread[0][1] if len(rows) == 1 and unread else "; ".join(f"{b}: {w}" for b, w in unread)
    if form == "approve":
        out = landing_card(dict(rows[0], key=key, held=held, follows=f.get("follows"), told=told))
        out.update(heads=heads, linked=True, **({"unread": why} if why else {}))
        return out
    n = len(rows)
    about = f"{kit}'s main"
    face = (f"**{told_opening(told)}**\n\n" if told else "") + "\n\n".join(
        row_paragraph(i, r, r["bolt"] in boxed) for i, r in enumerate(rows, 1)
    )
    if held:
        face += "\n\n**Held, with no box**\n\n" + "\n".join(f"- **{h['bolt']}**: {h['why']}" for h in held)
    left_said = [r["bolt"] for r in rows if r["left"] and not r.get("taking")]
    taking = [r["bolt"] for r in rows if r.get("taking")]
    waiting = n - len(boxed)
    summary = (
        (f"{told_opening(told)} " if told else "")
        + f"{n} bolts wait to land on {about}, in the order below. One send lands the ticked ones in that order, each "
        "queued behind the one before; clear a box to leave that bolt waiting."
        + (
            f" {waiting} more wait below with no box yet; the card that follows your send asks for them."
            if waiting
            else ""
        )
        + " A note can move one in the order, or name a defect in one, which goes to main-level ops."
        + (
            f" {joined(left_said)} {'was' if len(left_said) == 1 else 'were'} left by you, and "
            f"{'is' if len(left_said) == 1 else 'are'} unticked: {'it lands' if len(left_said) == 1 else 'they land'} "
            "only on your send, at the head shown."
            if left_said
            else ""
        )
        + (
            f" {joined(taking)} {'takes' if len(taking) == 1 else 'take'} main first, and "
            f"{'is' if len(taking) == 1 else 'are'} unticked."
            if taking
            else ""
        )
        + (f" Held, with no box: {joined([h['bolt'] for h in held])}." if held else "")
    )

    def option(i, r):
        return {
            "id": f"land:{r['bolt']}",
            "label": cut(f"{i}. {r['bolt']}", LABEL),
            "detail": by_words(
                (
                    f"{r['taking'][0].upper()}{r['taking'][1:].rstrip('.')}. "
                    if r.get("taking")
                    else f"Left by you: it lands only on your send, at {r['head'][:7]}. "
                    if r["left"]
                    else ""
                )
                + row_counts(r),
                DETAIL,
            ),
            "consequence": by_words(TAKING_TICKED if r.get("taking") else row_said(r), DETAIL),
        }

    options = [(option(i, r), r) for i, r in enumerate(rows, 1) if r["bolt"] in boxed]
    ticked = [o["id"] for o, r in options if not r["left"] and not r.get("taking")]
    then = by_words(
        "After you send: crew asks the runner to land them in this order, Flume submits each through the merge "
        "queue, each closed as it lands, and every host takes them.",
        DETAIL,
    )
    shape = dict(
        kind="multi",
        intent="decide",
        options=[o for o, _ in options],
        multi={"min": 0, "max": len(options)},
        recommendedIds=ticked,
        rationale=then,
        highStakes=True,
    )
    reads = [(f"Read {r['bolt']}", r["link"]) for r in rows if r.get("link")]
    previews = [
        (f"Preview {r['bolt']}: {label}", url) for r in rows for label, url in preview_said(r.get("preview"))[1]
    ]
    pulls = [
        (f"Pull request #{r['pr']['number']} for {r['bolt']}, opened by sluice", r["pr"]["url"])
        for r in rows
        if r.get("pr")
    ]
    links = reads + previews + pulls
    background = (
        "\n\n".join(
            f"{i}. {r['bolt']}: {row_counts(r)}. "
            + (taking_said(r) if r.get("taking") else forecast_said(r.get("forecast") or [], r.get("forecast_why")))
            + (
                f" Read it: {r['link']}"
                if r.get("link")
                else f" Its reading could not be opened: {r['unread']}"
                if r.get("unread")
                else ""
            )
            for i, r in enumerate(rows, 1)
        )
        + ("\n\nA preview lands nothing; your send is the word to land." if previews else "")
        + "\n\nA note naming a defect in a bolt goes to main-level ops, and holds that bolt on this card with no "
        "box until its fix merges."
    )
    shown = [markdown(f"What lands on {about}, in order", f"land-{kit}.md", face)]
    out = built(
        key,
        f"Land on {about}: {n} bolts in order",
        summary,
        background,
        links,
        shown + [link(t, u) for t, u in links[: ARTIFACTS - len(shown)]],
        f.get("follows"),
        **shape,
    )
    out.update(heads=heads, linked=True, **({"unread": why} if why else {}))
    return out


def deploy_card(f):
    """A deploy's card (record 0031 §5, plan.14 as record 0070 amends it): the hold-to-approve of risk high naming the
    environment and the commit, always, and no boxes, since crew raises it only once each step of the user's the deploy
    waits on is done; its summary counting the landings since the environment's last deploy, or saying it is the first
    deploy, which carries all of main, and naming the environments before and after it; on its face the kit's release
    notes as the deployer hands them, as inline Markdown, crew writing none, or the landings' subjects when it hands
    none, saying so, and the after-deploy steps with their doers; the landings' subjects in its details. A deploy that
    waited on steps of the user's (record 0059) says so first, each done, and lists them first on its face,
    before the notes. f: env, head, base (what the environment runs) or None, landings ([{pr, subject}], oldest
    first), landings_why (why they can't be read) or None, notes (Markdown) or None, release (the notes' name) or None,
    steps ([{n, text, doer, held}]), waited ([{n, text, why, state}], ops.waited_on), before ([env]), after ([{env,
    policy}]), follows."""
    env, head, landings, steps = f["env"], f["head"][:7], list(f.get("landings") or []), list(f.get("steps") or [])
    waited = list(f.get("waited") or [])
    why, first = f.get("landings_why"), not f.get("base")
    since = f"in the first deploy to {env}" if first else f"since {env}'s last deploy ({f['base'][:7]})"
    said = [f"It waited on {plural(len(waited), 'step')} of yours, each done."] if waited else []
    said += [
        f"Which landings it carries {since} can't be read: {why}."
        if why
        else f"The first deploy to {env}, carrying all of main up to {head}."
        if first
        else f"{plural(len(landings), 'landing')} since {env}'s last deploy ({f['base'][:7]})."
    ]
    if not f.get("notes"):
        said.append("The kit handed no release notes.")
    if f.get("before"):
        said.append(f"It comes after {joined(list(f['before']))}.")
    after = list(f.get("after") or [])
    auto = [a["env"] for a in after if a.get("policy") == "auto"]
    manual = [a["env"] for a in after if a.get("policy") != "auto"]
    then = (
        [
            f"{joined([f'{e} (auto)' for e in auto])} {'follows' if len(auto) == 1 else 'follow'} on "
            f"{'its' if len(auto) == 1 else 'their'} own"
        ]
        if auto
        else []
    ) + ([f"{joined(manual)} {'is' if len(manual) == 1 else 'are'} offered after {env}"] if manual else [])
    if then:
        said.append("; ".join(then) + ".")
    yours = sum(1 for s in steps if s["doer"] == "user")
    if steps:
        said.append(f"After the deploy: {plural(len(steps), 'step')}, {yours} yours.")
    subjects = [(f"#{l['pr']} " if l.get("pr") else "") + l["subject"] for l in landings]
    shown = (
        [markdown("What's in it" + (f": {f['release']}" if f.get("release") else ""), f"deploy-{env}.md", f["notes"])]
        if f.get("notes")
        else [
            text_list(
                "What's in it" + ("" if why or first else f": {plural(len(landings), 'landing')}"),
                f"deploy-{env}.txt",
                subjects or ([why] if why else [f"All of main up to {head}"] if first else []),
            )
        ]
    )
    if steps:
        shown.append(
            text_list(
                f"After the deploy: {plural(len(steps), 'step')}, {yours} yours",
                f"deploy-{env}-steps.txt",
                [
                    (
                        f"{s['n']}  {s['text']}",
                        "you"
                        if s["doer"] == "user"
                        else f"{s['doer']}, held for your word"
                        if s.get("held")
                        else s["doer"],
                    )
                    for s in steps
                ],
            )
        )
    if waited:
        shown.insert(
            0,
            text_list(
                f"Before the deploy: {plural(len(waited), 'step')}, yours, done",
                f"deploy-{env}-before.txt",
                [(f"{w['n']}  {w['text']}", "done") for w in waited],
            ),
        )
    background = f"Landings since {env}'s last deploy:\n" + "\n".join(subjects) if subjects else ""
    return built(
        f"deploy/{env}",
        f"Deploy main {head} to {env}",
        " ".join(said),
        background,
        (),
        shown,
        f.get("follows"),
        head=f["head"],
        kind="approve",
        intent="approve",
        approve=high(f"Deploy {head} to {env}"),
        recommendedIds=["approve"],
        rationale=f"{env} deploys only on your word, and a deploy is not undone.",
    )


QUIET = {
    "quiet": ("When the host is quiet", "No stage is cut; it could be hours"),
    "now": ("Now", "It runs at once, whatever is running"),
    "skip": ("Skip it", "It is not done"),
}


def step(words, command=None, short=None):
    """An action step as Pending You takes it: its words when they fit a step's budget (STEP), else short, words within
    it that say what to do, the card holding the long words whole elsewhere; its command whole, never cut, since a
    command cut short does not run."""
    s = {"text": words if len(words) <= STEP else short}
    return dict(s, command=command) if command else s


def step_tail(f):
    """The end of a user's step's title (Decision 4): the hosts it releases, "so <hosts> can deploy", for a step a
    deploy waits on; "after <host>'s deploy" or "after the deploys of <hosts>" when each step names a deploy; "on
    <hosts>" otherwise; the hosts counted instead, "so 9 hosts can deploy", when naming them would take more than half
    a title, the summary naming them."""
    hosts = list(f.get("hosts") or [f["env"]])

    def tail(names, one):
        if f.get("before"):
            return f"so {names} can deploy"
        if f.get("deployed", bool(f.get("to"))):
            return f"after {names}'s deploy" if one else f"after the deploys of {names}"
        return f"on {names}"

    said = tail(joined(hosts), len(hosts) == 1)
    return said if len(said) <= TITLE // 2 else tail(f"{len(hosts)} hosts", False)


def step_said(f):
    """The one sentence crew adds to a user's step's summary (Decision 4), made of host names alone: which deploys it
    releases, for a step a deploy waits on, else which hosts it waits on the user on; and, for more than one host,
    that one answer settles it on each."""
    hosts = list(f.get("hosts") or [f["env"]])
    said = (
        f"It releases the deploy{'s' if len(hosts) > 1 else ''} of {joined(hosts)}"
        if f.get("before")
        else f"It waits on you on {joined(hosts)}"
    )
    return said + ("; one answer settles it on each." if len(hosts) > 1 else ".")


def step_card(f):
    """A step's card (record 0031 §5, plan.14 as record 0070 amends it): the user's step a `do` with its words, where,
    each command whole and what is seen when it worked, its Done, Skip and Later the app's own, one card however many
    hosts wait on it, titled with a plain sentence, the step's words cut at whole words and the hosts it releases
    (step_tail), its summary the step's why as the deployer wrote it, or its words, then crew's one sentence of the
    hosts (step_said), no record or rule id of crew's on it; an agent's step held for the user's word a choice of when,
    quiet recommended, now or skip, each with its consequence; a deploy waiting at its gate (plan.14) the user's `do` to
    approve it there, its one step, its where and its link the gate's. Each of its action steps holds to a step's
    budget (step), and the step's words reach the user whole: in its title, its one action step or its summary when
    one holds them, else on its face as inline Markdown, so words of any length get their card. f: env, n, key (its
    row's, else op/<env>/<n>), text, doer ("user" or the agent), held, why, where, commands, done, gate (the gate's
    link) or None, to (the commit the step names) or None, hosts, heads (each step it names, <env>@<to> or <env>),
    before (a deploy waits on it), deployed (each step names a deploy), consequences ({quiet, now, skip}), follows.
    Also handed back: its heads, which the run record keeps on the card's post and change."""
    key, head, words = f.get("key") or f"op/{f['env']}/{f['n']}", f"After {f['env']}'s deploy: ", f["text"]
    heads = list(f.get("heads") or [f"{f['env']}@{f['to']}" if f.get("to") else f["env"]])
    face = [markdown("The step", f"op-{f['env']}-{f['n']}.md", words)]
    if f.get("gate"):
        link, of = f["gate"], f" of {f['to'][:7]}" if f.get("to") else ""
        said = (
            f"The deploy{of} to {f['env']} waits at its gate for your approval there. Approving it at the gate is the "
            "word to deploy; nothing else asks for it."
        )
        out = built(
            key,
            f"Approve the deploy{of} to {f['env']} at its gate",
            said + (f" {f['why']}" if f.get("why") else ""),
            links=[("The gate", link)],
            follows=f.get("follows"),
            kind="action",
            intent="do",
            action={
                "steps": [step(link, short="Open the gate at this card's link and approve the deploy there.")],
                "where": link,
                "done": "The run goes on past its gate.",
            },
        )
        return dict(out, heads=heads)
    if f["doer"] == "user":
        plain = " ".join(words.split())
        plain = plain[:-1] if plain.endswith(".") else plain
        tail = ", " + step_tail(f)
        titled = by_words(plain, TITLE - len(tail))
        steps = [step(c, c, "Run this command.") for c in f.get("commands") or []] or [
            step(words, short=prose(words, STEP))
        ]
        own = f.get("why") or words
        own = own.rstrip() + ("" if own.rstrip().endswith((".", "!", "?", "…")) else ".")
        summary = f"{own} {step_said(f)}"
        whole = (
            titled == plain
            or [s["text"] for s in steps] == [words]
            or (not f.get("why") and prose(summary) == prose(summary, 10**6))
        )
        action = dict({"steps": steps}, **{k: f[k] for k in ("where", "done") if f.get(k)})
        out = built(
            key,
            titled + tail,
            summary,
            artifacts=() if whole else face,
            follows=f.get("follows"),
            kind="action",
            intent="do",
            action=action,
        )
        return dict(out, heads=heads)
    said = dict(f.get("consequences") or {})
    options = [
        {"id": k, "label": label, "consequence": by_words(said.get(k) or then, DETAIL)}
        for k, (label, then) in QUIET.items()
    ]
    asks = ", now or when the host is quiet?"
    titled = by_words(words, TITLE - len(head) - len(asks))
    out = built(
        key,
        head + titled + asks,
        f"{f['doer']} can do it. " + (f"{f['why']} " if f.get("why") else "") + "Held for your word.",
        artifacts=() if titled == " ".join(words.split()) else face,
        follows=f.get("follows"),
        urgency="whenever",
        kind="choice",
        intent="decide",
        options=options,
        recommendedIds=["quiet"],
    )
    return dict(out, heads=heads)


AMENDED = re.compile(r"^Amended\b[^:.]*:\s*")


def first_words(text):
    """An amendment's own first words, which title its record's card (record 0031 as amended 2026-10-24): the first
    sentence of its paragraph, with its `Amended <date>:` lead, a list item's marker, its Markdown marks and its
    closing stop left out."""
    p = AMENDED.sub("", " ".join(MARKS.sub("", re.sub(r"^[-*+]\s+", "", (text or "").strip())).split()))
    return SENTENCE.split(p, 1)[0].rstrip(".") if p else ""


def record_card(f):
    """A decision record's card (record 0031 §5): a plain record's a hold-to-accept of low risk, holding the record
    whole as Markdown, its opening sentences the summary and the user's own words beside them; a record a rule of the
    user's decided between alternatives a choice asked once, loosen the rules as drafted and take the other path,
    accept the record as ruled, or send it back, its face the alternatives, the rules that decided and each loosened,
    then the record. An amendment's card is titled by the amendment's own first words, cut at whole words, not the
    record's title, so each amendment of one record reads as its own question (record 0031 as amended 2026-10-24).
    f: kit, number, title, opening, quoted (the user's words it records), text (the record, Markdown), amendment (its
    first words, first_words) or None, alternatives ({rules, other, text, recommended: loosen or accept}) or None,
    follows."""
    n = f"{int(f['number']):04d}"
    quoted = list(f.get("quoted") or [])
    words = "Your own words, recorded as your decision:\n" + "\n".join(f"“{q}”" for q in quoted) if quoted else ""
    record = markdown(f"Record {n}", f"record-{n}.md", f["text"])
    alt, amended = f.get("alternatives"), f.get("amendment")

    def titled(head):
        head += f" {n} in {f['kit']}: "
        return head + (by_words(amended, TITLE - len(head)) if amended else f["title"])

    if not alt:
        return built(
            f"record/{f['kit']}/{n}",
            titled("Accept an amendment to record" if amended else "Accept record"),
            f["opening"] + ("\n\n" + words if words else ""),
            words,
            (),
            [record],
            f.get("follows"),
            urgency="whenever",
            kind="approve",
            intent="approve",
            approve={"action": f"Accept record {n}", "risk": "low", "reversible": True},
            recommendedIds=["approve"],
        )
    rules = joined(list(alt["rules"]))
    options = [
        {
            "id": "loosen",
            "label": cut(f"Loosen {rules} as drafted", LABEL),
            "detail": by_words(f"Take the other path: {alt['other']}", DETAIL),
            "consequence": "The design agent rewrites the record and amends the rules in one commit",
        },
        {"id": "accept", "label": "Accept the record as ruled", "consequence": "The record stands as written"},
        {
            "id": "back",
            "label": "Send it back with a note",
            "consequence": "The design agent revises it from your note",
        },
    ]
    summary = (
        f"Your rules decided this one: {rules} chose the record's path over the other, {alt['other']}. One decision: "
        "the record as ruled, or loosen the rules as drafted and take the other path."
    )
    return built(
        f"record/{f['kit']}/{n}",
        titled("An amendment to record" if amended else "Record"),
        summary,
        words,
        (),
        [markdown("Where your rules decided, and the rules loosened", f"record-{n}-rules.md", alt["text"]), record],
        f.get("follows"),
        urgency="whenever",
        kind="choice",
        intent="decide",
        options=options,
        recommendedIds=[alt.get("recommended") or "accept"],
    )


def cancel_card(f):
    """The card a proposal's drop of work whose place stands raises (an-amendment-never-drops-a-live-place, Decision 3;
    a-changed-claim-reaches-work-in-flight-as-an-amendment@c86ebdebdab2, "a split or a cancel is a card"): one choice,
    asked once, of cancelling the place, which crew then drops, Flume keeping its branch while it holds work, or keeping
    it, the work staying in the plan as it was; nothing is dropped until it is answered. f: unit, kind (unit or chore),
    bolt, proposal (its number), intent, follows."""
    k, name, n = f.get("kind") or "unit", f["unit"], f["proposal"]
    options = [
        {
            "id": "cancel",
            "label": "Cancel its place",
            "consequence": "crew drops the place; Flume keeps its branch while it holds work",
        },
        {
            "id": "keep",
            "label": "Keep it",
            "consequence": f"The {k} stays in the plan as it was, and its place goes on",
        },
    ]
    summary = (
        f"Proposal {n}, which you approved, drops {k} {name} from bolt {f['bolt']}, and its place stands, so crew has "
        "dropped nothing of it. Cancel it, and crew drops its place; keep it, and it stays in the plan as it was."
    )
    return built(
        f"cancel/{name}",
        f"Cancel {k} {name}'s place?",
        summary,
        f"Its intent: {f['intent']}",
        (),
        (),
        f.get("follows"),
        urgency="today",
        kind="choice",
        intent="decide",
        options=options,
    )


# What a card carrying a thing that must run says of bringing it up (rail-cards "The user asks for a preview by writing
# on the card"): the user's own words on the card, never a command (briefs.13).
TRY = (
    "To try it running, write on this card naming it; it is put away when you write that you are done, or when this "
    "card closes."
)
MADE = ("name", "kind", "address", "branch", "revision")  # a made line's fields, as flume record 0007 names them


def made_line(text):
    """One line a stage's run recorded as made (made.jsonl; flume record 0007), read as written (rail-cards "A batch's
    card carries what each unit's stages recorded as made"): {name, kind}, with address for a durable thing and branch
    and revision for a thing that must run, each as the run wrote it, a field absent or null left out (read.2); or
    {text, unread: True} for a line that is no JSON object holding its name and kind as text, or holding a field of its
    as anything but text. crew checks nothing of what an address says."""
    try:
        d = json.loads(text)
    except ValueError:
        d = None
    if not (
        isinstance(d, dict)
        and isinstance(d.get("name"), str)
        and isinstance(d.get("kind"), str)
        and all(d.get(k) is None or isinstance(d[k], str) for k in MADE)
    ):
        return {"text": text, "unread": True}
    return {k: d[k] for k in MADE if d.get(k) is not None}


def made_said(unit, stages, up=None):
    """The Markdown lines a card carries under a unit for what its stages recorded as made (made_line), each named by
    the stage that recorded it, its fields as the run wrote them: a durable thing "`<stage>`: <name>, <kind>, at
    <address>", a branch and revision it also holds beside it; a thing that must run brought up from its branch at its
    revision, by the user's words on the card naming <unit>/<name>, or, while up holds crew's ask of it ({name: the
    runner's report of it as preview_said takes it}), that it is asked of the runner on its host, waits for room there,
    its addresses, that sluice no longer lists it, or why it could not be brought up; a line crew could not read
    carried as its text, saying so. stages: [(stage, [line])]; none recorded, no line."""
    out = []
    for stage, lines in stages:
        for text in lines:
            m = made_line(text)
            if m.get("unread"):
                out.append(f"- `{stage}`: crew could not read this line as a made thing: {m['text']}")
                continue
            said = f"- `{stage}`: {m['name']}, {m['kind']}"
            where = (
                f"{m['branch']} at {m['revision']}"
                if "branch" in m and "revision" in m
                else m.get("branch") or (f"revision {m['revision']}" if "revision" in m else None)
            )
            if "address" in m:
                out.append(said + f", at {m['address']}" + (f" (from {where})" if where else ""))
                continue
            if not ("branch" in m and "revision" in m):
                out.append(said + (f", from {where}" if where else ""))
                continue
            p = (up or {}).get(m["name"])
            said += f", brought up from {where}"
            state = (p or {}).get("state")
            if state in ("waiting", "starting", "up"):
                said += (
                    ("; up at " if state == "up" else "; coming up at ")
                    + ", ".join(f"{label} {url}" for label, url in p["addresses"].items())
                    + "; it lands nothing"
                )
            elif state == "asked":
                said += f"; it is asked of the runner on {p.get('host')}"
            elif state == "held":
                said += f"; it waits for room on {p.get('host')}"
            elif state == "unlisted":
                said += f"; {preview_gone(p)}"
            elif p and state != "ask":
                said += "; it could not be brought up: " + (
                    f"sluice on {p.get('host')} lists it failed"
                    if state == "failed"
                    else (p.get("words") or "the runner gave no words").rstrip(".")
                    if state == "refused"
                    else (p.get("why") or "crew can't read it").rstrip(".")
                )
            else:
                said += f"; write on this card naming {unit}/{m['name']} to bring it up"
            out.append(said)
    return out


def made_running(units):
    """Whether any unit's made lines name a thing that must run (made_line), so its card says how to bring one up."""
    return any(
        "address" not in m and "branch" in m and "revision" in m
        for u in units
        for _, lines in u.get("made") or []
        for m in map(made_line, lines)
    )


def batch_card(f):
    """A batch's card (record 0031 §5, briefs.9): a one-tap notice titled by what the batch is about, from its units'
    subjects; its summary opening "N changes to read, nothing to approve" with each unit's paragraph after it, cut at
    whole sentences; the reviewer's summary on its face as inline Markdown, a paragraph per unit with its bolt, and
    under it what the unit's stages recorded as made (made_said); its details opening with the one link to the batch's
    reading session, then where notes go and every unit with its bolt, paragraph and made lines, and how to bring a
    thing that must run up (TRY) when one is carried. f: n, previous (the batch before) or None, units ([{unit, bolt,
    subject, paragraph, made, up}], made [(stage, [line])] and up {name: preview} as made_said takes them, either
    absent for none), link (the reading session's) or None."""
    n, units = f["n"], list(f["units"])
    subjects = list(dict.fromkeys(u["subject"] for u in units if u.get("subject"))) or [u["unit"] for u in units]
    tail = f" (batch {n})"
    about = next(
        said
        for k in range(len(subjects), 0, -1)
        for said in [joined(subjects[:k] + ([f"{len(subjects) - k} more"] if k < len(subjects) else []))]
        if len(said) + len(tail) <= TITLE or k == 1
    )
    first = f"{plural(len(units), 'change')} to read, nothing to approve" + (
        f", since batch {f['previous']}." if f.get("previous") else "."
    )
    paragraphs = [f"{u['bolt']} · {u['unit']}: {u['paragraph']}" for u in units]
    notes = (
        "Notes go in the reading or in this card's note, naming the unit; each reaches the planner as your words, who "
        "hands it on to the unit's work, and the units go on building whatever you do with this card."
    )
    made = {u["unit"]: made_said(u["unit"], u.get("made") or [], u.get("up")) for u in units}
    tried = f"\n\n{TRY}" if made_running(units) else ""
    background = (
        (f"Read it all in one crit reading: {f['link']}\n\n" if f.get("link") else "")
        + notes
        + "\n\n"
        + "\n\n".join(
            f"{u['unit']} ({u['bolt']})\n{prose(u['paragraph'], 10**6)}" + "".join(f"\n{m}" for m in made[u["unit"]])
            for u in units
        )
        + tried
    )
    summary = (
        "\n\n".join(
            f"**{u['bolt']} · {u['unit']}**\n\n{u['paragraph'].strip()}"
            + ("\n\n" + "\n".join(made[u["unit"]]) if made[u["unit"]] else "")
            for u in units
        )
        + tried
    )
    shown = [markdown("The reviewer's summary", f"batch-{n}.md", summary)] + (
        [link(f"Read batch {n}", f["link"])] if f.get("link") else []
    )
    return built(
        f"batch/{n}",
        about[0].upper() + about[1:] + tail,
        "\n\n".join([first] + paragraphs),
        background,
        [(f"Read batch {n}", f["link"])] if f.get("link") else (),
        shown,
        urgency="whenever",
        kind="fyi",
        intent="tell",
    )


def proposal_rows(argvs):
    """The rows of a proposal's card from its commands alone, in order, each ("new", command): a unit or chore new to a
    bolt or the queue, once, at the command that adds it or moves it in. A drop, an amendment, a move out, an order or a
    new bolt is no row: it is drawn on the card's face and applies with it (briefs.13)."""
    new, seen, rows = new_units(argvs), set(), []
    for a in argvs:
        if (
            a.cmd in ("unit", "chore")
            and (a.sub == "add" or (a.sub == "move" and a.bolt != "queue"))
            and a.unit in new
            and a.unit not in seen
        ):
            seen.add(a.unit)
            rows.append(("new", a))
    return rows


def proposal_form(argvs):
    """The form of a proposal's card from its commands alone (proposal_card), by the count of units and chores it makes
    new: "approve", a hold-to-approve, when it makes none, or more than CARD_NEW, which link its reading session;
    "choice" for one; "multi" for one list, BOXES at most; "lists" for more, each list a question. Pending You's
    update_request changes neither a card's kind nor its questions, so a rewrite that moves its chain's card from one
    form to another is followed rather than changed (plan.raise_proposal_at)."""
    k = len(new_units(argvs))
    if not k or k > CARD_NEW:
        return "approve"
    return "choice" if k == 1 else "multi" if k <= BOXES else "lists"


def proposal_since(old_argvs, old_case, new_argvs, new_case):
    """What a proposal's rewrite changed, read against the proposal it replaces, as the card that follows the one the
    user answered says it (rail-cards "A follow-on card says what changed in the words its event gives"), from both
    proposals' commands, parsed, and cases: each unit or chore it makes new that the old did not, and each the old made
    new that it no longer does (new_units); each whose intent it words otherwise; each it newly drops, or no longer
    drops; how many of its other commands changed; and that its case is rewritten. Sentences, [] when its commands and
    its case are the old's."""

    def intents(argvs):
        return {
            a.unit: " ".join(a.intent.split())
            for a in argvs
            if a.cmd in ("unit", "chore") and a.sub in ("add", "amend", "split") and getattr(a, "intent", None)
        }

    def drops(argvs):
        return [a.unit for a in argvs if a.cmd in ("unit", "chore") and a.sub == "drop"]

    was, now = new_units(old_argvs), new_units(new_argvs)
    added, gone = [u for u in now if u not in was], [u for u in was if u not in now]
    dropping, undropped = (
        [u for u in drops(new_argvs) if u not in drops(old_argvs)],
        [u for u in drops(old_argvs) if u not in drops(new_argvs)],
    )
    old_i, new_i = intents(old_argvs), intents(new_argvs)
    worded = [u for u in new_i if u in old_i and new_i[u] != old_i[u]]
    named = set(added + gone + dropping + undropped)

    def others(argvs):  # every other command, its words of intent left to worded
        return [
            tuple(sorted((k, repr(v)) for k, v in vars(a).items() if k not in ("do", "label", "intent")))
            for a in argvs
            if getattr(a, "unit", None) not in named
        ]

    o, n = others(old_argvs), others(new_argvs)
    changed = max(
        sum(max(n.count(k) - o.count(k), 0) for k in set(n)), sum(max(o.count(k) - n.count(k), 0) for k in set(o))
    )
    said = ([f"It adds {joined(added)}."] if added else []) + ([f"It no longer adds {joined(gone)}."] if gone else [])
    said += (
        [
            f"It words {worded[0]}'s intent otherwise."
            if len(worded) == 1
            else f"It words the intents of {joined(worded)} otherwise."
        ]
        if worded
        else []
    )
    said += ([f"It drops {joined(dropping)}."] if dropping else []) + (
        [f"It no longer drops {joined(undropped)}."] if undropped else []
    )
    said += [f"It changes {plural(changed, 'other command' if said else 'command')}."] if changed else []
    return said + (
        ["Its case is rewritten."] if " ".join((old_case or "").split()) != " ".join((new_case or "").split()) else []
    )


def proposal_card(f):
    """A proposal's card (record 0031 §5, plan-proposals): titled "Plan change to <bolt>: <counts>", with no number and
    no question; a sentence of what the planner proposes and why, from its case, and what the user does with it; one
    checkbox list, a box only for each unit or chore new to a bolt or the queue, ticked, in groups of five, and nothing
    else to tap, what else it changes drawn and applied with it; a lone new unit the choice of its two sides, Pending
    You's lists holding two at least; a hold-to-approve of low risk when it makes no unit or chore new, declined with a
    note to keep what it drops or amends, or more than CARD_NEW, which link its reading session; a paragraph per new
    and dropped unit on its face as inline Markdown; the change drawn at twice the density and as text. f: n, first
    (the first proposal of its chain, its key's), state, case, before and after (the plan at the tip and as its
    commands leave it), argvs (its commands, parsed), session (the
    reading session's link) or None. Also handed back: the boxes, each {id, unit, is: new, ticked: true}, and whether
    the card needs its reading session."""
    n, argvs = f["n"], list(f["argvs"])
    f.get("state", "open") == "open" or fail(f"proposal {n} is {f['state']}: it is closed, so it has no card")
    d = drawn(f["before"], f["after"], argvs)
    counts = ", ".join(f"{d['counts'][c]} {c}" for c, _ in COUNTS if d["counts"][c])
    headings = [s["heading"] for s in d["sections"]] or [old for old, _ in d["renames"]]  # a rename draws no section
    room = TITLE - len(f"Plan change to : {counts}")
    to = next(
        said
        for k in range(len(headings), 0, -1)
        for said in [joined(headings[:k] + ([f"{len(headings) - k} more"] if k < len(headings) else []))]
        if len(said) <= room or k == 1
    )
    title = f"Plan change to {to}" + (f": {counts}" if counts else "")
    new, made, units, rows = new_units(argvs), {a.unit: a for _, a in proposal_rows(argvs)}, {}, []
    starting = {a.bolt for a in argvs if (a.cmd, a.sub) == ("bolt", "start")}
    for a in argvs:  # the new units and the dropped ones, in the order the commands name them, for the face
        if a.cmd not in ("unit", "chore") or a.unit in units:
            continue
        if made.get(a.unit) is a:
            units[a.unit] = a
            # Started as plan.started reads it, on the plan at the tip: the plan the commands leave is built with no runner.
            into, was, now = (
                a.bolt or None,
                f["before"].item(a.unit),
                f["after"].item(a.unit),
            )  # never `to`, the title's
            tip = f["before"].bolt(into) if into else None
            words = new_row_words(
                a.sub,
                a.unit,
                into,
                a.repo if a.sub == "add" else was.get("Repo") if was else None,
                d["came_from"].get(a.unit),
                tip is not None and tip.get("Path") == "flume",
                into in starting,
                now.all("After") if now else [],
            )
            rows.append(
                {
                    "id": f"add:{a.unit}",
                    "unit": a.unit,
                    "is": "new",
                    "ticked": True,
                    "label": words["go"],
                    "detail": d["intent"].get(a.unit) or "",
                    **{k: words[k] for k in ("went", "leave", "left")},
                }
            )
        elif a.sub == "drop" and a.unit not in made:
            units[a.unit] = a
    session = len(new) > CARD_NEW
    shape = proposal_form(argvs)
    also = bool(d["dropped"] or d["amended"])  # it drops or amends a unit, which no box asks

    def option(r, box=True):
        """A row's choice: on a box, its consequence what happens kept and, whole after "Left out, ", what happens not;
        a lone unit's going ahead, what happens kept alone."""
        left = " Left out, " + r["left"]
        return {
            "id": r["id"],
            "label": cut(r["label"], LABEL),
            "detail": by_words(r["detail"], DETAIL),
            "consequence": by_words(r["went"], DETAIL - len(left)) + left if box else by_words(r["went"], DETAIL),
        }

    if shape == "approve":
        how = ["Approved, all of it applies."] + (
            ["Declined, none of it does, and your note tells the planner what to keep."] if also and not session else []
        )
        form = dict(
            kind="approve",
            intent="approve",
            recommendedIds=["approve"],
            approve={"action": f"Apply the plan change to {to}", "risk": "low", "reversible": True},
        )
    elif shape == "choice":
        r = rows[0]
        how = []  # its two choices say what happens
        options = [
            option(r, box=False),
            {
                "id": "unticked",
                "label": cut(r["leave"], LABEL),
                "consequence": by_words(r["left"][0].upper() + r["left"][1:], DETAIL),
            },
        ]
        form = dict(kind="choice", intent="decide", options=options, recommendedIds=[r["id"]])
    else:
        how = ["Each new unit below goes ahead as proposed unless you leave it out."]
        g = -(-len(rows) // BOXES)
        sizes = [len(rows) // g + (1 if k < len(rows) % g else 0) for k in range(g)]
        groups = [rows[sum(sizes[:k]) : sum(sizes[: k + 1])] for k in range(g)]
        lists = [
            {
                "options": [option(r) for r in grp],
                "multi": {"min": 0, "max": len(grp)},
                "recommendedIds": [r["id"] for r in grp],
            }
            for grp in groups
        ]
        form = (
            dict(kind="multi", intent="decide", **lists[0])
            if g == 1
            else dict(
                intent="decide",
                about={"kind": "other", "title": cut(f"Plan change to {to}", ABOUT)},
                questions=[
                    dict(id=f"rows-{k}", kind="multi", title=f"The change, part {k} of {g}: each row as proposed", **q)
                    for k, q in enumerate(lists, 1)
                ],
            )
        )
    if shape != "approve" and also:
        how.append("What it drops or amends applies with it.")
    staying = list(dict.fromkeys(a.bolt for a in argvs if stays_of(a)))  # each bolt it marks to stay, said on its face
    if staying:
        how.append(
            f"{joined(staying)} "
            + (
                "stays unlanded until you say to land it."
                if len(staying) == 1
                else "stay unlanded until you say to land them."
            )
        )
    case = prose(f["case"], 10**6)
    said = (f"Read it all in its crit reading: {f['session']}\n\n" if f.get("session") else "") + " ".join(
        [SENTENCE.split(case)[0] if case else ""] + how
    )
    paragraphs = []
    for u, a in units.items():
        if a.sub == "drop":
            paragraphs.append(f"**Drop {u}**\n\n{d['intent'].get(u) or ''}\n\nWhy: {a.reason}")
        else:
            where = (
                f"from {d['came_from'].get(u) or 'the queue'} into {a.bolt}"
                if a.sub == "move"
                else (f"into {a.bolt}" if a.bolt else f"to the {a.repo} queue")
                + (f", before {a.before}" if a.before else "")
                + (f", after {joined(list(a.after))}" if a.after else "")
            )
            paragraphs.append(
                f"**{'Move' if a.sub == 'move' else 'Add'} {u}**\n\n{d['intent'].get(u) or ''}\n\nDirection: {where}."
            )
    named = ["dropped" if a.sub == "drop" else "new" for a in units.values()]
    shown = (
        [
            markdown(
                f"The {joined([w for w in ('new', 'dropped') if w in named])} units",
                f"proposal-{n}-units.md",
                "\n\n".join(paragraphs),
            )
        ]
        if paragraphs
        else []
    )
    shown += [
        {
            "kind": "image",
            "title": "The change, once approved",
            "ref": f"proposal-{n}.png",
            "upload": True,
            "caption": CAPTION,
        },
        {
            "kind": "code",
            "lang": "text",
            "title": "The change, in text",
            "ref": f"proposal-{n}.txt",
            "lines": d["lines"],
        },
    ]
    background = f["case"].strip()
    links = [(f"Read proposal {n}", f["session"])] if f.get("session") else ()
    out = built(
        f"proposal/{f.get('first') or n}",
        title,
        said,
        background,
        links,
        shown,
        picture=picture.draw(d["sections"]),
        **form,
    )
    out.update(boxes=[{k: r[k] for k in ("id", "unit", "is", "ticked")} for r in rows], session=session)
    return out


# ------------------------------------------------------------------------------------- what a card follows


def posted_cards(entries):
    """Each card the run record's entries show posted, oldest first: {key, card, by, state, rows}, by the agent its post
    names, its state None while it is open, else its close's, closed, withdrawn, declined or lost, and rows, how many
    rows a kit's landings card left that can land when it closed, as its close's Rows says (plan.landings_step), else
    0."""
    out = []
    for e in entries:
        if e.get("Act") == "card.post" and e.get("Card") and not e.get("Refused"):
            out.append({"key": e.get("Key") or "", "card": e["Card"], "by": e.get("By"), "state": None, "rows": 0})
        elif e.get("Act") == "card.close" and e.get("Card") and not e.get("Refused"):
            for c in out:
                if c["card"] == e["Card"] and c["state"] is None:
                    c["state"] = e.get("State") or "closed"
                    c["rows"] = int(e["Rows"]) if re.fullmatch(r"\d+", str(e.get("Rows") or "")) else 0
    return out


def follows_of(kind, thing, entries, by):
    """The card a card of kind posted in the name of `by` follows, so one thing's chain reads as one thread on the
    phone (record 0031 §5), from the run record's entries, oldest first: its id, or None. Only a card the entries show
    posted in by's own name is followed, since Pending You takes `follows` only to a card of the asker's own and
    refuses the post otherwise (briefs.11, read 2026-10-20). A landing raised again follows the bolt's last landing
    card once that is closed, as a defect note holds it; a deploy follows its environment's last deploy card when the
    user declined it, else nothing, never a landing's card, whose landings its face names (briefs.13); a step follows
    the step card raised after its environment's last deploy card, else that card. A proposal, a batch and a record
    follow nothing. A card lost to its owner is followed by none. A kit's landings card follows the kit's last one in
    by's name only once the user answered it and it closed with rows left that can land (rail-cards "An answered landings
    card closes once each bolt it ticked has landed, been held or stopped"), else nothing. thing: a bolt's landing's {bolt}, a kit's landings card's {kit}, a
    deploy's {env, head, after}, a step's {env, key, answered}. A step's card follows answered, the last card of its
    own step the user answered, for a host that recorded the step after that answer (record 0070), else the step card
    raised after its first-recorded environment's last deploy card, counting a card whose Heads name that environment
    (heads_envs), else that deploy card. A deploy's card follows after, the step card it waited on, closed once each
    such step is done (record 0070), else its last declined card."""
    cards = [c for c in posted_cards(entries) if c["state"] != "lost" and c["by"] == by]
    if kind == "land" and "kit" in thing:
        mine = [c for c in cards if c["key"] == f"land/{thing['kit']}"]
        return mine[-1]["card"] if mine and mine[-1]["state"] == "closed" and mine[-1]["rows"] else None

    def landing(bolt):  # a bolt's landing cards, keyed by the bolt, or by its head before record 0031
        return [c for c in cards if c["key"] == f"land/{bolt}" or c["key"].startswith(f"land/{bolt}/")]

    if kind == "land":
        mine = landing(thing["bolt"])
        return mine[-1]["card"] if mine and mine[-1]["state"] else None
    if kind == "deploy":
        if thing.get("after"):
            return thing["after"]
        mine = [c for c in cards if c["key"] == f"deploy/{thing['env']}"]
        return mine[-1]["card"] if mine and mine[-1]["state"] == "declined" else None
    if kind == "step":
        if thing.get("answered"):
            return thing["answered"]
        deploys = [i for i, c in enumerate(cards) if c["key"] == f"deploy/{thing['env']}"]
        if not deploys:
            return None
        steps = [
            c
            for c in cards[deploys[-1] + 1 :]
            if c["key"].startswith("op/")
            and c["key"] != thing.get("key")
            and thing["env"] in heads_envs(entries, c["card"], c["key"])
        ]
        return (steps[-1] if steps else cards[deploys[-1]])["card"]
    return None


def heads_envs(entries, card, key):
    """The environments a step card names, from the Heads its last post or change recorded, <env>@<to> or <env> each;
    its key's, op/<env>/<n>, alone for a card recording none (record 0070 Decision 3)."""
    heads = None
    for e in entries:
        if e.get("Act") in ("card.post", "card.update") and e.get("Card") == card and not e.get("Refused"):
            heads = e.get("Heads")
    return [w.partition("@")[0] for w in heads.split()] if heads else [key.split("/")[1]]


# ------------------------------------------------------------------------- a card asked again (record 0031)

STANDS = "stands"  # the State of a follow-on crew withheld, its earlier card's answer standing (plan.card_posted)
GIVEN = (
    "given back"  # the State of a post Pending You answered with no new card, refused (given_back, plan.card_posted)
)


def standing(entries, key, owner):
    """The card whose answer stands under a row's key (rail-cards "A follow-on with nothing changed is not posted"):
    the one the owner's newest post under the key names when that post is a follow-on crew withheld (State stands);
    None once a card is posted under it after, or when none was withheld. A post Pending You refused changes nothing,
    having shown the user nothing. entries are in the order they were written."""
    card = None
    for e in entries:
        if e.get("Act") != "card.post" or e.get("Key") != key or e.get("By") != owner:
            continue
        if e.get("State") == STANDS:
            card = e.get("Card")
        elif not e.get("Refused"):
            card = None
    return card


def answered_before(entries, follows, key, owner):
    """The card the user answered that a post under a row's key comes after (rail-cards "A follow-on card gives the answer
    crew recorded at the earlier card's close"), from the run record's entries, oldest first: the card the post follows (follows)
    when its close shows it closed or declined, else the card whose answer stands under the key (standing). As {card,
    posted, answered, answer}: when its last post and its close were recorded, as the run record writes them, and what
    the user answered as its close recorded it (answer_said), None when it recorded none; None when the post follows
    no card the user answered."""

    def last(act, card):
        return next(
            (e for e in reversed(entries) if e.get("Act") == act and e.get("Card") == card and not e.get("Refused")),
            None,
        )

    shut = last("card.close", follows) if follows else None
    card = (
        follows if shut and (shut.get("State") or "closed") in ("closed", "declined") else standing(entries, key, owner)
    )
    if not card:
        return None
    shut, post = last("card.close", card) or {}, last("card.post", card) or {}
    return {"card": card, "posted": post.get("At"), "answered": shut.get("At"), "answer": shut.get("Answer")}


def said_at(at, day=None):
    """A run record's time as a card says it, YYYY-MM-DD HH:MM UTC, its date left off when it is that of day, another
    time of the run record's."""
    m = re.fullmatch(r"(\d{4}-\d\d-\d\d)T(\d\d:\d\d)(?::\d\d)?Z", at or "")
    if not m:
        return at
    return f"{m.group(2)} UTC" if day and day.startswith(m.group(1)) else f"{m.group(1)} {m.group(2)} UTC"


def sentences(said):
    """Sentences said after a colon: each ending as a sentence ends, the first begun in lower case unless its first
    word holds a capital past its first letter, a name as GitHub or UTC."""
    out = [s if s[-1] in ".!?…" else s + "." for s in (x.strip() for x in said) if s]
    if out and out[0][1:].split(" ", 1)[0] == out[0][1:].split(" ", 1)[0].lower():
        out[0] = out[0][0].lower() + out[0][1:]
    return " ".join(out)


def answered_opening(earlier, since):
    """The paragraph a card opens with when it follows one the user answered (rail-cards "A follow-on card opens with one
    paragraph on the user's answer and what changed"): that they answered the card before it, when that card was posted and by when crew
    recorded their answer, what they answered, and what changed since, the event's sentences (since); None when the
    event gives nothing changed, so the card is not posted. earlier as answered_before gives it."""
    said = [s for s in since or [] if s and s.strip()]
    if not said:
        return None
    posted, answered = earlier.get("posted"), earlier.get("answered")
    times = (f", posted {said_at(posted)}" if posted else "") + (
        f", by {said_at(answered, posted)}" if answered else ""
    )
    what = earlier.get("answer") or "crew holds no record of what you answered"
    return f"You answered the card before this one{times}: {what}. Since then: {sentences(said)}"


def stands_said(earlier):
    """What crew records and says of a follow-on it withholds, nothing having changed since the user answered the card
    before it (earlier, as answered_before gives it), in its own words."""
    by = f" by {said_at(earlier['answered'])}" if earlier.get("answered") else ""
    return f"Not posted: nothing has changed since the user answered {earlier['card']}{by}, so their answer stands"


def deploy_since(earlier, head):
    """What changed since the user answered a deploy's card, as the card offered again says it: the head offered now
    and the one they answered on (earlier, the followed card's recorded head or the one they approved), or that crew
    holds no record of that one; nothing when the head is the one they answered on."""
    if earlier and (head.startswith(earlier) or earlier.startswith(head)):
        return []
    return [
        f"The offer is now {head[:7]}, where you answered on {earlier[:7]}."
        if earlier
        else f"The offer is now {head[:7]}, and crew holds no record of the head you answered on."
    ]


def step_since(followed, env, n, to=None, hosts=None):
    """What changed since the user answered the card a step's card follows, from that card's key (followed): hosts,
    when it is the same step's card, those that recorded the step since, which that answer did not settle (record
    0070); its deploy's, deploy/<env>, ended, and this is its step n; a step's before it, op/<env>/<m>, is behind them,
    and this is step n; nothing for any other key, or none."""
    if hosts:
        return [
            f"{joined(list(hosts))} {'has' if len(hosts) == 1 else 'have'} recorded this step, which that answer did not settle."
        ]
    m = re.fullmatch(r"op/[a-z0-9][a-z0-9-]*/(\d+)", followed or "")
    if m:
        return [f"Step {m.group(1)} is behind you, and this is step {n}."]
    if followed == f"deploy/{env}":
        return [f"The deploy{f' of {to[:7]}' if to else ''} to {env} ended, and this is its step {n}."]
    return []


def opened(card, opening, follows):
    """A card that follows one the user answered, its summary opening with what they answered and what changed since
    (answered_opening), cut again at whole sentences, and its details opening with it too; following that card,
    follows, when its builder set none."""
    context = dict(
        card["context"], background="\n\n".join(x for x in (opening, card["context"].get("background")) if x)
    )
    return dict(
        card, summary=prose(f"{opening}\n\n{card['summary']}"), context=context, follows=card.get("follows") or follows
    )


# ---------------------------------------------------------------------------------------- the act's decisions

ROWS = (
    (re.compile(r"^proposal/(\d+)$"), "proposal/{}"),
    (re.compile(r"^batch/(\d+)$"), "batch/{}"),
    (re.compile(r"^land/([a-z0-9][a-z0-9-]*)$"), "bolt/{}"),
    (re.compile(r"^deploy/([a-z0-9][a-z0-9-]*)$"), "env/{}"),
    (re.compile(r"^op/([a-z0-9][a-z0-9-]*)/\d+$"), "env/{}"),
    (re.compile(r"^record/([a-z0-9][a-z0-9-]*)/(\d{4})(?:/[0-9a-f]{7,40})?$"), "record/{}/{}"),
    (re.compile(r"^cancel/([a-z0-9][a-z0-9-]*)$"), "unit/{}"),
)
# What update_request takes of a card crew built. It changes neither a card's kind nor its questions, so a card whose
# kind changed, or one that carries questions, a proposal's rows in lists, is followed by a new card (revision).
CHANGED = (
    "title",
    "summary",
    "context",
    "artifacts",
    "approve",
    "options",
    "multi",
    "recommendedIds",
    "action",
    "rationale",
    "urgency",
    "blocking",
)
DEAD = "An older copy of this card was lost: dismiss it in the app."
# The fewest characters Pending You takes in an idempotencyKey (post_request's schema, pendingyou 0.35.1), and what
# fills a shorter key of crew's out to it: no row key, label or revision holds it, so a filled key is no other row's.
KEY_LEAST, FILL = 8, "_"


def row_object(key, kits=()):
    """The run record's object of one of crew's cards' keys, the row's: a proposal's, a batch's, a kit's for its
    landings card, land/<kit> where kits, the drive's kits (plan.drive_kits), hold it, else a bolt's for
    its reading or an old landing card of its own, an environment's for its deploy and steps, a record's, under record
    0031's key or the key with the commit after it, record/<kit>/<number>/<commit>, as the design agent posted it
    before, and a unit's for its cancel card, cancel/<unit>, a chore's too, whose name no unit shares; None for any
    other key."""
    m = re.fullmatch(r"land/([a-z0-9][a-z0-9-]*)", key or "")
    if m and m.group(1) in kits:
        return f"kit/{m.group(1)}"
    for pattern, obj in ROWS:
        m = pattern.match(key)
        if m:
            return obj.format(*m.groups())
    return None


def record_keys(entries, obj, by, kits=()):
    """The keys under which the agent `by` holds a decision record's card open, the record's object obj, in either
    form (row_object, kits as it takes them), in the order of their first post; entries are in the order they were
    written."""
    keys = dict.fromkeys(
        e["Key"]
        for e in entries
        if e.get("Act") == "card.post" and e.get("By") == by and e.get("Key") and row_object(e["Key"], kits) == obj
    )
    return [k for k in keys if card_under(entries, k, by)]


def adopt_line(card, owner):
    """The line that adopts a card crew posted in no session (briefs.16): the owner's own get_request under its name
    reads the card on the host's connection, and the fleet's wake mod then wakes the owner's idle session on its
    answer."""
    return f"call get_request (requestId {card}, name {owner})"


def told_to(owner, caller):
    """Whom crew tells a card's adopting line (roles.4): its owner when the command that raised it is not the owner's,
    a landing found on another's rail read or the deployer's offer; None when it is, a proposal in the planner's own
    shell."""
    return owner if caller != owner else None


def change_args(card, note):
    """update_request's arguments for a card crew built again, but the card's id, name and version: what it takes of
    the card, its face emptied when the card carries none now, so a step's words a face held whole go once its title
    or its step holds them, and the change note the user sees."""
    return dict(
        {k: card[k] for k in CHANGED if k in card}, artifacts=card.get("artifacts") or [], changeNote=cut(note, NOTE)
    )


# The statuses get_request gives a card that waits on nobody any more: picked up or acked (resolved, or closed),
# withdrawn, or expired. An answered card acked reads resolved (Pending You's ack_answer, read 2026-10-19), and
# pendingyou 0.35.1 gives no `closed` (its wake mod's CLOSED).
ENDED = ("resolved", "closed", "cancelled", "expired")
# Of those, the ones whose close the run record keeps as closed rather than withdrawn.
ACKED = ("resolved", "closed")


def ended(got):
    """The state crew records a card in once get_request gives it ended in Pending You by another hand than crew's
    close, so crew can neither change nor close it, and the run record must say it closed: "closed" when it is
    resolved, answered and picked up or acked, or closed, "withdrawn" when it is cancelled or expired, and None for any
    other reply. The
    mac-studio deploy card of 2026-10-19 was resolved by the after-deploy step's card posted following it, refused
    every close and change for six hours after, and no later offer of mac-studio reached the user."""
    status = got.get("status") if isinstance(got, dict) else None
    return None if status not in ENDED else "closed" if status in ACKED else "withdrawn"


def revision(got, kind_changed=False, questions=False, anew=False):
    """How crew puts a changed card before the user, from get_request's answer, whether the card's kind changed,
    whether the card crew built again carries questions, and whether what it asks changed since the user could answer
    it (anew): "change", the card changed in place, while it waits on them; "follow" when its kind changed or it
    carries questions, which update_request never changes (CHANGED): a card changed in place would keep its old
    questions under its new title, as proposal 140's did over proposal 139's rows on 2026-10-18. Once they have
    answered it, which Pending You changes no longer, picked up or acked since or not, "leave", the card left as it
    is, since an answered card is final for what it asked and the act their answer calls for goes on (record 0031 §1
    and §3): a change to what it offers, a reading's link, a preview's addresses, never
    closes it or asks again; only when what it asks changed, its kind or anew, a head that moved after the answer among
    them (head_anew), "follow", the new card following it (Pending You's guide, "Follow up with a new card"), or
    "ended" when Pending You has ended it already (ended), as it has a card withdrawn or expired unanswered."""
    state = ended(got)
    answered = state == "closed" or isinstance(got, dict) and got.get("status") == "answered"
    if answered and not (kind_changed or anew):
        return "leave"
    if state:
        return "ended"
    return "follow" if answered or kind_changed or questions else "change"


# Pending You's refusal of a change or a close of a card whose thread holds a question its owner asked the person, which
# asks that the change go on a new card that follows it: "You asked your person something in this thread; put it on a
# new card with follows instead of closing this one." (75 of crew's closes on deneb from 2026-11-16 to 2026-12-03), and
# its earlier words for the same, "Your latest message asks them something."
FOLLOW_ASKED = re.compile(r"new card with follows|asked your person something|asks them something", re.I)


def follow_asked(words):
    """Whether Pending You's words refusing a card's change or close ask that the change go on a new card that follows
    the card (FOLLOW_ASKED), as it refuses any change to one whose thread holds a question its owner asked the person."""
    return isinstance(words, str) and bool(FOLLOW_ASKED.search(words))


# What crew says in a card's thread, in its owner's name, before it sends again a close Pending You refused for a
# question in that thread (reply_due): words that ask the person nothing, so the thread's latest message from its owner
# no longer asks them anything. Pending You lets a card close once its owner's latest message asks nothing, as it let
# afterthought-planner's proposal/673 card and boomdrive-planner's batch/124 card close on 2026-12-05 and 2026-12-08
# after a reply that asked nothing, each refused before it as the deploy card req_f55311fa240a4bee810b was, whose
# owner's last message ended `I'll come back with a single "go?"` (read on deneb 2026-12-09).
ASKS_NOTHING = "Nothing on this card waits on you any more, so it closes now."


def reply_due(got, words):
    """Whether crew replies in a card's thread, ASKS_NOTHING, before it sends again a close Pending You refused (words): when
    the refusal asks for a card that follows it (follow_asked), the card's thread holding a question its owner asked
    the person, and the owner's latest message in the thread, as get_request gave it (got), is not ASKS_NOTHING already, so a
    close refused again after the reply is recorded refused and never replied to twice."""
    if not follow_asked(words):
        return False
    said = [
        m
        for m in (got.get("messages") if isinstance(got, dict) else None) or []
        if isinstance(m, dict) and m.get("author") == "agent"
    ]
    return not said or said[-1].get("body") != ASKS_NOTHING


def held_as(entries, card):
    """The key a card's newest post the run record holds names, and whether crew holds the card open as that key's
    card in the name it was posted in (card_under): (key, True) for a key's card, (key, False) for one a newer card of
    its owner's under the key took the place of, or one the run record holds closed though Pending You may still hold
    it open, and (None, False) for a card the record holds no post of. entries are in the order they were written."""
    key, by = None, None
    for e in entries:
        if e.get("Act") == "card.post" and e.get("Card") == card and not e.get("Refused"):
            key, by = e.get("Key"), e.get("By")
    return key, bool(key) and card_under(entries, key, by) == card


def follow_refused(entries, card):
    """The words of the refusal of a card's last close or change the run record holds, when Pending You refused it
    asking that the change go on a new card that follows it (follow_asked), so the card's next change is that card and
    not the close tried again; None when its last close or change went through, was refused in other words, or there
    was none. entries are in the order they were written."""
    said = None
    for e in entries:
        if e.get("Card") == card and e.get("Act") in ("card.close", "card.update"):
            said = e.get("Refused") if follow_asked(e.get("Refused")) else None
    return said


def form_asked(entries, card):
    """The form a card of crew's took at its last post or change the run record holds done, its Form, or None for a
    hold-to-approve or one posted before crew recorded forms: a deploy's card posted as boxes before record 0070,
    which crew reads only to withdraw it, or follow it with the hold-to-approve (ops.raise_deploy)."""
    form = None
    for e in entries:
        if e.get("Act") in ("card.post", "card.update") and e.get("Card") == card and not e.get("Refused"):
            form = e.get("Form")
    return form


def head_asked(entries, card):
    """The head a card of crew's asks about as the run record's entries hold it, oldest first: the Head of the last
    post or change of the card recorded done, or None when it records none, as one made before crew recorded heads."""
    head = None
    for e in entries:
        if e.get("Act") in ("card.post", "card.update") and e.get("Card") == card and not e.get("Refused"):
            head = e.get("Head")
    return head


def head_anew(entries, card, head):
    """What a landing's or a deploy's card asks anew at head, as row_card_change takes it (anew): None when no card is
    held or it asks about head already, so a card the user answered is left as it is (revision); once the head moved
    since the card they could answer, {"approved": the head it asked about}, "" when the run record holds none, since
    crew then can't tell which head they approved and asks again rather than take their answer for this one (read.1)."""
    if not card:
        return None
    asked = head_asked(entries, card)
    return None if asked == head else {"approved": asked or ""}


def post_key(entries, key, by, label, spent=0):
    """The idempotency key crew posts its card under a row's key with, from the drive's own run record's entries:
    the row's key qualified by the drive's label, <key>@<label>, for its first card, and for each card after one of
    `by`'s under it (answered and followed, declined, withdrawn or lost), that key with the card's revision,
    <key>@<label>:<n> (key_revision), since Pending You gives a key's card back as long as it keeps it and takes one key
    per question.
    The label is in the key because every drive's main level posts under the host's one sign-in (record 0031 §6)
    and a row's key is its drive's alone: one drive's batch 16 was given another drive's batch 16 card, closed four days
    before, when both were sent as batch/16 (briefs.16, 2026-10-26). The run record keeps the row's key, and the key's
    first part is still crew's (plan.crews_key). A card still open under the key keeps its own key, so posting it again
    gives it back. A key shorter than Pending You takes is filled out to KEY_LEAST at its end with FILL, the same on
    every post (batch 7's card on 2026-10-19, refused "idempotencyKey: Too small: expected string to have >=8
    characters")."""
    return sent_key(key, label, key_revision(entries, key, by, label, spent))


def sent_key(key, label, revision):
    """A row's key as crew sends it at a revision (post_key): <key>@<label> for the first, <key>@<label>:<n> after,
    filled out to KEY_LEAST with FILL."""
    sent = f"{key}@{label}"
    return (f"{sent}:{revision}" if revision > 1 else sent).ljust(KEY_LEAST, FILL)


def key_revision(entries, key, by, label, spent=0):
    """The revision of a row's key crew asks for `by`'s card under it, from the run record's entries: the revision of the
    card `by` holds open under the key, where its post recorded one, so posting it again gives it back; else the one
    after every revision the entries show spent (spent_revision, the open card left out of its count) and after spent,
    the highest a fuller read of the key's record found spent, so no revision is asked twice. Each post records the
    revision it asked (Revision), so the newest post the entries hold carries the key's revision forward however many
    of its cards have left the days they hold: counting them alone fell back as each day left, so that a kit's key, say
    land/switchboard-kit, asked :113 one day and :116 the next, revisions Pending You had spent, each given back
    (cards.DAYS).
    The count stands where no post recorded its revision: every card posted under the key in `by`'s name, closed or not,
    a card whose close Pending You refused asking for a card that follows it still counting (afterthought's
    deploy/chuck-herdr-alpha card req_e75bad1d53b2437fb752 followed req_f55311fa240a4bee810b, and once req_e75bad1d closed,
    counting closed cards alone asked its revision again, 2026-12-04, bafb266)."""
    held = card_under(entries, key, by)
    if held:
        own = [
            revision_of(e, key, label)
            for e in posts_under(entries, key, by)
            if e["Card"] == held and not e.get("Refused")
        ]
        if own and own[-1] is not None:
            return own[-1]
    return max(spent_revision(entries, key, by, label, held), spent) + 1


def spent_revision(entries, key, by, label, held=None):
    """The highest revision of a row's key the run record's entries show spent in `by`'s name, 0 for none: the highest a
    post under it asked (revision_of), Pending You's giving a card back among them, since a key it answers with a card is
    spent; and, for posts recorded before crew recorded a post's revision, as many as the cards posted under it, held
    left out, and the posts given back whose revision is not recorded, each of which spent a revision."""
    mine = posts_under(entries, key, by)
    posted, _ = given_under(entries, key, by)
    unread = sum(1 for e in mine if e.get("Refused") and e.get("State") == GIVEN and revision_of(e, key, label) is None)
    asked = [r for r in (revision_of(e, key, label) for e in mine if e["Card"] != held) if r is not None]
    return max([len(posted - {held}) + unread] + asked)


def posts_under(entries, key, by):
    """`by`'s posts under a row's key that name a card, done or given back, in written order."""
    return [
        e
        for e in entries
        if e.get("Act") == "card.post" and e.get("Key") == key and e.get("By") == by and e.get("Card")
    ]


def key_posted(entries, key, by):
    """Whether the run record's entries hold a card posted under a row's key in `by`'s name, done or given back: where
    they hold none, the key is new or its last post is older than the days they hold, and only a read of the key's
    whole record tells its revision (key_revision's spent)."""
    return bool(posts_under(entries, key, by))


def revision_of(e, key, label):
    """The revision of a row's key a post of crew's under it asked, as its run record entry holds it: its Revision, or,
    for a post given back recorded before crew recorded a post's revision, the one its words name (given_said); None for
    any other post, whose revision only the count of the key's cards tells (spent_revision)."""
    r = e.get("Revision")
    if isinstance(r, int) or isinstance(r, str) and r.isdigit():
        return int(r)
    m = e.get("State") == GIVEN and re.search(
        rf"\bfor {re.escape(f'{key}@{label}')}(?::(\d+))?: it is no new card", e.get("Refused") or ""
    )
    return (int(m.group(1)) if m.group(1) else 1) if m else None


def given_under(entries, key, by):
    """What the run record shows a row's key was given in `by`'s name: each card posted under it, done, as a set; and
    each post Pending You answered with no new card, refused as given back (GIVEN), the card it named, one a post,
    in written order, since each spends the revision it asked. entries are in written order."""
    mine = posts_under(entries, key, by)
    return {e["Card"] for e in mine if not e.get("Refused")}, [
        e["Card"] for e in mine if e.get("Refused") and e.get("State") == GIVEN
    ]


def given_back(entries, key, by, card, got):
    """Whether Pending You answered a post under a row's key with no new card: with one it reports ended (ended), or
    one the key was given before (given_under) that `by` no longer holds open under it, closed or followed, either of
    which it gives back for a key it keeps; never the card `by` holds open under the key, which a post gives back by
    design. Such a card is never the row's open card (plan.card_posted), from the run record's entries and
    post_request's answer (got)."""
    posted, back = given_under(entries, key, by)
    return card != card_under(entries, key, by) and (ended(got) is not None or card in posted or card in back)


def given_said(card, asked, got):
    """What crew records and says of a post Pending You answered with a card it gave back (given_back): the card, the
    key asked, which names the revision spent (revision_of), and that crew asks past every revision it knows spent."""
    how = "ended already" if ended(got) else "an earlier card of its key"
    return f"Pending You gave back {card}, {how}, for {asked.rstrip(FILL)}: it is no new card, so crew asks past every revision of the key it knows spent"


def posted_again(card):
    """A card posted again under its key once its first copy was lost to its owner: its summary saying so first."""
    return dict(card, summary=prose(f"{DEAD}\n\n{card['summary']}"))


def close_words(got, outcome=None, reason=None):
    """The words a card's close carries, whole, from get_request's answer: for one the user answered, the outcome, or
    the reason; for one still waiting, the reason, or the outcome."""
    first, then = (outcome, reason) if got.get("status") == "answered" else (reason, outcome)
    return first if first is not None else then


def close_call(got, card, name, outcome=None, reason=None, here=False):
    """How crew closes a card, from get_request's answer: one the user answered acked at its version with what was
    done on it, the outcome, or, where the event gives only a reason, the reason as its outcome, and closed, never
    withdrawn, since a withdrawal is for a card nobody answered and the user reads the ack's words as what became of
    their answer (record 0031 §1; rail-cards "A card the user answered is closed, never withdrawn"); one still waiting withdrawn with the reason, or the
    outcome (close_words), or, with here, the user having answered it in a conversation, as a landing said in ops's
    pane is (plan.16), cancelled as answered there (Pending You's answeredHere) and closed. Either is cut to OUTCOME
    characters, since Pending You refuses a longer one (proposal 142's close on 2026-10-18: "outcome: Too big: expected
    string to have <=200 characters"); the run record keeps crew's words whole. The tool, its arguments, and the
    close's state as the run record keeps it."""
    words = close_words(got, outcome, reason)
    said = cut(words, OUTCOME) if isinstance(words, str) else words
    if got.get("status") == "answered":
        return (
            "ack_answer",
            {"requestId": card, "name": name, "expectedVersion": version_of(got, card), "outcome": said},
            "closed",
        )
    if here:
        return "cancel_request", {"requestId": card, "name": name, "reason": said, "answeredHere": True}, "closed"
    return "cancel_request", {"requestId": card, "name": name, "reason": said}, "withdrawn"


def declined(got):
    """The user's words declining an approval, as get_request gives a card's answer: "" when they gave none; None when
    the card is no approval they declined."""
    answer = got.get("answer") if isinstance(got, dict) and got.get("turn") == "agent" else None
    if not isinstance(answer, dict) or answer.get("approved") is not False:
        return None
    return text_of(answer.get("note")) or text_of(answer.get("text")) or ""


def declined_outcome(words):
    """A declined approval's close, in the user's words."""
    return f"Declined: {words}" if words else "Declined, with no words"


def upload_of(got, title):
    """The upload URL Pending You gave for the artifact titled so, from a post's or a change's uploads; None when it
    gave none."""
    ups = (
        [u for u in got.get("uploads") or [] if isinstance(u, dict) and isinstance(u.get("uploadUrl"), str)]
        if isinstance(got, dict)
        else []
    )
    hit = next((u for u in ups if u.get("title") == title), ups[0] if len(ups) == 1 else None)
    return hit["uploadUrl"] if hit else None


# ------------------------------------------------------------------------------------- reads and the bridge


def host_entries(record, label, host):
    """This host's run record entries for the label, the last DAYS days', oldest first: an owner posts from its own
    host, so its card acts are here before they reach the branch."""
    import datetime

    since = (datetime.datetime.now(datetime.timezone.utc).date() - datetime.timedelta(days=DAYS)).isoformat()
    return record.host_days(label, host, since)  # each day's file read only where it grew (record.day_entries)


def git_remote(cwd):
    """The origin remote of the folder a command runs in, as Pending You files by it, or None."""
    try:
        r = subprocess.run(
            ["git", "-C", cwd, "remote", "get-url", "origin"], capture_output=True, text=True, timeout=10
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return remote_of(r.stdout.splitlines()[0]) if r.returncode == 0 and r.stdout.strip() else None


def put(url, data, kind):
    """A file put to the upload URL Pending You gave for it, with its content type and crew's own User-Agent: None once
    it is there, else why not, in the words that say so. Pending You's host refuses urllib's own, Python-urllib/3.x,
    as a banned browser signature (403 Forbidden, "error code: 1010"), as every proposal card's picture was refused on
    2026-10-18; curl's and a named agent's are taken."""
    import urllib.error, urllib.request

    try:
        with urllib.request.urlopen(
            urllib.request.Request(url, data=data, method="PUT", headers={"Content-Type": kind, "User-Agent": AGENT}),
            timeout=CALL,
        ) as r:
            return None if 200 <= r.status < 300 else f"its upload answered {r.status}"
    except (OSError, urllib.error.URLError) as e:
        return f"its upload failed: {getattr(e, 'reason', None) or e}"


class Bridge:
    """One session with Pending You through the fleet's `pendingyou mcp`, as the agent `name`: opened with initialize
    and whoami, each call waiting CALL seconds for its reply. Every failure is a Refusal that ends with `later`, what to
    do about it; `held`, the (key, card) a change, close or read acts on, turns Pending You's "not found" into the lost
    card's refusal."""

    def __init__(self, name, later, held=None):
        self.name, self.later, self.held, self.buf, self.next, self.proc = name, later, held, b"", 0, None

    def __enter__(self):
        try:
            self.proc = subprocess.Popen(
                BRIDGE, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
            )
        except OSError as e:
            fail(f"crew could not start Pending You's bridge, `{' '.join(BRIDGE)}`: {e.strerror or e}. {self.later}")
        try:
            self.request(
                "initialize",
                {"protocolVersion": PROTOCOL, "capabilities": {}, "clientInfo": {"name": "crew", "version": "1"}},
            )
            self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
            self.call("whoami", {"name": self.name})
        except BaseException:
            self.end()
            raise
        return self

    def __exit__(self, *exc):
        self.end()

    def end(self):
        if not self.proc:
            return
        try:
            self.proc.stdin.close()
        except OSError:
            pass
        try:
            self.proc.wait(timeout=CLOSE)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.proc.stdout.close()
        self.proc = None

    def send(self, message):
        try:
            self.proc.stdin.write((json.dumps(message) + "\n").encode())
            self.proc.stdin.flush()
        except OSError as e:
            self.end()
            fail(f"crew could not write to Pending You's bridge: {e.strerror or e}. {self.later}")

    def line(self, what, deadline):
        fd = self.proc.stdout.fileno()
        while b"\n" not in self.buf:
            left = deadline - time.monotonic()
            if left <= 0:
                self.end()
                fail(f"Pending You did not answer {what} within {CALL} seconds. {self.later}")
            ready, _, _ = select.select([fd], [], [], left)
            if not ready:
                continue
            chunk = os.read(fd, 65536)
            if not chunk:
                self.end()
                fail(f"Pending You's bridge ended before it answered {what}. {self.later}")
            self.buf += chunk
        line, _, self.buf = self.buf.partition(b"\n")
        return line

    def request(self, method, params, what=None):
        """One request's reply message, matched by its id; other lines are skipped."""
        self.next += 1
        rid, what = f"crew-{self.next}", what or method
        self.send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        deadline = time.monotonic() + CALL
        while True:
            try:
                m = json.loads(self.line(what, deadline))
            except ValueError:
                continue
            if isinstance(m, dict) and m.get("id") == rid and "method" not in m:
                break
        if isinstance(m.get("error"), dict):
            self.end()
            fail(f"{bridge_said(m['error'])}. {self.later}")
        return m.get("result")

    def answer(self, tool, args):
        """A Pending You tool's answer as an object and None, or None and Pending You's words refusing it; refused as
        unread when it answers with no object."""
        result = self.request("tools/call", {"name": tool, "arguments": args}, tool)
        words = refused_by(result)
        if words is not None:
            return None, words
        got = reply_object(result)
        got is not None or fail(f"Pending You answered {tool} with nothing crew can read. {self.later}")
        return got, None

    def call(self, tool, args):
        """A Pending You tool's answer, as an object; refused in Pending You's words when it refuses, or as unread
        when it answers with no object."""
        got, words = self.answer(tool, args)
        if words is not None and self.held and lost(words):
            fail(lost_said(*self.held, words))
        if words is not None:
            fail(f"Pending You refused {tool}: {words}")
        return got
