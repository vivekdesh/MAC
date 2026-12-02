PROJECT: ICICI_Direct — Cross-Bot Trade & Infra Audit
PATH: /Users/vivek/ICICI_Direct/
SCOPE: 9 VM-logged bots (+ dashboard & scheduled tasks), 2 days (<DATE_1>, <DATE_2> — default: last 2 trading days), read-only
DOMAIN: trading-bot / infrastructure

PRE-FLIGHT (per /Users/vivek/ICICI_Direct/AGENTS.md):
- Read /Users/vivek/ICICI_Direct/AGENTS.md and /Users/vivek/ICICI_Direct/memory/MEMORY.md
  (`## PENDING (check first)`, `## ALL BOTS`, and bot sections) before starting.
- In Antigravity: use built-in file/search tools (`read_file`, `list_dir`, `grep_search`)
  on /Users/vivek/ICICI_Direct/Google/ — never shell one-liners (`python3 -c`, etc.).
- Summarize large logs via search/line-ranges; do not dump full logs into context.

BOTS & LOG SOURCES (per Section 5 — logs from /Users/vivek/ICICI_Direct/Google/, never master code):
  - selling:         /Users/vivek/ICICI_Direct/Google/selling/
  - retire:          /Users/vivek/ICICI_Direct/Google/retire/
  - mod_rsi:         /Users/vivek/ICICI_Direct/Google/mod_rsi/
  - nifty:           /Users/vivek/ICICI_Direct/Google/nifty/
  - sell_index:      /Users/vivek/ICICI_Direct/Google/sell_index/
  - weekly:          /Users/vivek/ICICI_Direct/Google/weekly/
  - whatsapp:        /Users/vivek/ICICI_Direct/Google/whatsapp/
  - binance:         /Users/vivek/ICICI_Direct/Google/binance/
  - sensex:          /Users/vivek/ICICI_Direct/Google/sensex/ (quota/infra only — see Constraints)
  - Program_restart: /Users/vivek/ICICI_Direct/Google/Program_restart/ (VM restart/health logs)
  - dashboard:       Apps Script / Google Sheet UI (no /Users/vivek/ICICI_Direct/Google/dashboard/ log folder;
                     check only against sheet-related PENDING items if applicable)

AUDIT STEPS:
0. LOG FRESHNESS CHECK (run first):
   - Check latest file mtimes and log timestamps in each bot folder above for <DATE_1>, <DATE_2>.
   - If a bot lacks logs for a target date, mark it `STALE LOGS — needs <.d> sync` and do NOT
     report it as "no issues found".
1. TRADE WALKTHROUGH per bot (<DATE_1>, <DATE_2>; check `app.log`, `websocketLogs.log`, and relevant logs):
   - Entries, exits, SL placements/modifications, manual/EOD square-offs
   - Any INV-1..INV-4 violations (absence-as-evidence, unknown-status-as-healthy,
     confirmation spacing < cache TTL, unvalidated price)
2. ERRORS / EXCEPTIONS:
   - Tracebacks, unhandled exceptions, retries exhausted, `ERROR` / `CRITICAL` lines
3. API QUOTA & ACCOUNT-WISE STATISTICS:
   - Breeze account-wise stats: daily call count, limit, remaining, and % used per account & VM
     (note Vivek + Oracle2 `70867240` deliberate 4700/300 VM split per Section 8.6; also Oracle1, Suresh, Bandu if logged),
     plus any 429 / "Quota exceeded" hits and `/dev/shm` counter resets
   - FYERS (`whatsapp`/SILVERM, SILMIN): rate-limit hits
   - Google Sheets API: 429/500/502/503/504, quota-exceeded, retry/backoff success rate
     (judge against Section 7.1 60s stagger)
   - WebSocket pub/sub: subscribe refusals, "Subscribed" vs actual tick flow mismatches,
     WS-dead detection, reconnect storms
4. SESSION CODES & TOKEN ISSUES:
   - Breeze session token expiry, failed refresh, token mismatch across bots/VMs,
     `Could not ...` / auth-flag-stuck events, `sys.exit(1)` token-change reboots
   - FYERS auth/session refresh failures (`whatsapp`)
   - Spare account token sync (`Status_VM!G13` -> `credentials.nosync` & `index_temp.nosync` `spare_credentials.json`)
5. VM MEMORY & RESOURCE ISSUES:
   - OOM kills, memory/swap pressure, disk-full errors, `/dev/shm` issues, unexpected tmux/process
     crashes or restart loops across VMs (check bot logs + `/Users/vivek/ICICI_Direct/Google/Program_restart/`)
6. SCHEDULED DAILY TASKS STATUS (Morning 06:00 AM + Evening 05:00–06:00 PM):
   - 06:00 AM (`com.vivek.spare_token` / `/Users/vivek/ICICI_Direct/MAC/run_spare_token.sh`):
     `update_spare_credentials.py` run status & both `spare_credentials.json` copies updated
   - 05:00–06:00 PM (`com.vivek.evening_tasks` / `/Users/vivek/ICICI_Direct/MAC/run_evening_tasks.sh`):
     - 1-min spot/futures data download & local resampling (`md.nb` / `/Users/vivek/Documents/nifty/market_data_bot/market_data_bot.py`)
     - `fetchopt` (option quotes extraction, watchdog timeouts)
     - `md.bb_nb` (Binance market data)
     - `all.d` (`sync_master.sh all_d` VM log/code pull)
     - `extreme_break_whatif` daily run (`VALIDATION CLEAN` / errors), if applicable
7. PENDING MEMORY ITEMS (/Users/vivek/ICICI_Direct/memory/MEMORY.md):
   - Cross-check active `## PENDING` entries relevant to the bots/dates in scope against logs.
   - Classify each checked item as: `Verified & Ready to Close` | `Still Open (Unexercised)` |
     `Newly Broken / Regressed`.
8. BINANCE (paper bot):
   - Restart health, boot sequence, TF=120 config (since 30-11), max-on-roll, daily prune job status

OUTPUT FORMAT (per Section 6 — diagram first):
1. Summary table: Bot | Log Freshness | Errors | Quota Hits | INV-1..4 | Pending Status
2. Breeze Account-Wise Quota Table: Account / VM | Split / Limit | Calls Used | Remaining | 429s / Notes
3. Scheduled Tasks & VM Health Table: Task / VM | Schedule | Last Run Status | Session / Memory Issues
4. Per-bot findings table (only for bots with findings):
   Date | Time | Bot | Severity | Pattern | Log file + line ref
5. For any live-trading-impacting bug found: the 3-diagram treatment
   (A. Sequence of events, B. Built-in decision flow, C. Intended vs actual) + real-value table
6. `## PENDING` triage list (grouped by the 3 statuses above)
7. Plain `"No issues found"` list for clean bots (only if logs are fresh for both dates; no padding)

CONSTRAINTS:
- Read-only. No code changes, no VM commands, no deploys in this pass.
- Derived copies (`selling_1`, `vinay`, `algo_suresh`, `sensex_suresh`, `weekly suresh`):
  per Section 5.2, do NOT audit and do NOT list in tables or summaries (note only if a
  copy has genuinely diverged from its master in a way sync won't resolve).
- `sensex` / `sensex_suresh`: per /Users/vivek/ICICI_Direct/memory/feedback-sensex-out-of-radar-30-11.md,
  exclude `sensex`'s own errors from flagging (user request).
- Use real values/timestamps from logs only — no illustrative numbers.

VERIFICATION:
- Every finding must cite an exact log file path + line number/timestamp.
- Cross-reference /Users/vivek/ICICI_Direct/memory/MEMORY.md before declaring anything "new".

APPROVAL:
  This is read-only analysis — proceeding is itself the "safe inspection" allowed
  without prior approval per Section 0.3. Do NOT make any code/config changes
  or run VM restart commands without a separate explicit approval step.
