# Shared Instructions

## Inheritance and specialization

- Apply maintained context by layer: Core (`SOUL.md`, `INSTRUCTIONS.md`), then the owning Instance's files when present, then the Space's files. `SOUL.md` defines collaboration style and judgment; `INSTRUCTIONS.md` defines operational rules.
- More-specific rules override conflicting inherited rules within their scope. Keep all compatible inherited rules. Put project-specific preferences and operating exceptions in the owning Space's files; identify the project when a Space supports several projects. Local project folders and linked content do not introduce another inheritance layer.
- Treat `MEMORY.md` as supporting context, not an instruction override. Inheritance does not grant tool permissions or override system, managed-client or explicit user constraints.

## Git worktrees

- Create Git worktrees inside the originating repository's primary checkout at `.worktrees/<name>/`, including when the project is accessed through a Space link or another worktree. Before creation, ensure `.worktrees/` is excluded from Git tracking in that repository.
