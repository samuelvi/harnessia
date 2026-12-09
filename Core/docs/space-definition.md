# Space Definition Reference

`SPACE.md` is Markdown with required YAML frontmatter. Preparation rejects unknown top-level and capability-reference fields.

## Schema

| Field | Contract |
| --- | --- |
| `version` | Integer `2`. |
| `skills` | Required list of mappings containing exactly `source` and `path`. An empty list is valid. |
| `skills[].source` | `core/<source-id>` or `instance/<source-id>`. The latter resolves only inside the owning Instance. |
| `skills[].path` | Skill directory relative to its Source. The directory must contain `SKILL.md`. |
| `agents` | Optional list using the same `source` and `path` mapping. |
| `agents[].path` | OpenCode agent Markdown file relative to its Source. Its filename is the agent ID. |
| `commands` | Optional list using the same `source` and `path` mapping. |
| `commands[].path` | OpenCode command Markdown file relative to its Source. Its filename is the command ID. |
| `mcp` | Optional ordered list of logical MCP server IDs. OpenCode projects the selection; Claude always projects an empty catalog and denies MCP calls, without rejecting the selection. |

Every Source reference and capability path uses POSIX separators. Absolute paths, home expansion, parent segments, missing targets, cross-Instance access and resolved boundary escapes are rejected.

The Space ID is its directory name. The owning Instance comes from the registered layout. `SPACE.md` does not repeat either identity; `id`, `instance` and `profile` are unsupported fields.

## Skill contract

Imported and custom skills use the Agent Skills directory contract:

- exact file name `SKILL.md`;
- frontmatter fields `name` and `description`;
- `name` uses 1–64 lowercase alphanumeric or hyphen characters;
- a custom skill's `name` matches its directory; imported skill directories may differ from their effective frontmatter name;
- `description` is non-empty and at most 1024 characters.

Imported IDs must be unique. Valid custom skills under `capabilities/custom/skills/` activate automatically and replace imported skills with the same ID. Supporting files may exist below a skill directory; category directories above a skill are invalid.

### Assisted skill and MCP configuration

`make space-configure INSTANCE=<id> SPACE=<space-id>` is the interactive authoring path for the `skills` and `mcp` fields. It requires a terminal, OpenCode Mini and a regular, non-symlinked target `SPACE.md`. Harnessia generates a per-run JSONL catalog containing valid skills only from Core and the owning Instance; other Instances, external searches and unregistered skill Sources are outside the assistant's scope. Catalog entries include the exact `source` and `path`, effective ID, description, definition file, current-selection state and whether the Source is pinned or local. A best-effort, 15-second `opencode api get /api/mcp` request in Core adds only validated server IDs and known statuses to `mcp-inventory.json`; failure means unknown availability, not an empty installation. Raw output and credentials are never persisted. This request may start OpenCode's background service through normal CLI discovery.

The restricted `space-curator` agent uses the Space purpose and asks only for missing task, deliverable, technology, workflow and risk context. It shortlists skills from the index, reads only finalist `SKILL.md` bodies and follows the [MCP selection guide](mcp-guide.md). It proposes a minimal required set plus optional and rejected alternatives, including useful MCP servers not configured yet, with availability, usage triggers, authentication, cost and data/write risks. It must receive approval for the exact lists before editing. It cannot use shell, web, MCP tools or subagents, install or authenticate servers; OpenCode asks before every edit. MCP installation remains a separate approved maintenance operation.

Before launch, Harnessia validates the target Space's [effective context](#effective-space). The opening prompt lists absolute references to those same files in canonical order, including optional memory. Curation follows the inherited selection rules, including applicable dependencies and user-invoked-only triggers. These rules do not change the schema or automatically inherit capabilities; an installed but deselected Source may still appear in the local catalog.

The assistant may change only `skills` and `mcp`; the Markdown body and every other frontmatter field must remain semantically unchanged. It does not prepare projections itself. Once OpenCode Mini exits with status zero, Harnessia validates the proposal and prepares both clients. No change is a successful cancellation and performs no preparation. A missing TTY or executable fails before launch. Interruption, non-zero exit, deletion, invalid Definition, invalid capability selection, a change outside `skills` and `mcp` or preparation failure restores the original `SPACE.md`; transactional projection generation preserves the previous client output.

The curator's file scope is instruction-enforced: its read/search tools and external-directory access are broad, and every edit asks for approval. The deterministic guard validates only the target Definition; it is not a filesystem sandbox and cannot restore unrelated edits. Do not approve changes to other files in this session.

Ignored run evidence lives under `Core/.harnessia/space-configure/<Instance>/<Space>/<run-id>/`, separate from versioned product documentation and private working drafts. Every started run contains `SPACE.before.md`, `skills.jsonl` and sanitized `mcp-inventory.json`; a changed Definition also produces `SPACE.proposed.md`, or a marker when the assistant removed or made the file unreadable. `HARNESSIA_OPENCODE` may name an alternate executable; otherwise Harnessia resolves `opencode` from `PATH`.

When a proposed list includes both Matt Pocock's and Metaswarm's `handoff`, the curator follows the [handoff selection rule](core-definition.md#handoff-selection) before requesting approval.

## Agent contract

Selected agents remain unchanged at their Source. Each file requires YAML frontmatter with a non-empty `description` and `mode` set to `primary`, `subagent`, or `all`. The lowercase Markdown filename is its effective ID.

Imported IDs must be unique. Custom agents under `capabilities/custom/agents/<agent-id>.md` are discovered automatically and replace imported agents with the same ID.

## Command contract

Imported commands and custom commands under `capabilities/custom/commands/` are validated. A custom command replaces an imported command with the same ID. Markdown bodies remain native OpenCode prompt templates; frontmatter may use `description`, `agent`, `model`, `subagent`, or deprecated `subtask`. Native shell substitutions produce a warning.

## Space directory

A Space is an AI collaboration environment, separate from the projects it supports. It keeps rules, capability selection and generated client configuration together. Optional links connect external projects and documentation.

| Path | Contract |
| --- | --- |
| `SPACE.md` | Maintained Definition and capability selection. |
| `INSTRUCTIONS.md` | Required maintained regular file for Space operating rules and project-specific exceptions to inherited defaults. |
| `SOUL.md` | Required maintained regular file for explicit durable preferences about Space-specific collaboration style and judgment. It may be empty. |
| `MEMORY.md` | Optional maintained memory, limited to 32 KiB and loaded after instructions as supporting context, not policy. |
| `INDEX.md` | Optional local navigation. It is not active context or capability selection. |
| `capabilities/custom/` | Optional local skills, agents and commands. |
| `projects/` | Real directory for the Space's own work. Use one subdirectory per subproject, conversation or task; `default` may hold a sole project or shared material. |
| `docs/` | Optional local documentation. Its layout is a local convention, not an engine requirement. |
| `resources/<name>` | Symbolic links to external directories, using the target basename or the owning Instance's configured alias. |
| Legacy root working links | `project`, `documentation` and the owning Instance's declared names remain supported for gradual migration. |
| `AGENTS.md` | Generated [portable instruction index](#portable-agent-instructions) for this Space. |
| `opencode.jsonc`, `CLAUDE.md`, `.opencode/`, `.claude/` | Generated Client Projections; do not edit. |

`make space-create INSTANCE=<id> SPACE=<space-id>` creates this minimum maintained structure inside an available registered Instance: a version 2 `SPACE.md` with an empty skill selection, an empty `SOUL.md` and a minimal `INSTRUCTIONS.md`. It then validates and prepares the new Space. The target must not exist; Harnessia never merges with or overwrites an existing path. A creation or preparation failure removes the newly created scaffold and leaves no partial Space.

`make space-attach INSTANCE=<id> SPACE=<space-id>` initializes and prepares an existing regular directory that has no `SPACE.md`. Existing content and regular maintained `SOUL.md` or `INSTRUCTIONS.md` files are preserved; only the absent maintained files are added. Symlinked or non-regular maintained paths fail before any write. Preparation failure removes only files created by the attachment and restores the directory's prior state.

Core and Space require both `SOUL.md` and `INSTRUCTIONS.md`; each Instance file is independently optional. All must be maintained regular files when required or present: directories, symlinks and dangling links are invalid. Preparation preserves their content. A Space SOUL may start empty. Record only explicit durable user preferences about collaboration style and judgment, update it only at the user's explicit request and never infer preferences from ordinary conversation. `instance attach` atomically replaces a missing or symlinked Space SOUL with an empty regular file while preserving every existing regular Space SOUL.

Optional `MEMORY.md` must be a maintained regular file. It cannot be symlinked, generated or external, and preparation never creates, summarizes or modifies it. Keep only verified durable facts, explicit decisions and the latest useful checkpoint; current code, tests and user direction take precedence. Replace stale entries and never store transcripts, secrets, credentials, personal data, absolute paths or speculation. Loading memory adds no MCP, process, network request or model call.

The owning Instance or Space may define workspace and checkpoint rules. Preparation does not update checkpoints, create project workspaces or import nested project SOUL and instruction files into the effective context.

### Working links

Both `space-create` and `space-attach` scaffold regular `resources/` and `projects/` directories. By default, use the resolved external directory's exact basename, including case, spaces and punctuation. For example, `ln -s /external/ClientAPI resources/` creates `resources/ClientAPI`. An undeclared alias, broken link, non-directory target, target inside the Space or ordinary resource subdirectory fails validation. A regular `.DS_Store` metadata file is ignored. A symlink at `projects/` or immediately inside it belongs in `resources/`.

Local project files, including `projects/<id>/docs/{sources,wip,deliverables}/`, stay in place. Capability checkouts live separately under the owner's `repositories/`. Existing Spaces with the old `sources/` bindings must [migrate before preparation](../README.md#what-a-space-contains).

Preparation discovers resources in sorted name order, validates the links without opening linked content and excludes both the link and its resolved target from Claude instruction discovery. Reprepare a Space after changing its bindings.

For compatibility, root-level `project` and `documentation` links still work. Additional legacy root names can be declared in an optional, regular `WORKING_LINKS.yaml` at the Instance root:

```yaml
version: 1
names:
  - application
resource_aliases:
  handbook: /external/manuals/export
space_resource_aliases:
  maintenance:
    handbook: /external/code/handbook
```

`version` and `names` are required. In `names`, list unique lowercase IDs made from letters, digits and single hyphens. Do not repeat `project` or `documentation` or use the reserved paths `capabilities`, `docs`, `work`, `projects`, `resources` or `sources`.

Optional `resource_aliases` binds a lowercase resource name to an exact, resolved absolute directory for the Instance. Optional `space_resource_aliases` adds or overrides individual bindings for a named Space. In the example, `resources/handbook` must point to `/external/code/handbook` in `maintenance` and to `/external/manuals/export` in every other Space. Each target may have only one effective alias per Space. A declaration neither creates a link nor requires one.

Each legacy root binding is optional. The managed Git ignore block covers `spaces/*/resources/` and legacy root names. Reattach an already registered Instance to refresh that block after changing the legacy manifest.

## Effective Space

Preparation resolves one client-agnostic effective Space. Its maintained policy is ordered from general to specific:

1. Core `SOUL.md`, then Core `INSTRUCTIONS.md`;
2. owning Instance `SOUL.md`, then `INSTRUCTIONS.md`, each when present;
3. Space `SOUL.md`, then Space `INSTRUCTIONS.md`.

Optional Space `MEMORY.md` follows as supporting context without overriding policy. Client adapters consume the same ordered paths without copying, merging or rewriting maintained content.

The shared [inheritance rules](../INSTRUCTIONS.md#inheritance-and-specialization) tell agents to apply more-specific rules over conflicting inherited rules within their scope, retaining all compatible defaults. Project-specific preferences and operating exceptions belong in the owning Space's files; in a multi-project Space, name their project scope. For example, an Instance can choose a default language and one Space can explicitly choose another without changing sibling Spaces. Local project folders and linked repositories do not add another automatic inheritance layer.

The engine validates files and preserves their order; it does not interpret prose or prove an agent's conflict resolution. Instruction overrides do not expand runtime permissions or supersede higher-authority constraints.

This inheritance is role-based, not a scan of every Markdown file. `INDEX.md` is navigation, `SPACE.md` is a Definition, and README or linked documentation is reference material. They never become active instructions merely because they exist at more than one level.

### Portable agent instructions

Preparation writes an [AGENTS.md](https://agents.md/) at the Space root. Its ordinary Markdown links ask the agent to read the effective files in order, unless its client already loaded them. Links resolve relative to the Space; the client needs read access to their targets. The index never copies policy or memory, so edits to a referenced file do not require regeneration. Prepare again when the set or locations of the files change.

This index shares instructions, not client capabilities or permissions. [OpenCode](https://opencode.ai/docs/rules) also loads the files through its `instructions` array. [Claude Code](https://code.claude.com/docs/en/memory#agents-md) reads `AGENTS.md` directly from v2.1.277, but by default a `CLAUDE.md` or `CLAUDE.local.md` in the working directory or an ancestor takes precedence. Harnessia supports v2.1.220 and keeps native `@` imports in `CLAUDE.md`: importing only the Markdown index would not preload its link targets.

## OpenCode projection

The generated `opencode.jsonc` contains:

1. The effective context paths in the order above;
2. the relative skill catalog path, or `.claude/skills` when multiple catalogs contribute, so an unselected skill in another catalog cannot shadow the selected ID;
3. ordered skill permissions denying `*`, then allowing each effective skill ID;
4. ordered integration policies denying `mcp:*`, then allowing each selected `mcp:<server-id>`.

Selected agents and commands are projected as relative symlinks under `.opencode/agents/` and `.opencode/commands/`. Generated directories are replaced only when they carry the Harnessia ownership marker.

### Session skill inventory

Open the prepared Space directory as the OpenCode session location. A local Core plugin adds one inventory notice to the inbox of each new top-level session. The notice identifies the Instance and Space and groups the effective skill IDs by logical Source, with a separate `custom` group for Space skills. An empty selection reports zero. The list describes the prepared selection, including manual-invocation skills; it is not an execution log. Reprepare after changing the selection.

The notice is submitted with `resume: false`. Clients that do not display queued messages immediately may show it when the session first runs. Resuming a session does not generate another notice.

## Claude Code projection

`CLAUDE.md` imports the effective instruction files in canonical order. `.claude/skills/` contains one relative directory link per effective skill. Generated settings enable strict sandbox behavior, deny MCP tools and exclude instruction discovery beneath each recognized working link and its resolved target.

Every Space receives an empty `.claude/harnessia-mcp.json`, even when `mcp` selects servers for OpenCode. Claude Code CLI and Desktop discover the instruction and settings projection automatically; the empty catalog is supplied explicitly for strict CLI startup. Generated permissions deny MCP tool calls, although inherited servers may still load. Strict CLI isolation uses `--setting-sources project --strict-mcp-config --mcp-config .claude/harnessia-mcp.json`. No dummy server or MCP tool schema is generated. Claude has no exact project skill allowlist, so personal and nested skills may remain visible. The Core plugin is not inherited when a Space is the primary directory. OpenCode agents and commands are not translated.

Preparation validates all inputs before writing. Aggregate preparation validates every requested Consumer before writing any of them. Each Consumer then atomically replaces only files and directories carrying Harnessia ownership markers; failure in either client restores that Consumer's prior projections. Manual client content is preserved and blocks only conflicting output.

## MCP and environment

Harnessia selects MCP servers by ID only. It does not define endpoints, install servers, authenticate accounts, or store credentials. Configure each selected server in OpenCode's user or managed configuration, then list its ID under `mcp` in `SPACE.md`.

OpenCode configuration may obtain secrets through `{env:NAME}` or `{file:path}`. Harnessia never reads, sources, generates, copies, or logs `.env` files. Missing credentials appear as OpenCode or MCP connection failures rather than preparation failures.

Global, system, managed or OpenCode Console policy has higher authority than generated Space policy and may restrict or override it.

Ordered MCP allowlists require OpenCode 2.1.4 or newer. After upgrading OpenCode, restart its background service before verifying a Space.

## Diagnostics

Each run mirrors `INFO` and `WARNING` lines to the terminal and one UTC-timestamped file under `Core/logs/`, ignored by Git. Validation failures identify the affected path and rule, stop generation, and preserve any previous projection.
