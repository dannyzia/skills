from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import gaze_geometry as stock
import gaze_grid
from gaze_jobs import repair_jobs
from pet_jobs import native_request
from sprite_layout import V3_ROWS


class GridGazeTest(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.run = Path(temp.name)
        (self.run / "pet_request.json").write_text(
            json.dumps(
                {
                    "sprite_version_number": 3,
                    "gaze_layout": "4x4",
                    "rows": [{"state": name, "frames": count} for name, count in V3_ROWS],
                }
            )
        )
        self.base = self.run / "final/standard.png"
        self.raw = self.run / "originals/look-grid.png"
        self.output = self.run / "final/spritesheet-extended.png"
        self.base.parent.mkdir()
        self.raw.parent.mkdir()
        standard = Image.new("RGBA", (stock.ATLAS_WIDTH, stock.STANDARD_ATLAS_HEIGHT))
        ImageDraw.Draw(standard).rectangle((50, 18, 140, 191), fill="white")
        standard.save(self.base)

    def draw_grid(self, *, bad_cells: bool = False) -> None:
        grid = Image.new("RGBA", (259, 269))
        draw = ImageDraw.Draw(grid)
        for i in range(16):
            row, col = divmod(i, 4)
            x, y = col * grid.width // 4, row * grid.height // 4
            if bad_cells and i == 3:
                continue
            left = x if bad_cells and i == 9 else x + 14
            draw.rectangle((left, y + 8, x + 50, y + 55), fill=(i + 12, 55, 60, 255))
            draw.point((x + 1, y + 64), fill=(180, 0, 0, 1))
        grid.save(self.raw)

    def resize_grid_pose(self, index: int, width: int, height: int) -> None:
        with Image.open(self.raw) as grid:
            row, col = divmod(index, 4)
            x, y = col * grid.width // 4, row * grid.height // 4
            box = (x, y, (col + 1) * grid.width // 4, (row + 1) * grid.height // 4)
            grid.paste((0, 0, 0, 0), box)
            grid.paste("white", (x + 14, y + 8, x + 14 + width, y + 8 + height))
            grid.save(self.raw)

    def replacement(self, label: str) -> Path:
        path = self.run / "decoded/look-repairs" / f"{label}.png"
        path.parent.mkdir(exist_ok=True, parents=True)
        pose = Image.new("RGBA", (200, 240))
        ImageDraw.Draw(pose).rectangle((66, 30, 150, 219), fill="orange")
        pose.save(path)
        return path

    def build(self) -> dict[str, str]:
        return gaze_grid.assemble(self.run)

    def cell(self, index: int) -> Image.Image:
        with Image.open(self.output) as atlas:
            return stock.atlas_cell(atlas, 9 + index // 8, index % 8)

    def test_registered_order_baseline_and_transparent_fringe(self) -> None:
        self.draw_grid()
        self.assertEqual(self.build(), {})
        with Image.open(self.base) as base, Image.open(self.output) as atlas:
            self.assertEqual(atlas.size, (1536, 2288))
            self.assertEqual(
                stock.atlas_cell(atlas, 0, 6).tobytes(), stock.base_neutral_cell(base).tobytes()
            )
        for i in range(16):
            cell = self.cell(i)
            self.assertEqual(cell.getbbox()[3], 192)
            self.assertEqual(stock.cell_geometry(cell).height, 48)
            self.assertEqual(cell.getpixel((95, 160)), (i + 12, 55, 60, 255))

    def test_partial_grid_and_semantic_repair_keep_other_cells(self) -> None:
        self.draw_grid()
        self.assertEqual(self.build(), {})
        before = [self.cell(i).tobytes() for i in range(16)]
        self.draw_grid(bad_cells=True)
        self.assertEqual(set(self.build()), {"067.5", "202.5"})
        self.assertFalse(self.output.exists())
        cell_dir = self.run / "qa/look-grid"
        self.assertFalse((cell_dir / "202.5.png").exists())
        self.assertTrue((cell_dir / "180.png").exists())
        self.replacement("067.5")
        self.assertEqual(set(self.build()), {"202.5"})
        self.replacement("202.5")
        self.assertEqual(self.build(), {})
        self.assertEqual(
            json.loads((self.run / "qa/look-grid-extraction.json").read_text()), {"rejected": {}}
        )
        self.assertEqual([i for i in range(16) if self.cell(i).tobytes() != before[i]], [3, 9])
        self.assertEqual(stock.cell_geometry(self.cell(9)).height, 48)
        repaired = [self.cell(i).tobytes() for i in range(16)]
        self.replacement("225")
        self.assertEqual(self.build(), {})
        self.assertEqual([i for i in range(16) if self.cell(i).tobytes() != repaired[i]], [10])

    def test_adjacent_semantic_repairs_use_surviving_neighbors_across_north(self) -> None:
        self.draw_grid()
        self.assertEqual(self.build(), {})
        before = [self.cell(i).tobytes() for i in range(16)]
        small = {15, 0, 1}
        for i in small:
            self.resize_grid_pose(i, 10, 16)
            self.replacement(stock.LOOK_DIRECTION_LABELS[i])
        self.assertEqual(self.build(), {})
        for i in range(16):
            cell = self.cell(i)
            if i in small:
                self.assertEqual(stock.cell_geometry(cell).height, 48)
            else:
                self.assertEqual(cell.tobytes(), before[i])

    def test_all_sixteen_repairs_use_neutral_height(self) -> None:
        self.draw_grid()
        for label in stock.LOOK_DIRECTION_LABELS:
            self.replacement(label)
        self.assertEqual(self.build(), {})
        with Image.open(self.base) as base:
            neutral_height = stock.cell_geometry(stock.base_neutral_cell(base)).height
        for i in range(16):
            self.assertAlmostEqual(
                stock.cell_geometry(self.cell(i)).height, neutral_height, delta=1
            )

    def test_sparse_grid_and_repair_cannot_become_references(self) -> None:
        self.draw_grid()
        self.resize_grid_pose(0, 1, 1)
        path = self.replacement("022.5")
        sparse = Image.new("RGBA", (100, 100))
        sparse.putpixel((50, 50), (255, 255, 255, 255))
        sparse.save(path)
        self.replacement("045")
        self.assertEqual(set(self.build()), {"000", "022.5"})
        cells = self.run / "qa/look-grid"
        self.assertFalse((cells / "000.png").exists())
        self.assertFalse((cells / "022.5.png").exists())
        with Image.open(cells / "045.png") as cell:
            self.assertEqual(stock.cell_geometry(cell).height, 48)

    def test_registration_rejects_a_pose_that_shrinks_below_the_atlas_minimum(self) -> None:
        self.draw_grid()
        self.resize_grid_pose(0, 8, 8)
        base = Image.new("RGBA", (stock.ATLAS_WIDTH, stock.STANDARD_ATLAS_HEIGHT))
        ImageDraw.Draw(base).rectangle((88, 178, 103, 191), fill="white")
        base.save(self.base)
        self.assertEqual(set(self.build()), {"000"})
        self.assertFalse((self.run / "qa/look-grid/000.png").exists())

    def test_stock_and_pre_grid_runs_keep_their_saved_atlas(self) -> None:
        self.output.write_bytes(b"saved row-based atlas")
        for version in (2, 3):
            with self.subTest(version=version):
                (self.run / "pet_request.json").write_text(
                    json.dumps({"sprite_version_number": version})
                )
                result = subprocess.run(
                    [sys.executable, gaze_grid.__file__, "--run-dir", str(self.run)],
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("new", result.stderr)
                self.assertEqual(self.output.read_bytes(), b"saved row-based atlas")

    def test_opaque_repair_keeps_approved_neighbors_for_targeted_retry(self) -> None:
        self.draw_grid()
        self.assertEqual(self.build(), {})
        cells = self.run / "qa/look-grid"
        expected = {p.name: p.read_bytes() for p in cells.glob("*.png") if p.stem != "000"}
        path = self.replacement("000")
        Image.new("RGB", (20, 20)).save(path)
        rejected = self.build()
        self.assertEqual(set(rejected), {"000"})
        self.assertIn("no encoded alpha channel", rejected["000"])
        self.assertFalse(self.output.exists())
        self.assertEqual({p.name: p.read_bytes() for p in cells.glob("*.png")}, expected)
        self.assertEqual(
            json.loads((self.run / "qa/look-grid-extraction.json").read_text())["rejected"],
            rejected,
        )
        (self.run / "references").mkdir(exist_ok=True)
        (self.run / "references/canonical-base.png").write_bytes(expected["090.png"])
        (self.run / "qa/contact-sheet.png").write_bytes(expected["090.png"])
        (self.run / "qa/look-mechanics.md").write_text("Track the target with the head.")
        (job,) = repair_jobs(self.run, {"display_name": "Juniper"}, rejected)
        payload = native_request(self.run, job)
        self.assertIs(payload["transparent_background"], True)
        self.assertEqual(job["neighbor_directions"], ["337.5", "022.5"])
        self.assertEqual(
            [Path(p).read_bytes() for p in payload["referenced_image_paths"][-2:]],
            [expected["337.5.png"], expected["022.5.png"]],
        )


if __name__ == "__main__":
    unittest.main()
