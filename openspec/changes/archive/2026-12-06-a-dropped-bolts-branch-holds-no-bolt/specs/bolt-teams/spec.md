## MODIFIED Requirements

### Requirement: A bolt carrying another bolt's work is asked no land
Another bolt's work is a commit on the first-parent line beyond main of another bolt the plan holds open, as the kit's read holds the branches. crew SHALL post no land for a bolt whose head holds such a commit that main lacks, off its own first-parent line, whatever the user's send ticked, its row held naming each bolt and its landings (rail-cards). The bolt whose work was carried SHALL NOT be held for it. No land SHALL be posted for a bolt whose carried work can't be read, its row saying why.

#### Scenario: A bolt built on another bolt's landing posts no land
- **WHEN** bolt `popover`'s branch holds bolt `deleting`'s landing `f5e67f35`, which main lacks, and a raise of its kit's landings card reads a send that ticked `popover`
- **THEN** no land of `popover` is posted, and its row is held naming bolt `deleting` and its landing `f5e67f3`

#### Scenario: The bolt whose work was carried lands
- **WHEN** `popover` carries `deleting`'s landing, and the send ticked `deleting`
- **THEN** a land of `deleting` is posted, since it holds nothing on `popover`'s first-parent line

#### Scenario: Main holds the carried work
- **WHEN** `deleting` has landed on main and its branch is gone, and the send ticked `popover`
- **THEN** `popover` carries nothing main lacks, and its land is posted as any bolt's is

#### Scenario: What a head carries can't be read
- **WHEN** the kit's read could not list a bolt's own commits beyond main, and the send ticked `popover`
- **THEN** no land of `popover` is posted, and its row says why

#### Scenario: A dropped bolt's kept branch holds no bolt
- **WHEN** bolt `stack-reshape` was dropped from the plan, its branch kept, and bolt `switchboard`'s branch holds `stack-reshape`'s commit off its own first-parent line, which main lacks
- **THEN** the kit's read says `switchboard` carries nothing, and still reads `stack-reshape`'s branch as it stands
