from __future__ import annotations

import json
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import gaze_jobs
import pet_jobs
from sprite_layout import MIRRORS


class PetJobsTest(unittest.TestCase):
    def setUp(self) -> None:
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.run = Path(directory.name) / "run"
        self.prepare()
        self.request = self.read("pet_request.json")
        self.jobs = {job["id"]: job for job in self.read("imagegen-jobs.json")["jobs"]}

    def prepare(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "prepare_pet_run.py"),
                "--output-dir",
                str(self.run),
                "--pet-name",
                "Finch",
                "--pet-notes",
                "A bird with a band on its left foot",
                *args,
            ],
            check=True,
            capture_output=True,
            text=True,
        )

    def read(self, name: str) -> dict:
        return json.loads((self.run / name).read_text())

    def fixture(self, name: str, color: str = "red", size: tuple[int, int] = (768, 208)) -> Path:
        path = self.run / name
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGBA", size, color).save(path)
        return path

    def desktop_request(self, job: dict) -> dict:
        payload = pet_jobs.native_request(self.run, job)
        self.assertIs(payload["transparent_background"], True)
        self.assertNotIn("model", payload)
        return payload

    def test_initial_plan_and_individual_repair(self) -> None:
        groups = [job for job in self.jobs.values() if job["kind"] == "animation-batch"]
        self.assertEqual(len(self.jobs), 5)
        self.assertEqual(len(groups), 3)
        grid = self.jobs["look-grid"]
        self.assertEqual(grid["depends_on"], [job["id"] for job in groups])
        self.assertNotIn("look-cardinals", self.jobs)
        self.assertFalse((self.run / "prompts/rows/look-row-9.md").exists())
        states = [state for job in groups for state in job["states"]]
        self.assertEqual(len(set(states)), 12)
        self.assertTrue(all(len(job["states"]) == 4 for job in groups))
        for group in groups:
            guide = next(
                item
                for item in self.request["layout_guides"]
                if item.get("states") == group["states"]
            )
            self.assertEqual((guide["width"], guide["height"]), (1024, 1024))
            with Image.open(self.run / guide["path"]) as layout:
                self.assertEqual(layout.size, (1024, 1024))
            prompt = (self.run / group["prompt_file"]).read_text()
            self.assertIn("1024×1024", prompt)
            self.assertEqual(prompt.count("exactly 4 poses"), 4)
            self.assertNotIn("all 6 frames", prompt)
        self.assertEqual(self.request["sprite_version_number"], 3)
        self.assertEqual(self.request["atlas"]["height"], 3536)
        self.assertEqual(len(self.request["rows"]), 17)
        self.assertEqual(
            grid["directions"],
            self.request["rows"][9]["directions"] + self.request["rows"][10]["directions"],
        )
        self.fixture("references/canonical-base.png")
        for group in groups:
            payload = self.desktop_request(group)
            self.assertEqual(len(payload["referenced_image_paths"]), 2)
            self.assertIn("left foot", payload["prompt"])
        job = pet_jobs.repair(self.run, self.request, "jumping", "Landing changes size")
        self.assertEqual(job["states"], ["jumping"])
        self.assertEqual(job["decoded_rows"], {"jumping": "decoded/jumping.png"})
        payload = self.desktop_request(job)
        self.assertIn("Landing changes size", payload["prompt"])
        self.assertIn("1536×1024", payload["prompt"])
        self.assertIn("anticipation, takeoff, airborne peak, and landing", payload["prompt"])
        self.assertNotIn("Row 2:", payload["prompt"])

    def test_shared_background_retries_the_square_once_then_targets_failed_rows(self) -> None:
        original = self.jobs["animation-1"]
        original_path = self.fixture(original["output_path"])
        original_bytes = original_path.read_bytes()
        self.fixture("references/canonical-base.png")
        backdrop = "A painted wash spans all four rows."
        # A common backdrop can surface as different errors when extracting individual rows.
        failures = dict.fromkeys(original["states"], "No transparent separator")
        failures["down"] = "Foreground reaches the strip edge"
        (square,) = pet_jobs.animation_repairs(
            self.run, self.request, original["id"], failures, backdrop
        )
        self.assertEqual(square["id"], "animation-1-background-retry")
        self.assertEqual(square["states"], original["states"])
        self.assertEqual(square["output_path"], "originals/animation-1-background-retry.png")
        self.assertEqual(square["input_images"], original["input_images"])
        self.assertEqual(self.read(f"qa/{square['id']}.json"), square)
        payload = self.desktop_request(square)
        self.assertIn("1024×1024", payload["prompt"])
        self.assertIn(backdrop, payload["prompt"])

        with self.assertRaisesRegex(ValueError, "retry"):
            pet_jobs.animation_repairs(self.run, self.request, original["id"], failures, backdrop)
        with self.assertRaisesRegex(ValueError, "pending"):
            pet_jobs.animation_repairs(self.run, self.request, original["id"], {"down": "Clipped"})
        self.fixture(square["output_path"], color="blue")
        with self.assertRaisesRegex(ValueError, "saved square"):
            pet_jobs.native_request(self.run, square)
        with self.assertRaises(ValueError):
            pet_jobs.animation_repairs(self.run, self.request, original["id"], failures, backdrop)
        self.assertEqual(original_path.read_bytes(), original_bytes)

        for remaining, background in [
            ({}, None),
            ({"down": "Wrong heading"}, None),
            (failures, backdrop),
        ]:
            with self.subTest(remaining=list(remaining)):
                jobs = pet_jobs.animation_repairs(
                    self.run, self.request, square["id"], remaining, background
                )
                self.assertCountEqual(
                    [job["states"] for job in jobs], [[state] for state in remaining]
                )
                for job in jobs:
                    self.assertIn(remaining[job["states"][0]], self.desktop_request(job)["prompt"])

    def test_unrelated_strip_failures_do_not_retry_the_square(self) -> None:
        original = self.jobs["animation-2"]
        self.fixture(original["output_path"])
        # Four similar extraction messages alone do not establish a shared background defect.
        all_rows = dict.fromkeys(original["states"], "Not enough separate poses")
        for failures in ({"idle": "Clipped ear"}, all_rows):
            with self.subTest(failures=list(failures)):
                jobs = pet_jobs.animation_repairs(self.run, self.request, original["id"], failures)
                self.assertCountEqual(
                    [job["states"] for job in jobs], [[state] for state in failures]
                )

    def test_animation_repairs_require_a_saved_panel_and_its_own_rows(self) -> None:
        original = self.jobs["animation-1"]
        failures = dict.fromkeys(original["states"], "Painted background")
        with self.assertRaises((ValueError, FileNotFoundError)):
            pet_jobs.animation_repairs(
                self.run, self.request, original["id"], failures, "Painted background"
            )
        self.fixture(original["output_path"])
        with self.assertRaises(ValueError):
            pet_jobs.animation_repairs(self.run, self.request, original["id"], {"idle": "Clipped"})
        with self.assertRaises(ValueError):
            pet_jobs.animation_repairs(self.run, self.request, "look-grid", failures)

    def test_old_runs_are_refused_before_replanning_or_emitting_requests(self) -> None:
        old_shapes = [
            {**self.request, "sprite_version_number": 2},
            {k: v for k, v in self.request.items() if k != "sprite_version_number"},
            {k: v for k, v in self.request.items() if k != "gaze_layout"},
            {
                **self.request,
                "rows": [{**self.request["rows"][0], "frames": 6}, *self.request["rows"][1:]],
            },
        ]
        for request in old_shapes:
            with self.subTest(
                version=request.get("sprite_version_number"), gaze=request.get("gaze_layout")
            ):
                (self.run / "pet_request.json").write_text(json.dumps(request))
                before = {p: p.read_bytes() for p in self.run.rglob("*") if p.is_file()}
                with self.assertRaises(subprocess.CalledProcessError):
                    self.prepare()
                cmd = [sys.executable, str(SCRIPTS / "pet_jobs.py")]
                for task, args in [
                    ("request", ["--job", "base"]),
                    ("repair", ["--state", "jumping", "--reason", "size"]),
                ]:
                    result = subprocess.run(
                        [*cmd, task, "--run-dir", str(self.run), *args],
                        capture_output=True,
                        text=True,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("start a new run", result.stderr)
                self.assertEqual(
                    before, {p: p.read_bytes() for p in self.run.rglob("*") if p.is_file()}
                )

    def test_base_uses_desktop_default_with_or_without_references(self) -> None:
        base = self.jobs["base"]
        self.assertNotIn("referenced_image_paths", self.desktop_request(base))
        reference = self.fixture("references/puppy.png")
        base["input_images"] = [{"path": "references/puppy.png", "role": "pet reference"}]
        payload = self.desktop_request(base)
        self.assertEqual(payload["referenced_image_paths"], [str(reference.resolve())])

    def test_request_rejects_unsupported_image_settings(self) -> None:
        job = self.jobs["base"]
        for args in (
            {"transparent_background": False},
            {"transparent_background": True, "model": "gpt-image-2.5-flare"},
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                pet_jobs.native_request(self.run, {**job, "tool_args": args})

    def test_request_rejects_retired_jobs_in_current_hatch(self) -> None:
        for obsolete in [
            {"kind": "look-cardinal-strip"},
            {"kind": "look-row-strip"},
            {"kind": "row-strip"},
            {"kind": "animation-batch", "states": ["up", "down", "up-right"]},
        ]:
            with (
                self.subTest(job=obsolete),
                self.assertRaisesRegex(ValueError, "Unsupported hatch job"),
            ):
                pet_jobs.native_request(self.run, {**self.jobs["base"], **obsolete})

    def test_screen_directions_on_initial_left_and_repair_jobs(self) -> None:
        self.fixture("references/canonical-base.png")
        for source in MIRRORS.values():
            self.fixture(f"frames/{source}.png")
        left = pet_jobs.left_batch(self.run, self.request, dict.fromkeys(MIRRORS, "generate"))
        self.assertIn("specified view for each row", self.desktop_request(left)["prompt"])

        expected = {
            "up": "top edge",
            "down": "bottom edge",
            "up-right": "top-right corner",
            "up-left": "top-left corner",
            "down-right": "bottom-right corner",
            "down-left": "bottom-left corner",
        }
        for job in (self.jobs["animation-1"], self.jobs["animation-3"], left):
            prompt = self.desktop_request(job)["prompt"]
            rows = [line for line in prompt.splitlines() if line.startswith("Row ")]
            for state, row in zip(job["states"], rows, strict=True):
                with self.subTest(state=state):
                    if state in expected:
                        self.assertIn("overhead", row)
                        self.assertIn(expected[state], row)
                    elif state.startswith("running-"):
                        self.assertIn("in profile", row)
                        self.assertNotIn("overhead", row)

        repair = pet_jobs.repair(self.run, self.request, "up-left", "Faces right")
        row = self.desktop_request(repair)["prompt"]
        self.assertIn("overhead", row)
        self.assertIn(expected["up-left"], row)

    def test_mirror_guidance_applies_only_to_right_facing_run_rows(self) -> None:
        self.fixture("references/canonical-base.png")
        guidance = "flip these frames horizontally"
        sources = {"running-right", "up-right", "down-right"}
        for job in self.jobs.values():
            if job["kind"] != "animation-batch":
                continue
            prompt = pet_jobs.native_request(self.run, job)["prompt"]
            rows = [line for line in prompt.splitlines() if line.startswith("Row ")]
            for state, row in zip(job["states"], rows, strict=True):
                self.assertEqual(guidance in row, state in sources, state)

        repair = pet_jobs.repair(self.run, self.request, "up-right", "Fix the gait")
        self.assertIn(guidance, pet_jobs.native_request(self.run, repair)["prompt"])
        for state in MIRRORS:
            self.assertNotIn(guidance, pet_jobs.strip_action(state))

    def test_grid_repair_targets_failed_heading_and_freezes_approved_neighbors(self) -> None:
        grid = self.jobs["look-grid"]
        base = self.fixture("references/canonical-base.png")
        contact = self.fixture("qa/contact-sheet.png")
        mechanics = "Hover at idle height and move the display cursor toward the target."
        (self.run / "qa/look-mechanics.md").write_text(mechanics)
        payload = self.desktop_request(grid)
        self.assertEqual(
            payload["referenced_image_paths"],
            [
                str(path.resolve())
                for path in (self.run / grid["input_images"][0]["path"], base, contact)
            ],
        )
        self.assertIn("four-column by four-row", payload["prompt"])
        with self.assertRaisesRegex(ValueError, "gaze-repairs"):
            pet_jobs.repair(self.run, self.request, "look-row-10", "One reversed pose")
        self.assertEqual(gaze_jobs.repair_jobs(self.run, self.request, {}), [])
        for heading in ("157.5", "225"):
            self.fixture(f"qa/look-grid/{heading}.png", color="green", size=(192, 208))
        (self.run / "qa/look-grid-extraction.json").write_text('{"rejected": {}}')
        failed = {"180": "Looks right", "202.5": "Faces the opposite side"}
        repairs = gaze_jobs.repair_jobs(self.run, self.request, failed)
        self.assertEqual([job["direction"] for job in repairs], list(failed))
        prompts = [payload["prompt"]]
        for job in repairs:
            self.assertEqual(job["neighbor_directions"], ["157.5", "225"])
            requested = self.desktop_request(job)
            prompts.append(requested["prompt"])
            self.assertIn(failed[job["direction"]], requested["prompt"])
            self.assertEqual(len(requested["referenced_image_paths"]), 5)
            self.assertNotEqual(job["output_path"], grid["output_path"])
            saved = Path(requested["referenced_image_paths"][-1])
            self.assertNotEqual(saved, (self.run / "qa/look-grid/225.png").resolve())
            self.assertEqual(saved.read_bytes(), (self.run / "qa/look-grid/225.png").read_bytes())
        for prompt in prompts:
            self.assertTrue(prompt.endswith(mechanics))
            self.assertNotRegex(prompt, r"(?i)\b(seated|muzzle|feet|animal)\b")

    def test_gaze_repair_skips_unregistered_neighbors_across_zero(self) -> None:
        failure = {"337.5": "Reversed tilt"}
        with self.assertRaisesRegex(ValueError, "Extract the gaze grid"):
            gaze_jobs.repair_jobs(self.run, self.request, failure)
        self.assertFalse(any((self.run / "references").glob("repair-look-*")))
        for label in ("315", "022.5"):
            self.fixture(f"qa/look-grid/{label}.png", size=(192, 208))
        (self.run / "qa/look-grid-extraction.json").write_text('{"rejected": {"000":"clipped"}}')
        (job,) = gaze_jobs.repair_jobs(self.run, self.request, failure)
        self.assertEqual(job["neighbor_directions"], ["315", "022.5"])

    def test_moved_hatch_repairs_use_the_saved_base_references_in_order(self) -> None:
        self.run = self.run.parent / "original"
        sources = []
        for color in ("red", "blue"):
            source = self.run.parent / f"{color}.png"
            Image.new("RGBA", (64, 80), color).save(source)
            sources.append(source)
        self.prepare("--reference", str(sources[0]), "--reference", str(sources[1]))
        moved = self.run.parent / "restored"
        self.run.rename(moved)
        self.run = moved
        request = self.read("pet_request.json")
        base = self.read("imagegen-jobs.json")["jobs"][0]
        self.fixture("references/canonical-base.png")
        for state in MIRRORS.values():
            self.fixture(f"frames/{state}.png")
        decisions = dict.fromkeys(MIRRORS, "generate")
        for job in [
            pet_jobs.repair(moved, request, "jumping", "Wrong landing"),
            pet_jobs.left_batch(moved, request, decisions),
        ]:
            self.assertEqual(job["input_images"][-2:], base["input_images"])
            paths = [Path(p) for p in self.desktop_request(job)["referenced_image_paths"][-2:]]
            self.assertEqual([p.read_bytes() for p in paths], [p.read_bytes() for p in sources])
            self.assertTrue(all(p.is_relative_to(moved.resolve()) for p in paths))

    def test_base_with_many_references_uses_a_numbered_identity_sheet(self) -> None:
        base = self.jobs["base"]
        for i in range(6):
            path = f"references/extra-{i}.png"
            self.fixture(path)
            base["input_images"].append({"path": path, "role": "pet reference"})
        payload = pet_jobs.native_request(self.run, base)
        (sheet,) = payload["referenced_image_paths"]
        self.assertTrue(Path(sheet).name.startswith("identity-"))
        self.assertTrue(payload["prompt"].endswith("1. combined pet identity references"))

    def test_concurrent_requests_publish_only_complete_identity_sheets(self) -> None:
        batches = [job for job in self.jobs.values() if job["kind"] == "animation-batch"]
        self.fixture("references/canonical-base.png")
        for index in range(4):
            ref = f"references/pet-{index}.png"
            self.fixture(ref)
            for batch in batches:
                batch["input_images"].append({"role": "pet reference", "path": ref})

        save = Image.Image.save

        def save_while_another_request_loads(image: Image.Image, path: Path) -> None:
            path.write_bytes(b"partial PNG")
            with patch.object(Image.Image, "save", save):
                other = pet_jobs.native_request(self.run, batches[1])
                with Image.open(other["referenced_image_paths"][0]) as ready:
                    ready.load()
                    self.assertEqual(ready.tobytes(), image.tobytes())
            save(image, path)

        with patch.object(Image.Image, "save", save_while_another_request_loads):
            result = pet_jobs.native_request(self.run, batches[0])
        identity = Path(result["referenced_image_paths"][0])
        expected = identity.read_bytes()
        identity.write_bytes(b"partial PNG from an interrupted older run")
        resumed = pet_jobs.native_request(self.run, batches[2])
        self.assertEqual(Path(resumed["referenced_image_paths"][0]).read_bytes(), expected)

    def test_left_run_requests_label_the_right_facing_gait_reference(self) -> None:
        self.fixture("references/canonical-base.png")
        for source in MIRRORS.values():
            self.fixture(f"frames/{source}.png")
        batch = pet_jobs.left_batch(self.run, self.request, dict.fromkeys(MIRRORS, "generate"))
        repair = pet_jobs.repair(self.run, self.request, "up-left", "Wrong foot marking")
        for job, gait_path in (
            (batch, next((self.run / "references").glob("right-gaits-*.png"))),
            (repair, self.run / "frames/up-right.png"),
        ):
            with self.subTest(job=job["id"]):
                payload = self.desktop_request(job)
                paths = payload["referenced_image_paths"]
                gait_index = paths.index(str(gait_path.resolve())) + 1
                self.assertIn(
                    f"{gait_index}. right-facing artwork for gait timing only",
                    payload["prompt"].splitlines(),
                )

    def test_safe_mirrors_extra_batch_and_stale_review(self) -> None:
        policy = dict.fromkeys(MIRRORS, "mirror")
        with self.assertRaises(ValueError):
            pet_jobs.left_batch(self.run, self.request, policy)
        for source in MIRRORS.values():
            self.fixture(f"frames/{source}.png")
        self.assertIsNone(pet_jobs.left_batch(self.run, self.request, policy))
        policy.update({"running-left": "generate", "down-left": "generate"})
        job = pet_jobs.left_batch(self.run, self.request, policy)
        self.assertEqual(job["states"], ["running-left", "down-left"])
        self.fixture("references/canonical-base.png")
        self.desktop_request(job)
        again = pet_jobs.left_batch(self.run, self.request, policy)
        self.assertEqual(job, again)
        self.fixture("frames/running-left.png")
        receipt = self.run / "frames/running-left.decision-id"
        receipt.write_text(job["decision_ids"]["running-left"])
        self.assertEqual(
            pet_jobs.left_batch(self.run, self.request, policy)["states"], ["down-left"]
        )
        repair = pet_jobs.repair(self.run, self.request, "running-left", "Wrong eye marking")
        self.assertEqual(repair["states"], ["running-left"])
        self.desktop_request(repair)
        self.fixture("frames/running-right.png", "green")
        with self.assertRaises(ValueError):
            pet_jobs.repair(self.run, self.request, "running-left", "Wrong eye marking")
        renewed = pet_jobs.left_batch(self.run, self.request, policy)
        self.assertNotEqual(
            renewed["decision_ids"]["running-left"], job["decision_ids"]["running-left"]
        )
        self.assertEqual(renewed["decision_ids"]["down-left"], job["decision_ids"]["down-left"])

    def test_retired_version_selector_fails_before_creating_a_run(self) -> None:
        self.run = self.run.parent / "v2"
        with self.assertRaises(subprocess.CalledProcessError):
            self.prepare("--sprite-version", "2")
        self.assertFalse(self.run.exists())

    def test_input_failure_leaves_an_empty_output_directory_retryable(self) -> None:
        self.run = self.run.parent / "fresh"
        self.run.mkdir()
        source = self.run.parent / "identity.png"
        source.write_text("invalid PNG")
        with self.assertRaises(subprocess.CalledProcessError):
            self.prepare("--reference", str(source))
        self.assertEqual(list(self.run.iterdir()), [])
        Image.new("RGBA", (64, 80), "green").save(source)
        self.prepare("--reference", str(source))
        (reference,) = self.read("pet_request.json")["references"]
        self.assertEqual(Path(reference["copied_path"]).read_bytes(), source.read_bytes())
        manifest = self.read("imagegen-jobs.json")
        self.assertEqual(manifest["run_dir"], str(self.run.resolve()))
        self.assertEqual(
            manifest["jobs"][0]["input_images"][0]["path"], "references/reference-01.png"
        )

    def test_only_one_concurrent_prepare_publishes_its_manifest(self) -> None:
        self.run = self.run.parent / "race"
        self.run.mkdir()
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [
                pool.submit(self.prepare, "--display-name", name) for name in ("Moss", "Basil")
            ]
        winners = [
            name for name, future in zip(("Moss", "Basil"), futures) if future.exception() is None
        ]
        self.assertEqual(len(winners), 1)
        self.assertEqual(self.read("pet_request.json")["display_name"], winners[0])
        base = (self.run / self.read("imagegen-jobs.json")["jobs"][0]["prompt_file"]).read_text()
        self.assertIn(f"Codex pet {winners[0]}.", base)

    def test_prepare_preserves_the_saved_job_status_and_pet_identity(self) -> None:
        manifest = self.read("imagegen-jobs.json")
        manifest["jobs"][0]["status"] = "completed"
        (self.run / "imagegen-jobs.json").write_text(json.dumps(manifest))
        with self.assertRaises(subprocess.CalledProcessError) as refused:
            self.prepare("--display-name", "Different pet")
        self.assertIn("Resume the saved hatch", refused.exception.stderr)
        self.assertEqual(self.read("pet_request.json"), self.request)
        self.assertEqual(self.read("imagegen-jobs.json"), manifest)
