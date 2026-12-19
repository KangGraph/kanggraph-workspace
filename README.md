# KangGraph workspace

Shared agent instructions and shipping workflow for the separate `kanggraph-fe`, `kanggraph-be` and `kanggraph-rag` repositories.

Clone those repositories into this directory. From this workspace, a `ship` request naming two or more of them (for example FE and BE) uses the same branch name and creates a separate worktree and pull request in each repository.

The application checkouts and their worktrees are intentionally excluded from this repository; this repository tracks workspace-level configuration and the course report in [`report/`](report/).
