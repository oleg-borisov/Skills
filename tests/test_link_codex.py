import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "link-codex.ps1"
PWSH = shutil.which("pwsh")
SKILLS = {p.name for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").is_file()}


@unittest.skipUnless(sys.platform == "win32" and PWSH, "Windows PowerShell 7 required")
class LinkCodexTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dest = Path(self.temp.name) / "shared skills"

    def link(self, name=None):
        command = [
            PWSH, "-NoProfile", "-File", str(SCRIPT), "-Destination", str(self.dest)
        ]
        if name is not None:
            command.extend(["-Name", name])
        return subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")

    def assert_link(self, name):
        link = self.dest / name
        target = ROOT / "skills" / name
        self.assertEqual(link.resolve(), target.resolve())
        self.assertEqual((link / "SKILL.md").read_bytes(), (target / "SKILL.md").read_bytes())

    def test_links_all_skills_idempotently_without_touching_unrelated(self):
        self.dest.mkdir()
        unrelated = self.dest / "unrelated"
        unrelated.mkdir()
        note = unrelated / "note.txt"
        note.write_text("unchanged", encoding="utf-8")
        for _ in range(2):
            result = self.link()
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual({p.name for p in self.dest.iterdir()}, SKILLS | {"unrelated"})
            for name in SKILLS:
                self.assert_link(name)
            self.assertEqual(note.read_text(encoding="utf-8"), "unchanged")
        self.assertTrue((self.dest / "rustore-listing" / "references" / "gallery-design.md").is_file())

    def test_links_only_requested_skill(self):
        result = self.link("plain-russian-ui")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({p.name for p in self.dest.iterdir()}, {"plain-russian-ui"})
        self.assert_link("plain-russian-ui")

    def test_unknown_skill_does_not_create_destination(self):
        result = self.link("not-a-real-skill")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.dest.exists())

    def test_conflict_does_not_replace_or_partially_install(self):
        existing = self.dest / "rustore-listing"
        existing.mkdir(parents=True)
        local_file = existing / "SKILL.md"
        local_file.write_text("local skill", encoding="utf-8")
        result = self.link()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual({p.name for p in self.dest.iterdir()}, {"rustore-listing"})
        self.assertEqual(local_file.read_text(encoding="utf-8"), "local skill")

    def test_link_to_another_checkout_is_preserved(self):
        self.dest.mkdir()
        other = Path(self.temp.name) / "other checkout"
        other.mkdir()
        (other / "SKILL.md").write_text("other skill", encoding="utf-8")
        link = self.dest / "rustore-listing"
        result = subprocess.run(
            [PWSH, "-NoProfile", "-Command",
             "New-Item -ItemType Junction -Path $env:TEST_LINK -Target $env:TEST_TARGET | Out-Null"],
            env={**os.environ, "TEST_LINK": str(link), "TEST_TARGET": str(other)},
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.link()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(link.resolve(), other.resolve())
        self.assertEqual((other / "SKILL.md").read_text(encoding="utf-8"), "other skill")
        self.assertEqual({p.name for p in self.dest.iterdir()}, {"rustore-listing"})

    def test_destination_alias_inside_sources_is_rejected(self):
        base = Path(self.temp.name)
        fixture = base / "fixture checkout"
        source = fixture / "skills" / "example"
        source.mkdir(parents=True)
        (source / "SKILL.md").write_text("example", encoding="utf-8")
        helper = fixture / SCRIPT.name
        shutil.copyfile(SCRIPT, helper)
        alias = base / "aliased skills"
        create = subprocess.run(
            [PWSH, "-NoProfile", "-Command",
             "New-Item -ItemType Junction -Path $env:TEST_LINK -Target $env:TEST_TARGET | Out-Null"],
            env={**os.environ, "TEST_LINK": str(alias), "TEST_TARGET": str(source.parent)},
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(create.returncode, 0, create.stderr)
        result = subprocess.run(
            [PWSH, "-NoProfile", "-File", str(helper), "-Destination", str(alias / "nested")],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((source.parent / "nested").exists())


if __name__ == "__main__":
    unittest.main()