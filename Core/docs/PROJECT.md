# Harnessia Implementation and Maintenance Record

Status: initial implementation and operational acceptance completed on 2026-10-26. This file preserves dated Core delivery observations; the [README](../README.md), [current design](DESIGN.md), [Core Definition](core-definition.md) and [Space Definition](space-definition.md) references describe current behavior. Historical Instance and Consumer counts are acceptance measurements, not a current installation inventory. Instance-owned configuration and project evidence remain outside Core.

## Portable Space instructions — 2026-12-09

Space preparation now generates a [portable Markdown instruction index](space-definition.md#portable-agent-instructions) alongside the native OpenCode and Claude files. The generator rejects unowned files and symlinks before replacing any projection. Core's maintained `AGENTS.md` is separate. Local verification passed all 186 tests, Source checks and the registered Instance check. The generated index and both native configurations referenced the same ordered files in all 19 registered and seven unregistered local Spaces.

## Space-specific resource aliases — 2026-12-07

The Instance working-link manifest now supports a [per-Space alias](space-definition.md#working-links). Preparation and layout migration use the same naming policy. All 185 Core tests passed, including a regression that rejects swapped targets in two sibling Spaces. Both client projections were prepared for the new Space; seven existing links to the document export still resolved correctly. The Instance-wide check reported the same unrelated broken resource link before and after the change.

## Layered SOUL and instruction inheritance — 2026-12-05

Core now supplies maintained `SOUL.md` and `INSTRUCTIONS.md` as a pair, followed by the owning Instance's optional pair and the Space's required pair. Shared instructions define scoped overrides while retaining compatible inherited defaults; bounded memory remains supporting context. The worktree location convention moved from SOUL to instructions. The curator now validates and references the same ordered context as both client adapters. [ADR 0007](adr/0007-layered-context-inheritance.md) records the decision.

`make verify` passed: 184 tests, 28 pinned Sources, Core and 18 registered Spaces. Both client projections were regenerated and their exact context order verified across all 24 local Spaces, including six unregistered Spaces. Preparation preserved 89 maintained context/Definition files and the registry; the unregistered Instance also passed its read-only check. Tests cover independently optional Instance files, invalid layer files, preservation of previous projections and maintained content, and curator context. These checks verify resolution and projection, not semantic compliance by a model.

## Source refresh and Metaswarm Space selections — 2026-12-03 (UTC)

Of the 37 existing Git checkouts reviewed across Core and two local Instances, 18 advanced by fast-forward, 18 already matched their remote branches, and BMAD retained `61e01f82644c4bb533750cfa0d6d61ab61d2cc9b` because its remote history diverged. The two BMAD selections remain valid at that pin. The remote revision `6f79ae32` retains both IDs under `skills/core-tools/bmad-deep-recon` and `skills/method/bmad-agent-analyst`; those paths are for a future migration, not the current Definition.

The approved 94 Metaswarm references were added to 23 Spaces with Matt Pocock selections. No Metaswarm `handoff` was added. One Space required an Instance-owned Metaswarm checkout at the same pin. Exact selections and both client projections were checked across all 24 local Spaces; Instance registration was unchanged. `make verify` passed (178 tests). This records configuration checks, not execution of imported workflows.

## Metaswarm skills — 2026-12-02 (UTC)

Core added the [Metaswarm revision](https://github.com/dsifry/metaswarm/tree/1ca18ad49e9c056e44694ff7570a2f6baded26bc) to its catalog and prepared both clients with 14 Metaswarm skills and Matt Pocock's `handoff`. Both handoff providers remain selectable. A regression test prepared a mixed-source Space with each choice and checked the resulting client targets. `make verify` passed: 178 tests, 28 pinned Sources, Core and 18 registered Spaces. The checks cover selection and generated configuration; they did not execute Metaswarm workflows.

## Repository and Space resource layout — 2026-11-28

Core and Instance capability catalogs moved to `repositories/`. Each Space has
`resources/` for target-named external links and `projects/` for local work.
The migration preserved manifest pins and verified the directory identity of
all 37 previous bindings, including two duplicate aliases, across 23 Spaces.
Both client projections were regenerated for Core and all 23 Spaces without
changing Instance registration. A second migration preview reported no changes.
`make verify` passed with 176 Core tests; all 12 local inventory tests passed.

## Infrastructure and CI Sources — 2026-11-27

Two explicitly approved repositories were added to Core's [Source manifest](../REPOSITORIES.yaml) for selective use by an Instance-owned infrastructure and code Space:

- `hashicorp-agent-skills`: `hashicorp/agent-skills`, pinned at `5e30fa5c867ba6777c37e4206babfd08049c396f` (MPL-2.0).
- `wshobson-agents`: `wshobson/agents`, pinned at `c96b5f6552dba32e4492307493ee613581430715` (MIT).

Both were cloned independently through Harnessia's existing atomic clone and validation helpers and retain clean local `main` branches tracking `origin/main` at the declared pins. This bounded operation avoided touching unrelated Source checkouts. The user explicitly authorized extending the two already-modified Core files; their pre-existing content was preserved in local backups and retained in the working tree.

Static inspection covered the selected HashiCorp style guide and security reference, and the selected GitLab/Bash guides and Bash detail reference. Version-sensitive, portability and example-quality limitations are recorded in the consuming Space. The broader catalogs and optional tooling were not activated wholesale. Core's own capability selection is unchanged.

The target Space prepared 50 unique skills, no agents or commands, and three approved OpenCode MCP IDs. `make check INSTANCE=Work` validated all 17 Work Spaces without writing. These checks establish definition/projection consistency, not behavioral evaluation of third-party skills or runtime environment isolation. Private application research and the architecture recommendation remain in the Instance-owned project.

## macOS audit Sources — 2026-11-25

Two explicitly approved repositories were added to Core's [Source manifest](../REPOSITORIES.yaml) for selective use by an Instance-owned macOS application audit Space:

- `rev-skills`: `dslsdzc/rev-skills`, pinned at `1977504515d3f5fa8889da43974feb7a0f4eaab9` (Apache-2.0).
- `claude-code-apple-skills`: `rshankras/claude-code-apple-skills`, pinned at `f9589828e222113d49c7bff417c33038802856ff` (MIT).

Both retain a clean local `main` branch with `origin/main` as upstream and match their declared revisions. Static inspection covered the selected macOS, Mach-O, Swift, Ghidra, LLDB, tracing, concurrency and platform-capability skill paths and supporting references. Cloning does not activate the complete catalogs, install their suggested tools or plugins, execute target applications, change macOS security settings, authenticate MCP servers or authorize external writes.

The normal aggregate clone command stopped before writing because an unrelated Instance-owned Source already had a different but equivalent SSH origin spelling. That Source was preserved. The two approved Core Sources were cloned independently through Harnessia's existing atomic clone and validation functions. The target Space then prepared 37 unique skills and passed the read-only validation of all 16 Work Spaces. This establishes Source, selection and projection consistency, not behavioral evaluation of third-party skills or their optional runtimes.

## Architecture and modern web Sources — 2026-11-15

Added three explicitly approved repositories to Core's [Source manifest](../REPOSITORIES.yaml)
and cloned them through the existing `make sources-clone` lifecycle:

- `ddd-skills`: `full-stack-skills/ddd-skills`, pinned at
  `04596b5786e89ec70a019e795908fe1bdb3ad457` (Apache-2.0).
- `uncle-bob`: `robert-hoffmann/uncle-bob`, pinned at
  `3185d182c8d358d17a62485cb20f13024a81e429` (MIT).
- `googlechrome-modern-web-guidance`: `GoogleChrome/modern-web-guidance`, pinned
  at `4dd968349e54ca45a05dd5c818fb035c9054b022` (Apache-2.0 code;
  CC-BY-4.0 guide content).

All three retain their upstream `main` branch, origin and clean worktree.
Installation does not change Core's capability selection, activate entire
catalogs, install npm CLIs or plugins, or authorize their execution. In
particular, pinning Google's Source does not pin the npm `@latest` execution
suggested by its skill. Runtime download/execution needs separate approval.
DDD implementation examples are largely Java/Spring-oriented; the Uncle Bob
Source is Robert Hoffmann's collection, not an official Robert C. Martin
distribution. Consumers must account for these constraints in their selection.

`make verify` passed all 161 tests, 23 pinned Sources across registered owners
and 15 registered Consumers. This establishes engine/catalog consistency,
not behavior testing of third-party skills or their optional tools. Local
Instance configuration and its validation evidence remain with the Instance;
the Source addition did not register or regenerate other Consumers.

## Shared collaboration contract — 2026-11-08

Core's shared SOUL and instructions now define purpose-sensitive judgment, proportional validation, Matt-first methodology, concise Caveman chat, explicit choices before added agents/specialist consultation/worktrees, bounded delegation and resumable checkpoints. Maintenance instructions reuse the same task/capability contract. The curator prompt references it and recommends only applicable Matt skills plus Caveman; exact selection still requires approval. User-invoked workflows, external effects and file compression retain their separate authorization boundaries.

The Core Definition now selects 30 skills, including Caveman. Superpowers was removed from the reproducible catalog; its clean local checkout and Git history were preserved outside the active Source tree rather than deleted. This is authoring policy, not a new schema, automatic capability inheritance, semantic prose enforcement or autonomous runtime. Maintained Harnessia instructions/guides use English except `README-ES.md`; third-party content, prior evidence and agreed deliverable languages are preserved.

`make verify` passed all 161 tests, twenty pinned Sources across registered owners and fifteen registered Consumers. Explicit local-layout validation also checked unregistered Consumers without changing the registry. Both client projections were regenerated and compared with their effective selections; MCP selections were preserved. Local helper negative tests and 92 maintained-file relative-link checks passed. These checks establish configuration consistency, not live model behavior or token savings. Instance-specific adaptations and resumption evidence remain in ignored/local working material, not the published product inventory.

## Initial delivery — 2026-10-26

Harnessia delivered isolated, purpose-specific AI Spaces built from reusable capability Sources. Each maintained `SPACE.md` resolved into one client-agnostic `EffectiveSpace`, then into fail-closed OpenCode and Claude Code projections without copying or translating capability bodies.

The accepted system included:

- portable shared and Space-local context, Agent Skills and bounded `MEMORY.md`;
- OpenCode-native agents, commands and default-deny skill and MCP policies;
- Claude context, linked skills, safety settings and an empty strict MCP catalog;
- atomic projection replacement with ownership checks and rollback;
- pinned Source bootstrap, read-only checks, dynamic status and fetch, reviewed fast-forward pull, and explicit reconciliation;
- dynamic discovery and preparation of all nine Spaces.

All nine migrations were checked against the former presets. Unsupported or redundant presets received explicit dispositions rather than creating another preset abstraction. Space identities and capability selections belong to their owning Instances and are not a Core inventory.

Initial acceptance evidence:

- All 69 engine tests passed. `make verify` validated all sixteen Source pins, prepared all nine Spaces and recognized generated ownership markers for both clients.
- Claude Code 2.1.220 passed installation diagnostics. An authenticated Space smoke loaded the maintained instruction phrase and selected `codebase-design` skill.
- Normal Claude startup detected inherited MCP servers; the documented strict empty-catalog invocation blocked an inherited Context7 tool with `MCP_BLOCKED`.
- The project rename preserved Source revisions and moved the active OpenCode session to the final project directory.

## Source repair and updates

The initial audit found eighteen top-level Sources. Thirteen stale former-submodule pointers were restored at their exact upstream commits without changing Source content; `open-design` was attached from detached HEAD to `main` at its existing revision; CTO OS was restored to its upstream `*-skill` layout without changing effective skill IDs. The repair manifest recorded the original pointers, revisions and content hashes at that checkpoint.

Nine reviewed fast-forwards were applied on 2026-10-26 and four on 2026-10-27. At that checkpoint, all sixteen reproducible Git Sources were clean, matched their fetched upstream references and manifest pins, and reported `ahead=0`, `behind=0`. Two intentionally unversioned Sources remained local.

These are historical repair observations. The obsolete local recovery artifacts and runtime logs were removed during the 2026-11-05 cleanup; they are not retained as a current evidence register.

## Subsequent maintenance — 2026-10-27

The first maintenance pass added shared Core instructions to every projection, centralized `.work/` and worktree policy, and retained AUTO-specific Docker worktree guidance locally. The resulting suite had 70 passing tests and `make verify` covered all sixteen pins and nine Spaces.

The next pass added the dedicated `HARNESSIA.md` Core Definition, shared skill resolution, `EffectiveCoreContext`, separate Core adapters, Consumer-aware Source reporting and transactional Core preparation. The Core Definition selected the 27 promoted Matt Pocock skills only from `profiles/common/sources/external/`; it did not turn Core into a Space or broaden any Space allowlist.

That pass ended with 87 passing tests. `make verify` validated sixteen pins and ten Consumers, then prepared Core and all nine Spaces. A Claude fixture detected the local `@skills-dir` plugin from Core but not from a nested Space. The generated plugin passed strict validation; direct invocation loaded selected `codebase-design` and rejected unselected `migrate-to-shoehorn`.

The architectural rationale is preserved in [ADR 0001](adr/0001-core-context-client-adapters.md).

## Core and Instance separation — 2026-10-28

The first incremental separation introduced explicit `CoreLayout` and `InstanceLayout` modules before moving maintained content. A split-layout integration fixture proved that an Instance at an unrelated filesystem path can resolve capabilities from Core, compose optional Instance context and generate OpenCode and Claude projections. A strict ignored local registry records expected Instances even when their paths are missing, and the Make interface can register, list and prepare them. Source checks, status, aggregate preparation and reconciliation include registered Instance Consumers and fail closed when a registered path is unavailable.

The physical cut then moved the sole Git repository to `Core/` and all nine Spaces to two external Instances. Existing working-content bindings were preserved, Core context links were repaired, both Instances were registered locally, and all nine projections were regenerated from their final locations. `make sources-check` validated sixteen pins and ten Consumers. The embedded adapter remained temporarily as compatibility code, but no migrated Space depended on it. The resulting suite had 105 passing tests.

## Source ownership and Instance orchestration — 2026-10-28

The next phases removed Profile paths from the active Source model. Definitions now select logical `core/<id>` or `instance/<id>` Sources. Fourteen pinned and all shared Sources moved to `Core/sources/`; each external Instance received an owner-local Source catalog and manifest, including its prior local unversioned Sources. All sixteen Git revisions, origins and branches remained unchanged.

Core gained explicit Instance creation and attachment. Attachment preflights the registry, preserves existing ignore policy inside a managed block, registers the absolute path and initializes missing Space SOUL files without replacing maintained ones. Read-only `check --instance` and `check --all` operations validate effective contexts and both client plans, including projection ownership, without writing. The first aggregate check preserved the baseline of 27 Core skills, two Instances and nine Spaces. Reconciliation left all sixteen pins unchanged, regenerated all ten Consumers and the resulting suite had 117 passing tests.

## Core–Instance–Space simplification — 2026-10-28

The final simplification removed Profile as a concept rather than renaming it. `SPACE.md` version 2 derives its Space ID from the directory and its owning Instance from the registered layout. Definitions and manifests accept only logical `core/<source-id>` and `instance/<source-id>` references and version 2 manifests; physical `profiles/` paths, version 1 manifests and embedded Instances are rejected.

Instance creation and attachment now own the complete lifecycle, so the standalone registration command was removed. The public Make surface uses `prepare`, `prepare-core`, `prepare-instance`, `prepare-all`, `check`, Instance lifecycle commands and Source lifecycle commands. `prepare-instance` targets one Instance, `prepare-all` always covers Core and every registered Space, and `check` may target one Instance or validate everything. Alternate Core terminology and its duplicate Consumer alias were removed. All nine maintained Spaces were migrated without changing their capability selections. The simplified suite has 113 passing tests.

## Top-level repository layout — 2026-10-28

The redundant `engine/` directory was removed. Its `app/`, `tests/` and `logs/` directories now live directly under Core, and the Make commands run from Core without changing directory. Runtime and recovery logs use `logs/`. Two identical sets of ignored legacy `.mcprules-*` files were also removed: no active Harnessia client or contract used their obsolete Memory Bank and mode-switching rules.

## Context and orchestration simplification — 2026-10-28

Active Markdown inheritance is explicit. One context module validates and orders Core SOUL, optional Instance SOUL, maintained Space SOUL, Core instructions, optional Instance instructions, Space instructions and optional Space memory. Client projections reference the Core SOUL directly rather than through generated Space links. `INDEX.md`, Definitions, READMEs and documentation remain non-active navigation or reference material. Characterization tests cover both the effective-context interface and the generated OpenCode and Claude paths.

Consumer discovery, effective resolution and projection planning now share one orchestration seam. Aggregate Core or Instance preparation validates every requested Consumer before writing the first projection, while replacement and rollback remain atomic per Consumer. Source reconciliation reuses the same check and preparation paths. Source identity is represented internally as owner plus Source ID, missing selected Instance Sources resolve to the correct owner catalog, and shared Git operations no longer depend on private functions across modules.

The Core Claude adapter now generates one owned `harnessia-core` plugin from `HARNESSIA.md`; Source-owned Claude manifests and components cannot broaden or block it. The generated plugin contained 27 relative, valid skill links. Regenerating all Consumers left all 310 generated entries across the nine Space projections byte-identical. `make verify` is now read-only and passed 120 tests, sixteen pinned Sources, ten Consumers, two Instances and nine Spaces.

## Maintained Space SOUL — 2026-10-28

The nine generated Space SOUL links were replaced with empty maintained regular files. Client projections now load Core, optional Instance and Space SOUL paths directly; attachment initializes missing or legacy linked Space SOUL files, preserves regular files and removes obsolete generated Core-link state. Instance ignore policy no longer excludes Space SOUL files. All nine OpenCode and Claude projections were regenerated with the new order, and `make verify` passed 122 tests, sixteen pinned Sources, ten Consumers, two Instances and nine Spaces.

## Space creation lifecycle — 2026-10-28

The public `make space-create INSTANCE=<id> SPACE=<space-id>` command now creates the minimum maintained Space files and immediately prepares both client projections. Creation is fail-closed: an existing target is preserved and rejected, while a preparation failure removes only the newly created scaffold. Instance names now preserve capitalization instead of imposing lowercase aliases. Case-only reattachment migrates that legacy spelling without permitting unrelated names for one path. `make verify` passed 126 tests, sixteen pinned Sources, ten existing Consumers, two Instances and nine existing Spaces; the command tests use temporary Instances and do not change the maintained inventory.

## Assisted skill configuration — 2026-10-28

The public `make space-configure INSTANCE=<id> SPACE=<space-id>` command now opens OpenCode Mini with a dedicated restricted curator. A deterministic JSONL catalog exposes only validated skills from Core and the target Instance, with exact references, descriptions, current selection and pinned or local Source state. The agent asks only for missing context, proposes a minimal reviewed selection and cannot use shell, web, subagents or unrelated OpenCode skills; every edit requires human approval.

Harnessia snapshots the client-agnostic Definition before launch and remains responsible for validation and preparation after the session. Tests prove successful no-change cancellation, valid dual-client preparation, non-zero exit rollback, deleted or invalid Definition rollback, preservation of prior projections, rejection of changes outside `skills`, TTY and executable preflight, CLI wiring, Instance isolation and invalid-candidate filtering. All model-facing tests use a fake executable and make no model request.

The installed OpenCode 2.1.4 CLI discovered the maintained `space-curator` agent before model resolution. A real catalog smoke against an external Space indexed 1,796 valid Core and owning-Instance candidates, skipped 13 invalid definitions and retained all 46 imported references; its forty-seventh effective skill was an existing Space-local custom skill, not a `SPACE.md` reference. No maintained Space was changed. `make verify` passed 139 tests, sixteen pinned Sources, ten Consumers, two Instances and nine Spaces.

## Commented setup template — 2026-10-29

Core gained the reusable `templates/space-setup.sh` quick-setup template, referenced from both READMEs. Its three commented values distinguish the registered Instance name, its explicit absolute path and the lowercase Space ID. The script creates or attaches the Instance, installs missing pinned Sources, creates an absent Space, opens the restricted curator and finishes with a read-only Instance check. Existing initialized Instances and Spaces are attached or reused rather than recreated.

The template has no default Instance path and rejects empty, relative and documentation-placeholder paths before invoking Make. It recognizes an initialized Space through a regular, non-symlinked `SPACE.md`; an existing regular directory without one is attached by creating only its missing Harnessia files, while other collisions are preserved and reported. Attachment rollback removes only those new files. Instance directory creation errors are translated into a single Harnessia error instead of exposing a Python traceback. Regression tests cover the reported placeholder-path failure and safe initialization of an incomplete Space directory. The neutral demo Space name is `atlas`. `make verify` passed 146 tests, sixteen pinned Sources, eleven Consumers, two Instances and ten valid Spaces.

## Feedback Sources and Core skill discovery — 2026-11-03

Five reviewed repositories were added to Core `SOURCES.yaml` and cloned at pinned revisions: `anthropics-knowledge-work-plugins`, `refoundai-lenny-skills`, `softaworks-agent-toolkit`, `vercel-skills` and `codesigils-skill-discovery`. The first three make performance-review, feedback, coaching and difficult-conversation capabilities available for later Space selection; cloning them does not activate their complete skill sets, plugins or connectors.

Core now selects `find-skills` and `skill-discovery` alongside its 27 existing skills. Both client projections were regenerated with 29 selected skills. Repository instructions constrain discovery to evidence-based inspection and approved additions through Harnessia's Source lifecycle, without global skill installation. This does not change the local-only Space curator. Discovery skill instructions and supporting references received static inspection; no behavioral model evaluation or candidate scripts were run.

`make verify` passed all 146 tests and validated 21 pinned Sources, 13 Consumers, two Instances and twelve initialized Spaces. Both discovery skill links resolve to their pinned Sources in the Core OpenCode and Claude projections; all recommended feedback skill paths exist in clean Source checkouts.

## Container and browser Sources — 2026-11-04

Core pins `docker-skills` at `090ff3d39db5f8bc55d4e951c26218e7c95ea2d3` and `microsoft-playwright-cli` at `db2a0fad3a768319a16e3a2bb8078cf62e690b07`. Both checkouts were clean on their declared `main` branches. Source installation does not install runtime packages, browser binaries, plugins or hooks. Consumers select these capabilities independently; installation does not activate them in Core or authorize runtime operations.

Historical acceptance passed all 146 tests, 23 pinned Sources, 15 Consumers, two Instances and fourteen Spaces. Runtime experiments and Space-specific delivery evidence belong to the owning Instance, not this Core record.

## Local cleanup and standalone Core — 2026-11-05

The user authorized removal of obsolete plans, including deferred proposals, backups, configuration diagnostics and runtime/recovery logs. Core's machine-local Instance registry was emptied without changing any external Instance files. Documentation and test fixtures use neutral examples rather than a maintained inventory of real projects. Core remains able to attach arbitrary Instances explicitly; none is required for its own verification.

The user also requested a single initial Core commit instead of the mixed local history. No remote publication is part of this maintenance operation. Standalone `make verify` passed 147 tests and validated 21 pinned Core Sources, one Consumer, 29 Core skills, zero Instances and zero Spaces. A regression test confirms that unregistered external content is ignored, even when its Definition is invalid. Maintained relative Markdown links also resolved.

## License and public Source catalog — 2026-11-05

Core initially adopted MIT in the local pre-publication baseline; that decision is superseded by GPL-3.0-only below. Third-party Sources retained their own licenses. A private Source was removed from Core's catalog and relocated to its owning external Instance without changing its pinned revision or activating any capabilities. All 20 remaining catalog repositories were accessible through unauthenticated public lookups. Commit author identity was retained with the user's approval; the single initial commit was updated rather than retaining the former private URL in history. The Core ignore policy scoped local state, installed Sources and client projections to the project directory and removed obsolete embedded Space rules. No remote publication was included.

`make verify` passed 147 tests and validated 20 pinned Core Sources, one Consumer, 29 Core skills and no registered Instances or Spaces. The destination Instance's two pins matched their local revisions, branches and origins, and its existing Space projection plans passed read-only validation without registering the Instance or regenerating its projections. Maintained relative Markdown links resolved.

## GPL version 3 and repository entry points — 2026-11-05

The user selected GNU GPL version 3 only (`GPL-3.0-only`) for Harnessia Core, replacing the local MIT baseline before publication. At this checkpoint the complete license text and navigation READMEs were placed at the repository root. Their locations were superseded by the Core-only boundary below; the selected license and third-party ownership distinction are unchanged.

The Git working-tree root moved one level above `Core/`, preserving the existing origin configuration. That intermediate tree included `Core/` and four root metadata files: `.gitignore`, `README.md`, `README-ES.md` and `LICENSE`. A default-deny root ignore policy excluded all other siblings, with additional exclusions inside Core. Core READMEs remained the canonical operating guides and required commands to run from `Core/`. The context hierarchy was explicitly distinguished from the physical directory layout. No Instance content or Source checkout was moved, no Instance was registered, and no push was authorized.

`make verify` passed 149 tests and validated 20 pinned Core Sources, one Consumer, 29 Core skills and no registered Instances or Spaces. Two new tests cover root/Core entry points, license links and the layered ignore policy. Maintained relative Markdown links resolved. The complete license text matches the GNU Coreutils GPL version 3 reference.

A fresh local clone contained only Core and the root metadata, with no Instances, installed Sources or local registry. All 149 tests passed there with offline dependency resolution. This clean-clone check ran `make test`; the full `make verify` additionally requires installing the pinned Sources as documented.

## Core-only publication boundary and private working material — 2026-11-05

At this checkpoint the user clarified the boundary: all Harnessia project files belong in Core, with Git metadata and the repository-boundary `.gitignore` at the root. The license and canonical bilingual READMEs were kept in Core without duplicate root project files. Only `Core/` and the root `.gitignore` were versioned. Every sibling directory, including current and future local Instances, was excluded by default; exclusions for credentials and generated Core content did not broaden that boundary. The private documentation area and its local ignore policy were subsequently consolidated as recorded below.

Core's former `.work/` material initially moved to private root `docs/`, organized as `sources/` for original inputs, `deliverables/` for reviewed local outputs and `wip/` for plans, drafts and backups. Existing backups were preserved under `docs/wip/backups/`; maintained product documentation stayed in `Core/docs/`. At that stage the setup template resolved Core from either `Core/templates/` or a copy under root `docs/wip/`, independently of the caller's working directory. Both documentation areas and the template's copied location were later consolidated below.

The user explicitly retained runtime state inside Core: the unchanged registry remains at `Core/.harnessia/instances.yaml` and preparation and Source-update logs remain at `Core/logs/`. Assisted-configuration diagnostics now use ignored `Core/.harnessia/space-configure/`, so future operations do not recreate `Core/.work/`. No Instance was attached, and no existing Space or Source checkout was changed.

IDE configuration moved from root `.idea/` to explicitly ignored `Core/.idea/`. Its module scope and Git mapping were adjusted for Core and the parent repository; stale mappings to external projects were removed from the active IDE configuration, with the original configuration preserved in the private backup area. Capability Sources and client projections stay in Core because their resolution remains project-relative.

The agreed public operations were tested before changing their storage paths. `make verify` passed 150 tests, 20 pinned Core Sources, one Consumer, 29 Core skills and no registered Instances or Spaces. Tests cover registry placement, preparation logs, assisted-configuration diagnostics, execution of the copied setup template and the distinction between private root docs and versioned Core docs. No model call, external publication or push is part of this change.

A fresh local clone contained only `Core/` and the root `.gitignore`, apart from its own Git metadata. It contained no private working docs, Instances, IDE configuration, runtime state or installed Sources. All 150 tests passed there with offline dependency resolution; the full Source check was validated separately against the installed, pinned Core Sources.

## Consolidated Core documentation and private subdirectories — 2026-11-05

The user requested merging root `docs/` into `Core/docs/`. Its `sources/`, `deliverables/` and `wip/` directories moved alongside the maintained references and ADRs without name collisions or overwritten files. A file-hash, directory-identity and symlink inventory confirmed preservation of all inventoried non-Finder content. The obsolete root docs directory was removed.

The root `.gitignore` still excludes every sibling except Core. A tracked `Core/.gitignore` now explicitly excludes only `docs/sources/`, `docs/deliverables/` and `docs/wip/`; maintained product references elsewhere in `Core/docs/` remain versioned. The exclusion tests also prove that Core's allowed `.env.example` templates cannot expose a file inside private `docs/wip/`. The operating guides, repository instructions, glossary and architecture reference now use the consolidated locations. Runtime state and logs remain inside Core without changing their behavior.

The setup template resolves Core from `Core/templates/` or a copy directly under `Core/docs/wip/`. `make verify` passed 150 tests, 20 pinned Core Sources, one Consumer, 29 Core skills and no registered Instances or Spaces. Relative maintained-document links and bilingual shell examples validated. No private documentation content was added to Git or published.

## Project-local ignore rules — 2026-11-05

The root `.gitignore` was reduced to the publication boundary only: ignore all root entries except Core and the policy itself. Core's ignore file now owns all exclusions for local configuration, runtime state, installed Sources, client projections, credentials, caches and private documentation. Before/after checks preserved behavior for 34 representative paths, and expanded regression cases cover nested environment templates and private-folder exclusions. `make verify` passed 150 tests and validated 20 pinned Core Sources and one Consumer; no private files were included in Git.

## Accepted boundaries

- No general work launcher, daemon, private server, secret manager, background memory service or automatic updater. The explicit `space-configure` operation launches only its restricted OpenCode Mini curation session.
- Linked `project` and `documentation` targets remain external working content; preparation validates only their link boundaries.
- Cowork is unsupported, Gemini is deferred, and Doc Knowledge remains optional.
- Personal or account-level Claude skills may remain visible because Claude has no exact project skill allowlist. Ordinary Claude startup may load inherited MCP servers even though project settings deny their tools.
- `Core/docs/sources/`, `Core/docs/deliverables/`, `Core/docs/wip/`, `Core/.harnessia/`, `Core/logs/` and `Core/.idea/` are private ignored local material, not published project content. Maintained references elsewhere in `Core/docs/` remain versioned. No sibling folder is versioned by default.

There is no mandatory implementation or acceptance work left. Future changes are deliberate maintenance.

## Purpose-specific MCP curation — 2026-11-07

`space-configure` now recommends skills and MCP servers according to the Space's
purpose, including useful services not configured yet. The maintained curator and
Core maintenance instructions share `docs/mcp-guide.md`. A bounded, best-effort
OpenCode API request records only validated server IDs and known statuses; raw
configuration, connection errors and credentials are not persisted. Selection
approval remains separate from installation and authentication. The transaction
allows only `skills` and `mcp` changes and retains Definition/projection rollback.

Claude no longer rejects a nonempty OpenCode MCP selection: it still generates an
empty catalog and denies MCP calls. Strict startup needs no dummy server or tool
schema. A synthetic installed-CLI control-protocol smoke confirmed zero MCP servers
despite a project MCP configuration, without sending a user prompt or model request.
This is startup evidence, not a token benchmark or an interactive recommendation
quality evaluation.

The review also reproduced a pre-existing rollback gap that could leave a generated
MCP allowlist inconsistent with a restored Definition after write interruption or
completion-log failure. Projection rollback now covers unexpected exceptions and
interruptions, completion logging runs inside that transaction, and post-commit
backup cleanup is best-effort. Regression tests cover those paths and cleanup
failure/interruption without reverting an already committed selection.

`make verify` passed 161 tests and read-only validation of Core, one registered
Instance and fourteen Spaces. Explicit read-only validation of the unregistered Instance
passed for both Spaces without changing registration. Live OpenCode discovery
confirmed the updated curator's default-deny permissions, edit approval and question
access. Local Instance operating guides were updated outside the publication
boundary; their capability selections were preserved.

## Shared project workspaces and web guidance — 2026-11-20

The shared collaboration contract now places bounded Space projects and initiatives
under `work/<project-id>/docs/{sources,wip,deliverables}`. Existing external product
repositories remain at their authorized locations; local application code may live
beside a project's docs. Space-level docs retain genuinely shared templates and setup
evidence. Core maintenance keeps its repository-owned documentation layout. This is
an inherited working convention, not a schema addition, nested Space, automatic
context loader or engine-driven content migration.

An approved local maintenance pass reviewed fifteen registered and five unregistered
Spaces. It moved 29 local paths into 21 project workspaces, verified all
8,950 files remained present, and changed only twelve live text files within those
moved trees. Originals, binaries, archived evidence and backups retained their
bytes. Active navigation and local artifact helpers were repaired; four legacy
directory aliases preserve running readers and immutable paths, and four local
reference links preserve historical citations. A bounded scan of 137 migrated
Markdown files found no newly broken local links. Both existing reader HTTP
endpoints returned 200 without service restart. Private inventory and verification
evidence remain in ignored Core working material, outside publication.

General technical-design and evidence-based judgment preferences were consolidated
in Core SOUL. Purpose-specific review, Jira, deployment and language preferences
remain local. Duplicate or conflicting artifact-location instructions were removed
from active Space and project instructions; historical instructions remain evidence.

Google Chrome's existing Source was retained and its `modern-web-guidance` skill
selected in six additional Spaces, for seven Consumers in total. Web experiments
and QA report interfaces have explicit usage limits. The shared contract separates
the pinned local guides from the separately approved npm runtime; no CLI installer,
new runtime dependency, browser installation or Source-owned execution was run.

After reviewing selected skill changes and compatibility, twelve Core Source
repositories fast-forwarded and their manifest pins were reconciled. Nine were
already current. BMAD remains at its previous reviewed revision: the new tree moves
both selected skills and changes the analyst's workflow dependencies, requiring a
separate capability migration rather than silent selection expansion. Instance
Sources and manifests were not updated, and registration did not change.

All 162 engine tests pass, including a new regression confirming repeated
preparation preserves project workspaces without importing nested context. Core and
all twenty local Spaces validated; both client projections were regenerated, and
the twenty Space projection pairs match their rendered Definitions and inherit
Core context. All twenty-two pinned Core Sources match clean clones. The aggregate
`make verify` passed tests but encountered a pre-existing Instance Source origin
mismatch;
that unrelated binding was preserved. These are configuration and filesystem checks,
not proof of interactive client activation, browser behavior or product deployment.

## Instance-owned instructions and named working links — 2026-11-24

Operational context moved from Core to the owning Instance. Space projections and
the curator now use the optional Instance `INSTRUCTIONS.md`; Core still provides
its shared SOUL and maintains its own repository rules separately.

An initial implementation recognized two additional names globally so they
received the same directory validation, Claude instruction exclusions and Git
ignore rules as the generic working links. Twelve local bindings were migrated
across eight Spaces, including repair of a broken repository link. No linked
content was moved. The design below removes the globally fixed names.

All 166 tests passed. Both client projections were regenerated and checked in 21
local Spaces without changing registration. All 17 updated Markdown links resolve.
`make verify` remained blocked by the previously recorded Source origin mismatch.

## Instance-neutral working links and setup — 2026-11-24

The owning Instance can now declare additional link names in its optional
`WORKING_LINKS.yaml`. Core uses generic validation, projections and Git ignore
rules; it does not carry the local alias names. Existing links and destinations
were left in place. The setup template defaults to the name `Default` without
assigning it a path or reserving it. Setup clones Sources only for Core and the
chosen Instance; the unscoped command still covers all registered owners.

All 170 tests passed, including Core without Instances, independent link
manifests and scoped cloning with an unrelated missing Instance. Read-only
validation passed for Core and all 21 local Spaces without changing registration.

## Space reference and project layout — 2026-11-27

Space working links can now live under a regular `sources/` directory. Core
discovers direct entries, validates portable names and external directory targets,
and generates Claude exclusions for each alias and resolved target. Legacy root
links and Instance manifests remain compatible. Managed Instance ignore rules
cover the new directory. Core and Instance capability Sources remain independent.

The 23 local Spaces now organize complete local projects under `projects/`, with
`docs/{sources,wip,deliverables}/` in each project. Single-project Spaces use
`default`; multi-project Spaces retain their names and use `default` for shared
material. Instance instructions, navigation, operational scripts and the paired
Core guides reflect the convention. Preparation preserves project content and
does not activate nested project instructions.

The migration verified 9,223 relocated files byte-for-byte before reference edits;
each edited relocated file has a matching pre-change backup. Two residual Python
caches were also relocated and hash-verified. All 173 Core tests and 12 local
inventory tests passed. Joint validation and regeneration covered 23 projection
pairs, preserving capability selections and verifying 37 working-link exclusions.
Markdown and HTML checks found no migration-induced broken links; existing
historical and staged-document gaps were recorded separately. The revised
presentation passed offline browser checks and fresh visual inspection.

Prior user changes and Instance registration were preserved. The full Source
verification remains blocked by a pre-existing Instance Source origin and pinned
revision mismatch. These results establish local layout and configuration
correctness, not interactive client activation or application deployment.

## Instance Source reconciliation after update — 2026-11-28

The previously blocked Source verification is resolved. After the user updated
the local Instance Source, its manifest URL was aligned with the checkout and
the native reconciliation recorded the reviewed revision. The old pin was an
ancestor of the clean `main` checkout, which matched its tracked upstream.

The updated catalog had retired two skill names still selected by six Spaces.
With approval for the exact migration, six redundant selections were removed
where their canonical replacements were already selected, and one remaining
selection was replaced using the Source's official migration map. Reconciliation
advanced one Source pin, preserved the other 26 pins and regenerated Core and all
17 registered Spaces. Prior Core manifest changes and the Instance registry were
preserved.

The complete `make verify` passed: 173 tests, 27 pinned Sources and validation of
Core plus all 17 registered Spaces. A separate exact comparison covered Core and
all 23 local Space projection pairs, including the six unregistered Spaces, and
confirmed that only the approved capability selections changed. This establishes
catalog and projection compatibility, not interactive testing of skill behavior.
