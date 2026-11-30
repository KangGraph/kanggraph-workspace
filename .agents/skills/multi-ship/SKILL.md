---
name: multi-ship
description: Coordinates one KangGraph change across two or more of kanggraph-fe, kanggraph-be and kanggraph-rag using the same branch name, isolated worktrees, parallel implementation, and one PR per repository. Use with the workspace ship skill when a request starts with `ship` and names two or more repositories.
argument-hint: "<feature or fix prompt> in two or more of fe, be, rag"
compatibility: Requires git, GitHub CLI, and parallel subagent support; run from the KangGraph workspace root.
---

# Ship across KangGraph repositories

Follow the workspace-local `ship` skill at `.agents/skills/ship/SKILL.md` for each repository. This skill coordinates repository selection, shared branch naming, preflight, and parallel work; it overrides the single-repository workflow only for those parts.

## 1. Resolve the request

- Map `fe|frontend|web` to `kanggraph-fe`, `be|backend|api` to `kanggraph-be` and `rag|pipeline` to `kanggraph-rag`. Require every repository to be explicit; ask one concise question if selection or responsibilities are unclear.
- Derive one change kind (`feature` or `fix`) and one kebab-case name from the full prompt. Use the exact same branch (`<kind>/<name>`) in every named repository. If the user gives an exact branch name, use it in all of them.
- Use `main` as baseline and PR target for each repository unless the user explicitly names another branch. Do not silently fall back to another branch.
- Split the request by repository and agree on any shared API contract, routes, payloads, validation, and errors before implementation.

## 2. Preflight every named repository before creating worktrees

Inspect every named repository concurrently and read their `AGENTS.md`, README, package scripts (or `pyproject.toml`), remotes, and status. For each repository:

- require a clean canonical checkout and confirm its root and `origin`;
- verify `origin/<baseline>` exists and fetch it;
- verify the exact shared branch does not exist locally or remotely;
- verify the expected worktree path does not already exist.

Never hardcode absolute paths: each person clones the workspace somewhere different. Set `workspace_dir="$(pwd -P)"` from the workspace root (the directory that contains the repository checkouts). The workspace root is the parent of every worktree; never derive the parent from a repository's own directory, and never place a worktree inside a repository's own directory. This overrides the `ship` skill's per-repository parent derivation. For each `<repo>` (`kanggraph-fe`, `kanggraph-be` or `kanggraph-rag`):

- canonical checkout: `$workspace_dir/<repo>`;
- worktree root: `$workspace_dir/<repo>-worktrees/`, a separate folder beside the checkout;
- worktree path for `<kind>/<name>`: `$workspace_dir/<repo>-worktrees/<kind>-<name>`.

If any preflight fails, create no worktree. Do not stash, reset, delete, overwrite, or rename existing work.

## 3. Implement in parallel

After every preflight passes, create all worktrees from their respective `origin/<baseline>` using the identical branch name. Then launch one worker per repository in the same parallel call. Each worker must:

- stay within its assigned repository and worktree;
- follow the workspace-local `ship` skill from implementation through PR creation, using the exact shared branch and `main` target unless explicitly overridden;
- read that repository's `AGENTS.md` and use its documented setup and checks;
- coordinate any shared contract change before proceeding in any repo;
- commit, push, and open only its own repository's PR, returning worktree path, branch, commit SHAs/links, PR URL, checks, and blockers.

Install FE and BE dependencies with pnpm and the committed lockfile (`pnpm install --frozen-lockfile`), and RAG dependencies with `uv sync --locked`. Expected baseline checks:

- FE: `pnpm run lint`, `pnpm run build`.
- BE: `pnpm run lint`, `pnpm test`, `pnpm run build`.
- RAG: `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest`.

Run any additional checks required by the global/workspace `ship` skill or the repository instructions. For browser-visible changes, follow its Playwright requirements. There is no shared integrated runtime across these repositories configured in this workspace yet; do not pretend separate checks prove an integrated flow. Report an integration-runtime blocker if the change requires one.

## 4. Coordinate partial outcomes

Keep the implementation lanes independent after agreeing on the contract. If one worker is blocked, preserve the other repository's successful worktree, commit, push, or PR; never roll it back automatically. Report partial completion clearly and do not claim all repositories shipped unless every PR exists.

## 5. Report

Return one compact section per repository with the same branch name, worktree path, commit links, PR URL, validation, and blockers. Finish with a combined status (`complete`, `partial`, or `blocked`).
