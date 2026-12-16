## ADDED Requirements

### Requirement: The planner's band names each batch whose notes wait on its answer
`board.agent_views` SHALL give the planner's band a line for each review batch whose notes wait on the planner's answer: the batch, the bolts of the plan its changes are in, and `crew answer batch/<n>`. The line SHALL go once the planner's answer is recorded, and crew's mod SHALL draw it as any line of the band.

#### Scenario: A batch sent back with a note
- **WHEN** batch 257, holding changes of `tenant-environments`, was closed "Read; 1 note for its unit"
- **THEN** wldn-planner's view has the line `batch 257  its notes wait on your answer, holding tenant-environments  crew answer batch/257 once you have acted on them`, and none once the planner has answered it
