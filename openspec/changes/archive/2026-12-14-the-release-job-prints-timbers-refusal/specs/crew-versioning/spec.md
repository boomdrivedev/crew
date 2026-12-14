## ADDED Requirements

### Requirement: Main's publish job prints timber's answer when its publish fails
Where `timber publish` exits non-zero, `release.yml`'s job `publish` SHALL print `published.json`, the JSON answer timber wrote, its refusal among them, as timber wrote it and with nothing of its own, and SHALL end its step with timber's exit code before it reads a version (`absent-refused-and-unreadable-are-three-answers`).

#### Scenario: A publish that fails
- **WHEN** `tests/t-release.sh` reads the `publish` job
- **THEN** the line before `timber publish` sets `published=0`, the publish line keeps timber's exit code in `published`, and the four lines after it print `published.json` and exit with that code where it is not 0, and do nothing else
