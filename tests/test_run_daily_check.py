"""Offline tests of run_daily_check.py: no sheet, server, broker or real report.

Run from /Users/vivek/ICICI_Direct/MAC:  python3 -m unittest tests.test_run_daily_check -v
"""
import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_daily_check as r  # noqa: E402

HOLIDAYS = {dt.date(2026, 12, 25), dt.date(2027, 1, 26)}
FRI, THU = dt.date(2027, 1, 1), dt.date(2026, 12, 31)


def at(day, hhmm):
    return dt.datetime.combine(day, dt.time.fromisoformat(hhmm))


class WhatIsDue(unittest.TestCase):
    def due(self, now, state=None):
        return r.work_due(now, HOLIDAYS, state or {})[:2]

    def test_normal_day_and_friday(self):
        self.assertEqual(self.due(at(THU, "19:00")), (THU, ["day"]))
        self.assertEqual(self.due(at(FRI, "19:00")), (FRI, ["day", "week"]))

    def test_thursday_before_a_friday_holiday_gets_the_full_report(self):
        self.assertEqual(self.due(at(dt.date(2026, 12, 24), "19:00")), (dt.date(2026, 12, 24), ["day", "week"]))

    def test_holiday_and_weekend_have_nothing_left(self):
        done = {"2026-12-24": {"day": "x", "week": "x"}, "2027-01-01": {"day": "x", "week": "x"}}
        self.assertEqual(self.due(at(dt.date(2026, 12, 25), "19:00"), done)[1], [])
        self.assertEqual(self.due(at(dt.date(2027, 1, 2), "19:00"), done)[1], [])

    def test_missed_friday_is_made_on_saturday_morning(self):
        self.assertEqual(self.due(at(dt.date(2027, 1, 2), "10:00")), (FRI, ["day", "week"]))

    def test_only_the_failed_report_is_made_again(self):
        self.assertEqual(self.due(at(FRI, "20:30"), {"2027-01-01": {"day": "x"}}), (FRI, ["week"]))

    def test_nothing_runs_in_market_hours(self):
        self.assertEqual(self.due(at(dt.date(2027, 1, 4), "10:00"))[1], [])


class Running(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        self.report = d / "report.py"
        for name, value in dict(LOG_FILE=d / "a.log", STATE_FILE=d / "s.json", LOCK_FILE=d / "l.lock", REPORT=self.report, EVENING_LOG=d / "e.log",
                                EVENING_PID_FILES=[d / "p.pid"], EVENING_SCRIPT="no_such_script_xyz", WAIT_STEP_SECONDS=0.05,
                                EVENING_WAIT_SECONDS=0.3, NIFTY_LOG_DIR=d).items():
            p = patch.object(r, name, value)
            p.start()
            self.addCleanup(p.stop)
        p = patch.object(r, "page_path", autospec=True, side_effect=lambda day, e: d / f"{day}_{e}.html")
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(self.tmp.cleanup)
        self.d = d

    def script(self, body):
        self.report.write_text("import sys, time, pathlib\ne = sys.argv[2]; day = sys.argv[4]\n" + body)

    def text(self):
        return r.LOG_FILE.read_text()

    def main(self, editions):
        with patch.object(r, "work_due", autospec=True, return_value=(FRI, editions, "")), \
                patch.object(r, "nifty_log_ready", autospec=True, return_value=True), patch.object(sys, "argv", ["x"]):
            return r.main()

    def ended(self):
        r.EVENING_LOG.write_text("2027-01-01 17:00:35 - [END] All 5 PM evening tasks triggered\n")

    def test_both_reports_ok_are_remembered(self):
        self.ended()
        self.script(f"pathlib.Path({str(self.d)!r}, f'{{day}}_{{e}}.html').write_text('x')")
        self.assertEqual(self.main(["day", "week"]), 0)
        self.assertEqual(set(r.load_state()["2027-01-01"]), {"day", "week"})
        self.assertIn("all OK", self.text())

    def test_a_crash_is_reported_and_the_other_report_still_runs(self):
        self.ended()
        self.script(f"if e == 'day': raise RuntimeError('sheet 429')\npathlib.Path({str(self.d)!r}, f'{{day}}_{{e}}.html').write_text('x')")
        self.assertEqual(self.main(["day", "week"]), 1)
        self.assertEqual(set(r.load_state()["2027-01-01"]), {"week"})
        self.assertIn("sheet 429", self.text())
        self.assertIn("END 01-01-2027: FAILED day", self.text())

    def test_good_exit_without_a_new_page_is_a_failure(self):
        self.script("pass")
        self.assertEqual(r.make(FRI, "day"), "FAILED day")

    def test_a_hanging_report_is_stopped(self):
        self.script("time.sleep(60)")
        with patch.dict(r.TIME_LIMIT_SECONDS, day=1):
            self.assertEqual(r.make(FRI, "day"), "FAILED day")
        self.assertIn("time limit", self.text())

    def test_report_starts_in_a_folder_it_can_write_to(self):
        """launchd starts in "/": on 01-01-2027 Index Sell and Weekly could not create app.log there."""
        self.script(f"open('app.log', 'a').close()\npathlib.Path({str(self.d)!r}, f'{{day}}_{{e}}.html').write_text('x')")
        old = r.os.getcwd()
        self.addCleanup(r.os.chdir, old)
        r.os.chdir("/")
        self.assertEqual(r.make(FRI, "day"), "")
        self.assertTrue((self.d / "app.log").exists())

    def test_a_failed_backtest_is_not_complete_and_not_remembered(self):
        self.ended()
        r.LOG_FILE.write_text("19:00:00 [BT] Nifty: FAILED rc=1 (an older run)\n")
        self.script("if e == 'day':\n    for b in ('Index Sell', 'Weekly', 'Weekly'): print(f'19:03:55 [BT] {b}: FAILED rc=1 (see x.log)')\n"
                    f"pathlib.Path({str(self.d)!r}, f'{{day}}_{{e}}.html').write_text('x')")
        self.assertEqual(self.main(["day", "week"]), 1)
        self.assertIn("END 01-01-2027: NOT COMPLETE day (Index Sell, Weekly)\n", self.text())
        self.assertEqual(set(r.load_state()["2027-01-01"]), {"week"})

    def test_failure_text_is_the_one_the_report_writes(self):
        from report_lib import backtest_runner as br
        lines = []
        with patch.object(br.subprocess, "run", autospec=True, return_value=r.subprocess.CompletedProcess([], 1)):
            br.launch({"key": "sell_index", "name": "Index Sell"}, FRI, FRI, self.d / "out", lines.append)
        self.assertEqual(r.BACKTEST_FAILED.findall("\n".join(lines)), ["Index Sell"])

    def test_evening_job_states(self):
        self.assertEqual(r.wait_for_evening_job(FRI), "missing")
        r.EVENING_LOG.write_text("2026-12-31 17:00:35 - [END] yesterday\n")
        self.assertEqual(r.wait_for_evening_job(FRI), "missing")
        self.ended()
        self.assertEqual(r.wait_for_evening_job(FRI), "ended")
        with patch.object(r, "evening_job_running", autospec=True, return_value=True):
            self.assertEqual(r.wait_for_evening_job(FRI), "running")

    def test_no_report_while_the_evening_job_is_busy(self):
        with patch.object(r, "wait_for_evening_job", autospec=True, return_value="running"), patch.object(r, "make", autospec=True) as make:
            self.assertEqual(self.main(["day"]), 1)
        make.assert_not_called()

    def test_reused_process_id_does_not_count(self):
        r.EVENING_PID_FILES[0].write_text(str(r.os.getpid()))
        self.assertFalse(r.evening_job_running())

    def nifty(self, content, code=0):
        """One fetch answered by a fake rsync that writes `content`."""
        def rsync(cmd, **_k):
            if content is not None:
                Path(cmd[-1]).write_text(content)
            return r.subprocess.CompletedProcess(cmd, code, "", "refused")
        with patch.object(r.subprocess, "run", autospec=True, side_effect=rsync) as run:
            return r.nifty_log_ready(FRI), run.call_count

    def test_nifty_log(self):
        name = self.d / "app_01Jan27.log"
        self.assertEqual(self.nifty(None, 23), (False, 1))
        self.assertEqual(self.nifty("2027-01-04 06:23:00 - INFO\n"), (False, 1))          # emptied since: another day
        self.assertFalse(name.exists())
        self.assertEqual(self.nifty("2027-01-01 09:15:00 - INFO\n"), (True, 1))
        r.os.utime(name, (at(FRI, "17:01").timestamp(),) * 2)
        self.assertEqual(self.nifty(None), (True, 0))                                     # complete copy: no fetch
        r.os.utime(name, (at(FRI, "12:00").timestamp(),) * 2)
        with patch.object(r.subprocess, "run", autospec=True, side_effect=r.subprocess.TimeoutExpired("rsync", 1)):
            self.assertFalse(r.nifty_log_ready(FRI))
        self.assertTrue(name.exists())
        self.assertEqual(list(self.d.glob("*.fetch")), [])

    def test_second_start_stops(self):
        with r.LOCK_FILE.open("w") as held:
            r.fcntl.flock(held, r.fcntl.LOCK_EX)
            self.assertEqual(self.main(["day"]), 0)
        self.assertIn("still running", self.text())


if __name__ == "__main__":
    unittest.main()
