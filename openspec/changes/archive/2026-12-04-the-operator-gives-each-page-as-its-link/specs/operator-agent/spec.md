# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: The operator agent opens what is running`
- TO: `### Requirement: The operator agent gives the link to what is running`

- FROM: `### Requirement: The operator agent opens the lineage page`
- TO: `### Requirement: The operator agent gives the lineage page's link`

## MODIFIED Requirements

### Requirement: The operator agent gives the link to what is running
On request, the operator agent SHALL list the running dev servers with `crew sites` and give the user the one they pick as its whole URL, as `crew sites` shows it, in one line. On a host that is no Mac, it SHALL also say that the URL opens from the user's Mac.

#### Scenario: On a Mac
- **WHEN** the user asks the operator agent on a Mac to show a place running there
- **THEN** its brief tells it to give the user the whole URL `crew sites` shows, in one line, and names no other way to show it

#### Scenario: On the box
- **WHEN** the user asks the operator agent on a box to show the same place
- **THEN** its brief tells it to give the user the whole URL `crew sites` shows, in one line, and say it opens from their Mac, naming no fleet's domain

### Requirement: The operator agent gives the lineage page's link
On request, the operator agent SHALL make the drive's lineage page with `crew page <label>` and give the user the whole `file://` URL of the file it writes, in one line; on a box, the file's path, saying it opens from a Mac once the file is copied there. It SHALL say when the page was made and name any host the page could not read.

#### Scenario: Show me the flow
- **WHEN** the user asks the operator agent on mac-studio to show how the week's findings flowed
- **THEN** it runs `crew page wldn`, gives the user the file's whole `file://` URL in one line, and says as of when it is
