import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import gaze_geometry as gaze
import pet_frames as v3
from animation_frames import fit_strip, frames_by_state
from sprite_layout import V3_ROWS


class V3FramesTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def batch(self, states: list[str], counts: dict[str, int] | None = None) -> Path:
        canvas = Image.new("RGBA", (640, len(states) * 100))
        draw = ImageDraw.Draw(canvas)
        for row, state in enumerate(states):
            n = (counts or {}).get(state, dict(V3_ROWS)[state])
            for i in range(n):
                x = 10 + i * 75
                y = row * 100 + (10 if i == 1 else 40)
                draw.rectangle((x, y, x + 29, y + 39), fill=(120 + i, 30, 204, 255))
        file = self.root / "batch.png"
        canvas.save(file)
        return file

    def test_partial_failure_and_single_row_repair_preserve_siblings(self) -> None:
        names = ["waving", "running-right", "jumping", "failed"]
        result = v3.extract_batch(self.batch(names, {"running-right": 3}), names, self.root)
        self.assertEqual(set(result["accepted"]), {"waving", "jumping", "failed"})
        self.assertEqual(set(result["rejected"]), {"running-right"})
        jump = Path(result["accepted"]["jumping"])
        saved = jump.read_bytes()
        result = v3.extract_batch(self.batch(["running-right"]), ["running-right"], self.root)
        self.assertFalse(result["rejected"])
        self.assertEqual(jump.read_bytes(), saved)
        with Image.open(jump) as strip:
            ground = gaze.atlas_cell(strip, 0, 0).getbbox()
            airborne = gaze.atlas_cell(strip, 0, 1).getbbox()
        self.assertEqual(ground[3] - ground[1], airborne[3] - airborne[1])
        self.assertGreater(ground[3], airborne[3])

    def test_extract_cli_uses_job_row_order_and_refuses_mismatched_source_or_states(self) -> None:
        (self.root / "pet_request.json").write_text(
            json.dumps(
                {
                    "sprite_version_number": 3,
                    "gaze_layout": "4x4",
                    "rows": [{"state": name, "frames": count} for name, count in V3_ROWS],
                }
            )
        )
        states = ["idle", "running-right"]
        source = self.batch(states)
        job_file = self.root / "job.json"
        job_file.write_text(json.dumps({"states": states, "output_path": source.name}))
        command = [
            sys.executable,
            str(SCRIPTS / "pet_frames.py"),
            "extract",
            "--run-dir",
            str(self.root),
            "--job-file",
            str(job_file),
        ]
        subprocess.run(command, check=True, capture_output=True)
        strips = {name: self.root / "frames" / f"{name}.png" for name in states}
        accepted = {name: path.read_bytes() for name, path in strips.items()}
        wrong_source = self.root / "unrelated.png"
        Image.new("RGBA", (400, 200)).save(wrong_source)
        for image, requested, args, expected_error in (
            (source, ["running-left"], ["--states", "running-right"], "states"),
            (wrong_source, states, [], "original"),
        ):
            with self.subTest(image=image.name, states=requested):
                job_file.write_text(json.dumps({"states": requested, "output_path": source.name}))
                result = subprocess.run(
                    [*command, "--image", str(image), *args], capture_output=True, text=True
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(expected_error, result.stderr)
                self.assertEqual(
                    accepted, {name: path.read_bytes() for name, path in strips.items()}
                )

    def test_single_scan_line_gutter_preserves_both_neighbors(self) -> None:
        image = Image.new("RGBA", (400, 200))
        draw = ImageDraw.Draw(image)
        for i in range(4):
            x = 20 + 85 * i
            draw.rectangle((x, 10, x + 40, 99), fill="red")
            draw.rectangle((x, 101, x + 40, 189), fill="blue")
        source = self.root / "narrow.png"
        image.save(source)
        result = v3.extract_batch(source, ["up", "down"], self.root)
        self.assertEqual(set(result["accepted"]), {"up", "down"})

    def test_faint_pixels_at_edges_and_across_gutters_preserve_the_original_frames(self) -> None:
        states = ["up", "down", "up-right"]
        source = self.batch(states)
        clean = v3.extract_batch(source, states, self.root)
        expected = {state: Path(clean["accepted"][state]).read_bytes() for state in states}
        with Image.open(source) as src:
            image = src.copy()
        faint = (120, 30, 204, 16)
        ImageDraw.Draw(image).line((3, 0, 3, image.height - 1), fill=faint)
        image.save(source)

        replay = v3.extract_batch(source, states, self.root)
        self.assertEqual(replay["rejected"], {})
        for state in states:
            self.assertEqual(Path(replay["accepted"][state]).read_bytes(), expected[state])
            with Image.open(self.root / "decoded" / f"{state}.png") as decoded:
                self.assertEqual(decoded.getpixel((3, 5)), faint)

    def test_disjoint_poses_in_adjacent_or_overlapping_columns_stay_in_order(self) -> None:
        colors = [(80 + 20 * i, 30, 204, 255) for i in range(8)]
        for overlap in (0, 3, 16):
            with self.subTest(overlap=overlap):
                image = Image.new("RGBA", (640, 100))
                draw = ImageDraw.Draw(image)
                for index, left in enumerate([10, 85, 160, 235, 310, 340 - overlap, 460, 535]):
                    top = 10 if index == 5 else 55
                    draw.rectangle((left, top, left + 29, top + 29), fill=colors[index])

                packed = fit_strip(image, 8)
                for index, color in enumerate(colors):
                    cell = gaze.atlas_cell(packed, 0, index)
                    self.assertEqual({rgba for _, rgba in cell.getcolors() if rgba[3]}, {color})

    def test_overlap_cannot_hide_a_missing_or_extra_body(self) -> None:
        image = Image.new("RGBA", (400, 100))
        draw = ImageDraw.Draw(image)
        for index in range(4):
            x, y = 20 + index * 29, 10 if index % 2 else 55
            draw.rectangle((x, y, x + 32, y + 29), fill="red")

        with self.assertRaises(ValueError):
            fit_strip(image, 3)
        draw.point((300, 50), fill="red")
        with self.assertRaises(ValueError):
            fit_strip(image, 5)

    def test_separated_pose_must_have_enough_foreground_across_its_components(self) -> None:
        image = Image.new("RGBA", (400, 100))
        draw = ImageDraw.Draw(image)
        for left in (10, 105, 200):
            draw.rectangle((left, 20, left + 79, 79), fill="red")
        draw.rectangle((300, 20, 331, 39), fill="blue")
        with self.assertRaises(ValueError):
            fit_strip(image, 4)

        draw.rectangle((300, 50, 331, 69), fill="red")
        frame = gaze.atlas_cell(fit_strip(image, 4), 0, 3)
        self.assertIsNotNone(frame.getchannel("B").getbbox())
        self.assertIsNotNone(frame.getchannel("R").getbbox())

    def test_visible_clipping_fused_poses_and_an_extra_isolated_pose_are_rejected(self) -> None:
        with Image.open(self.batch(["failed"])) as src:
            clean = src.copy()
        for problem, box, alpha in [
            ("visible clipping", (0, 40, 10, 70), 17),
            ("fused neighboring poses", (37, 45, 85, 48), 255),
            ("extra separated pose", (590, 40, 619, 79), 255),
        ]:
            with self.subTest(problem=problem):
                image = clean.copy()
                ImageDraw.Draw(image).rectangle(box, fill=(255, 0, 0, alpha))
                with self.assertRaises(ValueError):
                    fit_strip(image, 4)

    def test_discarded_opaque_pixels_leave_the_extracted_strip_unchanged(self) -> None:
        with Image.open(self.batch(["idle"])) as clean:
            expected = fit_strip(clean, 4)
            for pixel in [(56, 60), (0, 60)]:
                with self.subTest(pixel=pixel):
                    noisy = clean.copy()
                    noisy.putpixel(pixel, (255, 0, 0, 255))
                    self.assertEqual(fit_strip(noisy, 4).tobytes(), expected.tobytes())

    def test_no_cross_row_slicing_when_gutter_is_missing(self) -> None:
        names = ["waiting", "running", "review"]
        path = self.batch(names)
        with Image.open(path) as src:
            image = src.copy()
        ImageDraw.Draw(image).rectangle((15, 55, 25, 170), fill="blue")
        image.save(path)
        result = v3.extract_batch(path, names, self.root)
        self.assertEqual(set(result["rejected"]), {"waiting", "running"})
        self.assertEqual(set(result["accepted"]), {"review"})
        opaque = image.convert("RGB")
        opaque.save(path)
        result = v3.extract_batch(path, ["review"], self.root)
        self.assertIn("alpha", result["rejected"]["review"])
        self.assertFalse((self.root / "frames/review.png").exists())

    def test_gaits_keep_a_common_size_and_ground_with_room_for_the_whole_stride(self) -> None:
        def strip(width: int, height: int, bottom: int, count: int = 4) -> Image.Image:
            image = Image.new("RGBA", (count * v3.W, v3.H))
            draw = ImageDraw.Draw(image)
            for index in range(count):
                left = index * v3.W + (v3.W - width) // 2
                foot = bottom - (12 if index == 0 else 0)
                pose_height = height // 2 if index == 0 else height
                draw.rectangle((left, foot - pose_height, left + width - 1, foot - 1), fill="red")
            return image

        moves = {
            "running-right": strip(180, 40, 130),
            "down": strip(90, 150, 190),
            "up-left": strip(72, 80, 150),
        }
        actions = {"idle": strip(110, 110, 170), "jumping": strip(110, 110, 170)}
        working = strip(30, 40, 120)
        for context in ({}, {"idle": actions["idle"]}, actions):
            with self.subTest(context=list(context)):
                registered = v3.register_animation_strips({**moves, **context, "running": working})
                if not context:
                    self.assertEqual(registered["running"].tobytes(), working.tobytes())
                poses = frames_by_state(registered)
                areas, grounds = [], []
                for name in (*moves, *context):
                    boxes = []
                    for frame in poses[name]:
                        box = frame.getchannel("A").point(lambda a: 255 if a > 127 else 0).getbbox()
                        assert box is not None
                        x0, y0, x1, y1 = box
                        self.assertGreater(min(x0, y0, v3.W - x1, v3.H - y1), 0)
                        boxes.append(box)
                    x0, y0, x1, y1 = boxes[1]
                    areas.append((x1 - x0) * (y1 - y0))
                    grounds.append(y1)
                    self.assertAlmostEqual((boxes[0][3] - boxes[0][1]) / (y1 - y0), 0.5, delta=0.04)
                    self.assertLess(boxes[0][3], y1 - 2)
                self.assertLess(max(areas) / min(areas), 1.05)
                self.assertLessEqual(max(grounds) - min(grounds), 2)

    def test_jump_registration_matches_idle_without_flattening_or_inventing_movement(
        self,
    ) -> None:
        strips = {}
        for state, side, feet in [
            ("idle", 82, [160] * 4),
            ("jumping", 43, [183, 158, 90, 183]),
        ]:
            strip = Image.new("RGBA", (len(feet) * v3.W, v3.H))
            draw = ImageDraw.Draw(strip)
            for i, bottom in enumerate(feet):
                x = i * v3.W + (v3.W - side) // 2
                draw.rectangle((x, bottom - side, x + side - 1, bottom - 1), fill="red")
            strips[state] = strip
        registered = v3.register_animation_strips(strips)

        def bounds(state: str, idx: int) -> tuple[int, int, int, int]:
            alpha = gaze.atlas_cell(registered[state], 0, idx).getchannel("A")
            box = alpha.point(lambda a: 255 if a > 127 else 0).getbbox()
            assert box is not None
            return box

        idle, landing = bounds("idle", 0), bounds("jumping", 3)
        self.assertLessEqual(abs((idle[2] - idle[0]) - (landing[2] - landing[0])), 1)
        self.assertLessEqual(abs(idle[3] - landing[3]), 1)
        self.assertEqual(landing[3], bounds("jumping", 0)[3])
        self.assertGreater(landing[3] - bounds("jumping", 2)[3], 80)
        for i in range(1, 4):
            self.assertEqual(bounds("idle", i), idle)

    def test_compose_mixed_mirrors_registered_gaze_and_v3_validator(self) -> None:
        decisions = {
            "running-left": "mirror",
            "up-left": "generate",
            "down-left": "mirror",
        }
        for index, (state, _count) in enumerate(V3_ROWS):
            if state in v3.GAZE_ROWS or state in decisions:
                continue
            path = self.batch([state])
            with Image.open(path) as src:
                image = src.copy()
            ImageDraw.Draw(image).rectangle((18, 45, 21, 50), fill=(42, index * 10, 200, 255))
            image.save(path)
            self.assertFalse(v3.extract_batch(path, [state], self.root)["rejected"])
        with self.assertRaisesRegex(ValueError, "review all three"):
            v3.compose(self.root, decisions, None)
        source_hashes = {
            source: hashlib.sha256(
                (self.root / "frames" / f"{source}.png").read_bytes()
            ).hexdigest()
            for source in v3.MIRRORS.values()
        }
        decision_ids = {state: f"first-{state}" for state in decisions}
        record = {
            "decisions": decisions,
            "source_sha256": source_hashes,
            "decision_ids": decision_ids,
        }
        review_path = self.root / "qa/mirror-review.json"
        review_path.parent.mkdir()
        review_path.write_text(json.dumps(record))
        path = self.batch(["up-left"])
        job = {
            "states": ["up-left"],
            "output_path": path.name,
            "decision_ids": {"up-left": decision_ids["up-left"]},
        }
        self.assertFalse(v3.extract_batch(path, ["up-left"], self.root, job)["rejected"])
        base = v3.compose(self.root, decisions, None)
        extended = Image.new("RGBA", (1536, 2288))
        extended.paste(base)
        neutral = gaze.atlas_cell(base, 0, 0)
        gaze.paste_neutral_cell(extended, neutral)
        gaze.paste_look_cells(extended, [neutral] * 16)
        registered = self.root / "extended.png"
        extended.save(registered)
        final = v3.compose(self.root, decisions, registered)
        self.assertEqual(final.size, (1536, 3536))
        self.assertEqual(final.crop((0, 0, 1536, 2288)).tobytes(), extended.tobytes())
        rows = {name: i for i, (name, _) in enumerate(V3_ROWS)}
        for i in range(4):
            right = gaze.atlas_cell(final, rows["down-right"], i)
            left = gaze.atlas_cell(final, rows["down-left"], i)
            self.assertEqual(left.tobytes(), ImageOps.mirror(right).tobytes())
        self.assertNotEqual(
            gaze.atlas_cell(final, rows["up-left"], 0).tobytes(),
            ImageOps.mirror(gaze.atlas_cell(final, rows["up-right"], 0)).tobytes(),
        )
        path, report = self.root / "v3.png", self.root / "result.json"
        v3.compose_atlas.save_outputs(final, path, None)
        (self.root / "pet_request.json").write_text(
            json.dumps(
                {
                    "sprite_version_number": 3,
                    "gaze_layout": "4x4",
                    "rows": [{"state": name, "frames": count} for name, count in V3_ROWS],
                }
            )
        )
        preview = [sys.executable, str(SCRIPTS / "preview_pet.py"), "--run-dir", str(self.root)]
        subprocess.run(preview, check=True, capture_output=True)
        previews = self.root / "qa" / "v3-previews"
        approved = {gif.name: gif.read_bytes() for gif in previews.glob("*.gif")}
        for name in approved:
            (previews / name).unlink()
        subprocess.run([*preview, "--atlas", str(path)], check=True, capture_output=True)
        self.assertEqual(approved, {gif.name: gif.read_bytes() for gif in previews.glob("*.gif")})
        command = [
            sys.executable,
            str(SCRIPTS / "validate_atlas.py"),
            str(path),
            "--require-v3",
            "--json-out",
            str(report),
        ]
        subprocess.run(command, check=True, stdout=subprocess.DEVNULL)
        self.assertEqual(json.loads(report.read_text())["sprite_version_number"], 3)
        final.putpixel((4 * v3.W + 12, rows["running-left"] * v3.H + 12), (1, 2, 3, 255))
        final.save(path)
        self.assertEqual(subprocess.run(command, stdout=subprocess.DEVNULL).returncode, 1)
        self.assertIn("unused column", " ".join(json.loads(report.read_text())["errors"]))
        record["decision_ids"]["up-left"] = "reviewed-again"
        review_path.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "generate up-left"):
            v3.compose(self.root, decisions, None)
        with self.assertRaisesRegex(ValueError, "current left-generation job"):
            v3.extract_batch(self.root / job["output_path"], ["up-left"], self.root, job)
        record["source_sha256"]["up-right"] = "outdated"
        review_path.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "up-right changed"):
            v3.compose(self.root, decisions, None)
        subprocess.run(preview, check=True, capture_output=True)
        page = (previews / "index.html").read_text()
        self.assertIn("up-left (mirror candidate)", page)
        self.assertIn("down-left (mirrored)", page)


if __name__ == "__main__":
    unittest.main()
