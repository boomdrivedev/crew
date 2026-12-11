## ADDED Requirements

### Requirement: Setup tells the person where the drive's code is
At its end, crew's setup skill SHALL tell the person, in one line, where the drive's code is: the runner's repository root as the Mac's flake evaluates it, each repository at `<owner>/<name>` under it. The line SHALL say that this code is the drive's, which the runner keeps current, and that the person's own work stays in their own clones.

#### Scenario: A Mac set up from the template
- **WHEN** the setup ends on a Mac whose flake gives `drive` `elm` and no repository root of its own
- **THEN** the agent tells the person, in one line, that the drive's code is in `~/Boomdrive/elm`, each repository at `~/Boomdrive/elm/<owner>/<name>`, kept current by the runner, and that their own work stays in their own clones

#### Scenario: A flake that gives its own repository root
- **WHEN** the setup ends on a Mac whose own flake gives `services.boomdrive.settings.repository_root` `/Users/alice/src/elm`
- **THEN** the line names the folder the flake's evaluation gives, `/Users/alice/src/elm`, written `~/src/elm` with the person's home as `~`, and not `~/Boomdrive/elm`
