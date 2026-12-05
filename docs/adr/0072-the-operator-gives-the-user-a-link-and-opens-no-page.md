---
status: rejected
date: 2026-12-04
decision-makers: the user (decision 1, in boomdrive-design's pane and on afterthought-design's card, on 2026-12-04); boomdrive-design (decisions 2 and 3, and the record's wording)
---

# 0072. The operator gives the user a link and opens no page

Status: rejected by the user on 2026-12-04, on its card. A choice of how the operator shows a page needs no design record.

Amends: record 0071's choice that a Mac opens a page beside the operator's pane. Sources: crew main at 15e61320: `plugin/lib/crew.py` 2129-2132 (the brief's `SHOWING`), `plugin/roles/operator.md` 30, `openspec/specs/operator-agent/spec.md` ("The operator agent opens what is running", "The operator agent opens the lineage page") and `tests/t-briefs.sh` 56-59.

## Context and problem statement

The operator's brief tells it, on a Mac, to open a dev server and the lineage page in terminal-browser beside its pane. terminal-browser is slow, and pages opened in it often do not work. The user reads pages in their own browser and asks for the link.

## Considered options

1. **The operator gives the user the link, and opens no page (chosen).**
2. **The operator opens the page in terminal-browser beside its pane on a Mac.** The user does not read pages there.
3. **The operator opens the page in the Mac's own browser with `open <url>`.** A window opens that the user did not ask for, and on a box nothing opens.

## Decision outcome

Option 1.

1. **No crew agent opens terminal-browser,** on any host. The command stays installed for the user.
2. **The operator gives the user the whole link in one line,** on any host: the URL that `crew sites` shows for a dev server, and the `file://` URL of the page that `crew page` writes. The link opens with one click in the user's own browser.
3. **On a box, the operator says where the link opens.** A dev server's URL opens from the user's Mac. The lineage page is a file on the box, so the operator gives its path and says that it opens from a Mac once the file is copied there.

## Consequences

- Good: the user opens each page in the browser they use, with nothing slow beside the pane.
- Good: the operator's words about a page are the same on a Mac and on a box, except for where a link opens.
- Bad: the user makes one click to see a page that the operator once opened for them.
