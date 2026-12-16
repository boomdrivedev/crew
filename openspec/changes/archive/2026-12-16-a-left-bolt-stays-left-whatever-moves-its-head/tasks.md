# Tasks

## 1. A leave is keyed to the bolt

- [x] 1.1 A bolt the user left, by `crew bolt leave` or by clearing its row on a send, stays left at whatever head a fix, a take of main or a landing fix moves it to, a tick lifting no leave, and the raise keeps the recorded leave of a bolt the plan holds that is no row now (design, Decision 1; Task notes 1.1). Verify `devenv shell -- moon run tests:test-files -- tests/py/test_landings.py` ends with "passed".

## 2. A left bolt's send stands at the head it named alone

- [x] 2.1 No land of a left bolt is posted on proof; a send naming its head now lands it; a send naming an earlier head posts no land, and the card that follows asks for it again saying what changed; a bolt not left lands as before (design, Decision 2; Task notes 2.1). Verify `devenv shell -- moon run tests:test-files -- tests/py/test_landings.py tests/py/test_runner.py` ends with "passed".

## 3. The write re-checks the leave

- [x] 3.1 The plan write that posts lands on proof posts none of a bolt any leave at its tip names (design, Decision 3; Task notes 3.1). Verify `devenv shell -- moon run tests:test-files -- tests/py/test_landings.py` ends with "passed".

## 4. Each reader says so

- [x] 4.1 The rail's land line, `crew bolts` and the landings card say a left bolt lands only on the user's send at its head now, and the rail says nothing of crew asking the runner for it (design, Decision 4; Task notes 4.1). Verify `devenv shell -- moon run tests:test-files -- tests/py/test_rail.py tests/py/test_bolt_submissions.py tests/py/test_cards.py tests/py/test_landings.py` ends with "passed".

## 5. The brief and the docs

- [x] 5.1 Main-level ops's brief, README, the skill and the usage say a left bolt stays left whatever moves its head and lands only on the user's send at the head it named (Task notes 5.1). Verify `tests/suite t-briefs t-docs` ends with "0 failed".

## 6. The tiers the change affects

- [x] 6.1 The logic tier passes with the change. Verify `tests/suite logic` ends with "0 failed".
