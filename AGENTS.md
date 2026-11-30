# KangGraph workspace instructions

This directory coordinates three independent Git repositories (`kanggraph-fe`, `kanggraph-be` and `kanggraph-rag`, cloned into it and gitignored here). The workspace root is itself a small Git repository that tracks only shared agent instructions and skills, never application code. Keep application changes inside the selected repository's worktree.

## Repository routing

- `fe`, `frontend`, and `web` mean `kanggraph-fe`.
- `be`, `backend`, and `api` mean `kanggraph-be`.
- `rag` and `pipeline` mean `kanggraph-rag`, the Python PDF-to-answer pipeline and experiment harness.
- All repositories use `main` as the default worktree baseline and PR target. Never silently substitute another branch.

## Shipping

- A request beginning with the literal word `ship` that names two or more repositories (for example FE and BE) must use the workspace `multi-ship` skill together with `.agents/skills/ship/SKILL.md`. Do not run unrelated single-repository ships.
- A `ship` request naming only one repository uses the workspace `ship` skill for that repository.
- Derive one branch name from the full request and use that exact branch in every named repository's separate worktree and PR.
- Preflight every named repository before creating any worktree. If any is dirty, missing its requested base branch, or has a conflicting local/remote branch or worktree, create none and report the blockers.
- Each repository gets its own isolated worktree, commits, push, and PR targeting `main`. Never commit application changes to the canonical checkouts or this workspace root.
- A multi-repository request authorizes one independent implementation worker per repository. Agree on shared API contracts before parallel implementation; never let a worker edit the other repository.
- Keep worktrees in `<repo>-worktrees/` folders directly under this workspace root, beside the checkouts and never inside a repository's own directory (`kanggraph-fe/`, `kanggraph-be/`, `kanggraph-rag/`), with the same `<kind>-<name>` suffix in each.

## Project checks

- `kanggraph-fe` and `kanggraph-be` use pnpm; each pins the exact version in `package.json` (`packageManager`) and Node in `.nvmrc`. Install with `pnpm install --frozen-lockfile`.
- Frontend (`kanggraph-fe`): run `pnpm run lint` and `pnpm run build`.
- Backend (`kanggraph-be`): run `pnpm run lint`, `pnpm test`, and `pnpm run build`.
- Pipeline (`kanggraph-rag`): uses uv, with Python pinned in `.python-version`. Install with `uv sync --locked`, then run `uv run ruff check .`, `uv run ruff format --check .` and `uv run pytest`. Tests use fakes and need no key. Real runs need `AI_API_KEY` in a gitignored `.env`; see its `AGENTS.md`.
- Follow each repository's own `AGENTS.md` and the workspace ship skill for additional checks, browser verification, commits, and PR creation.
