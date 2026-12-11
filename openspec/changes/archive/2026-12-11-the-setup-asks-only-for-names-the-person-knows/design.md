# Design

## Context

See proposal.md for why. Four facts shape the approach.

- **What the setup asks today.** Step 6 of `plugin/skills/setting-up-crew/SKILL.md`, *The choices*, asks in one message for the repositories and the drive's name (on a Mac with no attach), the state repository, the Claude account's name, the review links' host, and the Mac's name where `hostname -s` is not in crew's form. *What you ask the person* lists the same. Step 8 writes the answers into the flake's `let`.
- **What the Claude account's name is.** It is a label crew gives the one Claude sign-in every role runs under. crew checks it as a name it accepts (`code.4`, `^[a-z0-9][a-z0-9-]*$`), shows it on the fleet page and in the host module's refusal of two accounts in one herdr session, and nothing signs in under it: step 11's `claude auth login` is the sign-in itself.
- **Why the Mac's name matters.** crew finds its host by `hostname -s` (`flake.2`; `services.crew.host` is that name), and every host name it takes is one it accepts (`code.4`). A Mac's own name, such as `Alices-MacBook-Pro`, has capitals, so the flake must give the Mac a lower-case name. nix-darwin's `networking.hostName` and `networking.localHostName` set the names `hostname -s` reads; its `networking.computerName`, left unset, leaves the name in System Settings' Sharing as the person gave it. crew's own activation, which compares `hostname -s` with `services.crew.host`, runs at `postActivation`, after nix-darwin has set the names (`nix/modules/darwin.nix`).
- **What no check reads.** The skill is an agent's instructions in Markdown. No check reads its words or form (host-setup's first requirement; Boom `no-task-reads-markdown`); `nix:test` finds the file by its path alone.

The rule pages this change touches: `core.md`; `briefs.md` (`plugin/skills/`); `flake.md` (`nix/templates/`); `docs.md` (`openspec/`). It edits none of them (`docs.7`).

## Goals / Non-Goals

**Goals:**
- The person is asked only for what is theirs to choose, and each name the setup makes for crew's own form is told to them before the flake is written.
- Where the Mac is renamed, the person sees why and both names.

**Non-Goals:**
- Any change to what crew checks of a name, or to the teams file, the host module or the template's values.
- The NixOS path of the setup, which the skill does not cover.
- The drive's label on an attached Mac, which the setup already makes and asks for no answer to (`crews-setup-takes-an-attached-macs-repositories-from-its-drive`).

## Decisions

**1. The setup asks only for the person's own choices.** Its one message of choices asks, each with its proposal: on a Mac with no attach, the drive's repositories and its name; the state repository; and the review links' host. Each is the person's plan or a place they will open. The quick start's decision lets the agent ask only to sign in, pay or choose (`the-quick-start-is-one-line-a-person-gives-their-agent`), and `briefs.6` has an agent never ask for what it can do itself. A name only crew's form needs is the agent's to make. Not taken: proposing each name and asking the person to confirm it. That is still a question about a name the person has no reason to choose.

**2. The Claude sign-in's name is the person's GitHub login in lower case.** The setup reads the login with `gh api user --jq .login` after GitHub's sign-in (step 5), as it already does for the state repository's proposal. A GitHub login holds only letters, digits and single hyphens, and never starts with a hyphen. So the login in lower case is always a name crew accepts (`code.4`), and no fallback is needed. Every role gets that name in the flake's `accounts`. The name stands for the person, who owns the sign-in. Not taken: the drive's label, which names the drive rather than whose sign-in it is, and which a second drive on another Mac would not share. Also not taken: Claude Code's own account, which is not signed in until step 11, after the flake is written, and whose email is no name crew accepts.

**3. The Mac's name is read as a drive's label is read.** Where `hostname -s` is not a name crew accepts, the setup takes it in lower case, with each space and each `_` read as `-`. This is the reading step 3 already gives a drive's name, so the setup has one reading for every label it makes. macOS's local host name holds only letters, digits and hyphens, so the reading gives a name on any Mac whose name the person has not set by hand. Where it still gives no name crew accepts, the setup stops before it edits the flake. It names what `hostname -s` gave, and writes no name it guessed (`read.1`). Not taken: reading every other character as `-` and trimming hyphens. That would give more Macs a name, but one the person might not recognise as their Mac's, for a case that rarely arises. Also not taken: asking the person for a name in crew's form, which Decision 1 rules out.

**4. The flake renames the Mac where its name changes.** The flake's `host` is the name of Decision 3, which keys the system and is `services.crew.host`. Where that differs from `hostname -s`, the flake also sets `networking.hostName` and `networking.localHostName` to it beside `system.primaryUser`, so the switch makes it the name `hostname -s` gives. It leaves `networking.computerName` unset, so the name in System Settings' Sharing stays as the person gave it. Since crew's activation runs after nix-darwin sets the names, it agrees with `services.crew.host` on the first switch. Not taken: keying crew's host by a name the Mac does not answer to, which `flake.2` rules out.

**5. Each name the setup makes is told in the message of choices.** The same one message that asks the choices also tells the person:
- the name crew gives their Claude sign-in;
- where the Mac is renamed, why (crew finds the Mac by its name and takes only lower-case letters, digits and hyphens), its old name and its new one, and that its name in Sharing stays.

Telling is not asking. Where the person answers with a name of their own for either, the setup takes it, read as Decision 3 reads a name. The person sees every name before the flake is written, and the step asks once (step 6's practice). Where the Mac's name is already one crew accepts, the message says nothing of it. Not taken: telling at the end of the setup, after the switch has already renamed the Mac.

**6. A Mac with its own nix-darwin flake gets the same name and the same words.** In *A Mac with its own nix-darwin flake*, `services.crew.host` is the name of Decision 3. Where it differs from `hostname -s`, the setup sets `networking.hostName` and `networking.localHostName` to it in the person's flake. Where that flake already sets either, the setup changes that line in place rather than adding a second definition, which Nix would refuse. The person's flake is the one place their host's choices live (`the-quick-start-is-one-line-a-person-gives-their-agent`). The person is told as Decision 5 has it.

**7. The template's comments say what the setup writes.** The comment on `host` says that the name is in crew's form, and that where the Mac's own name is not, the setup sets the Mac's host names to it. The comment on `accounts` says that the name is the one crew gives the sign-in, which the setup takes from the GitHub login. No value changes, so the template's system and `nix/tests/files/developer.json` stay as they are (`flake.2`).

**Departures.** `openspec/config.yaml` asks that a check in crew's tiers prove each scenario. No check proves this change's scenarios: they are an agent's instructions, which no check reads (host-setup's first requirement; `no-task-reads-markdown`). The setup's earlier changes have the same departure. `openspec/config.yaml` also asks that a last task run `tests/suite --affected`. No task does: CLAUDE.md has no agent run it by hand, on the user's word of 2026-12-03, and the verify stage runs the whole checks once.

## Risks / Trade-offs

- [A person who set their Mac's host name by hand to one with other characters, such as `Mac+1`, is stopped.] → The setup names what it read. Their way on is a name of their own in the message of choices (Decision 5), or a rename of the Mac.
- [The rename changes the Mac's name on the local network, `<name>.local`, which other machines may use.] → Bonjour names match without regard to case, so a rename that only lowers the case reaches the same machines. The message says the Mac is renamed before the flake is written, and the person may answer with another name.
- [A person's Claude sign-in is named for their GitHub login, which may not be the account they sign in to Claude with.] → The name is a label on crew's pages. The person is told it, may answer with another, and can change it later in `accounts` (*Keeping the flake*).

## Migration Plan

None. A Mac set up before this change keeps its flake. Its names were the person's answers, and they stay as they are.

## After deploy

None. The skill's steps are an agent's instructions, which no check reads (`no-task-reads-markdown`). A person's first run proves them on their own Mac, which is no step of this change's.

## Task notes

**1.1** `plugin/skills/setting-up-crew/SKILL.md`:
- *What you ask the person*: the *Their choices* bullet lists only the repositories and the drive's name (on a Mac with no attach), the state repository and the review links' host. Add a line that the setup names the Claude sign-in and, where it must, the Mac itself, and tells the person both (Decisions 1 and 5).
- Step 6, *The choices*: drop the *Claude account's name* and *Mac's name* bullets from what is asked. After the asked bullets, add what the same message tells:
  - the Claude sign-in's name, the GitHub login in lower case (Decision 2);
  - where `hostname -s` is no name crew accepts, the Mac's new name read as step 3 reads a drive's name. Use the example `Alices-MacBook-Pro` becoming `alices-macbook-pro`. Give the why in one sentence (crew finds this Mac by its name and takes only lower-case letters, digits and hyphens). Say that the name in System Settings' Sharing stays (Decisions 3 to 5).
  - Where the reading gives no name crew accepts, stop before step 7, naming what `hostname -s` gave. A name the person answers with is taken, read the same way.

**1.2** `plugin/skills/setting-up-crew/SKILL.md`, step 8, *The choices into the flake*:
- `host` is `hostname -s` where crew accepts it, else the name step 6 told. Where it differs from `hostname -s`, add `networking.hostName = host;` and `networking.localHostName = host;` beside `system.primaryUser` (Decision 4).
- `accounts`: every role on the Claude sign-in's name from step 6 (Decision 2).

**1.3** `plugin/skills/setting-up-crew/SKILL.md`, *A Mac with its own nix-darwin flake*: `services.crew.host` is the name step 6 gives. Where it differs from `hostname -s`, set `networking.hostName` and `networking.localHostName` to it, changing either line in place where the person's flake already sets it. The person is told as step 6 tells (Decision 6).

**2.1** `nix/templates/darwin/flake.nix`, comments only:
- `host`: the Mac's name as `hostname -s` gives it, in crew's form (lower-case letters, digits and hyphens). Where the Mac's own name is not in that form, the setup gives it one and sets `networking.hostName` and `networking.localHostName` to it.
- `accounts`: the name crew gives the Claude sign-in each role runs under, which the setup takes from the GitHub login in lower case; roles in one herdr session share one.

No value changes (Decision 7).
