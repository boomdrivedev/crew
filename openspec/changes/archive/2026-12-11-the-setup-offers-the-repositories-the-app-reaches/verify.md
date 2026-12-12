# Verify: the-setup-offers-the-repositories-the-app-reaches

Read on 2026-12-11 on `change/the-setup-offers-the-repositories-the-app-reaches` at `d3801c83`, cut from `bolt/the-setup-offers-the-drives-repositories`.

## Verdict

The work holds. The whole checks pass, every task is done, the change validates strictly, and the skill meets every requirement and scenario of its delta spec. The change is ready to archive.

## The whole checks

crew's whole checks are what its merge gate runs: the tasks tagged `check-static` (`.config/sluice.toml`), which are the `nix` project's `format`, `lint` and `typecheck` (`nix/moon.yml`). No test runs in a gate, and no agent runs the whole suite by hand (CLAUDE.md, *Tests*).

| Check | Command | Outcome |
|---|---|---|
| format, lint, typecheck | `devenv shell -- moon run nix:format nix:lint nix:typecheck` | exit 0, "Tasks: 3 completed (3 cached)"; "nix: typecheck: every case holds". The change touches none of their inputs, so moon replayed passes on identical inputs. |
| The tasks' own check | `devenv shell -- moon run nix:test` | exit 0, run afresh in 1 m 58 s; "nix: test: every case holds", with no `nix:` failure line. Its case "The package holds the skill" reads `plugin/skills/setting-up-crew/SKILL.md`, one of the task's inputs. |

`moon run '#check-static'` is refused by moon 2.6.1 ("tags are not supported for default project targets"), so the three tasks were named. They are the only tasks with that tag.

## OpenSpec

| Check | Command | Outcome |
|---|---|---|
| Tasks | `openspec instructions apply --change the-setup-offers-the-repositories-the-app-reaches --json` | `state` `all_done`, 5 of 5 complete |
| Validation | `openspec validate the-setup-offers-the-repositories-the-app-reaches --strict` | "Change 'the-setup-offers-the-repositories-the-app-reaches' is valid", exit 0 |

The modified requirement's text above its first scenario is 473 characters, under the 500 that `t-specs` holds every spec to.

## Requirements and scenarios

Every scenario was read against `plugin/skills/setting-up-crew/SKILL.md` at `d3801c83`. No check reads the skill's words (`no-task-reads-markdown`; design, *Departures*), so this reading is the proof.

**An attached Mac's drive and blueprints repository come from its account** (modified)
- *A new account's first run*: step 3's **One repository** takes the one registered. The drive's label, `cloud_id`, and the flake's `repositories = null` are unchanged from before.
- *Repositories the cloud has not sent yet*: on `null`, the skill runs `flume host` in the background for at most five minutes, and ends it before the switch.
- *A drive whose repository cannot be told*: still `null` after five minutes, it stops, names the drive and what it read, and guesses nothing.
- *An account of several drives* and *A drive's name crew does not accept*: the paragraph **The drive** is unchanged.

**The setup offers what the Boomdrive App reaches for a drive with no repository**
- *A drive with no repository*: `[]` goes to **A drive with no repository**. *The offer* names every repository by `<owner>/<name>` in one message, saying that the first picked is where the main level works. The part's opening sentence uses no `gh` and no request to GitHub under the person's token.
- *An installation of several pages*: *The offer* calls `pick` again with the installation's id and the next page, 2 and then on, until every repository is read.
- *No repository the App reaches*: it gives `<address>/a/<account>/repositories`, and calls `pick` again on the person's word.

**The setup reaches the cloud's MCP server through the person's own agent**
- *Claude Code with no server of the cloud's*: *The server* runs `claude mcp add --transport http --scope user boomdrive-cloud <address>/mcp`. Then, where `claude mcp get` does not read the server as connected, it runs `claude mcp login <name>`, and the person only signs in in their browser, choosing the attached account.
- *A server the agent names already*: a server that `claude mcp list` names at the address is used by its name, and one that `claude mcp get` reads as connected gets no sign-in.
- *A session that has not loaded the server*: the person quits and runs `claude --continue` in the named folder, and the continued session starts `flume host` again where none runs before it calls `pick`.
- *A sign-in to another account*: **No such drive** runs `claude mcp logout` then `claude mcp login`, then `pick` again.

**The setup adds the repositories the person picks through the cloud's add**
- *The person picks two*: *The adds* calls `add` in the order picked with `pick`'s ids. *The wait* reads `host.toml` until each one is registered, and the first in the person's order is the blueprints repository.
- *A form the person declines*: **Declined** leaves that repository out, and the blueprints repository is the first one added.
- *Nothing added*: the skill stops, names the drive, says that no repository was added, and writes no blueprints repository.
- *An agent that shows no form*: on the page's link, it gives the link with the picks in order, waits for the person's word, and calls no more `add`.
- *A repository the drive has already*: it counts as added.
- *A repository the cloud does not send in time*: after five minutes, the skill stops and names the drive and that repository.

**The person names the blueprints repository among several**
- *A Mac set up again*: **Several** takes the first repository picked in this run. Where the person picked none, it asks which repository the main level works in, by name, and takes the one they name. The former stop on several repositories is gone.

The skill agrees with the parts the change does not touch. *Never* forbids writing a tool's file by hand, and *The server* has Claude Code's own commands write its files. *What you ask the person* names the new sign-in, the restart and the step-3 pick. Step 6's choices are unchanged.

## Departures the design states

- No check in crew's tiers proves these scenarios, which `openspec/config.yaml` asks for. They are an agent's instructions, which no check reads.
- No task runs `tests/suite --affected`. CLAUDE.md has no agent run it, on the user's word of 2026-12-03.
- `crews-setup-takes-an-attached-macs-repositories-from-its-drive` needs a new version for the ask on a drive with no repository. Proposing it is the design agent's work.
