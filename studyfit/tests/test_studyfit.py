import argparse
import contextlib
import io
import os
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

import studyfit

WEEKDAYS_2H = {d: 120 for d in studyfit.DAYS[:5]}
SATURDAY = date(2026, 12, 26)


def task(name, due, needs):
    return {"name": name, "due": due, "needs": needs}


class ParsingTest(unittest.TestCase):
    def test_durations(self):
        for text, minutes in [("2h", 120), ("90m", 90), ("1h30m", 90), ("1.5h", 90)]:
            self.assertEqual(studyfit.parse_duration(text), minutes)
        for bad in ["", "2", "h", "-2h", "2 days"]:
            with self.assertRaises(argparse.ArgumentTypeError):
                studyfit.parse_duration(bad)

    def test_days(self):
        self.assertEqual(studyfit.parse_days("mon,weekends"), ["mon", "sat", "sun"])
        with self.assertRaises(argparse.ArgumentTypeError):
            studyfit.parse_days("someday")


class PlanTest(unittest.TestCase):
    def test_skips_days_without_free_time(self):
        sessions, short = studyfit.make_plan(
            WEEKDAYS_2H, [task("Lab", "2027-01-08", 300)], SATURDAY)
        self.assertEqual(sessions, [(date(2026, 12, 28), "Lab", 120),
                                    (date(2026, 12, 29), "Lab", 120),
                                    (date(2026, 12, 30), "Lab", 60)])
        self.assertEqual(short, {})

    def test_earliest_deadline_first_and_days_are_shared(self):
        sessions, short = studyfit.make_plan(
            WEEKDAYS_2H,
            [task("Later", "2027-01-08", 60), task("Sooner", "2026-12-29", 90)],
            SATURDAY)
        self.assertEqual(sessions, [(date(2026, 12, 28), "Sooner", 90),
                                    (date(2026, 12, 28), "Later", 30),
                                    (date(2026, 12, 29), "Later", 30)])
        self.assertEqual(short, {})

    def test_reports_what_does_not_fit(self):
        _, short = studyfit.make_plan(
            WEEKDAYS_2H, [task("Lab", "2026-12-29", 300)], SATURDAY)
        self.assertEqual(short, {"Lab": 180})


class CommandTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "data.json"
        old = os.environ.get("STUDYFIT_FILE")
        os.environ["STUDYFIT_FILE"] = str(self.file)
        self.addCleanup(lambda: os.environ.pop("STUDYFIT_FILE") if old is None
                        else os.environ.update(STUDYFIT_FILE=old))
        self.due = (date.today() + timedelta(days=14)).isoformat()

    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = studyfit.main(list(args))
        return code, out.getvalue()

    def test_add_log_finish(self):
        self.run_cli("free", "daily", "2h")
        self.assertEqual(self.run_cli("add", "Lab", "--due", self.due, "--needs", "5h")[0], 0)
        code, out = self.run_cli("plan")
        self.assertEqual(code, 0)
        self.assertIn("Everything fits.", out)
        self.assertIn("3h left", self.run_cli("done", "lab", "--spent", "2h")[1])
        self.assertIn("Finished Lab", self.run_cli("done", "Lab")[1])
        self.assertIn("No tasks", self.run_cli("list")[1])

    def test_errors_leave_data_alone(self):
        add = ["add", "Lab", "--due", self.due, "--needs", "5h"]
        self.run_cli(*add)
        before = self.file.read_text()
        self.assertEqual(self.run_cli(*add)[0], 2)
        self.assertEqual(self.run_cli("done", "Nope")[0], 2)
        self.assertEqual(self.run_cli("plan")[0], 2)  # no free time set
        self.assertEqual(self.file.read_text(), before)

    def test_damaged_file_is_not_overwritten(self):
        self.file.write_text("{oops")
        self.assertEqual(self.run_cli("free", "daily", "2h")[0], 2)
        self.assertEqual(self.file.read_text(), "{oops")


if __name__ == "__main__":
    unittest.main()
