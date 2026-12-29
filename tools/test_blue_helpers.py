import importlib.util
import tempfile
import unittest
from pathlib import Path

from ksParity.compare_board import compare
from check_blue_faders import check, ROOT


class BoardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.left, self.right = (Path(temp.name) / name for name in ("a.old", "b.new"))
        for prefix in (self.left, self.right):
            for suffix in (".pcm", ".state", ".flash", ".midi"):
                Path(str(prefix) + suffix).write_bytes(b"" if suffix == ".midi" else b"data")

    def test_equal_with_empty_midi(self):
        self.assertTrue(compare(self.left, self.right))

    def test_each_difference(self):
        for suffix in (".pcm", ".state", ".flash", ".midi"):
            with self.subTest(suffix=suffix):
                path = Path(str(self.right) + suffix)
                original = path.read_bytes()
                path.write_bytes(b"diff")
                self.assertFalse(compare(self.left, self.right))
                path.write_bytes(original)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            compare(self.left, self.left)
        state = Path(str(self.left) + ".state")
        state.write_bytes(b"")
        with self.assertRaises(ValueError):
            compare(self.left, self.right)
        state.unlink()
        with self.assertRaises(ValueError):
            compare(self.left, self.right)


@unittest.skipUnless(importlib.util.find_spec("PIL"), "Optional Pillow dependency")
class FaderTests(unittest.TestCase):
    def test_exports(self):
        check()

    def test_changed_pixel(self):
        from PIL import Image
        import shutil
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            master = Path("Design/Masters/fader-blue-glass.png")
            (root / master).parent.mkdir(parents=True)
            shutil.copyfile(ROOT / master, root / master)
            thumb = Path("Skins/Silver-K Blue Standard v1.0/assets/faderThumb-blue-glass.png")
            (root / thumb).parent.mkdir(parents=True)
            with Image.open(ROOT / thumb) as image:
                image.putpixel((0, 0), (255, 0, 0, 255))
                image.save(root / thumb)
            with self.assertRaisesRegex(ValueError, "pixels differ"):
                check(root)


if __name__ == "__main__":
    unittest.main()
