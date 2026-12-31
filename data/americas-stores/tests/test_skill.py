"""The /store-control skill stays consistent with storectl and with the skill-file rules."""
import os
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import storectl  # noqa: E402
import storelib as L  # noqa: E402

SKILL = L.ROOT / '.claude' / 'skills' / 'store-control'


class SkillFiles(unittest.TestCase):
    def setUp(self):
        self.text = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        self.fm = self.text.split('---')[1]

    def test_frontmatter(self):
        self.assertTrue(self.text.startswith('---\n'), 'frontmatter must start on line 1')
        self.assertRegex(self.fm, r'(?m)^name: store-control$')
        desc = re.search(r'(?m)^description: (.+)$', self.fm).group(1)
        when = re.search(r'(?m)^when_to_use: (.+)$', self.fm).group(1)
        self.assertLessEqual(len(desc) + len(when), 1536, 'description + when_to_use are cut at 1,536 characters')
        self.assertLess(len(self.text.splitlines()), 500)

    def test_linked_files_exist(self):
        for link in set(re.findall(r'\]\(([^)#]+\.md)', self.text)):
            self.assertTrue((SKILL / link).is_file(), link)

    def test_every_storectl_command_exists_and_is_preapproved(self):
        sub = storectl.parser()._subparsers._group_actions[0].choices
        used = set(re.findall(r'storectl\.py ([a-z-]+)', self.text)) | set(re.findall(r'`(?:init|validate|fetch|run|status|verify|check-secrets) ', self.text))
        for cmd in {u.strip('` ') for u in used}:
            self.assertIn(cmd, sub, cmd)
        allowed = re.search(r'(?m)^allowed-tools: (.+)$', self.fm).group(1)
        for interp in ('python3', 'python', 'py -3'):
            self.assertIn(f'Bash({interp} data/americas-stores/storectl.py *)', allowed)

    def test_no_token_like_values_in_skill_files(self):
        for f in SKILL.glob('*.md'):
            self.assertEqual(storectl.find_secrets(f.read_text(encoding='utf-8')), [], f.name)


if __name__ == '__main__':
    unittest.main()
