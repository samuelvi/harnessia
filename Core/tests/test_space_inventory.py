import unittest
from pathlib import Path
from types import SimpleNamespace

from app.capabilities.skills import Skill, SkillInventory
from app.projections.opencode import _session_inventory


class SessionInventoryTest(unittest.TestCase):
    def notice(self, *skills):
        space = SimpleNamespace(
            definition=SimpleNamespace(
                id="demo", instance=SimpleNamespace(id="Example"),
                directory=Path("/spaces/demo"), core=SimpleNamespace(directory=Path("/core")),
            ),
            skills=SkillInventory(skills, ()),
        )
        return _session_inventory(space)["options"]["notice"]

    def test_empty_space_identifies_itself(self):
        self.assertEqual(self.notice(), "Space: Example/demo · Skills disponibles: 0")

    def test_only_effective_ids_are_grouped_using_source_identity(self):
        skills = [
            Skill("triage", Path("/a"), "description", "instance/tools"),
            Skill("handoff", Path("/b"), "description"),
            Skill("review", Path("/c"), "description", "core/tools"),
            Skill("audit", Path("/d"), "description", "core/tools"),
        ]
        self.assertEqual(self.notice(*skills).splitlines(), [
            "Space: Example/demo · Skills disponibles: 4",
            "core/tools: audit, review", "custom: handoff", "instance/tools: triage",
        ])
