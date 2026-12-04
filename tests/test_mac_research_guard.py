"""Bounded guard tests; no market data, memory stress, browser or live bot imports."""
import importlib.util
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

GUARD_PATH = Path(__file__).resolve().parents[1] / 'mac_research_guard.py'
SPEC = importlib.util.spec_from_file_location('mac_research_guard', GUARD_PATH)
GUARD = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = GUARD
SPEC.loader.exec_module(GUARD)
SAFE = GUARD.Metrics(12 * GUARD.GIB, 1, 0)
WAIT_SECONDS = 5


class PolicyTests(unittest.TestCase):
    def test_memory_cap_includes_equal_boundary(self):
        self.assertIsNotNone(GUARD.violation(SAFE, rss=GUARD.MAX_RSS))

    def test_low_headroom_alone_is_allowed(self):
        # Free-RAM floor removed 04-12-2026: low headroom at normal pressure no longer refuses.
        self.assertIsNone(GUARD.violation(GUARD.Metrics(3 * GUARD.GIB, 1, 0)))

    def test_warning_pressure_is_refused(self):
        self.assertIsNotNone(GUARD.violation(GUARD.Metrics(12 * GUARD.GIB, 2, 0)))

    def test_market_data_rebuild_is_recognized(self):
        row = dict(pid=os.getpid() + 100000, parent=0, group=-1, rss=0, state='S',
                   command='python3 /Users/vivek/Documents/nifty/market_data_bot/market_data_bot.py')
        self.assertEqual(GUARD.other_heavy_jobs([row]), [row['pid']])

    def test_interactive_chrome_is_not_a_research_job(self):
        row = dict(pid=os.getpid() + 100000, parent=0, group=-1, rss=0, state='S',
                   command='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
        self.assertEqual(GUARD.other_heavy_jobs([row]), [])

    def test_copilot_prebuild_directory_is_not_a_rebuild_job(self):
        row = dict(pid=os.getpid() + 100000, parent=0, group=-1, rss=0, state='S',
                   command='/Applications/Visual Studio Code.app/Contents/Resources/app/node_modules.asar.unpacked/@microsoft/copilot-sdk-darwin-arm64/prebuilds/darwin-arm64/copilot-runtime --headless --no-auto-update --log-level info --stdio --no-auto-login')
        self.assertEqual(GUARD.other_heavy_jobs([row]), [])

    def test_probe_exception_prevents_launch(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(GUARD, 'system_metrics', autospec=True, side_effect=TimeoutError('synthetic timeout')) as probe:
                with patch.object(GUARD.subprocess, 'Popen', autospec=True) as launch:
                    with self.assertRaises(TimeoutError):
                        GUARD.run_guard([sys.executable, '-c', 'pass'], Path(folder) / 'lock', probe=probe)
                    launch.assert_not_called()

    def test_existing_lock_blocks_second_owner(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'lock'
            with GUARD.ExclusiveLock(path):
                with self.assertRaises(BlockingIOError):
                    with GUARD.ExclusiveLock(path):
                        self.fail('A second owner acquired the lock')


class BoundedProcessTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        self.processes = []

    def tearDown(self):
        for process in self.processes:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=WAIT_SECONDS)
        # Any surviving guard-owned group is stopped, never a user process group.
        path = self.root / 'lock'
        if path.exists():
            metadata = json.loads(path.read_text() or '{}')
            if metadata.get('active'):
                GUARD.kill_job_group(metadata['group'])
        self.folder.cleanup()

    def start_manager(self, job, cap=None, failure=None):
        # Only this test injects healthy metrics, around tiny sleeping Python jobs.
        # Production CLI has no option to bypass pressure/headroom checks.
        source = (f'import sys\nsys.path.insert(0, {str(GUARD_PATH.parent)!r})\n'
                  'import mac_research_guard as g\nfrom pathlib import Path\n'
                  'def probe():\n'
                  f' ready = Path({str(self.root / "ready")!r}).exists()\n'
                  f' if ready and {failure!r} == "timeout": raise TimeoutError("injected probe timeout")\n'
                  f' if ready and {failure!r} == "pressure": return g.Metrics(12*g.GIB,2,0)\n'
                  f' if ready and {failure!r} == "swap": return g.Metrics(12*g.GIB,1,1024)\n'
                  ' return g.Metrics(12*g.GIB,1,0)\n'
                  f'g.run_guard({job!r}, lock_path={str(self.root / "lock")!r}, '
                  'probe=probe, '
                  f'max_rss={cap if cap is not None else 128 * 1024 ** 2})')
        process = subprocess.Popen([sys.executable, '-c', source], stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL)
        self.processes.append(process)
        return process

    def await_file(self, path):
        until = time.monotonic() + WAIT_SECONDS
        while time.monotonic() < until:
            if path.exists() and path.read_text():
                return path.read_text()
            time.sleep(0.05)
        self.fail(f'Test child did not become ready: {path}')

    def group_has_live_members(self, group):
        return any(row['group'] == group and 'Z' not in row['state'] for row in GUARD.process_snapshot())

    def await_group_stopped(self, group):
        until = time.monotonic() + WAIT_SECONDS
        while time.monotonic() < until:
            if not self.group_has_live_members(group):
                return
            time.sleep(0.05)
        self.fail('Guard-owned test group survived')

    def sleeping_job(self):
        ready = self.root / 'ready'
        code = ('import os,time,sys,subprocess; from pathlib import Path; '
                'child=subprocess.Popen([sys.executable,"-c","import time; time.sleep(30)"]); '
                f'Path({str(ready)!r}).write_text(str(os.getpid())); time.sleep(30)')
        return [sys.executable, '-c', code]

    def test_small_command_completes(self):
        manager = self.start_manager([sys.executable, '-c', 'pass'])
        self.assertEqual(manager.wait(timeout=WAIT_SECONDS), 0)

    def test_real_rss_limit_stops_small_job(self):
        manager = self.start_manager(self.sleeping_job(), cap=1)
        self.assertNotEqual(manager.wait(timeout=WAIT_SECONDS), 0)
        metadata = json.loads((self.root / 'lock').read_text())
        if metadata.get('group'):
            self.await_group_stopped(metadata['group'])

    def test_manager_death_stops_owned_group(self):
        manager = self.start_manager(self.sleeping_job())
        self.await_file(self.root / 'ready')
        metadata = json.loads((self.root / 'lock').read_text())
        manager.kill()
        manager.wait(timeout=WAIT_SECONDS)
        self.await_group_stopped(metadata['group'])

    def test_supervisor_death_stops_owned_job(self):
        manager = self.start_manager(self.sleeping_job())
        self.await_file(self.root / 'ready')
        metadata = json.loads((self.root / 'lock').read_text())
        os.kill(metadata['group'], signal.SIGKILL)
        self.assertNotEqual(manager.wait(timeout=WAIT_SECONDS), 0)
        self.await_group_stopped(metadata['group'])

    def test_second_manager_is_blocked_by_shared_lock(self):
        first = self.start_manager(self.sleeping_job())
        self.await_file(self.root / 'ready')
        second = self.start_manager([sys.executable, '-c', 'pass'])
        self.assertNotEqual(second.wait(timeout=WAIT_SECONDS), 0)
        self.assertIsNone(first.poll())

    def check_running_fault(self, failure):
        manager = self.start_manager(self.sleeping_job(), failure=failure)
        self.await_file(self.root / 'ready')
        metadata = json.loads((self.root / 'lock').read_text())
        self.assertNotEqual(manager.wait(timeout=WAIT_SECONDS), 0)
        self.await_group_stopped(metadata['group'])

    def test_measurement_failure_stops_running_job(self):
        self.check_running_fault('timeout')

    def test_pressure_warning_stops_running_job(self):
        self.check_running_fault('pressure')

    def test_swap_growth_stops_running_job(self):
        self.check_running_fault('swap')


if __name__ == '__main__':
    unittest.main()
