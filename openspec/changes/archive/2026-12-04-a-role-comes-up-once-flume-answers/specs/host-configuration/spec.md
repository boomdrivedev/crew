## MODIFIED Requirements

### Requirement: A standing role is not started where Flume's configuration cannot be read
Where `flume status --json` does not answer within 60 seconds, or refuses, as while flume host restarts, crew SHALL start no standing role's agent until it answers. The start SHALL ask again on a bounded backoff, saying Flume's words, and SHALL start the agent once Flume answers; its starter SHALL give it its name then. Where the answer gives no configuration values, crew SHALL refuse the start. A change of the host's instructions SHALL not by itself make a standing agent due a restart.

#### Scenario: Flume does not answer
- **WHEN** `flume status --json` refuses twice, flume host answering on no socket, and then answers, and `crew-role` starts the planner of drive `pat`
- **THEN** no claude is started while Flume refuses, each refusal is said with Flume's words and when crew asks again, and the planner's claude is started once Flume answers, with the host's instructions after its brief

#### Scenario: A restart for an update while flume host restarts
- **WHEN** an update made `pat`'s operator due, and at its restart `flume status --json` refuses twice and then answers
- **THEN** the operator comes up resumed, with its name, and is told of its restart, with no hand

#### Scenario: The backoff
- **WHEN** Flume has given no answer to a role's start n times
- **THEN** the start waits before it asks again between half and all of a step that is two seconds at the first try, doubles at each try and is never more than thirty seconds, and never asks with no pause

#### Scenario: The start still runs after a minute
- **WHEN** a role's agent is not up a minute after its start typed `crew-role` into its pane, and `crew-role` still runs there
- **THEN** the start looks for the agent for another minute, again while `crew-role` runs, and for one minute after it no longer runs, and gives the agent its name once it is up

#### Scenario: An answer with no values
- **WHEN** `flume status --json` answers with no `status.host.configuration.values`, and crew starts the planner of drive `pat`
- **THEN** the start is refused, naming what is missing, and no claude is started

#### Scenario: Instructions changed
- **WHEN** the host's instructions for `crew-planner` change while its standing planner runs on the same crew
- **THEN** the planner is not read as due a restart; it gets them at its next start
