---
name: multi-ship
description: Coordinates one KangGraph change across kanggraph-fe and kanggraph-be using the same branch name, isolated worktrees, parallel implementation, and one PR per repository. Use with the workspace ship skill when a request starts with `ship` and names both FE and BE.
argument-hint: "<feature or fix prompt> in fe and be"
compatibility: Requires git, GitHub CLI, and parallel subagent support; run from the KangGraph workspace root.
---

# Ship across KangGraph repositories

Follow the workspace-local `ship` skill at `.agents/skills/ship/SKILL.md` for each repository. This skill coordinates repository selection, shared branch naming, preflight, and parallel work; it overrides the single-repository workflow only for those parts.

## 1. Resolve the request

- Map `fe|frontend|web` to `kanggraph-fe` and `be|backend|api` to `kanggraph-be`. Require both repositories to be explicit; ask one concise question if selection or responsibilities are unclear.
- Derive one change kind (`feature` or `fix`) and one kebab-case name from the full prompt. Use the exact same branch (`<kind>/<name>`) in both repositories. If the user gives an exact branch name, use it in both.
- Use `main` as baseline and PR target for each repository unless the user explicitly names another branch. Do not silently fall back to another branch.
- Split the request by repository and agree on any shared API contract, routes, payloads, validation, and errors before implementation.

## 2. Preflight both repositories before creating worktrees

Inspect both repositories concurrently and read their `AGENTS.md`, README, package scripts, remotes, and status. For each repository:

- require a clean canonical checkout and confirm its root and `origin`;
- verify `origin/<baseline>` exists and fetch it;
- verify the exact shared branch does not exist locally or remotely;
- verify the expected worktree path does not already exist.

Never hardcode absolute paths: each person clones the workspace somewhere different. Set `workspace_dir="$(pwd -P)"` from the workspace root (the directory that contains both `kanggraph-fe/` and `kanggraph-be/`). The workspace root is the parent of every worktree; never derive the parent from a repository's own directory, and never place a worktree inside `kanggraph-fe/` or `kanggraph-be/`. This overrides the `ship` skill's per-repository parent derivation. For each `<repo>` (`kanggraph-fe` or `kanggraph-be`):

- canonical checkout: `$workspace_dir/<repo>`;
- worktree root: `$workspace_dir/<repo>-worktrees/`, a separate folder beside the checkout;
- worktree path for `<kind>/<name>`: `$workspace_dir/<repo>-worktrees/<kind>-<name>`.

If any preflight fails, create neither worktree. Do not stash, reset, delete, overwrite, or rename existing work.

## 3. Implement in parallel

After both preflights pass, create both worktrees from their respective `origin/<baseline>` using the identical branch name. Then launch one worker per repository in the same parallel call. Each worker must:

- stay within its assigned repository and worktree;
- follow the workspace-local `ship` skill from implementation through PR creation, using the exact shared branch and `main` target unless explicitly overridden;
- read that repository's `AGENTS.md` and use its documented setup and checks;
- coordinate any shared contract change before proceeding in either repo;
- commit, push, and open only its own repository's PR, returning worktree path, branch, commit SHAs/links, PR URL, checks, and blockers.

Use pnpm and the committed lockfile (`pnpm install --frozen-lockfile`) when installing dependencies. Expected baseline checks:

- FE: `pnpm run lint`, `pnpm run build`.
- BE: `pnpm run lint`, `pnpm test`, `pnpm run build`.

Run any additional checks required by the global/workspace `ship` skill or the repository instructions. For browser-visible changes, follow its Playwright requirements. There is no shared integrated FE+BE runtime configured in this workspace yet; do not pretend separate app checks prove an integrated API flow. Report an integration-runtime blocker if the change requires one.

## 4. Coordinate partial outcomes

Keep the two implementation lanes independent after agreeing on the contract. If one worker is blocked, preserve the other repository's successful worktree, commit, push, or PR; never roll it back automatically. Report partial completion clearly and do not claim both repositories shipped unless both PRs exist.

## 5. Report

Return one compact section per repository with the same branch name, worktree path, commit links, PR URL, validation, and blockers. Finish with a combined status (`complete`, `partial`, or `blocked`).
