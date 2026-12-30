import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import cute_pet as cp  # noqa: E402

NOW = datetime(2026, 12, 30, tzinfo=timezone.utc)


def run_cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = cp.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class PetLogicTest(unittest.TestCase):
    def test_new_pet_defaults_and_mood(self):
        pet = cp.new_pet("Mochi", "cat", NOW)
        self.assertEqual(pet["species"], "cat")
        self.assertEqual(cp.mood_of(pet), "happy")
        self.assertEqual(cp.level_of(pet), 1)

    def test_decay_over_time_and_clamp(self):
        pet = cp.new_pet("Mochi", "cat", NOW)
        cp.apply_decay(pet, NOW + timedelta(hours=10))
        self.assertAlmostEqual(pet["fullness"], 40.0)
        self.assertAlmostEqual(pet["energy"], 60.0)
        cp.apply_decay(pet, NOW + timedelta(days=365))
        self.assertEqual(pet["fullness"], 0.0)
        self.assertEqual(cp.mood_of(pet), "hungry")

    def test_moods(self):
        pet = cp.new_pet("P", "dog", NOW)
        pet.update(fullness=100, happiness=100, energy=100)
        self.assertEqual(cp.mood_of(pet), "joyful")
        pet.update(fullness=90, happiness=90, energy=10)
        self.assertEqual(cp.mood_of(pet), "sleepy")
        pet.update(fullness=50, happiness=10, energy=50)
        self.assertEqual(cp.mood_of(pet), "sad")

    def test_feed_play_pet_sleep_and_level_up(self):
        pet = cp.new_pet("Mochi", "bunny", NOW)
        pet["fullness"] = 10
        msg = cp.interact(pet, "feed", "feast")
        self.assertIn("munches", msg)
        self.assertEqual(pet["fullness"], 70)
        pet["xp"] = 95
        msg = cp.interact(pet, "play")
        self.assertIn("Level up", msg)
        self.assertEqual(cp.level_of(pet), 2)
        cp.interact(pet, "pet")
        pet["energy"] = 5
        self.assertIn("too sleepy", cp.interact(pet, "play"))
        cp.interact(pet, "sleep")
        self.assertGreater(pet["energy"], 40)

    def test_render_all_species_and_blink_frame(self):
        for species in cp.SPECIES:
            pet = cp.new_pet("X", species, NOW)
            self.assertNotEqual(cp.render(pet, 0), cp.render(pet, 1))

    def test_phrase_is_deterministic(self):
        pet = cp.new_pet("Mochi", "fox", NOW)
        self.assertEqual(cp.phrase_for(pet), cp.phrase_for(dict(pet)))


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.state = str(Path(self.tmp.name) / "state.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_adopt_feed_status_star_last_line(self):
        code, out, _ = run_cli("--state", self.state, "adopt",
                               "--name", "Mochi", "--species", "cat")
        self.assertEqual(code, 0)
        self.assertIn("You adopted Mochi", out)
        self.assertEqual(out.strip().splitlines()[-1], cp.STAR_LINE)
        code, out, _ = run_cli("--state", self.state, "feed", "snack")
        self.assertEqual(code, 0)
        self.assertEqual(out.strip().splitlines()[-1], cp.STAR_LINE)
        saved = json.loads(Path(self.state).read_text(encoding="utf-8"))
        self.assertEqual(saved["interactions"], 1)

    def test_adopt_twice_needs_force_and_no_pet_errors(self):
        code, _, err = run_cli("--state", self.state, "status")
        self.assertEqual(code, 2)
        self.assertIn("No pet yet", err)
        run_cli("--state", self.state, "adopt")
        code, _, err = run_cli("--state", self.state, "adopt")
        self.assertEqual(code, 2)
        self.assertIn("--force", err)
        code, _, _ = run_cli("--state", self.state, "adopt", "--force",
                             "--species", "fox")
        self.assertEqual(code, 0)

    def test_animate_and_talk(self):
        run_cli("--state", self.state, "adopt", "--species", "dog")
        code, out, _ = run_cli("--state", self.state, "animate",
                               "--frames", "2", "--delay", "0")
        self.assertEqual(code, 0)
        self.assertEqual(out.count("mood:"), 2)
        self.assertEqual(out.strip().splitlines()[-1], cp.STAR_LINE)
        code, out, _ = run_cli("--state", self.state, "talk")
        self.assertEqual(code, 0)
        self.assertIn("Mochi:", out)


if __name__ == "__main__":
    unittest.main()
