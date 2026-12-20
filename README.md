# KangGraph workspace

Workspace for three independent Git repositories, cloned here and gitignored:

- `kanggraph-fe` — frontend
- `kanggraph-be` — backend API
- `kanggraph-rag` — Python PDF-to-answer pipeline and experiment harness

This repository tracks shared configuration, agent instructions, and the [course report](report/). Application changes belong in the selected repository's isolated worktree under `<repo>-worktrees/`.

## Workspace files

- [AGENTS.md](AGENTS.md) — repository routing, shipping rules, and project checks
- [`.agents/skills/ship/SKILL.md`](.agents/skills/ship/SKILL.md) — single-repository shipping workflow
- [`.agents/skills/multi-ship/SKILL.md`](.agents/skills/multi-ship/SKILL.md) — multi-repository shipping workflow

## Shipping

- `fe`, `frontend`, and `web` map to `kanggraph-fe`; `be`, `backend`, and `api` map to `kanggraph-be`; `rag` and `pipeline` map to `kanggraph-rag`.
- A request starting with `ship` and naming one repository uses the `ship` skill.
- A request starting with `ship` and naming two or more repositories uses `multi-ship` with `ship`: each named repository gets the same branch name, its own worktree under `<repo>-worktrees/`, and its own PR targeting `main`.
- All named repositories must pass preflight before any worktree is created. See [AGENTS.md](AGENTS.md) for the full rules.
