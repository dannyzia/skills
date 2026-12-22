import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw, ImageSequence

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from sprite_layout import MIRRORS, V3_ROWS


class V3Previews(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.run = Path(self.temp.name)
        (self.run / "pet_request.json").write_text(
            json.dumps(
                {
                    "sprite_version_number": 3,
                    "gaze_layout": "4x4",
                    "rows": [{"state": name, "frames": count} for name, count in V3_ROWS],
                }
            )
        )
        (self.run / "frames").mkdir()
        self.out = self.run / "qa" / "v3-previews"

    def render(self, *args) -> None:
        subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "preview_pet.py"),
                "--run-dir",
                str(self.run),
                *args,
            ],
            check=True,
            capture_output=True,
        )

    def test_partial_strips_show_candidates(self) -> None:
        """An undecided left heading previews the per-frame reflection and stays marked as provisional."""
        strip = Image.new("RGBA", (4 * 192, 208))
        drawer = ImageDraw.Draw(strip)
        for n in range(4):
            drawer.rectangle((n * 192 + 30, 70, n * 192 + 75, 130), fill="red")
        strip.save(self.run / "frames" / "up-right.png")
        self.render()
        page = (self.out / "index.html").read_text()
        self.assertIn("up-left (mirror candidate)", page)
        self.assertIn("running-left (waiting for strip)", page)
        self.assertFalse((self.run / "qa" / "contact-sheet.png").exists())
        with Image.open(self.out / "up-left.gif") as preview:
            self.assertEqual(preview.size, (112, 121))
            self.assertEqual(preview.convert("RGB").getpixel((85, 58)), (255, 0, 0))

    def test_standard_composition_emits_gaze_input_without_a_preview(self) -> None:
        """A complete set of registered and reviewed strips creates the contact sheet used for gaze."""
        (self.run / "qa").mkdir()
        for state, count in V3_ROWS:
            if state in MIRRORS or state.startswith("look-row-"):
                continue
            strip = Image.new("RGBA", (192 * count, 208))
            draw = ImageDraw.Draw(strip)
            for col in range(count):
                x = col * 192 + 70 + col
                draw.rectangle((x, 65, x + 50, 145), fill="red")
            strip.save(self.run / "frames" / f"{state}.png")
        decisions = self.run / "decisions.json"
        decisions.write_text(json.dumps(dict.fromkeys(MIRRORS, "mirror")))
        subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "pet_jobs.py"),
                "left-batch",
                "--run-dir",
                str(self.run),
                "--decisions",
                str(decisions),
            ],
            check=True,
            capture_output=True,
        )
        contact_path = self.run / "qa" / "contact-sheet.png"
        subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "pet_frames.py"),
                "compose",
                "--run-dir",
                str(self.run),
                "--mirror-decisions",
                str(decisions),
                "--standard-only",
                "--output",
                str(self.run / "standard.png"),
            ],
            check=True,
            capture_output=True,
        )
        self.assertFalse(self.out.exists())
        with Image.open(contact_path) as contact:
            self.assertEqual(contact.size, (8 * 112, 9 * (121 + 20)))
        contact_path.unlink()
        self.render("--mirror-decisions", str(decisions))
        self.assertIn("up-left (mirrored)", (self.out / "index.html").read_text())
        self.assertFalse(contact_path.exists())

    def test_final_uses_the_encoded_sheet(self) -> None:
        """All actions, jump landing and sixteen gaze headings can be reviewed with only the packaged file."""
        atlas = Image.new("RGBA", (8 * 192, 208 * len(V3_ROWS)))
        draw = ImageDraw.Draw(atlas)
        for i, (_, count) in enumerate(V3_ROWS):
            for col in range(count):
                x, y = col * 192 + 72 + col, i * 208 + 84
                draw.rectangle((x, y, x + 40, y + 40), fill=(255, 15 * i, 20 * col, 255))
        encoded = self.run / "final.webp"
        atlas.save(encoded, lossless=True)
        self.render("--atlas", str(encoded))
        page = (self.out / "index.html").read_text()
        self.assertNotIn("waiting for strip", page)
        self.assertNotIn("mirror candidate", page)
        with Image.open(self.out / "landing.gif") as loop:
            self.assertEqual(loop.n_frames, 6)
            self.assertEqual(
                [frame.info["duration"] for frame in ImageSequence.Iterator(loop)],
                [500, 170, 170, 170, 310, 500],
            )
        with Image.open(self.out / "gaze.png") as gaze:
            self.assertEqual(gaze.size, (8 * 112, 2 * (121 + 20)))
            self.assertEqual(gaze.getpixel((7 * 112 + 57, 141 + 20 + 60)), (255, 150, 140))


if __name__ == "__main__":
    unittest.main()
