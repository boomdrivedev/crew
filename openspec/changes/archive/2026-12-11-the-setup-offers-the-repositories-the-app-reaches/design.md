# Design

## Context

See proposal.md for why. These facts shape the approach.

- **Where the setup stops today.** Step 3 of `plugin/skills/setting-up-crew/SKILL.md`, *The account*, reads the drive's repositories from `registered_repositories."<id>"` in the account's `host.toml`, which `flume host` writes once it holds the account's connection. It takes the one repository there as `blueprints`. Where the list holds none or several, or is still `null` after five minutes, it stops. Step 3 comes before GitHub's sign-in, step 5, so `gh` is not signed in there.
- **Why a drive has none.** The cloud's first run registers a repository before its machine step (boomdrive-cloud's `first-run` spec). A drive that a member makes later on the account's page has none until a member picks one there (`an-accounts-page-makes-a-drive-and-attaches-a-host-at-any-time`).
- **What the cloud's MCP server gives.** Its catalogue is `drives`, `rail`, `pick`, `answer` and `add` (boomdrive-cloud's `mcp-server` spec; `workers/control-plane/src/mcp/`, read on its main at 76f753d5 on 2026-12-11).
  - `pick` takes a drive's id, and optionally an installation's id and a page. It gives each installation of the Account with its login, its id, its total and one page of fifty repositories, each by its id (`gh-repo-<n>`) and its name, marked where the drive has it. Its structured content also gives the Account's id. It reads GitHub under the Boomdrive App's installation tokens.
  - `add` takes a drive, a repository and its installation, by their ids. It checks the repository again under the installation, then asks the member to confirm by one form, `Add <name> to <drive>?`. On their yes it registers the repository to the drive. Where the client declares no form mode, it registers nothing and answers the link to the Account's Repositories page, `<origin>/a/<account>/repositories`.
  - Both check the member's grant at each call. A member without `boomdrive.map.edit` is refused, and a drive outside the grant's Account reads as no such drive.
  - The server answers only a token the cloud issued. A member's client gets that token by OAuth from the cloud's own authorization page, where the member signs in through WorkOS and chooses one Account (`a-members-mcp-client-gets-its-token-from-the-clouds-own-oauth-server`).
- **What Claude Code gives.** Read from Claude Code 2.1.327 and its documentation on 2026-12-11:
  - `claude mcp add --transport http --scope user <name> <url>` adds a remote server for every session of the home, and `claude mcp list` and `claude mcp get` read what stands.
  - `claude mcp login <name>` runs the server's OAuth sign-in in the browser, and `--no-browser` prints the address for a session over ssh. `claude mcp logout <name>` clears it.
  - Claude Code declares form and URL elicitation to the servers of the home's configuration from 2.1.287, and shows a form as a dialog.
  - Its documentation does not say that a session started before `claude mcp add` loads the server. It loads servers at a session's start, and `claude --continue` starts a session that continues the folder's last conversation.
- **What no check reads.** The skill is an agent's instructions in Markdown. No check reads its words or form (host-setup's first requirement; Boom `no-task-reads-markdown`), and `nix:test` finds the file by its path alone.

The rule pages this change touches: `core.md`; `briefs.md` (`plugin/skills/`); `docs.md` (`openspec/`). It edits none of them (`docs.7`).

## Goals / Non-Goals

**Goals:**
- An attached Mac whose drive has no repository is set up in the same run: the person picks from what the Boomdrive App reaches, the cloud registers the picks, and the setup goes on with the drive's blueprints repository.
- The person's GitHub sign-in plays no part: what the setup offers is what the drive can hold.
- A run of the setup again, after a pick of several, goes on without stopping.

**Non-Goals:**
- A Mac with no attach, whose step 6 still offers the repositories from `gh repo list`.
- Adding or removing a repository on a Mac already set up, which stays the page's, or the person's own client's, as *Keeping the flake* says.
- Any change to the cloud's tools, flume host, the runner, crew's load of a cloud drive (`cloud-drives`) or the template.
- A coding agent other than Claude Code beyond saying that its own commands do the same: the cloud's first run gives its line for Claude Code (`adding-a-machine-is-three-guided-steps-with-the-setup-line-built-in`).

## Decisions

**1. The offer comes only where the drive has no repository.** The setup offers the pick where `registered_repositories."<id>"` holds an empty list, read once `flume host` has written it. Where the key is still missing after the five minutes, the setup stops as before. That is a connection that never answered, and a pick would not reach the Mac either (`read.1`). Where the list holds one repository, nothing changes: that repository is the blueprints repository, as a first run leaves it. Not taken: offering the pick on every attached Mac. The person picked on the page already, and `crews-setup-takes-an-attached-macs-repositories-from-its-drive` has the setup ask nothing the account holds.

**2. The setup reads and adds through the cloud's MCP server, as the person.** It calls `pick` and `add`, the page's own pick, served to a member's own client (`each-page-action-is-a-tool-of-the-clouds-mcp-server`; `every-channel-sits-behind-one-seam`). So the cloud stays the one owner of a drive's repositories, and crew calls it as the page does (CLAUDE.md, *The family*; `roles.5`). A drive can hold only what the App reaches, since the cloud reads each repository under an installation's token. `pick` offers exactly that set, so no repository the person picks is refused for want of the App. Not taken:
- `gh repo list`, as step 6 offers on a Mac with no attach. It lists what the person's own sign-in sees, which is not what the App reaches, and `add` would refuse a repository the App does not cover. It also needs GitHub's sign-in before step 5.
- The host's own connection, `flume host`'s socket. It carries the host's credential, not the member's, while registering a repository is a member's act under `boomdrive.map.edit`.
- The setup speaking MCP itself, with `curl` and an OAuth client of its own. The person's coding agent is already an MCP client that signs in and shows `add`'s form.

**3. The MCP client is the person's own coding agent, with the server at user scope.** The server's address is the account's `cloud_origin` with `/mcp`. On a first attach, that is the line's `--cloud` address, which `host.toml` keeps. In Claude Code:
- Where `claude mcp list` names a server at that address, the setup uses it.
- Otherwise it adds `boomdrive-cloud`, the server's own name, with `claude mcp add --transport http --scope user boomdrive-cloud <address>/mcp`.
- It runs `claude mcp login <name>` in the background. The person signs in in their browser, choosing the account the Mac is attached to. Over ssh, `--no-browser` prints the address to give the person.

Signing in is the person's to do, as GitHub's sign-in is (`briefs.6`; `the-quick-start-is-one-line-a-person-gives-their-agent`). User scope leaves the server for the person's later sessions, where they read and answer their rail from the same client (`each-page-action-is-a-tool-of-the-clouds-mcp-server`). The setup writes no Claude Code file by hand: Claude Code's own commands write it (the skill's *Never*). Not taken:
- `--mcp-config` for one session. It needs a new session all the same, and leaves the person's later sessions without the server.
- `local` scope. It ties the server to the folder the setup happened to run in.

**4. A session that has not loaded the server is restarted by the person, keeping its conversation.** After the add and the sign-in, the setup reads whether its session has the server's `pick` tool. Where it has, it goes on. Where it has not, it asks the person to quit Claude Code and run `claude --continue` in the same folder. That starts a session that loads the server and continues the conversation, this skill's steps among it. A restart ends the shell's background processes. So in the continued session, the setup starts `flume host` again in the background where none runs, before it calls `pick`. The agent cannot restart its own session, so this is the person's one extra step, asked only where the session needs it. Not taken: asking the person to start the whole setup again, which loses the conversation's place.

**5. The offer is every repository that the App reaches, by name, in one message.** The setup calls `pick` with the drive's id. For each installation whose total is more than its first page holds, it calls `pick` again with that installation's id and each next page, until it has every repository. It offers them by `<owner>/<name>`, grouped by installation login, and names any installation that GitHub no longer answers for. It keeps each name's repository id and installation id from `pick`'s answer, and uses no id that `pick` did not give. The message says that the first repository the person picks is the drive's blueprints repository, where its main level works, as step 6 says on a Mac with no attach. The person may pick several. The answers that end the offer:
- **The App reaches nothing.** `pick` answers that the Account holds no installation, or the installations reach no repository. The setup gives the person the account's Repositories page, `<address>/a/<account>/repositories`, with `account` from `pick`'s answer, to install the Boomdrive App on the GitHub account or organisation where their repositories are. It calls `pick` again once they say it is done.
- **No such drive.** The sign-in chose another account. The setup asks the person to sign in again, `claude mcp logout <name>` then `claude mcp login <name>`, choosing the account the Mac is attached to, and calls `pick` again.
- **The member's role does not pick.** The setup stops and gives the cloud's words. A member whose role adds repositories adds one on the page, and the setup runs again (`read.1`).
- **The cloud could not check, or GitHub cannot be reached.** Both answers say to try again. The setup calls once more, then stops with the cloud's words.

**6. Each pick is added by `add`, in the order picked, on the person's own yes.** The setup tells the person that their agent will ask them to confirm each repository. It then calls `add` with the drive's id and the repository's and installation's ids from `pick`:
- **Added.** The cloud registered it.
- **The drive has it already.** The setup counts it as added.
- **Declined.** Nothing was added, and the setup leaves that repository out. The first added repository in the person's order becomes the blueprints repository.
- **A link.** The agent declared no form mode, so nothing is added from it. The setup gives the person the link, with the repositories they picked in their order, and waits for their word that they added them on the page. It asks no more `add` for them.
- **Another error.** The setup gives the cloud's words. Where they say to try again, it calls once more. Otherwise it stops.

The person's yes in the form is the member's confirmed write that the cloud asks of a write from a client (`a-conversation-reads-only-what-its-asker-may-see-and-writes-only-confirmed-calls`). The setup never answers a form for the person. Where nothing is added, the setup stops, names the drive and says that no repository was added, and writes no blueprints repository (`read.1`).

**7. The setup goes on once `host.toml` registers what was added.** With `flume host` still running in the background, the setup reads `registered_repositories."<id>"` again every few seconds, for at most five minutes, until it holds each added repository. The blueprints repository is the first of them in the person's order. crew's load takes a cloud drive's repositories from that file and refuses a blueprints repository that is not among them (`cloud-drives`). So the setup writes into the flake only what crew will read. The bound is the five minutes step 3 already gives the cloud. Where a repository does not arrive in time, the setup stops, naming the drive and the repository. Not taken: taking `add`'s answer as enough. It says the cloud registered the repository, not that this Mac has it.

**8. Where the drive has several repositories, the person names the blueprints repository.** Where the list holds several, the setup takes the first of them that the person picked in this run. Where they picked none of them, as on a second run after a pick of several, or on a drive picked on the page, it asks which one the drive's main level works in, as a choice among their names (`read.1`: no guess). This replaces the stop where the list holds several, so the setup runs again without stopping (the skill's opening: running it again changes nothing). Not taken: keeping the stop. It would stop every second run after a pick of several.

**9. *What you ask the person* names the new asks.** The person's sign-ins gain the cloud's MCP server, at step 3, only where the drive has no repository. That bullet also names the restart where the session needs it. Their choices gain the pick on an attached Mac whose drive has none, at step 3. The message of choices at step 6 is as it was: on an attached Mac it asks for the state repository and the review links' host.

**Departures.**
- `crews-setup-takes-an-attached-macs-repositories-from-its-drive` says that on an attached Mac the setup asks for no repository, the drive's repositories picked on the page. Where the drive has none, this change has the setup ask, through the page's own act served to the person's client. The claim's reason holds: one list, in the cloud, and none in the flake. Its words "picked on the page" are narrower than `each-page-action-is-a-tool-of-the-clouds-mcp-server`, under which no caller has a tool the others lack. The claim's new version is the design agent's to propose.
- `openspec/config.yaml` asks that a check in crew's tiers prove each scenario. No check proves this change's scenarios: they are an agent's instructions, which no check reads (host-setup's first requirement; `no-task-reads-markdown`). The setup's earlier changes have the same departure.
- `openspec/config.yaml` also asks that a last task run `tests/suite --affected`. No task does. CLAUDE.md has no agent run it by hand, on the user's word of 2026-12-03, and the verify stage runs the whole checks once.

## Risks / Trade-offs

- [Claude Code may load an added server in a running session in a release after 2.1.327, or never.] → The setup reads whether the session has the tool, and asks for the restart only where it has not (Decision 4).
- [`claude --continue` continues the folder's last conversation, which is another one where the person ran Claude Code there in between.] → The setup asks for the restart at once, in the folder where it runs, and names that folder.
- [The person signs in to the server with another account than the Mac's.] → `pick` reads it as no such drive, and the setup asks for the sign-in again (Decision 5).
- [An Account whose installations reach hundreds of repositories gives a long offer.] → Each name is one line under its installation, and the person answers with names. `pick` gives fifty to a page, so ten pages give five hundred.
- [A coding agent that declares no form mode sends the person to the page.] → `add` gives the page's link, and the setup waits for the person's word, then reads `host.toml` as for an add (Decision 6).
- [The server stays in the person's Claude Code after the setup.] → It is the person's own server, signed in as them, which reads and answers their rail. `claude mcp remove <name>` takes it out.

## Migration Plan

None. A Mac set up before this change keeps its flake, and its drive's repositories stay as the cloud registers them.

## After deploy

None. The skill's steps are an agent's instructions, which no check reads (`no-task-reads-markdown`). A person's setup of a Mac whose drive has no repository proves them on their own Mac, which is no step of this change's.

## Task notes

**1.1** `plugin/skills/setting-up-crew/SKILL.md`, *What you ask the person*:
- **Their sign-ins**: add the cloud's MCP server at step 3, only where the drive has no repository.
- Add one line under it: where the agent's session has not loaded that server, ask the person to restart the session, keeping its conversation (Decisions 3 and 4).
- **Their choices**: add, on an attached Mac whose drive has no repository, which repositories the Boomdrive App reaches to add to it, at step 3 (Decision 9). The step 6 choices stay as they are.

**1.2** `plugin/skills/setting-up-crew/SKILL.md`, step 3, *The account*, its *Its blueprints repository* paragraph:
- Keep the one-repository case.
- The key still missing after the five minutes stays a stop.
- An empty list goes to a new sub-part, **A drive with no repository**. Several go to the case of task 1.5.

**A drive with no repository** opens with the cloud's MCP server (Decisions 2 to 4):
- The address is `host.toml`'s `cloud_origin` with `/mcp`.
- Where `claude mcp list` names a server at that address, use it.
- Otherwise run `claude mcp add --transport http --scope user boomdrive-cloud <address>/mcp`.
- Then run `claude mcp login <name>` in the background, and tell the person to sign in in their browser, choosing the account the Mac is attached to. Over ssh (`SSH_CONNECTION` set), add `--no-browser` and give the person the address it prints.
- Where the session then has no tool of that server, ask the person to quit Claude Code and run `claude --continue` in the folder where it runs, naming it. In the continued session, start the install's `flume host` again in the background where none runs.
- One sentence says that another coding agent does the same by its own commands.
- Say that none of this uses the person's own GitHub tools: no `gh`, and no GitHub request under their token.

**1.3** The same sub-part, the offer (Decision 5):
- Call `pick` with the drive's id. Read each next page of an installation, with its id and the page, until every repository is read.
- Offer them in one message by `<owner>/<name>`, grouped by installation login, naming an installation GitHub no longer answers for. Say that the first picked is the drive's blueprints repository, where its main level works, and that the person may pick several.
- Keep each name's repository and installation ids from `pick`'s answer, and use no other.
- The ends:
  - No installation, or no repository reached: give `<address>/a/<account>/repositories`, `account` from `pick`'s answer, to install the Boomdrive App where the person's repositories are, and call `pick` again on their word.
  - No such drive: `claude mcp logout <name>`, then `claude mcp login <name>`, the person choosing the attached account; then `pick` again.
  - The role's refusal: stop with the cloud's words.
  - Could not check, or GitHub unreachable: once more, then stop with the words.

**1.4** The same sub-part, the adds and the wait (Decisions 6 and 7):
- Tell the person their agent will ask them to confirm each.
- Call `add` for each pick in their order, with the drive's id and the ids from `pick`.
- The answers:
  - added;
  - the drive has it already, counted as added;
  - declined, left out;
  - the page's link: give it with the picks in order, wait for the person's word, and call no more `add`;
  - another error: the cloud's words, once more where they say to try again, else stop.
- Never answer a form for the person.
- Nothing added: stop, name the drive and say no repository was added, write no blueprints repository.
- Then, with `flume host` still in the background, read `registered_repositories."<id>"` every few seconds, for at most five minutes, until it holds each added repository.
- The blueprints repository is the first of them in the person's order. A repository that does not arrive: stop, naming the drive and it.
- End `flume host` before the switch, as step 3 already says.

**1.5** Step 3, the several case (Decision 8):
- Where the list holds several, take the first that the person picked in this run.
- Otherwise ask which one the drive's main level works in, as a choice among their names, as the several-drives case asks.
- Remove "or several" from the stop.
