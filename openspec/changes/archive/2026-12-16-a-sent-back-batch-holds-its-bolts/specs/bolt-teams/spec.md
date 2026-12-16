## MODIFIED Requirements

### Requirement: An answer to a bolt's base place is refused while a batch of its work waits
`crew answer` naming a bolt's base place SHALL be refused, before its stage is read, while a review batch holding a change of one of the bolt's units waits on the user's answer, its card neither answered nor closed and the batch not waiting on nothing, or waits on the planner's answer to the notes the user gave it. The refusal SHALL name each such batch and how it is answered, and `requests.rec` SHALL gain nothing.

#### Scenario: A bolt whose change waits on a batch
- **WHEN** unit `a` of started bolt `x` has its change in batch 219, whose card the user has not answered, `x`'s base place waits on its caller for a retry of its submission, and main-level ops runs `crew answer bolt/x "Submit it again."`
- **THEN** it is refused naming batch 219, its card `batch/219` and `crew card answer batch/219`, and `requests.rec` gains nothing

#### Scenario: The batch answered
- **WHEN** the user's answer has closed `batch/219` with no notes, and `crew answer bolt/x` runs
- **THEN** no batch refuses it, and it is read by its place's stage as any answer is

#### Scenario: A batch whose notes wait on the planner
- **WHEN** the user sent batch 219 back with a note, its card closed "Read; 1 note for its unit", and `crew answer bolt/x` runs before the planner's `crew answer batch/219`
- **THEN** it is refused naming batch 219, that its notes wait on the planner's answer, and `crew answer batch/219`, and `requests.rec` gains nothing

#### Scenario: A batch of other work, or one that waits on nothing
- **WHEN** batch 220 holds only bolt `y`'s unit, or batch 219 waits on nothing since `a` has landed, and `crew answer bolt/x` runs
- **THEN** no batch refuses it
