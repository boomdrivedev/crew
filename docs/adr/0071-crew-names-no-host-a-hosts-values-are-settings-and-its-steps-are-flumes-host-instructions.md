---
status: proposed
date: 2026-12-04
decision-makers: the user (decisions 1 to 4, in the exploration explore--crew-for-other-developers on 2026-12-04); boomdrive-design (decision 5 and the record's wording)
---

# 0071. crew names no host: a host's values are settings, and its steps are Flume's host instructions

Status: proposed to the user on 2026-12-04, as `briefs.15` has it; accepted only on their yes.

Amends: `code.12`. Relies on `the-quick-start-is-one-line-a-person-gives-their-agent` and `a-host-that-runs-crew-takes-the-boomdrive-crew-flake` (Boom, proposed). Sources: crew main at 2a954bec, read in the exploration: `plugin/roles/operator.md` 51-55 (the operator edits swancloud's Nix files), `plugin/lib/crew.py` 2063-2108 (`SWANCLOUD_CHECKOUT`, `SWANCLOUD_FOLDER`, `SWANCLOUD_FETCH` in the briefs), `plugin/lib/plan.py` 13448-13451 (a card's reading refused on localhost), and the fleet's names in `gather.py`, `sites.py`, `board.py`, `page.py`, `ops.py` and `cards.py`.

## Context and problem statement

Another developer runs a drive of their own on their own Mac, set up by their agent. crew's briefs and code still assume our fleet. The operator edits swancloud's Nix files to add a drive. Briefs carry swancloud's checkout in environment variables. A card's reading is refused unless it opens on our tailnet. Worktree addresses come from our fleet's URL tool, and deploy offers wait on our fleet's deployer. `code.12` already said crew names no fleet, but it let a host's configuration name its fleet's parts. That left the fleet's words in crew wherever the fleet was there.

## Considered options

1. **A host's values are settings, and its steps are Flume's host instructions (chosen).** crew's words are the same on every host. What differs between hosts is a value, which the `boomdrive-crew` module's settings give, or a step, which the host's Flume configuration gives as instructions to each kind's agents.
2. **Keep `code.12` as it was, with the fleet's parts named where a host has them.** The fleet's words would stay in crew's briefs on every host that has the fleet.
3. **A file of host words that crew reads.** It is a second place for what Flume's instructions already carry.

## Decision outcome

Option 1.

1. **crew holds no environment variable, word or path of a fleet.** No `SWANCLOUD_` variable stays, and no brief names swancloud, its timer, its jobs or its deployer.
2. **Review links open on the host's link host,** `localhost` or the host's Tailscale name, which the host's settings name. A reading on localhost is never refused.
3. **crit opens a reading for review in place of Plannotator:** a proposal or a record, code, and a live test site.
4. **The operator changes "this host's configuration".** How it does so, such as editing the host's flake and switching, comes from the host's Flume instructions. A host overrides any kind's words the same way.
5. **crew's standing roles read the host's Flume instructions too.** They start in panes of their own, not as Flume runs, so crew reads the same key from Flume's configuration and gives it to each standing role. A worktree's address is its portless name where the host runs portless, else its local one. A kit's deploy offer comes only from a deployer that the host's settings name, and none by default.

### Consequences

- A developer's crew drive runs with no fleet, and its agent writes only the host's flake and Flume's instructions.
- The fleet's hosts take the same crew. Their own words move into their Flume instructions and settings.
- The unit `crew-runs-on-a-host-with-no-fleet` carries this record.
