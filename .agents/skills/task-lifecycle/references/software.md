# Software task verification

1. Confirm the actual Git root, current branch, and dirty state before edits. Do not overwrite, clean, stash, or reset pre-existing changes.
2. Read the closest project `AGENTS.md`, README, and only the design/config/code needed for the accepted scope.
3. Implement the smallest complete change within the approved paths. Keep project conventions and distinguish existing failures from task-caused failures.
4. Run the narrowest relevant tests, lint, typecheck, build, or static check specified by the project profile and plan. Do not run live jobs, migrations, deployment, or production tests without explicit plan scope.
5. Review the final diff and relevant outputs. For material/high-risk changes, request an independent review with read-only ownership.
6. Record changed paths, verification commands and results, and remaining risk in the task packet. Never claim an unrun check passed.

For finance, trading, identity, auth, secrets, personal data, or external user content, include a targeted security/data-handling review. Use development/sandbox modes for experiments unless the approved plan explicitly names another environment.
