import sys
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import gaze_geometry as geometry


class GazeGeometryTest(unittest.TestCase):
    def test_registration_keeps_small_sources_at_native_size_and_asymmetric_poses_inside(
        self,
    ) -> None:
        neutral = Image.new("RGBA", (192, 208))
        ImageDraw.Draw(neutral).rectangle((40, 18, 151, 197), fill="white")
        target = geometry.cell_geometry(neutral)
        small = Image.new("RGBA", (192, 208))
        ImageDraw.Draw(small).rectangle((60, 80, 131, 179), fill="white")
        wide = Image.new("RGBA", (300, 300))
        draw = ImageDraw.Draw(wide)
        draw.rectangle((0, 20, 299, 50), fill="white")
        draw.rectangle((0, 20, 50, 279), fill="white")
        for source in (small, wide):
            with self.subTest(size=source.size):
                scale = geometry.normalization_scale([source], target)
                cell = geometry.normalize_cell_to_geometry(source, target, scale)
                self.assertIsNotNone(cell.getbbox())
                self.assertEqual(geometry.edge_alpha_count(cell, 2), 0)
                if source is small:
                    self.assertEqual(geometry.cell_geometry(cell).height, 100)
