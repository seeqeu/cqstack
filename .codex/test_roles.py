"""Check the restrictions in the generated roles without using an account."""
import json
from pathlib import Path
import unittest

import port_agents


class TestRoles(unittest.TestCase):
    def test_eight_roles(self):
        expected = {"builder", "librarian", "chief-of-staff", "coach", "researcher",
                    "reviewer", "red-team", "scout"}
        self.assertEqual({p.stem for p in port_agents.SOURCE.glob("*.md")}, expected)
        for role in sorted(expected):
            with self.subTest(role=role):
                source = port_agents.SOURCE / (role + ".md")
                content = port_agents.render(source)
                settings = set(content.split("[features]\n")[1].splitlines())
                limits = {"apps = false", "plugins = false", "memories = false",
                          "request_permissions_tool = false"}
                self.assertEqual(settings, limits)
                self.assertEqual('sandbox_mode = "read-only"' in content, role not in {"builder", "librarian"})
                self.assertIn("\ntools: ", source.read_text())
                self.assertIn("Leave missing checks open", content)
                if role == "reviewer":
                    self.assertIn("Never run programs", content)
                    self.assertNotIn("Bash", content)

    def test_patch_and_app_have_separate_matchers(self):
        hooks = json.loads(port_agents.hook_config())["hooks"]
        self.assertEqual(len(hooks), 4)
        self.assertEqual({h["matcher"] for h in hooks["PreToolUse"]},
                         {"^mcp__.*", "^apply_patch$"})


if __name__ == "__main__":
    unittest.main()
