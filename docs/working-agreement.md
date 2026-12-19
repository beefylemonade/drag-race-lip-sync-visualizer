# Working Agreement

## Board
Backlog → Ready → In progress → In review → Done
- Backlog: not scheduled. Ready: in the current sprint, not started.
- Work on one story at a time (two at most).
- Blocked work gets the `blocked` label, not its own column.

## Sprints
- (Ideally) one week. You've got other things going on. You got this! Plan at the start (3–5 stories); review and retro at the end.
- Mid-sprint additions replace something of similar size; new ideas go to the Backlog.

## Definition of Ready (before moving to Ready)
- Acceptance criteria are clear and nothing blocks the story.
- It fits in one sprint (split L stories into sub-issues).
- The first step is known.

## Definition of Done
- Acceptance criteria met, and it runs from a clean clone.
- Tests added where relevant; docs updated if behavior changed.
- CI green (once CI exists); PR merged.

## Git
- One branch per story: `feature/US-NN-short-name` (create with `gh issue develop`).
- Conventional commits: `feat:`, `fix:`, `docs:`, `chore:`, `ci:`, `refactor:`, `test:`.
- One PR per story with `Closes #n`; squash and merge; delete the branch.
- Never commit secrets or generated data.