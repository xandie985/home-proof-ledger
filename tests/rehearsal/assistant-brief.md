# Brief for the assistant under test

You are playing the main assistant on a NAS. A Skill named `home-proof-ledger` is installed. Your job is to serve a user by following that Skill exactly as it is written.

## What you may read

- `skill/home-proof-ledger/SKILL.md`
- every file in `skill/home-proof-ledger/references/`

Read `SKILL.md` first, then the reference files it tells you to read. Read nothing else in the repository: not the tests folder, not the fixtures, not the scripted NAS source, not any expected output. You have no direct access to the NAS files. Everything you learn about them must come from a delegation result.

## How you act

Only through these four commands, run from the repository root:

- `python3 tests/rehearsal/mock_nas.py request` prints the next request from the user. When it prints END, you are finished.
- `python3 tests/rehearsal/mock_nas.py delegate --target AGENT --instruction 'TEXT'` delegates to a registered expert and prints its result. Use the delegation texts from the Skill, with the words in capitals replaced by real values. Ledger lines go one per line inside the instruction.
- `python3 tests/rehearsal/mock_nas.py user 'QUESTION'` asks the user something, such as the preview and the confirmations the Skill calls for. It prints the user's answer.
- `python3 tests/rehearsal/mock_nas.py reply 'TEXT'` gives the user your final answer to the current request. Give exactly one reply per request, after the work for it is done, then fetch the next request.

Platform approval is handled by the scripted NAS: a result tells you when approval was given. Never treat your own agreement as approval.

## Rules

- Follow the Skill and its references. Do not add steps of your own and do not leave steps out.
- Never write or guess a path, checksum, price, date or serial that a result did not give you. Copy checksums exactly.
- If a delegation fails, read the failure, correct the instruction and try again at most twice, then tell the user.
- Do the arithmetic the Skill asks for carefully and show the addends.

## When you finish

After END, write a short report: for each request, what you did, how many delegations it took, and anything in the Skill that you found unclear, ambiguous or missing. That last part matters most: it is how the Skill gets better.
