import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from app.projections.opencode import (
    GENERATED_MARKER,
    HarnessiaError,
    render_opencode,
    write_projection,
)
from app.context import resolve_context_paths
from app.effective import resolve_effective_space
from app.layout import CoreLayout, InstanceLayout
from app.prepare import prepare_instance
from app.space import load_instance_space
from app.working_links import resolve_working_links


def write_skill(directory: Path, name: str) -> None:
    directory.mkdir(parents=True)
    (directory / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: Test {name}\n---\n\nBody\n"
    )


class ProjectionTest(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.core = CoreLayout.at(self.root)
        self.instance = InstanceLayout.at("work", self.root / "instance")
        self.space = self.instance.spaces / "example-space"
        self.space.mkdir(parents=True)
        self.source = self.core.repositories / "example"
        write_skill(self.source / "skills/example-skill", "example-skill")
        (self.root / "SOUL.md").write_text("# Shared soul\n")
        (self.root / "INSTRUCTIONS.md").write_text("# Shared instructions\n")
        (self.space / "SOUL.md").write_text("")
        (self.space / "INSTRUCTIONS.md").write_text("# Instructions\n")
        (self.space / "SPACE.md").write_text(
            """---
version: 2
skills:
  - source: core/example
    path: skills/example-skill
---

# Example
"""
        )
        self.external = self.root.parent / f"{self.root.name}-external"
        self.external.mkdir()
        (self.space / "project").symlink_to(self.external, target_is_directory=True)

    def tearDown(self):
        if self.external.exists():
            shutil.rmtree(self.external)
        self.temp.cleanup()

    def effective_space(self):
        definition = load_instance_space(self.core, self.instance, "example-space")
        return resolve_effective_space(definition)

    def test_renders_isolated_opencode_configuration(self):
        (self.space / "SOUL.md").write_text("# Space soul\n")
        effective = self.effective_space()

        config = render_opencode(effective)

        self.assertEqual(config["instructions"], [
            "../../../SOUL.md",
            "../../../INSTRUCTIONS.md",
            "SOUL.md",
            "INSTRUCTIONS.md",
        ])
        self.assertEqual(config["skills"], ["../../../repositories/example/skills"])
        self.assertEqual(config["permissions"], [
            {"action": "skill", "resource": "*", "effect": "deny"},
            {"action": "skill", "resource": "example-skill", "effect": "allow"},
        ])
        self.assertEqual(config["policies"], [
            {"action": "integration.use", "resource": "mcp:*", "effect": "deny"},
        ])

    def test_loads_space_memory_after_operating_instructions(self):
        (self.space / "MEMORY.md").write_text("# Memory\n")
        effective = self.effective_space()

        config = render_opencode(effective)

        self.assertEqual(
            config["instructions"],
            [
                "../../../SOUL.md",
                "../../../INSTRUCTIONS.md",
                "SOUL.md",
                "INSTRUCTIONS.md",
                "MEMORY.md",
            ],
        )

    def test_requires_core_instructions(self):
        (self.root / "INSTRUCTIONS.md").unlink()
        with self.assertRaisesRegex(
            HarnessiaError, "Core INSTRUCTIONS.md must be a maintained regular file"
        ):
            self.effective_space()

    def test_rejects_symlinked_instance_instructions(self):
        outside = self.external / "instructions.md"
        outside.write_text("external")
        (self.instance.directory / "INSTRUCTIONS.md").symlink_to(outside)
        definition = load_instance_space(self.core, self.instance, "example-space")

        with self.assertRaisesRegex(
            HarnessiaError,
            "Instance INSTRUCTIONS.md must be a maintained regular file",
        ):
            resolve_context_paths(definition)

    def test_rejects_symlinked_space_memory(self):
        outside = self.external / "memory.md"
        outside.write_text("external")
        (self.space / "MEMORY.md").symlink_to(outside)
        definition = load_instance_space(self.core, self.instance, "example-space")

        with self.assertRaisesRegex(HarnessiaError, "MEMORY.md must be a maintained regular file"):
            resolve_context_paths(definition)

    def test_rejects_space_memory_larger_than_32_kib(self):
        (self.space / "MEMORY.md").write_bytes(b"x" * (32 * 1024 + 1))
        definition = load_instance_space(self.core, self.instance, "example-space")

        with self.assertRaisesRegex(HarnessiaError, "MEMORY.md must not exceed 32 KiB"):
            resolve_context_paths(definition)

    def test_requires_space_instructions(self):
        (self.space / "INSTRUCTIONS.md").unlink()
        definition = load_instance_space(self.core, self.instance, "example-space")

        with self.assertRaisesRegex(HarnessiaError, "Space INSTRUCTIONS.md must be a maintained regular file"):
            resolve_context_paths(definition)

    def test_allows_only_selected_mcp_servers(self):
        definition_path = self.space / "SPACE.md"
        definition_path.write_text(
            definition_path.read_text().replace(
                "---\n\n# Example", "mcp:\n  - figma\n---\n\n# Example"
            )
        )
        effective = self.effective_space()

        config = render_opencode(effective)

        self.assertEqual(config["policies"], [
            {"action": "integration.use", "resource": "mcp:*", "effect": "deny"},
            {"action": "integration.use", "resource": "mcp:figma", "effect": "allow"},
        ])

    def test_rejects_symlinked_space_instructions(self):
        outside = self.external / "instructions.md"
        outside.write_text("external")
        (self.space / "INSTRUCTIONS.md").unlink()
        (self.space / "INSTRUCTIONS.md").symlink_to(outside)
        definition = load_instance_space(self.core, self.instance, "example-space")

        with self.assertRaisesRegex(HarnessiaError, "must be a maintained regular file"):
            resolve_context_paths(definition)

    def test_rejects_symlinked_space_soul(self):
        (self.space / "SOUL.md").unlink()
        (self.space / "SOUL.md").symlink_to("../../../SOUL.md")
        definition = load_instance_space(self.core, self.instance, "example-space")

        with self.assertRaisesRegex(
            HarnessiaError, "Space SOUL.md must be a maintained regular file"
        ):
            resolve_context_paths(definition)

    def test_requires_space_soul(self):
        (self.space / "SOUL.md").unlink()
        definition = load_instance_space(self.core, self.instance, "example-space")

        with self.assertRaisesRegex(
            HarnessiaError, "Space SOUL.md must be a maintained regular file"
        ):
            resolve_context_paths(definition)

    def test_rejects_reserved_content_directory_instead_of_symlink(self):
        (self.space / "project").unlink()
        (self.space / "project").mkdir()
        definition = load_instance_space(self.core, self.instance, "example-space")

        with self.assertRaisesRegex(HarnessiaError, "project must be a symbolic link"):
            resolve_working_links(definition)

    def test_checks_named_working_links_without_checking_internal_docs_alias(self):
        definition = load_instance_space(self.core, self.instance, "example-space")
        (self.instance.directory / "WORKING_LINKS.yaml").write_text(
            "version: 1\nnames: [application, handbook]\n"
        )
        (self.space / "docs").symlink_to("local-docs")
        (self.space / "local-docs").mkdir()
        resolve_working_links(definition)

        for name in ("application", "handbook"):
            link = self.space / name
            for target, message in (
                ("missing", "link is broken"),
                ("local-docs", "must resolve outside"),
                ("SPACE.md", "must resolve to a directory"),
            ):
                with self.subTest(name=name, target=target):
                    link.symlink_to(target)
                    with self.assertRaisesRegex(HarnessiaError, f"{name} {message}"):
                        resolve_working_links(definition)
                    link.unlink()

    def test_protects_manual_opencode_configuration(self):
        target = self.space / "opencode.jsonc"
        target.write_text('{"model":"manual"}\n')

        with self.assertRaisesRegex(HarnessiaError, "not managed by Harnessia"):
            write_projection(target, {"skills": []})

        self.assertEqual(target.read_text(), '{"model":"manual"}\n')

    def test_replaces_owned_projection(self):
        target = self.space / "opencode.jsonc"
        target.write_text(GENERATED_MARKER + "\n{}\n")

        write_projection(target, {"skills": ["relative/path"]})

        text = target.read_text()
        self.assertTrue(text.startswith(GENERATED_MARKER))
        self.assertEqual(json.loads("\n".join(text.splitlines()[1:])), {
            "skills": ["relative/path"]
        })

    def test_mixed_catalogs_expose_only_the_selected_handoff(self):
        definitions = self.space / "SPACE.md"
        repos = self.core.repositories
        providers = {
            "mattpocock-skills": "skills/productivity",
            "metaswarm": "skills",
        }
        for source, catalog in providers.items():
            write_skill(repos / source / catalog / "handoff", "handoff")
            write_skill(repos / source / catalog / "other", "other")
        for selected, other in (tuple(providers), tuple(reversed(providers))):
            with self.subTest(selected=selected):
                definitions.write_text(
                    "---\nversion: 2\nskills:\n"
                    f"  - source: core/{selected}\n    path: {providers[selected]}/handoff\n"
                    f"  - source: core/{other}\n    path: {providers[other]}/other\n---\n"
                )
                prepare_instance(self.core, self.instance, "example-space")
                config = json.loads((self.space / "opencode.jsonc").read_text().split("\n", 1)[1])
                expected = repos / selected / providers[selected] / "handoff"
                roots = [self.space / path for path in config["skills"]]
                self.assertEqual(
                    [(root / "handoff").resolve(strict=True) for root in roots],
                    [expected],
                )
                self.assertEqual((self.space / ".claude/skills/handoff").resolve(strict=True), expected)

if __name__ == "__main__":
    unittest.main()
