import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from sprite_layout import V3_ROWS


def fixture(run: Path) -> tuple[Path, Path]:
    request = {
        "pet_id": "patch",
        "display_name": "Patch",
        "description": "A corgi",
        "sprite_version_number": 3,
        "gaze_layout": "4x4",
        "rows": [{"state": name, "frames": count} for name, count in V3_ROWS],
    }
    (run / "pet_request.json").write_text(json.dumps(request))
    atlas = Image.new("RGBA", (1536, len(V3_ROWS) * 208))
    draw = ImageDraw.Draw(atlas)
    for row, (_, count) in enumerate(V3_ROWS):
        for col in [*range(count), 6] if row == 0 else range(count):
            x, y = col * 192 + 60, row * 208 + 80
            draw.rectangle((x, y, x + 55, y + 60), fill=(150, 110, 75, 255))
    source = run / "approved.webp"
    atlas.save(source, lossless=True)
    return source, run / "pets" / "patch"


def invoke(run: Path, source: Path, destination: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            sys.executable,
            str(SCRIPTS / "package_pet.py"),
            "--run-dir",
            str(run),
            "--atlas",
            str(source),
            "--destination",
            str(destination),
        ],
        text=True,
        capture_output=True,
        check=False,
    )


class V3Package(unittest.TestCase):
    def test_packages_only_into_fresh_folder(self) -> None:
        """The loader receives the exact approved WebP and version, and a second run cannot replace them."""
        with tempfile.TemporaryDirectory() as temp:
            run = Path(temp)
            source, destination = fixture(run)
            result = invoke(run, source, destination)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((destination / "spritesheet.webp").read_bytes(), source.read_bytes())
            manifest = json.loads((destination / "pet.json").read_text())
            self.assertEqual(
                manifest,
                {
                    "id": "patch",
                    "displayName": "Patch",
                    "description": "A corgi",
                    "spriteVersionNumber": 3,
                    "spritesheetPath": "spritesheet.webp",
                },
            )
            result = invoke(run, source, destination)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("already exists", result.stderr)

    def test_rejects_lossy_or_incomplete_before_publication(self) -> None:
        """A lossy encoding or a missing V3 row leaves the pets directory without a loadable package."""
        with tempfile.TemporaryDirectory() as temp:
            run = Path(temp)
            source, destination = fixture(run)
            with Image.open(source) as image:
                image.save(run / "lossy.webp", lossless=False)
            result = invoke(run, run / "lossy.webp", destination)
            self.assertIn("lossless WebP", result.stderr)
            self.assertFalse(destination.exists())
            Image.new("RGBA", (1536, 208)).save(source, lossless=True)
            result = invoke(run, source, destination)
            self.assertIn("Invalid V3 atlas", result.stderr)
            self.assertFalse(destination.exists())


if __name__ == "__main__":
    unittest.main()
