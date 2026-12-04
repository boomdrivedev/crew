# Spec Delta

## MODIFIED Requirements

### Requirement: A landed bolt is closed in ops's name and leaves the plan
The act that reads a started bolt's base place landed ("A landing is recorded by the first act that reads it in the runner's report") SHALL close the bolt in main-level ops's name by one `bolt.land` entry. The close SHALL take the bolt and its work out of the plan and close its kit's landings card naming the commit its base place landed at and that each host's folder follows as that host updates it. It SHALL delete no branch and remove no worktree.

#### Scenario: The landing's commit
- **WHEN** the runner carries the base place of switchboard-kit's bolt `y` over, landed at `9c1e4b7`, and the raise of switchboard-kit's landings card reads `y`
- **THEN** the run record holds a `bolt.land` on `bolt/y` in ops's name naming switchboard-kit and `9c1e4b7` as its head, `y` and its work are gone from the plan, and no branch is deleted and no worktree removed
