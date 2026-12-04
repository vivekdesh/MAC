"""Fail-closed macOS launcher for one foreground research job at a time.

Jobs must stay in the launcher's process group (no daemonizing or setsid).
The supervisor also watches the manager heartbeat, so either guard failing
stops the isolated job group. Limits are sampled, not a kernel RSS quota.
"""
import argparse
import fcntl
import json
import os
import re
import select
import signal
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

GIB = 1024 ** 3
MAX_RSS = 2 * GIB
MIN_AVAILABLE = 0   # free-RAM floor removed 04-12-2026 (user): macOS keeps ~6 GiB compressed, so 8 GiB blocked normal days; RSS cap, pressure and swap checks still enforce
INTERVAL = 0.5
HEARTBEAT_TIMEOUT = 2.0
COMMAND_TIMEOUT = 1.0
SWAP_CHECKS = 2
LOCK_PATH = Path('/Users/vivek/ICICI_Direct/.mac_research.lock')
SCRIPT_PATH = Path(__file__).resolve()
HEAVY_PATTERN = re.compile(
    r'backtest|run_replays\.py|fetch_option|fetch_sensex_option_history|market_data_bot\.py|'
    r'(?:^|[/\s_-])(?:rebuild|consolidat)[\w.-]*|silver_extension_grid|build_revamped_silver_excel|build_final_excel|'
    r'(?:soffice|Google Chrome).*--headless', re.I)
THREAD_VARS = ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
               'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'POLARS_MAX_THREADS',
               'ARROW_IO_THREADS')


class GuardError(RuntimeError):
    pass


@dataclass
class Metrics:
    available: int
    pressure: int
    swap_used: int


def read_command(arguments):
    return subprocess.check_output(arguments, text=True, timeout=COMMAND_TIMEOUT)


def system_metrics():
    pressure = int(read_command(['/usr/sbin/sysctl', '-n', 'kern.memorystatus_vm_pressure_level']).strip())
    memory = read_command(['/usr/bin/vm_stat'])
    page_size = int(re.search(r'page size of (\d+) bytes', memory).group(1))
    pages = {name: int(value) for name, value in re.findall(r'^(Pages [^:]+):\s+(\d+)\.', memory, re.M)}
    # Conservative reclaimable estimate; compressed memory and swap are excluded.
    available = sum(pages[name] for name in ('Pages free', 'Pages inactive', 'Pages speculative')) * page_size
    swap = read_command(['/usr/sbin/sysctl', '-n', 'vm.swapusage'])
    match = re.search(r'used\s*=\s*([\d.]+)([KMG])', swap)
    if match is None:
        raise GuardError('Cannot measure swap usage')
    swap_used = int(float(match.group(1)) * {'K':1024, 'M':1024 ** 2, 'G':GIB}[match.group(2)])
    return Metrics(available, pressure, swap_used)


def process_snapshot():
    output = read_command(['/bin/ps', '-axo', 'pid=,ppid=,pgid=,rss=,stat=,command='])
    rows = []
    for line in output.splitlines():
        values = line.strip().split(None, 5)
        if len(values) != 6:
            raise GuardError('Cannot parse process table')
        pid, parent, group, rss, state, command = values
        rows.append(dict(pid=int(pid), parent=int(parent), group=int(group),
                         rss=int(rss) * 1024, state=state, command=command))
    return rows


def violation(metrics, rss=0, max_rss=MAX_RSS, min_available=MIN_AVAILABLE):
    if metrics.pressure != 1:
        return f'macOS memory pressure {metrics.pressure}; normal level 1 required'
    if metrics.available < min_available:
        return f'Available RAM {metrics.available / GIB:.2f} GiB; {min_available / GIB:.2f} GiB required'
    if rss >= max_rss:
        return f'Job-group RSS {rss / GIB:.3f} GiB reached limit {max_rss / GIB:.3f} GiB'
    return None


def other_heavy_jobs(rows, owned_group=None):
    parents = {row['pid']:row['parent'] for row in rows}
    ancestors, current = set(), os.getpid()
    while current and current not in ancestors:
        ancestors.add(current)
        current = parents.get(current, 0)
    return [row['pid'] for row in rows if row['pid'] not in ancestors
            and row['group'] != owned_group and 'Z' not in row['state']
            and HEAVY_PATTERN.search(row['command'])]


def group_exists(group):
    try:
        os.killpg(group, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


class ExclusiveLock:
    def __init__(self, path=LOCK_PATH):
        self.path, self.file = Path(path), None

    def __enter__(self):
        self.file = self.path.open('a+')
        os.fchmod(self.file.fileno(), 0o600)
        try:
            fcntl.flock(self.file, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.file.seek(0)
            text = self.file.read()
            previous = json.loads(text) if text else {}
            if previous.get('active') and group_exists(int(previous['group'])):
                raise GuardError('An earlier research process group is still present')
            return self
        except BaseException:
            self.file.close()
            raise

    def write(self, value):
        self.file.seek(0)
        self.file.truncate()
        json.dump(value, self.file)
        self.file.flush()
        os.fsync(self.file.fileno())

    def __exit__(self, *_args):
        self.file.close()


def kill_job_group(group):
    if group == os.getpgrp():
        raise GuardError('Refusing to signal the caller process group')
    try:
        os.killpg(group, signal.SIGKILL)
    except ProcessLookupError:
        pass
    except PermissionError:
        if any(row['group'] == group and 'Z' not in row['state'] for row in process_snapshot()):
            raise


def supervisor(control_fd, status_fd, lock_fd, command):
    # lock_fd intentionally remains open until this supervisor is killed.
    os.fstat(lock_fd)
    os.nice(10)
    group = os.getpgrp()
    if group != os.getpid():
        raise GuardError('Supervisor does not own an isolated process group')
    job, last_heartbeat, completed = None, time.monotonic(), False
    try:
        while True:
            ready, _, _ = select.select([control_fd], [], [], INTERVAL)
            if ready:
                message = os.read(control_fd, 4096)
                if not message:
                    break
                last_heartbeat = time.monotonic()
                if job is None and b'G' in message:
                    env = dict(os.environ, **{key:'1' for key in THREAD_VARS})
                    job = subprocess.Popen(command, env=env, close_fds=True)
                    os.write(status_fd, (json.dumps({'started':job.pid}) + '\n').encode())
            if time.monotonic() - last_heartbeat >= HEARTBEAT_TIMEOUT:
                break
            if job is not None and not completed and job.poll() is not None:
                os.write(status_fd, (json.dumps({'exit':job.returncode}) + '\n').encode())
                completed = True
    finally:
        # All supported descendants inherit this private group. No user app is signalled.
        os.killpg(group, signal.SIGKILL)


def run_guard(command, lock_path=LOCK_PATH, probe=system_metrics,
              snapshot=process_snapshot, max_rss=MAX_RSS, min_available=MIN_AVAILABLE):
    with ExclusiveLock(lock_path) as lock:
        initial = probe()
        reason = violation(initial, max_rss=max_rss, min_available=min_available)
        if reason:
            raise GuardError(reason)
        if other_heavy_jobs(snapshot()):
            raise GuardError('Another heavy research process is present')
        control_r, control_w = os.pipe()
        status_r, status_w = os.pipe()
        worker = None
        handlers = {}

        def interrupted(signum, _frame):
            raise GuardError(f'Guard interrupted by signal {signum}')

        try:
            for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
                handlers[signum] = signal.signal(signum, interrupted)
            worker = subprocess.Popen(
                [sys.executable, str(SCRIPT_PATH), '--supervisor', str(control_r), str(status_w),
                 str(lock.file.fileno()), '--', *command],
                start_new_session=True, pass_fds=(control_r, status_w, lock.file.fileno()))
            os.close(control_r)
            os.close(status_w)
            control_r = status_w = None
            lock.write({'active':True, 'manager':os.getpid(), 'group':worker.pid})
            os.write(control_w, b'G')
            buffer, swap_checks, peak_rss, result = b'', 0, 0, None
            while True:
                metrics = probe()
                rows = snapshot()
                own = [row for row in rows if row['group'] == worker.pid]
                rss = sum(row['rss'] for row in own)
                peak_rss = max(peak_rss, rss)
                reason = violation(metrics, rss, max_rss, min_available)
                swap_checks = swap_checks + 1 if metrics.swap_used > initial.swap_used else 0
                if swap_checks >= SWAP_CHECKS:
                    reason = 'Sustained swap growth since research launch'
                if other_heavy_jobs(rows, worker.pid):
                    reason = 'Another heavy research job appeared'
                if reason:
                    raise GuardError(reason)
                if select.select([status_r], [], [], 0)[0]:
                    buffer += os.read(status_r, 4096)
                    while b'\n' in buffer:
                        line, buffer = buffer.split(b'\n', 1)
                        event = json.loads(line)
                        if 'exit' in event:
                            result = event['exit']
                if result is not None:
                    return dict(exit_code=result, peak_group_rss=peak_rss)
                if worker.poll() is not None:
                    raise GuardError('Supervisor exited unexpectedly; stopping the job')
                os.write(control_w, b'H')
                time.sleep(INTERVAL)
        finally:
            if worker is not None:
                kill_job_group(worker.pid)
                worker.wait(timeout=HEARTBEAT_TIMEOUT)
                # Keep the active record if any descendant is still present.
                if not group_exists(worker.pid):
                    lock.write({'active':False})
            for fd in (control_r, control_w, status_r, status_w):
                if fd is not None:
                    os.close(fd)
            for signum, handler in handlers.items():
                signal.signal(signum, handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--supervisor', nargs=3, type=int, help=argparse.SUPPRESS)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    if args.supervisor is not None:
        supervisor(*args.supervisor, command)
        return
    try:
        if args.check:
            metrics = system_metrics()
            reason = violation(metrics)
            if reason is None:
                with ExclusiveLock():
                    if other_heavy_jobs(process_snapshot()):
                        reason = 'Another heavy research process is present'
            print(json.dumps(dict(allowed=reason is None, reason=reason,
                                  available_gib=metrics.available / GIB, pressure=metrics.pressure)))
            raise SystemExit(0 if reason is None else 2)
        if not command:
            parser.error('Supply --check or a foreground command after --')
        result = run_guard(command)
        print(json.dumps(result))
        raise SystemExit(result['exit_code'])
    except (GuardError, OSError, ValueError, subprocess.SubprocessError) as error:
        print(f'RESEARCH BLOCKED/STOPPED: {error}', file=sys.stderr)
        raise SystemExit(2) from error


if __name__ == '__main__':
    main()
