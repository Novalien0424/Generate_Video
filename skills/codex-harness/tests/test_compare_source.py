import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image, ImageDraw, ImageFilter

spec = importlib.util.spec_from_file_location("compare_source", Path(__file__).resolve().parents[1] / "compare_source.py")
compare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare)


class SourceComparison(unittest.TestCase):
    def test_cropped_original_and_blurred_alternative(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "source.png"
            im = Image.new("RGB", (32, 20), "black")
            draw = ImageDraw.Draw(im)
            for x in range(8, 24, 2):
                draw.line((x, 3, x, 16), fill="white")
            im.save(p)
            ref = compare.read_region(p, 0, (8, 3, 16, 14))
            out = ref.resize((32, 28), Image.Resampling.LANCZOS)
            self.assertEqual(compare.difference(ref, out), 0)
            self.assertGreater(compare.difference(ref.filter(ImageFilter.GaussianBlur(3)), out), 20)
            with self.assertRaises(ValueError):
                compare.read_region(p, 0, (20, 0, 16, 14))
