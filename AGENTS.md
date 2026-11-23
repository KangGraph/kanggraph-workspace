# KangGraph workspace instructions

This directory coordinates two independent Git repositories; it is not itself a Git repository. Keep application changes inside the selected repository's worktree.

## Repository routing

- `fe`, `frontend`, and `web` mean `kanggraph-fe`.
- `be`, `backend`, and `api` mean `kanggraph-be`.
- Both repositories use `main` as the default worktree baseline and PR target. Never silently substitute another branch.

## Shipping

- A request beginning with the literal word `ship` that names both FE and BE must use the workspace `multi-ship` skill together with `.agents/skills/ship/SKILL.md`. Do not run two unrelated single-repository ships.
- A `ship` request naming only one repository uses the workspace `ship` skill for that repository.
- Derive one branch name from the full request and use that exact branch in both repositories' separate worktrees and PRs.
- Preflight both repositories before creating either worktree. If either is dirty, missing its requested base branch, or has a conflicting local/remote branch or worktree, create none and report the blockers.
- Each repository gets its own isolated worktree, commits, push, and PR targeting `main`. Never commit application changes to the canonical checkouts or this workspace root.
- A multi-repository request authorizes one independent implementation worker per repository. Agree on shared API contracts before parallel implementation; never let a worker edit the other repository.
- Keep worktrees under each repository's sibling `<repo>-worktrees/` directory, with the same `<kind>-<name>` suffix in each.

## Project checks

- Frontend (`kanggraph-fe`): use npm; run `npm run lint` and `npm run build`.
- Backend (`kanggraph-be`): use npm; run `npm run lint`, `npm test`, and `npm run build`.
- Follow each repository's own `AGENTS.md` and the workspace ship skill for additional checks, browser verification, commits, and PR creation.
