# fleet-page Specification

## Purpose
The fleet page: every drive in the teams file at once, where it runs, the kits it builds and their mains, its teams and how busy each is, the Claude account each session runs on and what needs attention, each drive's page a link away.

## Requirements

### Requirement: The fleet page shows every drive at once
`crew page --fleet` SHALL write one page holding every drive in the teams file, in its order, each as a block of its own, from one read of all of them that is the read `crew board` makes. The page SHALL say when that read was made and, for each drive, the commit of its plan it was read at. A host that did not answer, or a plan that could not be read, SHALL be named in its drive's block and in what the command prints, and everything else SHALL still be shown.

#### Scenario: Three drives
- **WHEN** the teams file holds madswan, swancloud and wrnl and `crew page --fleet` is run
- **THEN** the page holds a block for madswan, then swancloud, then wrnl, and says as of when and which commit of each plan

#### Scenario: A host that does not answer
- **WHEN** one of wrnl's hosts does not answer as the fleet page is made
- **THEN** wrnl's block names that host as not answering, the command prints it, and the other drives and wrnl's other hosts are shown in full

### Requirement: Each drive shows what needs attention
A drive's block SHALL show its attention items in the words the board uses for them, and how many of its cards are open, or that nothing needs attention.

#### Scenario: A bolt still in the plan once landed
- **WHEN** a bolt of swancloud has every unit landed and is still in the plan
- **THEN** swancloud's block carries the board's attention line for that bolt

### Requirement: The fleet page is written beside the drives' pages
Written with no `--out`, the fleet page SHALL be `page.html` in crew's state folder, beside each drive's folder.

#### Scenario: Crew's own layout
- **WHEN** `crew page --fleet` is run with no `--out`
- **THEN** it writes `~/.local/state/crew/page.html` and prints that path, and wrnl's name links to `wrnl/page.html`

### Requirement: The fleet page is one self-contained file that answers nothing
The fleet page SHALL be one file that holds its own data, style and script and fetches nothing, light and dark as the viewer prefers, its blocks side by side on a desktop and stacked under 760 px. Every text it shows from the state SHALL be set as text, never as markup. It SHALL hold no control that answers a card or moves anything, and making it SHALL write nothing to any drive's state.

#### Scenario: Offline
- **WHEN** the fleet page is opened from disk with the network off
- **THEN** every block draws in full and the browser makes no request

#### Scenario: Typed words
- **WHEN** the words of an attention item, a host's error as it was read, hold `</script><b>here</b>`
- **THEN** the page shows those characters as they are, and its data block is not ended by them

### Requirement: The fleet page shows every Claude subscription
The fleet page SHALL hold a section of Claude subscriptions, one for each account a drive's `accounts` in the teams file gives a role and each account a host published a reading for, by name, apart from the drives' blocks.

#### Scenario: Accounts from sessions and from readings
- **WHEN** the teams file gives the drives' roles the accounts madswan, madswan-2 and ia, and deneb has published a reading for madswan and for fable-test, which no role's account names
- **THEN** the subscriptions section holds fable-test, ia, madswan and madswan-2, in that order

### Requirement: A subscription shows its use as it was published
A subscription SHALL show the five-hour and seven-day use of its newest reading a host made, each as the percentage used and when it resets, and each weekly use by model the reading gives, Opus, Sonnet and each model the server names, as published. A window the reading leaves out or gives no figure for SHALL be said not given. Nothing SHALL be graded, summed or derived from the figures.

#### Scenario: Use with a model the server names
- **WHEN** deneb read madswan at 11:58Z with five-hour 34% resetting at 14:00Z, seven-day 61% resetting on 2026-10-27 at 09:00Z, Sonnet's week 20% and Fable's week 40% with their resets, and no Opus window
- **THEN** madswan shows five-hour 34% resetting 14:00Z, seven-day 61% resetting 2026-10-27 09:00Z, Sonnet 20% and Fable 40% with their resets, and no Opus line

#### Scenario: A window with no figure
- **WHEN** a reading gives the five-hour window with no utilization
- **THEN** the subscription says the five-hour use is not given, never a blank or 0%

### Requirement: A subscription says which host read it and how old the reading is
A subscription SHALL name the host whose reading it shows and how long before the page was made that reading was made, and SHALL list each other host that published for it with its reading's age, or with that host's own words for why it could not read.

#### Scenario: Read on two hosts
- **WHEN** deneb read madswan 2 minutes before the page was made and mac-studio read it 9 minutes before
- **THEN** madswan's figures are deneb's, said read by deneb 2 min ago, and mac-studio is listed as read 9 min ago

### Requirement: A reading a host could not make is marked
A reading a host published as not made SHALL be marked so on its subscription with the host's words for why and when it tried. A subscription with no reading made SHALL say its use could not be read; one no host published for SHALL say no host has published its use.

#### Scenario: Only a failed reading
- **WHEN** deneb published for credits that it could not read its use, "the usage endpoint answered 401", and no other host published for credits
- **THEN** credits shows no figures, says its use could not be read, and names deneb with "the usage endpoint answered 401" and when it tried

#### Scenario: Nothing published
- **WHEN** wrnl's `accounts` gives its planner ia and no host published a reading for ia
- **THEN** ia says no host has published its use

### Requirement: What crew cannot read of the published use is named
A published file the fleet page cannot read, or a reading in it that is not of the published shape, SHALL be named on the page and in what `crew page --fleet` prints, with what was wrong, and every other reading SHALL still be shown. When no host has published anything, the command SHALL say so. The page SHALL still be written.

#### Scenario: A file that is not of the shape
- **WHEN** the published use holds deneb's readings and a file for mac-studio that is not JSON
- **THEN** the page shows deneb's readings, names mac-studio's file as unreadable, and the command prints a line saying so

#### Scenario: No use published
- **WHEN** no host has published any use
- **THEN** the page is written, each subscription says no host has published its use, and the command prints that no use is published

### Requirement: Each drive's page is a link away, and a subscription's dock on it
Each drive's name on the fleet page SHALL link to that drive's page, and each drive a subscription names to that page with the subscription's dock open, in the layout of the fleet page's own file: `<label>.html` beside it when the fleet page's file is `index.html`, as the board is served; `<label>/page.html` beside it when its file is `page.html`, crew's own layout. For any other name the drives SHALL be named and not linked, and the command SHALL say so.

#### Scenario: Served beside the drives' pages
- **WHEN** `crew page --fleet --out <folder>/index.html` writes the page
- **THEN** wrnl's name links to `wrnl.html`, and swancloud under the madswan subscription to swancloud's page with madswan's dock open

#### Scenario: A name that says no layout
- **WHEN** `crew page --fleet --out <folder>/fleet.html` writes the page
- **THEN** the drives are named and not linked, and the command prints a line saying so

### Requirement: A subscription shows the main levels' sessions and drives on it beside its use
A subscription SHALL list each session a drive's main-level role runs in under its account, as the drive's `accounts` gives it, by host, with crew's agents in it, the main levels' roles, and SHALL name the drives whose agents run in those sessions. Nothing SHALL be computed from the use and the work together, and no team or slot SHALL be named.

#### Scenario: Two main levels on one subscription
- **WHEN** madswan's main level runs in deneb's session madswan and swancloud's design agent, planner and ops in deneb's session swancloud, every one of those roles on account madswan
- **THEN** madswan lists deneb's sessions madswan, with madswan's design agent, planner, ops and operator, and swancloud, with swancloud's design agent, planner and ops, and names the drives madswan and swancloud

#### Scenario: A main-level session that runs nothing
- **WHEN** deneb's herdr runs a session agentplot-2, which no drive's role runs in, and madswan is the account of every role of madswan's main level
- **THEN** madswan lists madswan's sessions alone, and no subscription lists agentplot-2

### Requirement: A drive's block names its hosts, and under each the sessions its agents run in with their account
A drive's block SHALL name each host the board asked for it, its main level's and its runners', one that did not answer marked so, and its main level's host, marked not asked where the board did not ask it; and under each host each herdr session an agent of the drive runs in: its main-level agents in it (design agent, planner, ops, operator), and the Claude account the drive's `accounts` gives the roles in that session. A session no agent of the drive runs in SHALL not be shown.

#### Scenario: Two sessions of one main level
- **WHEN** swancloud's design agent, planner and ops run in deneb's session swancloud and its operator in deneb's session swancloud-3, and swancloud's `accounts` gives the first three madswan and its operator madswan-2
- **THEN** swancloud's block shows deneb with session swancloud, its design agent, planner and ops, account madswan, and session swancloud-3, its operator, account madswan-2

#### Scenario: A runner's host
- **WHEN** wrnl's runner on chuck-herdr-alpha takes its work and its main level runs on mac-studio, which the board did not ask
- **THEN** wrnl's block shows chuck-herdr-alpha answered with no session under it, and mac-studio not asked with session wrnl and its main-level agents

### Requirement: A drive's block names no team
A drive's block SHALL name no team.

#### Scenario: A drive's block with no team
- **WHEN** the fleet page is made for madswan, swancloud and wrnl
- **THEN** no drive's block names a team

### Requirement: Each drive lists its kits once, with each one's last landing and what is queued for its main
A drive's block SHALL list each of its kits, the repositories its plan and its landings name, once; the last landing on its main in the run record's window, its bolt, the commit main held after it, when and who landed it, or that none is in the window; and what is queued for that main: the bolts of that kit that wait to land, with whether their landing card is open, the bolts of it in construction, and how many bolts of it are planned and units of it are queued.

#### Scenario: A kit with a landing and a bolt waiting
- **WHEN** crew's main last took bolt a at 3f2c1d0 two days ago, bolt w of crew waits to land with its card open, and one unit of crew is queued
- **THEN** crew's line says it last landed a at 3f2c1d0 with when and who landed it, that w waits to land with its card open, and that one unit is queued, and names no team

#### Scenario: A kit with no landing in the window
- **WHEN** swancloud has had no landing in the run record's window
- **THEN** swancloud's line says no landing is in the window, never a blank

### Requirement: No kit names a team that builds it
No kit SHALL name a team that builds it.

#### Scenario: Kits with no team
- **WHEN** swancloud's plan and landings name crew and swancloud
- **THEN** swancloud's block lists crew and swancloud, and neither names a team
