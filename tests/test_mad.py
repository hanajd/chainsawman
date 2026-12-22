import unittest, sys, zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mad import c, compose, load, frames, value, ROOT


class TestMad(unittest.TestCase):
    def test_assets(self):
        self.assertEqual(len(c.data), 178)
        for k in c.data:
            im, mask, _ = c.asset(k)
            self.assertEqual(im.size, mask.size, k)

    def test_timing(self):
        self.assertAlmostEqual(value([[0, 1], [1, 5]], 0.5), 3)
        with self.assertRaises(ValueError):
            value([[1, 1], [0, 2]], 0.1)
        with self.assertRaises(ValueError):
            next(frames([{"mode": "card", "frames": 1}], 1))

    def test_sequences(self):
        for path in (ROOT / "examples").glob("*.json"):
            for s in load(path):
                for t in (0, 0.5, 1):
                    im = compose(s, t)
                    self.assertEqual((im.mode, im.size), ("RGB", (1920, 1080)))

    def test_reference(self):
        with zipfile.ZipFile(ROOT / "keyframes/reference.zip") as z:
            with zipfile.ZipFile(ROOT / "keyframes/clean.zip") as clean:
                self.assertIsNone(clean.testzip())
                self.assertEqual(clean.namelist(), z.namelist())
                name = "3321-3377.webp"
                self.assertNotEqual(clean.read(name), z.read(name))
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()), len(c.starts) - 1)


if __name__ == "__main__":
    unittest.main()
