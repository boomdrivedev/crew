## MODIFIED Requirements

### Requirement: A waiting bolt's hold is posted once for its words, and again as its bound nears
The rail's read SHALL post no hold of a launch while a hold of it waits on the runner's answer, while a land of it is asked or submitted, or while its base place waits on nothing of crew's, and none while the hold standing on its waiting move has the words due and more than half its bound left. A land the merge queue refused, or one stopped, holds none back. It SHALL post those words again once half its bound or more has passed or it lapsed, and new words once the wait changes.

#### Scenario: Read again
- **WHEN** a later rail read finds `z` waiting on the same send, the hold crew posted standing on its base place's waiting move with the same words, posted a day before
- **THEN** it posts no hold

#### Scenario: Past half its bound
- **WHEN** the hold standing on `z`'s base place's waiting move has the words due and was taken four days before
- **THEN** the rail's read posts a hold of `z`'s launch with the same words and a bound of seven days

#### Scenario: Lapsed
- **WHEN** the hold crew posted of `z`'s base place lapsed at its bound, and `z` still waits on the user's send
- **THEN** the rail's read posts its hold again

#### Scenario: Waiting on the runner's answer
- **WHEN** crew posted hold 52 of `z`'s launch and the runner has not answered it
- **THEN** the rail's read posts no hold of `z`'s launch, whatever `z` waits on

#### Scenario: A land standing
- **WHEN** crew's land of `y` is asked or submitted
- **THEN** the rail's read posts no hold of `y`'s launch

#### Scenario: Waiting on a batch after a refused landing
- **WHEN** the merge queue refused crew's land of `y` in conflict with main, a fix has landed on `y` since, its unit `b`'s latest change is in batch 5, whose card the user has not answered, and `y`'s base place waits on crew for a retry of its submission under no hold
- **THEN** the rail's read posts a hold of `y`'s launch whose words are `the user, by answering review batch 5 on its card, batch/5`

#### Scenario: The batch answered after a refused landing
- **WHEN** `y` waits under crew's hold for batch 5 after that refusal, and the user's answer to batch 5 leaves `y` waiting on nothing of theirs
- **THEN** the rail's read posts a hold of `y`'s launch with bound 0, recorded as an end

#### Scenario: A base place that waits on nothing of crew's
- **WHEN** `z` can land and its base place waits on a fix live on its branch, Flume's status giving it no move waiting on crew
- **THEN** the rail's read posts no hold of `z`'s launch

#### Scenario: The wait changes
- **WHEN** `z`, marked to stay, waits on the user's send under crew's hold, and the user puts a hold on crew saying `Cutover`
- **THEN** the next rail read posts a hold of `z`'s launch whose words name the send and then the hold on crew's landings

## ADDED Requirements

### Requirement: An answer to a bolt's base place is refused while a batch of its work waits
`crew answer` naming a bolt's base place SHALL be refused, before its stage is read, while a review batch holding a change of one of the bolt's units waits on the user's answer, its card neither answered nor closed and the batch not waiting on nothing. The refusal SHALL name each such batch and how the user answers it, and `requests.rec` SHALL gain nothing.

#### Scenario: A bolt whose change waits on a batch
- **WHEN** unit `a` of started bolt `x` has its change in batch 219, whose card the user has not answered, `x`'s base place waits on its caller for a retry of its submission, and main-level ops runs `crew answer bolt/x "Submit it again."`
- **THEN** it is refused naming batch 219, its card `batch/219` and `crew card answer batch/219`, and `requests.rec` gains nothing

#### Scenario: The batch answered
- **WHEN** the user's answer has closed `batch/219`, and `crew answer bolt/x` runs
- **THEN** no batch refuses it, and it is read by its place's stage as any answer is

#### Scenario: A batch of other work, or one that waits on nothing
- **WHEN** batch 220 holds only bolt `y`'s unit, or batch 219 waits on nothing since `a` has landed, and `crew answer bolt/x` runs
- **THEN** no batch refuses it
