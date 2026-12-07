# Design

## Context

`plan_propose` refuses a proposal whose new work names a decision record its kit's main does not hold accepted (`record_items`, `proposal_records`, `unaccepted`). The family now records decisions in Boom too, and a unit's source may name one at a version, `<name>@<12 hex>`, which crew read as words. Boom keeps its claims in a store on the host and answers through its CLI, whose repository is the one the working folder's `.config/boom.toml` declares; `boom show <name>@<version> --json` answers one version as `boom-show/2` with its `status` (`proposed`, `accepted`, `rejected`, `withdrawn`, `superseded`), or refuses as `boom-refused/1` with a reason on standard output and `boom: refused: …` on standard error, exit 2 (read on deneb with boom 0.29.3, 2026-12-07). Boom is the one owner of a claim's status; crew calls its CLI and keeps nothing of it (`roles.5`).

## Decisions

### 1. The same work as the record check

The claims read are those named in the sources of each bolt the proposal creates and each unit or chore it makes new to a bolt or the queue, as the plan its commands leave holds them: `proposal_work`, the enumeration `record_items` made inline, shared so the two checks read one set. Work the proposal only reorders, amends or drops is not read, as for records.

### 2. A claim is named by its name and version

`CLAIM_REF` takes a lowercase claim name, an `@` and twelve lowercase hex digits, with no word, `.`, `/`, `@` or `-` before it, and no word, `-` or `.`-and-word after it, so an address (`owner/repo@…`), an e-mail or host name and a longer hex word name none. A claim named without its version names no version, and crew asks Boom nothing for it: what a bare name binds is Boom's newest accepted version, which needs no check.

Considered: also checking a bare name, for a claim with no accepted version at all. The brief rules it out ("A claim named without a version … change[s] nothing").

### 3. Asked through Boom's CLI, in the kit's checkout, on the main-level host

Each distinct version is asked once per command, `cd <checkout> && exec boom show <name>@<version> --json`, run by `crew.on_machine` on the drive's main-level host in the checkout that host keeps of the work's kit (`main_kit`), where the record check also acts, and where Boom's repository is the kit's. Work naming a claim whose kit that host keeps no checkout of is refused, as for a record (`read.1`). crew never opens Boom's store.

### 4. Only `accepted` passes

A version passes only when Boom gives its `status` as `accepted`. `proposed`, `rejected`, `withdrawn` and `superseded` refuse, each named as Boom names it: a superseded version is no longer what binds (`only-an-accepted-version-binds-work`), so work citing it cites old words.

### 5. Boom's words when it cannot answer

A non-zero exit refuses with what boom said on standard error, else its refusal's `reason`, else its output, else its exit; a zero exit with no `status` crew can read refuses saying so (`read.1`, `read.2`). Neither is ever read as accepted.

### 6. Both checks are said together

`plan_propose` runs the record check and the claim check and refuses with every line of each, records first, so one refusal names all the planner must settle. The record check's words are unchanged.
