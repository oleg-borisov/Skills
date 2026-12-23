import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

try:
    from PIL import Image
except ImportError:
    Image = None

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "rustore-listing"
GUARD = """
import os, runpy, sys
from pathlib import Path
source = Path(sys.argv[1]).resolve()
script = Path(sys.argv[2]).resolve()
def guard(event, args):
    if event.startswith('socket.'):
        raise PermissionError('Network is forbidden in this example')
    if event == 'open' and args and isinstance(args[0], (str, bytes, os.PathLike)):
        path = Path(os.fsdecode(args[0])).resolve()
        if path == source or source in path.parents:
            raise PermissionError('Original checkout is forbidden')
sys.addaudithook(guard)
sys.path.insert(0, str(script.parent))
sys.argv = [str(script), *sys.argv[3:]]
runpy.run_path(str(script), run_name='__main__')
"""


@unittest.skipIf(Image is None, "Install the public gallery requirements to run these tests")
class GalleryTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.copy = self.root / "portable-skill"
        shutil.copytree(SKILL, self.copy, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    def run_isolated(self, script, *args):
        return subprocess.run(
            [sys.executable, "-I", "-c", GUARD, str(ROOT),
             str(self.copy / "scripts" / script), *map(str, args)],
            cwd=self.root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
        )

    def assert_gallery(self, output, manifest):
        expected = [f"{i:02d}_{row['name']}.png" for i, row in enumerate(manifest["frames"], 1)]
        actual = sorted(path.name for path in (output / "final").iterdir())
        self.assertEqual(actual, expected)
        with ZipFile(output / "gallery.zip") as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.namelist(), expected)
            for name in expected:
                frame = output / "final" / name
                self.assertEqual(frame.read_bytes(), archive.read(name))
                self.assertLessEqual(frame.stat().st_size, manifest["max_bytes"])
                with Image.open(frame) as image:
                    self.assertEqual(image.size, tuple(manifest["size"]))
                    self.assertEqual(image.format, "PNG")
        self.assertTrue((output / "contact-sheet.jpg").is_file())

    def test_demo_and_recomposition_from_clean_copy_without_network_or_original_checkout(self):
        self.assertFalse((self.copy / ".git").exists())
        first = self.root / "example"
        result = self.run_isolated("demo_gallery.py", "--output", first)
        self.assertEqual(result.returncode, 0, result.stderr)
        path = first / "inputs" / "manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(manifest["example_label"])
        self.assert_gallery(first / "gallery", manifest)
        second = self.root / "recreated"
        result = self.run_isolated("compose_gallery.py", path, "--output", second)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_gallery(second, manifest)
        for path in (first / "gallery").rglob("*"):
            if path.is_file():
                relative = path.relative_to(first / "gallery")
                self.assertEqual(hashlib.sha256(path.read_bytes()).digest(),
                                 hashlib.sha256((second / relative).read_bytes()).digest(), relative)

    def test_rejects_images_outside_manifest_directory_without_output(self):
        inputs = self.root / "input"
        inputs.mkdir()
        Image.new("RGB", (20, 20), "#FFFFFF").save(self.root / "outside.png")
        manifest = inputs / "manifest.json"
        manifest.write_text(json.dumps({
            "size": [240, 400],
            "frames": [{
                "name": "sample", "title": ["Test"], "background": ["#FFFFFF", "#EEEEEE"],
                "ink": "#000000", "layers": [{"image": "../outside.png", "center": [.5, .5], "width": .8}],
            }]
        }), encoding="utf-8")
        output = self.root / "not-created"
        result = self.run_isolated("compose_gallery.py", manifest, "--output", output)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("asset must remain inside manifest directory", result.stderr)
        self.assertFalse(output.exists())

    def test_existing_output_is_not_replaced(self):
        manifest = self.root / "manifest.json"
        manifest.write_text(json.dumps({"size": [240, 400], "frames": [{
            "name": "sample", "title": ["Test"], "background": ["#FFFFFF", "#EEEEEE"],
            "ink": "#000000", "layers": [],
        }]}), encoding="utf-8")
        output = self.root / "existing"
        output.mkdir()
        note = output / "note.txt"
        note.write_text("unchanged", encoding="utf-8")
        result = self.run_isolated("compose_gallery.py", manifest, "--output", output)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("output already exists", result.stderr)
        self.assertEqual(note.read_text(encoding="utf-8"), "unchanged")
        self.assertEqual(list(output.iterdir()), [note])


if __name__ == "__main__":
    unittest.main()