# The operator gives each page as its link

## Why

The operator's brief has it open a site, and the drive's lineage page, in terminal-browser beside its pane on a Mac. The user wants the link instead: "i need that boom page link. don[t open in terminal browser". A link the user opens themselves works the same on every host, and the brief that says how to give it names no tool to open it with.

## What Changes

- On a Mac, the operator gives the user the site they pick as its whole URL, as `crew sites` shows it, in one line (the `SHOWING` token, `plugin/lib/crew.py`).
- On a box, the operator gives the same whole URL in one line and says it opens from the user's Mac.
- For the lineage page, the operator gives the user the whole `file://` URL of the file `crew page` writes, in one line; on a box, the path, saying it opens from a Mac once the file is copied there (`plugin/roles/operator.md`).
- No brief names terminal-browser.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `operator-agent`: the operator gives the user the link to what is running and to the lineage page, in one line, on a box saying where it opens.

## Impact

- `plugin/lib/crew.py`: `main_tokens`' `SHOWING`.
- `plugin/roles/operator.md`: the lineage page's paragraph.
- `tests/py/test_teams.py`, `tests/t-briefs.sh`: the link's wording pinned on a Mac and on a box.
- Unchanged: `docs/architecture/`, since no rule names how the operator shows a page; `board.agent_views` and crew's mod (`code.8`), since nothing crew models changes.
