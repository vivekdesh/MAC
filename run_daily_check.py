#!/usr/bin/env python3
"""19:00 on trading days: the one-page daily check, and the full rpt after the week's last trading day.

Started by launchd (com.vivek.daily_check). Reads and reports only: no order, no setting, no message, no commit.
Which day: the last completed trading day (the report's own rule), so a holiday or a second start finds the work done and
stops. After a start that was missed (Mac asleep) launchd starts it on wake, and that day is still reported.

    python3 /Users/vivek/ICICI_Direct/MAC/run_daily_check.py --plan     # say what it would do now, run nothing
"""
import argparse
import datetime as dt
import fcntl
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("/Users/vivek/ICICI_Direct")
DASHBOARD = ROOT / "Results/dashboard"
sys.path.insert(0, str(DASHBOARD))
from report_lib import config, cutoff as co  # noqa: E402

REPORT = DASHBOARD / "build_bot_report.py"
LOG_FILE = ROOT / "logs/daily_check.log"
STATE_FILE = ROOT / "logs/daily_check_state.json"
LOCK_FILE = ROOT / "logs/daily_check.lock"
EVENING_PID_FILES = [ROOT / "logs/market_data_bot.pid", ROOT / "logs/binance_market_data_bot.pid"]
EVENING_SCRIPT, EVENING_LOG = "run_evening_tasks.sh", ROOT / "logs/daily_evening_tasks.log"
NIFTY_LOG_DIR = ROOT / "Google/nifty"
NIFTY_LOG_REMOTE = "deshpande_vivek@34.26.75.26:/home/deshpande_vivek/nifty/app.log"
SSH = f"ssh -i {Path.home()}/.ssh/gcp_key -o BatchMode=yes -o ConnectTimeout=15"
# WHY: a heavy job must not run beside the live market (late wake-up in the morning)
MARKET_HOURS = (dt.time(8, 45), dt.time(15, 45))
EVENING_WAIT_SECONDS = 30 * 60
WAIT_STEP_SECONDS = 20
DOWNLOAD_TIMEOUT_SECONDS = 180
TIME_LIMIT_SECONDS = {"day": 45 * 60, "week": 90 * 60}
STATE_DAYS_KEPT = 60
BACKTEST_FAILED = re.compile(r"\[BT\] (.+?): FAILED rc=")      # the line of report_lib/backtest_runner.launch()


def log(text):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a") as fh:
        fh.write(f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} - {text}\n")


def load_state():
    try:
        return json.loads(STATE_FILE.read_text())
    except (FileNotFoundError, ValueError):
        return {}


def save_done(day, edition):
    state = load_state()
    state.setdefault(day.isoformat(), {})[edition] = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S}"
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(dict(sorted(state.items())[-STATE_DAYS_KEPT:]), indent=1))
    tmp.replace(STATE_FILE)


def last_day_of_week(day, holidays):
    """True when the next trading day falls in another week (a Thursday before a Friday holiday counts)."""
    nxt = day + dt.timedelta(days=1)
    while not co.is_trading_day(nxt, holidays):
        nxt += dt.timedelta(days=1)
    return nxt.isocalendar()[:2] != day.isocalendar()[:2]


def work_due(now, holidays, state):
    """(day, editions still to make, reason when there are none)."""
    day = co.report_cutoff(now, holidays)
    if co.is_trading_day(now.date(), holidays) and MARKET_HOURS[0] <= now.time() < MARKET_HOURS[1]:
        return day, [], "market hours: nothing heavy runs now"
    wanted = ["day"] + (["week"] if last_day_of_week(day, holidays) else [])
    left = [e for e in wanted if e not in state.get(day.isoformat(), {})]
    return day, left, "" if left else "already done"


def evening_job_running():
    """True while the 17:00 script or a price bot it started is alive. A reused process id of another program does not count."""
    if subprocess.run(["/usr/bin/pgrep", "-f", EVENING_SCRIPT], capture_output=True).returncode == 0:
        return True
    for pid_file in EVENING_PID_FILES:
        try:
            pid = int(pid_file.read_text().strip())
        except (FileNotFoundError, ValueError):
            continue
        if "market_data_bot" in subprocess.run(["/bin/ps", "-p", str(pid), "-o", "command="], capture_output=True, text=True).stdout:
            return True
    return False


def evening_job_ended(day):
    """Its log has an [END] line from `day` after the close, or later."""
    try:
        lines = EVENING_LOG.read_text(errors="replace").splitlines()
    except FileNotFoundError:
        return False
    close = f"{dt.datetime.combine(day, MARKET_HOURS[1]):%Y-%m-%d %H:%M:%S}"
    return any("[END]" in x and x[:19] >= close for x in lines)


def wait_for_evening_job(day):
    """The 17:00 job writes the price files the report reads: never read them half written.

    WHY the log line too: after a late wake-up both timers fire together, and for some minutes the 17:00 job has no price bot yet.
    Returns "ended", "missing" (it never ran; the report downloads prices itself) or "running" (still busy at the limit).
    """
    end = time.monotonic() + EVENING_WAIT_SECONDS
    while True:
        busy = evening_job_running()
        if not busy and evening_job_ended(day):
            return "ended"
        if time.monotonic() >= end:
            return "running" if busy else "missing"
        time.sleep(WAIT_STEP_SECONDS)


def nifty_log_ready(day):
    """The day's Nifty log is on the Mac; fetched when it is not. Read-only on the server.

    WHY the date check: the server keeps one app.log and empties it every morning, so after a late start it may hold another day.
    """
    local = NIFTY_LOG_DIR / f"app_{day:%d%b%y}.log"
    complete = dt.datetime.combine(day, MARKET_HOURS[1]).timestamp()
    if local.exists() and local.stat().st_mtime >= complete:
        return True
    log(f"Nifty log {local.name} missing or from before the close: fetching it")
    fresh = local.with_suffix(".fetch")
    try:
        r = subprocess.run(["/usr/bin/rsync", "-az", "-e", SSH, NIFTY_LOG_REMOTE, str(fresh)],
                           timeout=DOWNLOAD_TIMEOUT_SECONDS, capture_output=True, text=True)
        if r.returncode != 0 or not fresh.exists():
            log(f"Nifty log not fetched: {(r.stderr or '').strip()[-200:]}")
            return False
        with fresh.open(errors="replace") as fh:
            if not any(line.startswith(day.isoformat()) for line in fh):
                log("Nifty log on the server is from another day")
                return False
        fresh.replace(local)
        return True
    except subprocess.TimeoutExpired:
        log("Nifty log not fetched: time limit")
        return False
    finally:
        fresh.unlink(missing_ok=True)


def page_path(day, edition):
    return config.REPORTS_DIR / str(day.year) / f"{day.isoformat()}_{edition}.html"


def failed_backtests(log_start):
    """Bots whose backtest failed, from the log text after byte `log_start`. The report ends well and writes its page without them."""
    with LOG_FILE.open("rb") as fh:
        fh.seek(log_start)
        return list(dict.fromkeys(BACKTEST_FAILED.findall(fh.read().decode(errors="replace"))))


def make(day, edition):
    """Run one report. Returns "" when it ended well, wrote a new page and every backtest ran; else the problem for the END line."""
    page, started = page_path(day, edition), time.time()
    log(f"[{edition}] started for {day:%d-%m-%Y}")
    log_start = LOG_FILE.stat().st_size
    with LOG_FILE.open("a") as out:
        p = subprocess.Popen(["/usr/bin/nice", "-n", "15", sys.executable, "-W", "ignore", str(REPORT), "--edition", edition,
                              "--asof", day.isoformat()], stdout=out, stderr=subprocess.STDOUT, start_new_session=True,
                             # WHY: launchd starts in "/", where the bots' own logging cannot create its app.log
                             cwd=LOG_FILE.parent)
        try:
            code = p.wait(timeout=TIME_LIMIT_SECONDS[edition])
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGTERM)                       # only the report started here and its own children
            try:
                p.wait(timeout=30)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
            code = "time limit"
    fresh = page.exists() and page.stat().st_mtime >= started - 1
    minutes = (time.time() - started) / 60
    if code == 0 and fresh:
        failed = ", ".join(failed_backtests(log_start))
        if failed:
            log(f"[{edition}] NOT COMPLETE after {minutes:.1f} min, backtest failed for {failed}: {page}")
            return f"NOT COMPLETE {edition} ({failed})"
        log(f"[{edition}] OK in {minutes:.1f} min: {page}")
        return ""
    log(f"[{edition}] FAILED after {minutes:.1f} min (exit {code}, new page {'yes' if fresh else 'no'}). Lines above say why.")
    return f"FAILED {edition}"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plan", action="store_true", help="say what would run now and stop")
    a = ap.parse_args()
    day, editions, reason = work_due(dt.datetime.now(), co.load_holidays(), load_state())
    if a.plan:
        print(f"{day:%d-%m-%Y}: {' + '.join(editions) or 'nothing'}{' (' + reason + ')' if reason else ''}")
        return 0
    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOCK_FILE.open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            log("Another daily check is still running: stopped")
            return 0
        if not editions:
            log(f"Nothing to do for {day:%d-%m-%Y}: {reason}")
            return 0
        log(f"START {day:%d-%m-%Y}: {' + '.join(editions)}")
        evening = wait_for_evening_job(day)
        if evening == "missing":
            log("WARNING: the 17:00 download job did not run; the report downloads the prices it needs")
        if evening == "running":
            log(f"FAILED: the 17:00 download job still runs after {EVENING_WAIT_SECONDS // 60} min; no report made")
            return 1
        if not nifty_log_ready(day):
            log("WARNING: no complete Nifty log; the page will show Nifty as NOT CHECKED")
        bad = []
        for edition in editions:
            problem = make(day, edition)
            if problem:
                bad.append(problem)
            else:
                save_done(day, edition)
        log(f"END {day:%d-%m-%Y}: {', '.join(bad) or 'all OK'}")
        return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
