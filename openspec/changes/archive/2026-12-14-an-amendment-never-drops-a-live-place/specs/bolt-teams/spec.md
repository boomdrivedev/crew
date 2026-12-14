## REMOVED Requirements

### Requirement: An amendment's retry refused while its place's stage is live is asked again once it is not
**Reason**: An amendment no longer retries its place's stage: a retry starts the stage afresh, the stop and relaunch the accepted decision `a-changed-claim-reaches-work-in-flight-as-an-amendment@c86ebdebdab2` turned down. crew asks no such retry, so none is asked again.
**Migration**: An amendment of a unit whose launch stands is a `message` request of its place (`bolt-plan` "A unit's intent is amended through crew, and its place is told"). An amendment retry already in `requests.rec` is read as any retry and asked again by nobody.

### Requirement: The rail's read asks a refused amendment's retry again by one plan write in the planner's name
**Reason**: As above: no amendment retry is asked, so the rail's read asks none again. Its slot in the read is the carry of the user's answers on cancel cards.
**Migration**: `rail-cards` "A proposal's drop of a place that stands has one cancel card, carried on the user's answer".

### Requirement: An amendment's retry names the place's own stage
**Reason**: An amendment names no stage: it is told to the place by a message, which Flume hands its agent once it waits.
**Migration**: `bolt-plan` "A unit's intent is amended through crew, and its place is told".
