# ADR 0007: Layered Context Inheritance

Status: accepted on 2026-12-05. Extends [ADR 0004](0004-maintained-space-soul.md).

## Context

Core shared collaboration preferences through `SOUL.md`, but the engine ignored
Core `INSTRUCTIONS.md`. A common operational rule therefore had no appropriate
inherited home. The previous ordering also loaded Space SOUL before Instance
instructions, mixing ownership layers. Projects need shared defaults and explicit
local exceptions without changing sibling environments.

## Decision

Resolve `SOUL.md` and `INSTRUCTIONS.md` together at each layer: Core, owning
Instance, then Space. Require both Core and Space files; keep each Instance file
independently optional. All participating files must be maintained regular files.
Append bounded Space memory as supporting context, never as an instruction override.

Both client adapters and the configuration curator use the same context resolver.
Preserve direct file references and maintained content. Shared instructions define
specialization: more-specific rules override conflicts within their scope and
retain compatible inherited defaults. The engine orders files; it does not merge
prose, prove model compliance or expand runtime permissions.

Keep project-specific exceptions in the owning Space's maintained files. Nested
project folders and external working links remain content, not additional context
layers. Move the shared worktree location rule from Core SOUL to Core instructions.

## Consequences

Existing Spaces need preparation to reference Core instructions and the corrected
order. Existing Instance and Space context is preserved. New client sessions load
the regenerated references. Validation fails before projection replacement or
curator launch when required context is absent or invalid.

Core maintenance keeps its separate `AGENTS.md`, which points to the shared
defaults but is not inherited by Spaces. Capability selection remains independent
of instruction inheritance.
