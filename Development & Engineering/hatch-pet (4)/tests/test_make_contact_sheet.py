import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class ContactSheetTest(unittest.TestCase):
    def test_required_cells_match_each_animation_layout(self) -> None:
        legacy = (6, 8, 8, 4, 5, 8, 6, 6, 6)
        with tempfile.TemporaryDirectory() as tmp:
            atlas = Path(tmp) / "atlas.png"
            sheet = Path(tmp) / "contact.png"
            for counts, version_args in (
                (legacy, []),
                ((*legacy, 8, 8), []),
                ((4,) * 9 + (8, 8), ["--sprite-version", "3"]),
            ):
                with self.subTest(rows=len(counts), version=version_args):
                    Image.new("RGBA", (1536, len(counts) * 208)).save(atlas)
                    subprocess.run(
                        [
                            sys.executable,
                            str(SCRIPTS / "make_contact_sheet.py"),
                            str(atlas),
                            "--output",
                            str(sheet),
                            *version_args,
                        ],
                        capture_output=True,
                        check=True,
                    )
                    with Image.open(sheet) as rendered:
                        for row, count in enumerate(counts):
                            for col in range(8):
                                neutral = len(counts) == 11 and (row, col) == (0, 6)
                                used = col < count or neutral
                                self.assertEqual(
                                    rendered.getpixel((col * 96, row * (104 + 22) + 22)),
                                    (24, 160, 88) if used else (204, 51, 68),
                                    (row, col),
                                )
