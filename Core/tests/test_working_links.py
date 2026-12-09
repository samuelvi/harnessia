import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from app.instance_lifecycle import attach_instance, create_instance
from app.layout import CoreLayout
from app.prepare import prepare_all, prepare_instance
from app.space import HarnessiaError, load_instance_space
from app.space_lifecycle import create_space
from app.working_links import load_working_link_names, resolve_working_links


class WorkingLinksTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.core = CoreLayout.at(self.root / "core")
        self.core.directory.mkdir()
        (self.core.directory / "SOUL.md").write_text("# Core\n")
        (self.core.directory / "INSTRUCTIONS.md").write_text("# Core instructions\n")
        (self.core.directory / "HARNESSIA.md").write_text(
            "---\nversion: 1\nskills: []\n---\n"
        )

    def instance(self, name):
        return create_instance(self.core, name, self.root / name).instance.layout

    def test_optional_manifest_has_no_requirement_for_a_default_instance(self):
        self.assertEqual(prepare_all(self.core.directory).spaces, ())

    def test_resources_use_exact_target_name_and_are_excluded(self):
        instance = self.instance("Example")
        space = create_space(self.core, instance, "atlas").directory
        outside = self.root / "External API.v2"
        outside.mkdir()
        (outside / "CLAUDE.md").write_text("External instructions\n")
        resources = space / "resources"
        self.assertTrue((space / "projects").is_dir())
        (resources / ".DS_Store").write_bytes(b"metadata")
        (resources / outside.name).symlink_to(outside)
        (space / "project").symlink_to(outside)

        prepare_instance(self.core, instance, "atlas")

        settings = json.loads((space / ".claude/settings.json").read_text())
        self.assertEqual(settings["claudeMdExcludes"], [
            f"{space / 'project'}/**", f"{outside}/**",
            f"{resources / outside.name}/**",
        ])
        definition = load_instance_space(self.core, instance, "atlas")
        self.assertEqual(len(resolve_working_links(definition)), 2)
        self.assertEqual(definition.skills, ())
        self.assertIn("spaces/*/resources/\n", (instance.directory / ".gitignore").read_text())
        self.assertEqual((outside / "CLAUDE.md").read_text(), "External instructions\n")

    def test_invalid_resource_links_fail_before_replacing_projections(self):
        instance = self.instance("Example")
        space = create_space(self.core, instance, "atlas").directory
        settings = space / ".claude/settings.json"
        before = settings.read_bytes()
        resources = space / "resources"
        local = space / "projects/default/docs"
        local.mkdir(parents=True)
        link = resources / "repository"
        for target, message in (
            ("missing", "link is broken"),
            ("repository", "link is broken"),
            (local, "must resolve outside"),
            (space / "SPACE.md", "must resolve to a directory"),
        ):
            with self.subTest(target=target):
                link.symlink_to(target)
                with self.assertRaisesRegex(HarnessiaError, message):
                    prepare_instance(self.core, instance, "atlas")
                self.assertEqual(settings.read_bytes(), before)
                link.unlink()
        link.mkdir()
        with self.assertRaisesRegex(HarnessiaError, "must be a symbolic link"):
            prepare_instance(self.core, instance, "atlas")
        link.rmdir()
        link.write_text("not a link\n")
        with self.assertRaisesRegex(HarnessiaError, "must be a symbolic link"):
            prepare_instance(self.core, instance, "atlas")
        link.unlink()
        (resources / "alias").symlink_to(self.root)
        with self.assertRaisesRegex(HarnessiaError, "must match target directory"):
            prepare_instance(self.core, instance, "atlas")
        self.assertEqual(settings.read_bytes(), before)

    def test_resource_alias_is_specific_to_one_owner_and_one_resolved_directory(self):
        owner, other = self.instance("Example-A"), self.instance("Example-B")
        target = self.root / "manuals/export"
        target.mkdir(parents=True)
        (owner.directory / "WORKING_LINKS.yaml").write_text(
            f"version: 1\nnames: []\nresource_aliases:\n  handbook: {target}\n"
        )
        for instance in (owner, other):
            space = create_space(self.core, instance, "atlas").directory
            link = space / "resources/handbook"
            link.symlink_to(target)
            definition = load_instance_space(self.core, instance, "atlas")
            if instance == other:
                with self.assertRaisesRegex(HarnessiaError, "must match"):
                    resolve_working_links(definition)
                continue
            prepare_instance(self.core, owner, "atlas")
            settings = json.loads((space / ".claude/settings.json").read_text())
            self.assertEqual(settings["claudeMdExcludes"], [f"{link}/**", f"{target}/**"])
            link.rename(link.with_name("export"))
            with self.assertRaisesRegex(HarnessiaError, "handbook"):
                resolve_working_links(definition)
            link.with_name("export").unlink()
            unrelated = self.root / "unrelated/export"
            unrelated.mkdir(parents=True)
            link.symlink_to(unrelated)
            with self.assertRaisesRegex(HarnessiaError, "must match"):
                resolve_working_links(definition)

    def test_space_can_rebind_an_alias_without_changing_its_siblings(self):
        owner = self.instance("Example")
        export, repo = self.root / "manuals/export", self.root / "code/handbook"
        for target in (export, repo):
            target.mkdir(parents=True)
        (owner.directory / "WORKING_LINKS.yaml").write_text(
            f"version: 1\nnames: []\nresource_aliases:\n  handbook: {export}\n"
            f"space_resource_aliases:\n  maintenance:\n    handbook: {repo}\n"
        )
        for name, expected, wrong in (("maintenance", repo, export), ("reader", export, repo)):
            with self.subTest(space=name):
                space = create_space(self.core, owner, name).directory
                link = space / "resources/handbook"
                link.symlink_to(expected)
                prepare_instance(self.core, owner, name)
                settings = json.loads((space / ".claude/settings.json").read_text())
                self.assertEqual(settings["claudeMdExcludes"], [f"{link}/**", f"{expected}/**"])
                link.unlink()
                link.symlink_to(wrong)
                with self.assertRaises(HarnessiaError):
                    prepare_instance(self.core, owner, name)

    def test_resources_container_must_be_regular_and_empty_container_is_valid(self):
        instance = self.instance("Example")
        space = create_space(self.core, instance, "atlas").directory
        definition = load_instance_space(self.core, instance, "atlas")
        resources = space / "resources"
        resources.rmdir()
        for target in ("missing", self.root):
            with self.subTest(target=target):
                resources.symlink_to(target)
                with self.assertRaisesRegex(HarnessiaError, "must be a regular directory"):
                    resolve_working_links(definition)
                resources.unlink()
        resources.write_text("not a directory\n")
        with self.assertRaisesRegex(HarnessiaError, "must be a regular directory"):
            resolve_working_links(definition)
        resources.unlink()
        resources.mkdir()
        self.assertEqual(resolve_working_links(definition), ())

    def test_manifests_scope_validation_claude_and_git_ignore_to_the_owner(self):
        first = self.instance("Example-A")
        second = self.instance("Example-B")
        self.assertEqual(load_working_link_names(first), ("project", "documentation"))
        outside = self.root / "external"
        outside.mkdir()
        for instance, name in ((first, "repository"), (second, "manuals")):
            (instance.directory / "WORKING_LINKS.yaml").write_text(
                f"version: 1\nnames: [{name}]\n"
            )
            attach_instance(self.core, instance.id, instance.directory)
            create_space(self.core, instance, "atlas")
            (instance.spaces / "atlas" / name).symlink_to(outside)

        for instance, own, other in (
            (first, "repository", "manuals"),
            (second, "manuals", "repository"),
        ):
            space = instance.spaces / "atlas"
            (space / other).mkdir()
            prepare_instance(self.core, instance, "atlas")
            settings = json.loads((space / ".claude/settings.json").read_text())
            self.assertEqual(
                settings["claudeMdExcludes"], [f"{space / own}/**", f"{outside}/**"]
            )
            ignore = (instance.directory / ".gitignore").read_text()
            self.assertIn(f"spaces/*/{own}\n", ignore)
            self.assertNotIn(f"spaces/*/{other}\n", ignore)
            self.assertIn("spaces/*/project\n", ignore)
            self.assertTrue((space / other).is_dir())

    def test_bad_manifests_fail_before_attachment_modifies_ignore_policy(self):
        instance = self.instance("Example")
        manifest = instance.directory / "WORKING_LINKS.yaml"
        ignore = instance.directory / ".gitignore"
        before = ignore.read_bytes()
        for content in (
            "version: true\nnames: []\n",
            "version: 1\nnames: not-a-list\n",
            "version: 1\nnames: [a, a]\n",
            "version: 1\nnames: [project]\n",
            "version: 1\nnames: [docs]\n",
            "version: 1\nnames: [sources]\n",
            "version: 1\nnames: [resources]\n",
            "version: 1\nnames: [projects]\n",
            "version: 1\nnames: [../outside]\n",
            "version: 1\nnames: ['a*']\n",
            "version: 1\nnames: []\nextra: true\n",
            "version: 1\nnames: []\nspace_resource_aliases: []\n",
            "version: 1\nnames: []\nspace_resource_aliases: {'../bad': {}}\n",
            "version: 1\nnames: []\nspace_resource_aliases: {atlas: {a: relative}}\n",
            "version: 1\nnames: []\nresource_aliases: {a: /one}\n"
            "space_resource_aliases: {atlas: {b: /one}}\n",
        ):
            with self.subTest(content=content):
                manifest.write_text(content)
                with self.assertRaisesRegex(HarnessiaError, "WORKING_LINKS.yaml"):
                    attach_instance(self.core, instance.id, instance.directory)
                self.assertEqual(ignore.read_bytes(), before)

        manifest.unlink()
        manifest.symlink_to("missing")
        with self.assertRaisesRegex(HarnessiaError, "must be a regular file"):
            load_working_link_names(instance)
