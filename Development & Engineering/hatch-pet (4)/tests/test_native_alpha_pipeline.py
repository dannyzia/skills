"""Exercise native transparency at the shipped extraction and encoding entry points."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from compose_atlas import save_outputs
from sprite_layout import V3_ROWS


class NativeAlphaPipelineTest(unittest.TestCase):
    def test_documented_alpha_check_uses_the_original_image(self) -> None:
        skill = SCRIPTS.parent
        command = (
            (skill / "SKILL.md")
            .read_text()
            .split("<<'PY_ALPHA'\n", 1)[1]
            .split("\nPY_ALPHA\n", 1)[0]
        )
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "original.png"
            valid = Image.new("RGBA", (32, 32))
            valid.paste("red", (6, 6, 26, 26))
            for source, expected in [(valid, True), (valid.convert("RGB"), False)]:
                source.save(path)
                result = subprocess.run(
                    [sys.executable, "-", skill, path],
                    input=command,
                    text=True,
                    capture_output=True,
                )
                self.assertEqual(result.returncode == 0, expected, result.stderr)
                if not expected:
                    self.assertIn("no encoded alpha channel", result.stderr)

    def test_extract_preserves_original_and_visible_alpha_through_encoding(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            run = Path(temp)
            sources = run / "originals"
            sources.mkdir()
            (run / "qa").mkdir()
            request = {
                "sprite_version_number": 3,
                "gaze_layout": "4x4",
                "rows": [{"state": name, "frames": count} for name, count in V3_ROWS],
            }
            (run / "pet_request.json").write_text(json.dumps(request))
            path = sources / "idle.png"
            rgba = Image.new("RGBA", (400, 100))
            for col in range(4):
                x = col * 100 + 30
                ImageDraw.Draw(rgba).rectangle((x, 24, x + 35, 67), fill=(255, 0, 255, 254))
                rgba.putpixel((x - 1, 40), (210, 40, 190, 32))
            palette = Image.new("P", rgba.size)
            palette.putpalette([0, 0, 0, 255, 0, 255] + [0] * 762)
            palette.paste(1, mask=rgba.getchannel("A").point(lambda alpha: 255 if alpha else 0))
            palette.info["transparency"] = 0
            visible_corner = rgba.copy()
            visible_corner.putpixel((0, 0), (255, 0, 0, 255))
            for name, image, passes in (
                ("rgba", rgba, True),
                ("palette", palette, True),
                ("rgb", rgba.convert("RGB"), False),
                ("opaque", Image.new("RGBA", rgba.size, "white"), False),
                ("empty", Image.new("RGBA", rgba.size), False),
                ("visible corner", visible_corner, False),
            ):
                with self.subTest(input=name):
                    image.save(path)
                    original = path.read_bytes()
                    result = subprocess.run(
                        [
                            sys.executable,
                            SCRIPTS / "pet_frames.py",
                            "extract",
                            "--run-dir",
                            run,
                            "--image",
                            path,
                            "--states",
                            "idle",
                        ],
                        text=True,
                        capture_output=True,
                    )
                    self.assertEqual(result.returncode == 0, passes, result.stderr)
                    self.assertEqual(path.read_bytes(), original)
                    strip = run / "frames/idle.png"
                    self.assertEqual(strip.exists(), passes)
                    if name == "rgba":
                        with Image.open(strip) as opened:
                            save_outputs(opened, run / "packed.png", run / "packed.webp")
                        for file in ("packed.png", "packed.webp"):
                            with Image.open(run / file) as packed:
                                colors = {color for _, color in packed.getcolors()}
                                self.assertIn((210, 40, 190, 32), colors)
                                self.assertIn((255, 0, 255, 254), colors)
