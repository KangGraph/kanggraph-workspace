# KangGraph workspace

Shared agent instructions and shipping workflow for the separate `kanggraph-fe` and `kanggraph-be` repositories.

Clone those application repositories into this directory. From this workspace, a `ship` request naming both FE and BE uses the same branch name and creates a separate worktree and pull request in each repository.

The application checkouts and their worktrees are intentionally excluded from this repository; only workspace-level configuration is tracked here.
