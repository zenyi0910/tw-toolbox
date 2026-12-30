import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pomodoro as pm  # noqa: E402


def run_cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = pm.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class ScheduleTest(unittest.TestCase):
    def test_classic_schedule_no_trailing_break(self):
        phases = pm.phase_schedule(25, 5, 15, 4)
        self.assertEqual([p["kind"] for p in phases],
                         ["focus", "break"] * 3 + ["focus"])
        self.assertEqual(sum(p["minutes"] for p in phases), 115)

    def test_long_break_every_four(self):
        phases = pm.phase_schedule(25, 5, 15, 5)
        kinds = [p["kind"] for p in phases]
        self.assertIn("long-break", kinds)
        long_phase = phases[kinds.index("long-break")]
        self.assertEqual(long_phase["minutes"], 15)
        self.assertEqual(long_phase["cycle"], 4)

    def test_progress_bar_and_clock(self):
        self.assertEqual(pm.progress_bar(0, 10), "░" * 10)
        self.assertEqual(pm.progress_bar(1, 10), "█" * 10)
        self.assertEqual(pm.progress_bar(2, 10), "█" * 10)  # clamped
        self.assertEqual(pm.format_clock(1500), "25:00")
        self.assertEqual(pm.format_clock(61), "01:01")


class RunTest(unittest.TestCase):
    def test_run_with_fake_clock_bell_and_progress(self):
        clock = {"t": 0.0}
        lines = []

        def fake_sleep(seconds):
            clock["t"] += seconds

        def emit(*args, **kwargs):
            lines.append("".join(str(a) for a in args))

        phases = pm.phase_schedule(0.05, 0.02, 0.1, 2)  # 3s focus, 1.2s break
        result = pm.run_phases(phases, task="demo", tick=1.0,
                               sleep_fn=fake_sleep,
                               monotonic=lambda: clock["t"], emit=emit)
        self.assertEqual(result, {"completed_focus": 2, "focus_minutes": 0.1})
        text = "\n".join(lines)
        self.assertIn("Focus #1", text)
        self.assertIn("█", text)
        self.assertIn("\a", text)  # terminal bell rang

    def test_no_bell(self):
        clock = {"t": 0.0}
        lines = []
        pm.run_phases(pm.phase_schedule(0.01, 0.01, 0.01, 1), bell=False,
                      tick=10, sleep_fn=lambda s: clock.update(t=clock["t"] + s),
                      monotonic=lambda: clock["t"],
                      emit=lambda *a, **k: lines.append("".join(map(str, a))))
        self.assertNotIn("\a", "\n".join(lines))


class LogStatsTest(unittest.TestCase):
    def test_append_load_summarize(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sessions.jsonl"
            pm.append_log(path, {"date": "2026-12-30", "task": "a",
                                 "completed_focus": 4, "focus_minutes": 100})
            pm.append_log(path, {"date": "2026-12-20", "task": "b",
                                 "completed_focus": 2, "focus_minutes": 50})
            with open(path, "a", encoding="utf-8") as fh:
                fh.write("not json\n")  # tolerated
            summary = pm.summarize(pm.load_log(path), today=date(2026, 12, 30))
            self.assertEqual(summary["sessions"], 2)
            self.assertEqual(summary["total_focus_minutes"], 150)
            self.assertEqual(summary["today_focus_minutes"], 100)
            self.assertEqual(summary["last_7_days_focus_minutes"], 100)


class CliTest(unittest.TestCase):
    def test_plan_and_validation(self):
        code, out, _ = run_cli("plan", "--cycles", "4", "--task", "report")
        self.assertEqual(code, 0)
        self.assertIn("Total: 115:00 (100 focus min)", out)
        self.assertEqual(out.strip().splitlines()[-1], pm.STAR_LINE)
        code, _, err = run_cli("start", "--work", "0")
        self.assertEqual(code, 2)
        self.assertIn("greater than 0", err)

    def test_short_session_logs_and_stats(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = str(Path(tmp) / "sessions.jsonl")
            code, out, _ = run_cli("--log", log, "start", "--work", "0.001",
                                   "--cycles", "1", "--tick", "0.01",
                                   "--no-bell", "--task", "demo")
            self.assertEqual(code, 0)
            self.assertIn("Session complete: 1 focus block(s)", out)
            self.assertEqual(out.strip().splitlines()[-1], pm.STAR_LINE)
            record = json.loads(Path(log).read_text(encoding="utf-8"))
            self.assertEqual(record["task"], "demo")
            code, out, _ = run_cli("--log", log, "stats")
            self.assertEqual(code, 0)
            self.assertIn("sessions logged:    1", out)


if __name__ == "__main__":
    unittest.main()
