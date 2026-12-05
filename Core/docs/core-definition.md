# Core Definition Reference

`HARNESSIA.md` is the portable capability selection for sessions that maintain Core. It is not a Space Definition and does not affect the capability selection inside any Space.

The maintained selection includes Caveman chat, Matt Pocock maintenance methods and 14 of Metaswarm's 15 skills. Core uses Matt's `handoff`; Metaswarm's version is available in the catalog. `AGENTS.md` governs Core maintenance; selecting skills neither installs their plugin dependencies nor authorizes the actions they describe.

Core's maintained `SOUL.md` and `INSTRUCTIONS.md` supply collaboration preferences and shared operational defaults to every Space through [layered context inheritance](space-definition.md#effective-space). They are separate from `HARNESSIA.md` and capability selection. `AGENTS.md` specializes Core maintenance and is not inherited by Spaces.

## Handoff selection

When a proposed Core or Space selection includes **both** `handoff` skills, ask which to use before saving the Definition. Offer these choices in order:

- **Matt Pocock (default):** `core/mattpocock-skills` → `skills/productivity/handoff`. Writes to the operating system's temporary directory.
- **Metaswarm:** `core/metaswarm` → `skills/handoff`. Writes a persistent document under `docs/handoffs/`.

Accepting the default selects Matt. Save only the chosen reference. If exactly one version was requested, keep it without asking; if neither was requested, add neither. Other skills from the two Sources can coexist. This is an authoring rule: unattended preparation still rejects duplicate IDs.

## Schema

`HARNESSIA.md` is Markdown with a required YAML frontmatter mapping:

```yaml
---
version: 1
skills:
  - source: core/mattpocock-skills
    path: skills/engineering/codebase-design
---
```

| Field | Contract |
| --- | --- |
| `version` | Required integer `1`. |
| `skills` | Required ordered list. An empty list is valid. |
| `skills[].source` | A Core Source identified as `core/<source-id>`. Instance Sources are rejected. |
| `skills[].path` | A skill directory relative to its Source. It must contain `SKILL.md` directly. |

References contain exactly `source` and `path`. Absolute paths, home expansion, parent segments, missing targets, duplicate effective IDs and resolved boundary escapes fail validation. Effective skill IDs come from `SKILL.md` frontmatter.

Agents, commands, MCP servers, memory and custom Core capabilities are not part of version 1.

## Effective Core Context

The engine resolves the Core Definition into one client-agnostic `EffectiveCoreContext`. It contains the validated definition and imported skill inventory, with no OpenCode or Claude format decisions. Core has no custom capability overlay.

## OpenCode adapter

The adapter writes relative links under `.opencode/skills/<skill-id>`. The directory carries a Harnessia ownership marker. Existing manual content or an invalid marker blocks preparation without being replaced.

OpenCode can discover Core skills from a descendant directory. Prepared Spaces remain isolated because their generated permissions deny all skills before allowing only their effective IDs.

## Claude adapter

The adapter generates one isolated plugin under `.claude/skills/harnessia-core/`. Its `skills/` directory contains relative links only to the selected Source skill directories; capability bodies remain in their Sources. The generated manifest enumerates the same effective IDs. Claude loads the plugin only when Core is the primary directory. Opening a Space directly does not inherit it from Core. Claude applies its normal one-time project trust approval before loading a local plugin; non-interactive commands report the plugin as suppressed until that approval exists.

Source-owned Claude manifests and standard plugin components are not inputs to this projection and cannot broaden it. Harnessia validates the selected skills themselves, then owns the wrapper manifest and links. It does not copy skill bodies, register a marketplace or install a global plugin.

## Preparation and Source lifecycle

`make prepare-core` validates both adapters before replacing either projection. A validation or write failure preserves both previous projections. Aggregate preparation validates every selected Consumer before writing the first one. `make prepare-all` always includes Core and every registered Space; `make prepare-instance INSTANCE=<id>` includes only the Spaces in that Instance. `make repositories-check`, `make repositories-status` and `make repositories-reconcile` include Core as a Consumer; `make verify` performs read-only tests and checks.
