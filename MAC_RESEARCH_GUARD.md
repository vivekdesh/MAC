# Mac research resource guard

Launcher: `/Users/vivek/ICICI_Direct/MAC/mac_research_guard.py`.
Policy: Section 0.6 of `/Users/vivek/ICICI_Direct/AGENTS.md`.

```text
Shared lock -> resource preflight -> isolated job group
                                      |
                              sampled RSS + pressure
                                      |
                         limit / probe failure -> kill job
```

| Setting | Default |
|---|---|
| Heavy research jobs | One across guarded launches |
| Aggregate job-group RSS | Stop at 2 GiB |
| Available RAM | At least 8 GiB; free + inactive + speculative pages, excluding swap/compressor |
| macOS pressure | Normal, level 1 |
| Monitor interval | 0.5 seconds |
| Supervisor heartbeat timeout | 2 seconds |
| Swap growth | Stop after two consecutive checks above launch baseline |
| Job priority / compute workers | Nice +10; single-worker/thread environment |
| Global lock | `/Users/vivek/ICICI_Direct/.mac_research.lock` |

Read-only preflight, without loading research data:

```sh
python3 /Users/vivek/ICICI_Direct/MAC/mac_research_guard.py --check
```

After explicit approval of a particular local workload's runtime/memory estimate,
launch a trusted foreground command through the guard:

```sh
python3 /Users/vivek/ICICI_Direct/MAC/mac_research_guard.py -- python3 /absolute/path/to/approved_research_script.py
```

The manager checks memory and the process table. A separate low-priority
supervisor owns a private process group and watches the manager heartbeat. The
supervisor kills its own group if the heartbeat stops or its pipe closes; the
manager kills that group on resource/probe failure or supervisor death. The lock
stays inherited by the supervisor if the manager dies. Active stale groups block
another launch. No Chrome, Codex, live bot or unrelated user group is targeted.

Limits are sampled, not a kernel-enforced instantaneous RSS quota. Jobs must not
daemonize, detach, call setsid or create new process groups; all supported child
processes must inherit the supervisor's group. Jobs must explicitly configure
their own compute pools to one thread where environment variables are insufficient.
The SilverM grid must use one foreground worker and no subprocess pool.

The guard does not intercept direct script launches, existing launch agents or
unrecognized external workloads. Every agent must use this launcher. It also
refuses recognizable existing backtests/rebuilds and aborts its own job if another
recognizable heavy job appears. Memory pressure monitoring remains active.

No real research workload is used to test protection. Tests use bounded sleeping
Python children and synthetic metric faults; they do not allocate toward the 2 GiB
limit, load market data, open browsers, contact brokers or change system settings.

```sh
python3 -m unittest discover -s /Users/vivek/ICICI_Direct/MAC/tests -p 'test_mac_research_guard.py' -v
```
