# Proposal

## Why

crew's setup skill asks the person for two names they cannot know: the name crew gives the Claude sign-in every role runs under, and, where the Mac's own name has capitals, a lower-case name for the Mac. Neither is a choice the person has: each is a label crew needs in its own form, which the agent can make itself. The quick start's decision has the agent ask only to sign in, pay or choose (`the-quick-start-is-one-line-a-person-gives-their-agent`), and `briefs.6` has an agent never ask a person for what it can do itself.

## What Changes

- The setup names the Claude sign-in itself: the person's GitHub login in lower case, every role's account in the flake's `accounts`. It tells the person that name in the message that asks their choices, and asks for none.
- Where `hostname -s` is not a name crew accepts, as `Alices-MacBook-Pro` is not, the setup gives the Mac its name in crew's form itself, read as a drive's label is read (`alices-macbook-pro`). It tells the person why, crew finds this Mac by that name and takes only lower-case letters, digits and hyphens, and shows the old name and the new one. It asks for no Mac's name. Where that reading gives no name crew accepts, it stops and names what it read.
- The same holds on a Mac with its own nix-darwin flake: the setup sets the new name in that flake, editing a host name it already sets.
- *What you ask the person* and *The choices* list only what is the person's: the repositories and the drive's name on a Mac with no attach, the state repository and the review links' host.
- The template's comments on `host` and `accounts` say what the setup writes there.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `host-setup`: the setup names the Claude sign-in and the Mac itself, tells the person each name, and says why where it renames the Mac.

## Impact

- `plugin/skills/setting-up-crew/SKILL.md`: *What you ask the person*, *The choices*, *The choices into the flake* and *A Mac with its own nix-darwin flake*.
- `nix/templates/darwin/flake.nix`: the comments on `host` and `accounts`; no value changes, and the template's system is as it was.
- No change to crew's code, its modules, the teams file, or any other tool.
