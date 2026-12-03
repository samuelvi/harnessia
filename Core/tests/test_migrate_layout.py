from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from app.migrate_layout import migrate
from app.space import HarnessiaError


class MigrateLayoutTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.core = self.root / "Core"
        self.instance = self.root / "Instance"
        for owner in (self.core, self.instance):
            (owner / "sources").mkdir(parents=True)
            (owner / "SOURCES.yaml").write_text("version: 2\nsources: []\n")
        self.space = self.instance / "spaces/a"
        (self.space / "sources").mkdir(parents=True)
        (self.space / "SPACE.md").touch()
        self.checkout = self.core / "sources/External.v2"
        self.checkout.mkdir()
        (self.space / "sources/project").symlink_to(self.checkout)

    def test_preview_apply_and_repeat_with_project_links_and_local_work(self):
        (self.space / "projects/task").mkdir(parents=True)
        note = self.space / "projects/task/note.md"
        note.write_text("in progress")
        (self.space / "projects/alias").symlink_to("../sources/project")
        other = self.space.with_name("b")
        other.mkdir()
        (other / "SPACE.md").touch()
        (other / "projects").symlink_to(self.checkout)
        self.assertTrue(migrate(self.core, [self.instance]))
        self.assertFalse((self.space / "resources").exists())
        migrate(self.core, [self.instance], apply=True)
        for space in (self.space, other):
            self.assertEqual(list((space / "resources").iterdir()), [space / "resources/External.v2"])
            self.assertEqual((space / "resources/External.v2").resolve(strict=True), self.core / "repositories/External.v2")
            self.assertFalse((space / "projects").is_symlink())
        self.assertEqual(note.read_text(), "in progress")
        self.assertEqual(migrate(self.core, [self.instance], apply=True), [])

    def test_collision_in_last_space_prevents_all_writes(self):
        target = self.root / self.checkout.name
        target.mkdir()
        (self.space / "projects").symlink_to(target)
        with self.assertRaisesRegex(HarnessiaError, "same resource name"):
            migrate(self.core, [self.instance], apply=True)
        self.assertTrue(self.checkout.exists())
        self.assertTrue((self.space / "projects").is_symlink())
        self.assertFalse((self.space / "resources").exists())

    def test_write_error_restores_catalogs_manifests_and_links(self):
        (self.space / "projects").symlink_to(self.checkout)
        with patch.object(Path, "write_text", side_effect=OSError("read-only ignore")):
            with self.assertRaisesRegex(OSError, "read-only ignore"):
                migrate(self.core, [self.instance], apply=True)
        self.assertTrue(self.checkout.is_dir())
        for owner in (self.core, self.instance):
            self.assertFalse((owner / "REPOSITORIES.yaml").exists())
            self.assertEqual((owner / "SOURCES.yaml").read_text(), "version: 2\nsources: []\n")
        self.assertEqual((self.space / "projects").resolve(strict=True), self.checkout)
        self.assertEqual((self.space / "sources/project").resolve(strict=True), self.checkout)
        self.assertFalse((self.space / "resources").exists())
