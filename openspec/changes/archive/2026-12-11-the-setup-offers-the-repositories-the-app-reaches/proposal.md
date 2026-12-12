# Proposal

## Why

On a Mac it attaches to a cloud account, crew's setup takes the drive's blueprints repository from the one repository the cloud registers to the drive. Where the drive has none, as a drive made on the account's page after the first run has none, the setup stops and the person must leave it for the page. The cloud's MCP server now gives the page's own pick to a member's own client: `pick` reads the repositories that the Boomdrive App reaches for a drive, and `add` adds one on the member's yes (`each-page-action-is-a-tool-of-the-clouds-mcp-server`). So the setup can offer the person those repositories itself, as the person, and go on.

## What Changes

- Where the account's `host.toml` registers no repository to an attached Mac's drive, the setup connects the person's own coding agent to the cloud's MCP server, at the cloud's address with `/mcp`, and the person signs in to it, choosing the account the Mac is attached to. Where the agent's session does not load the server it added, the setup asks the person to restart the session, keeping the conversation.
- The setup reads, with `pick`, every repository that the Boomdrive App reaches for the drive, and offers them to the person by name in one message. The first that the person picks is the drive's blueprints repository. Where the App reaches none, the setup gives the person the account's Repositories page to install the App, and reads again on their word.
- The setup adds each picked repository to the drive with `add`, by the ids `pick` gave, the person confirming each in their agent's own form. Where the agent can show no form, the setup gives the person the page's link that `add` answers. It then waits until `host.toml` registers what was added, and writes the first of them into the flake as `blueprints`.
- The setup uses none of the person's own GitHub tools for this: no `gh`, and no GitHub request under the person's own token.
- Where the account's `host.toml` registers several repositories to the drive, the setup takes the first that the person picked, and otherwise asks which one the drive's main level works in, by name. It no longer stops there.
- *What you ask the person* lists the cloud's sign-in, the restart and the pick.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `host-setup`: on an attached Mac whose drive has no repository, the setup offers the repositories that the Boomdrive App reaches, through the cloud's MCP server as the person, and adds the ones the person picks; where the drive has several, the person names the blueprints repository.

## Impact

- `plugin/skills/setting-up-crew/SKILL.md`: *What you ask the person* and step 3, *The account*.
- No change to crew's code, its modules, the template, the teams file, flume, the runner or the cloud. The setup calls the cloud's MCP server's `pick` and `add` as the cloud's `mcp-server` spec gives them.
