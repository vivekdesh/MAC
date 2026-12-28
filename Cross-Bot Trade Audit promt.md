PROJECT: ICICI_Direct — Cross-Bot Trade & Infra Audit
PATH: /Users/vivek/ICICI_Direct/
SCOPE: 10 VM-logged bots (+ dashboard & scheduled tasks), <DATE_1>, <DATE_2> (default: last 2 completed trading sessions; Binance: last 2 completed calendar days), read-only
DOMAIN: trading-bot / infrastructure

PRE-FLIGHT (per /Users/vivek/ICICI_Direct/AGENTS.md):
- Read /Users/vivek/ICICI_Direct/AGENTS.md and /Users/vivek/ICICI_Direct/memory/MEMORY.md
  (`## PENDING (check first)`, `## ALL BOTS`, and bot sections) before starting.
- In Antigravity: use built-in file/search tools (`view_file`, `list_dir`, `grep_search`)
  on /Users/vivek/ICICI_Direct/Google/ — never shell one-liners (`python3 -c`, etc.).
- Summarize large logs via search/line-ranges; do not dump full logs into context.

DATE & SCOPE RESOLUTION:
- Before auditing, state the target date(s) or explicit `<START_DATE> -> <END_DATE>` range in Asia/Kolkata.
- If a date range is given (e.g., `01-12 to 07-12` or `last 5 days`), audit all trading sessions in that
  range (note any days where local `Google/<bot>/app_DDMonYY.log` is missing, and use Google Sheet `Results` /
  `All_Trades_Feed` read-only if needed for multi-day trade history).
- If dates are omitted, use the last two completed trading sessions for the
  relevant exchange; verify the calendar from available authoritative evidence.
  Treat Binance separately because it trades every calendar day.
- Do not treat today's unfinished session as complete. If the calendar cannot
  be verified, state the uncertainty rather than silently assuming weekdays.
- Use the listed bot scope; do not discover and add unrelated projects.
- Treat schedules, limits, configurations, and memory entries as expectations
  to verify, not proof of current behavior.

EVIDENCE & COVERAGE:
- For each bot/date, record the absolute source path, earliest/latest in-scope
  event timestamps, relevant gaps, and available rotation/archive files.
- File mtime indicates copy activity, not trading-session coverage.
- Classify coverage as COMPLETE, PARTIAL, MISSING, or STALE. Explain the basis:
  COMPLETE = evidence covers the expected operating window without material gaps;
  PARTIAL = some target-date evidence exists but material gaps remain;
  MISSING = no target-date evidence is available;
  STALE = the available copy ends before the target window.
  If both MISSING and STALE apply, record MISSING for the date and STALE for the copy.
- A missing date is an evidence gap; do not assume a sync can recover it.
- Local downloaded logs establish historical observations only. Current VM
  health, deployment identity, live positions, and live sheet state remain
  UNVERIFIED unless directly supported by evidence available in this pass.
- Logs establish what was recorded. For a suspected logic defect, inspect
  the relevant master source under /Users/vivek/ICICI_Direct/ and cite its
  absolute path and line numbers. Never review downloaded .py copies as master.
- Current master behavior does not prove which version ran during the incident.
- Separate CONFIRMED findings, SUSPECTED findings, EXPECTED behavior, and
  INSUFFICIENT EVIDENCE. Absence of a log message is not proof of success.

COUNTERS & RECONCILIATION:
- Identify account/VM scope, counter timestamp, reset boundaries, and whether
  counts are cumulative snapshots or individual events.
- Never sum cumulative snapshots, duplicate log copies, or overlapping sources.
- Compute remaining and percentage used only when counter and limit share
  the same scope and period. Otherwise show N/A with the reason.
- Do not infer a full-day total from the last observed counter.
- For retry recovery rates, state numerator, denominator, and how attempts
  were matched. If recovery cannot be linked, report counts and unknown outcomes.
- Reconstruct each observable trade lifecycle, including carried-in positions,
  partial fills, protection, exits, and unresolved states. Preserve unknowns.
- Deduplicate repeated symptoms into one incident; retain occurrence counts.

BOTS & LOG SOURCES (per Section 5 — logs from /Users/vivek/ICICI_Direct/Google/, never master code):
  - selling:         /Users/vivek/ICICI_Direct/Google/selling/
  - retire:          /Users/vivek/ICICI_Direct/Google/retire/
  - mod_rsi:         /Users/vivek/ICICI_Direct/Google/mod_rsi/
  - nifty:           /Users/vivek/ICICI_Direct/Google/nifty/
  - sell_index:      /Users/vivek/ICICI_Direct/Google/sell_index/
  - weekly:          /Users/vivek/ICICI_Direct/Google/weekly/
  - whatsapp:        /Users/vivek/ICICI_Direct/Google/whatsapp/
  - straddle:        /Users/vivek/ICICI_Direct/Google/whatsapp/ (own Oracle2 tmux session
                     `straddle`, own log `straddle_DDMonYY.log`; LIVE money, separate from
                     whatsapp/SILVERM. Master code: /Users/vivek/ICICI_Direct/whatsapp/straddle_live.py
                     + straddle_sheet.py. Backtester + research: /Users/vivek/ICICI_Direct/Straddle/)
  - binance:         /Users/vivek/ICICI_Direct/Google/binance/
  - sensex:          /Users/vivek/ICICI_Direct/Google/sensex/ (quota/infra only — see Constraints)
  - Program_restart: /Users/vivek/ICICI_Direct/Google/Program_restart/ (VM restart/health logs)
  - dashboard:       Apps Script / Google Sheet UI (no /Users/vivek/ICICI_Direct/Google/dashboard/ log folder;
                     check only against sheet-related PENDING items if applicable)

NIFTY COMPASS 31 FORWARD REVIEW (user approved 04-12-2026):
- Review window: 04-12-2026 through 25-12-2026; interim review 18-12-2026.
- Keep live Nifty and all other bots/settings unchanged. Candidate: fresh-entry-only
  completed normal 5-minute spot EMA31 / ATR14 x1.5 gate; live signal remains 10 minutes.
- During each daily audit, compare baseline and candidate full trade paths using
  available completed-session data, OPT5TO1 option prices only, identical quantity,
  costs and slippage. Do not infer candidate P&L by merely deleting live trades.
- Record each rejected BUY/SELL signal, decision time, completed candle time,
  EMA31, ATR14, directional extension, reason, and subsequent baseline/candidate
  trades. Deduplicate signals across overlapping audit dates.
- Report daily and cumulative net P&L, candidate-minus-baseline, avoided losses,
  missed profits, trades, maximum trade-equity drawdown and data coverage. Show
  floating drawdown separately when supported; mark unavailable values UNVERIFIED.
- If the read-only audit cannot reconstruct both paths, report the gap and propose
  a separate sequential research replay; do not launch jobs or change live behavior.
- At 2-3 weeks review evidence, costs, missed winners and sample size. Retain the
  adverse 2024 result as a limitation; short-window profit alone is not validation.
  Any deployment requires a fresh explicit user approval; never auto-enable.
- Candidate references:
  /Users/vivek/ICICI_Direct/Results/nifty/NIFTY_SENSEX_WEEKLY_PNL_2024-2026.xlsx
  /Users/vivek/ICICI_Direct/Results/Monthly_Income_Blueprint_All_Engines_Jan2025_Nov2026_best4.xlsx
  /Users/vivek/ICICI_Direct/Results/research_grids/2026-12-04/nifty_best4/

LIVE vs BACKTEST DRIFT — SLIPPAGE & UNKNOWN FACTORS (user request 06-12-2026, all bots):
- Goal: as live days accumulate, measure per bot how far live fills and P&L drift from the
  backtester, so the research slippage assumption (0.50 pt/leg) is checked by evidence.
- Baseline (mod_rsi, user study, 02-11 → 03-12-2026, 35 trades with 1-min data):
  median 0.56 pt/leg, mean 0.71 pt/leg; entries ~0.01-0.11, exits 0.33 median / 1.18 mean.
  Source: /Users/vivek/ICICI_Direct/Results/mod_rsi/archive_winners_v1_v2/nov01_dec03_live_vs_bt_slippage.csv
  Memory: /Users/vivek/ICICI_Direct/memory/live-vs-backtest-slippage-tracking-06-12.md
- Method (read-only): for every live option trade, slippage = live fill vs the OPT5TO1 1-min
  candle close before the fill (entry: live − close; exit: close − live; positive = cost).
  Use the central parquet under /Users/vivek/Documents/nifty/data/index_options/. A trade
  without that contract's candles is UNPRICED — count it, never estimate it.
- Proactive pricing & EOD pipeline (never build a separate system or extra Excel/Sheet tabs):
  - Mid-day (live session before 15:45 IST): for already-closed trades, fetch 1-min spot/VIX +
    5-min option candles in memory using ONLY `/Users/vivek/Documents/nifty/data/index_temp.nosync/spare_credentials.json`
    (never touch live VM sessions or master parquets) and run `derive_1min_ohlc()` (`/Users/vivek/ICICI_Direct/weekly/option_1min_model.py`)
    to compute exact `OPT5TO1` slippage + `0.50 pt/leg` fill benchmark.
  - After 15:45 IST or for a completed date range (`<START_DATE> -> <END_DATE>`): run the existing 4-step
    pipeline (with 3x retry on fetch): (1) `md.yb` (1-min spot/futures/VIX), (2) run the live-rules backtesters (`best12` basis) with
    `--start <START_DATE> --end <END_DATE>` to generate missing `needs.csv`, (3) `python3 /Users/vivek/ICICI_Direct/weekly/fetch_option_contract_days.py <needs.csv> --creds spare [--symbol sensex]`,
    (4) re-run the same backtesters for full Live vs Backtest + `OPT5TO1` slippage across the entire range.
- Reference blueprint for quantities, charges, and engine benchmarks (built on the R0-R3 per-date cut):
  `/Users/vivek/ICICI_Direct/Results/Monthly_Income_Blueprint_All_Engines_Jan2025_Nov2026_best12.xlsx`
  (Rs 86,91,800 for Jan 2025 - Nov 2026: completed option prices, 0.50 pt per fill in every option bot, SENSEX weekly ratio 0.5.
  Best1 to Best11 are history: never quote them as current. Rule: /Users/vivek/ICICI_Direct/memory/use-best12-everywhere-10-12.md)
- PRICE CHECK (10-12-2026): every backtester prints `PRICE CHECK <bot>: OK` or `NOT RELIABLE` (more than 1% of entries, in total or in
  any year, met a missing option price) and stores `price_check` in summary.json. If NOT RELIABLE, report it as finding
  `BACKTEST_PRICE_GAP` with the affected count and ASK THE USER before using its figures. On a short date range one or two gaps
  already pass 1%: give the count, not only the percentage.
- Backtester per bot (existing outputs only; never re-run inside this audit):
  selling   /Users/vivek/ICICI_Direct/Results/scripts/selling_backtest.py
  retire    /Users/vivek/ICICI_Direct/Results/scripts/retire_backtest.py
  nifty     /Users/vivek/ICICI_Direct/Results/scripts/nifty_backtest.py
  sell_index /Users/vivek/ICICI_Direct/Results/scripts/sell_index_backtest.py
  mod_rsi   /Users/vivek/ICICI_Direct/Results/scripts/mod_rsi_backtest.py (--mode live)
  weekly    /Users/vivek/ICICI_Direct/Results/scripts/weekly_backtest.py
  whatsapp  /Users/vivek/ICICI_Direct/Results/scripts/whatsapp_silverm_backtest.py (FYERS MCX; no OPT5TO1 — fills vs FYERS 1-min only)
  straddle  /Users/vivek/ICICI_Direct/Straddle/straddle_lb3_backtest.py (OPT5TO1 CE+PE pair; reference
            /Users/vivek/ICICI_Direct/Results/Monthly_Income_Blueprint_All_Engines_Jan2025_Nov2026_best13.xlsx
            straddle sheet at B x0.80. Per-leg slippage is per LEG, so one round trip = 4 legs.)
  binance   paper bot — no real fills; skip slippage, report N/A
- Unknown factors to tag on each mismatched trade (one main tag, evidence cited):
  MISSED_ENTRY | EXTRA_ENTRY | DIFFERENT_STRIKE | LATE_FILL | PARTIAL_FILL | STOP_GAP |
  MANUAL_INTERVENTION | RESTART/OUTAGE | DATA_GAP | CODE_VERSION | UNEXPLAINED.
- If a backtest replay is needed for the dates in scope, say so and give the exact command
  for the user to run; do not launch it (READ-ONLY BOUNDARY, user runs long jobs).

BACKTEST SESSION REGIMES R0-R3 (user rule 08-12-2026, every backtester / grid / blueprint):
- Every engine must use the SAME per-date session as the live bots. A fixed day-end on all dates is a bug.
  | Regime | Dates                | Index bars for indicators     | F&O (options) trade until |
  | R0     | before 03-08-2026    | 09:15-15:29 (end 15:30)        | 15:30                     |
  | R1     | 03-08 .. 06-12-2026  | 09:15-15:14 (auction excluded) | 15:40                     |
  | R2     | from 07-12-2026      | 09:15-15:29 (auction excluded) | 15:45                     |
  | R3     | R2 expiry day        | as R2                          | expiring contract 15:30   |
  There is no R4. Live helpers: index_session_mask / index_session_end_time / fno_session_end_time.
- Index indicators (EMA, RSI, ATR, SuperTrend, HA, TTM, LB3 warm-up): bars only through the bot's live
  `index_session_mask`. Never a fixed `15:14` / `15:15` / `15:30` cut, and never no cut (R1/R2 auction bars leak in).
- Options: an OPT5TO1 1-min bar may be derived only from a 5-min option candle that ENDS by the date's index
  session end; after that, price from the real 5-min candle ending at or before the order minute.
  No fill or EOD price at or after `fno_session_end_time(date)` (R3: the expiring contract's 15:30).
- Why: 08-12-2026 the fixed 15:15 cut dropped every R0 day's last bar. Retire ATR11 x1 edge fell from +1,27,592 to
  +33,217 and Best8 (portfolio) fell Rs 2,68,202 vs Best7 once fixed. See
  /Users/vivek/ICICI_Direct/memory/backtests-per-date-cas-cut-best8-08-12.md.
- Known state 08-12-2026 (verify, do not assume): per-date in retire_backtest.py, nifty_backtest.py,
  selling_backtest.py, nifty_selling_retire_grid.py, sweep_v2_alt_engines.py (mod_rsi TTM), mod_rsi LB3 via the
  live engine; sell_index Best rows NOT verified; weekly uses fixed clock times only; whatsapp/SilverM is MCX (n/a).
- IF NOT COMPLIANT -> PROMPT: if any backtester, grid or blueprint used in this audit lacks the per-date cut
  (or the regime cannot be confirmed), report it as finding `BACKTEST_REGIME_DRIFT` and ASK THE USER before using
  its figures. Do not report its live-vs-backtest drift numbers as valid until the user decides.

AUDIT STEPS:
0. LOG COVERAGE CHECK (run first):
   - Apply EVIDENCE & COVERAGE to each bot/date before interpreting events.
   - Check available rotations/archives before declaring evidence missing.
   - Record unresolved gaps and the evidence needed; do not execute a sync.
1. TRADE WALKTHROUGH per bot (<DATE_1>, <DATE_2>; check `app.log`, `websocketLogs.log`, and relevant logs):
   - For `whatsapp`, also inspect `silverm_*.log`, `line_break_monitor_*.log`, and `nifty_paper/decisions.csv` alongside `app.log` / `app_single.log`.
   - For `straddle`, inspect `straddle_DDMonYY.log`, `straddle_state.json` (`losses_today`, `position`,
     `orphan_hedge`, `reconcile_block`) and `straddle_trades.csv`. Reconstruct BOTH legs: a CE/PE pair is
     ONE trade and a one-leg fill is a naked short. Check per entry/exit: `LIVE ENTRY #n` / `LIVE EXIT #n`,
     `Partial/pending exit saved`, `orphan_hedge`, `BROKE_HIGH` / `BROKE_LOW` with no matching order, and
     `Warmup ... Regime=`. Count `Breeze Connect initialized successfully` / `Live loop started` per session:
     more than 2-3 in one session means the bot traded live under changing code -> tag CODE_VERSION.
   - On Vivek VM (`selling`, `retire`, `nifty`, `sell_index`), all bots receive shared-account `WS: Order ... Executed` events; filter trade walkthroughs by each bot's own `ENTRY`/`EXIT`/`Results` markers rather than raw `WS: Order` lines.
   - Entries, exits, SL placements/modifications, manual/EOD square-offs
   - Any INV-1..INV-4 violations (absence-as-evidence, unknown-status-as-healthy,
     confirmation spacing < cache TTL, unvalidated price)
2. ERRORS / EXCEPTIONS:
   - Tracebacks, unhandled exceptions, retries exhausted, `ERROR` / `CRITICAL` lines
3. API QUOTA & ACCOUNT-WISE STATISTICS:
   - Breeze account-wise stats: proven daily total or explicitly labelled last observed
     counter, limit, remaining, and % used per account & VM, subject to COUNTERS & RECONCILIATION
     (note Vivek + Oracle2 `70867240` deliberate 4700/300 VM split per Section 8.6; also Oracle1, Suresh, Bandu if logged),
     plus any `HTTP 429` / `\[429\]` / `Quota exceeded` hits (avoid bare `429` which matches `:429` ms timestamps) and `/dev/shm` counter resets
   - FYERS (`whatsapp`/SILVERM, SILMIN): rate-limit hits
   - Google Sheets API: `HTTP 429`/500/502/503/504, `Quota exceeded`, retry/backoff success rate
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
   - VM RECORDER (daily; user request 29-12-2026): read `vm_recorder_DDMonYY.log` (one line every 2 s, 09:00-15:50 IST) in
     `/Users/vivek/ICICI_Direct/Google/retire/` (Vivek VM), `.../Google/mod_rsi/` (Oracle), `.../Google/whatsapp/` (Oracle2).
     Report per VM: lowest `mem_avail`, highest `swap_used`, highest `cpu` / `iowait` / `steal`, largest `gap=`, missing hours.
     For every bot freeze over 5 s, read the lines at that time: `<bot>:D,maj=high` = waiting on disk for its memory;
     `<bot>:R,cpu=high` = CPU / code; bot not listed = asleep (lock or network); `steal` high = cloud host.
   - ACCOUNT-BOOK LOCK (daily; `selling`, `retire`, `nifty`, `sell_index`): count `ACCOUNT_BOOK_LOCK_BUSY`, `_SAVED`, `_SLOW`,
     `_LOST` in `app.log`. Every BUSY must be followed by a SAVED from the same bot; any LOST, or a BUSY with no SAVED, is a finding.
6. SCHEDULED DAILY TASKS STATUS (Morning 07:00 AM + Evening 05:00–06:00 PM):
   - 07:00 AM (`com.vivek.spare_token` / `/Users/vivek/ICICI_Direct/MAC/run_spare_token.sh`):
     `update_spare_credentials.py` run status & both `spare_credentials.json` copies updated;
     compare the fetched token in `/Users/vivek/ICICI_Direct/logs/spare_token_run.log` against the latest
     `Vivek` token in `/Users/vivek/ICICI_Direct/Google/Program_restart/restart_agent_oracle2_vm.log` (~06:21 AM) to catch stale-token races
   - 05:00–06:00 PM (`com.vivek.evening_tasks` / `/Users/vivek/ICICI_Direct/MAC/run_evening_tasks.sh`):
     - 1-min spot/futures data download & local resampling (`md.nb` / `/Users/vivek/Documents/nifty/market_data_bot/market_data_bot.py`; check `/Users/vivek/ICICI_Direct/logs/market_data_bot_background.log` for `Errno 11` / `Resource deadlock`)
     - `fetchopt` (`extract_option_data.py` — scrapes sheet `Log_backup` quotes to CSV only; does NOT rebuild `/Users/vivek/Documents/nifty/data/index_options/` parquets)
     - `md.bb_nb` (Binance market data)
     - `all.d` (`sync_master.sh all_d` VM log/code pull)
     - `extreme_break_whatif` daily run (`VALIDATION CLEAN` / errors), if applicable
7. PENDING MEMORY ITEMS (/Users/vivek/ICICI_Direct/memory/MEMORY.md):
   - Cross-check active `## PENDING` entries relevant to the bots/dates in scope against logs.
   - Classify each checked item as: `Verified & Ready to Close` | `Still Open (Unexercised)` |
     `Still Open (Insufficient Evidence)` | `Newly Broken / Regressed`.
   - Recommend closure only when the documented acceptance condition is evidenced;
     do not edit memory or equate an unexercised path with missing evidence.
8. BINANCE (paper bot):
   - Restart health, boot sequence, expected TF=120 config (since 30-11; verify),
     max-on-roll, daily prune job status
9. LIVE vs BACKTEST DRIFT per bot (apply LIVE vs BACKTEST DRIFT above):
   - Live trades, priced trades, entry / exit / round-trip slippage median and mean (pts and pts/leg).
   - Matched trades: live net vs backtest net; unmatched trades with their factor tag.
   - Cumulative since the bot's baseline date (mod_rsi 02-11-2026; other bots: first audit
     that reports them), so the sample grows each run. Flag when the mean per leg exceeds 0.50.
10. BACKTEST REGIME CHECK R0-R3 (apply BACKTEST SESSION REGIMES above, read-only):
   - For every backtester listed under LIVE vs BACKTEST DRIFT and the blueprint's source runs, search the
     master script for fixed cuts (`between_time`, `time(15, 14)`, `time(15, 15)`, `'15:14'`, `'15:15'`,
     `SIGNAL_DATA_END`, `INDEX_DATA_END`, `SESSION_END_TIME`) and confirm it calls the live `index_session_mask`.
   - Check option pricing: no OPT5TO1 bar from a candle past the index session end; latest exit per regime
     < that date's F&O close (R0 15:30, R1 15:40, R2 15:45, R3 expiring 15:30).
   - Any engine that fails or cannot be confirmed -> `BACKTEST_REGIME_DRIFT` finding + explicit question to the user.
11. SIGNAL -> ORDER DELAY (daily; user request 29-12-2026; `selling`, `retire`, `sell_index`, `nifty`, `mod_rsi`):
   - Run (reads the downloaded logs only, about 5 s for a month):
     `python3 /Users/vivek/ICICI_Direct/MAC/order_delay_report.py <DD-MM-YYYY> [<DD-MM-YYYY>] [--all]`
   - Per bot report entries, median and worst of: candle close->signal, signal->trade bot sees it, seen->order sent, order->filled,
     filled->stop accepted, candle close->order. List every entry over a limit:
     close->signal 30 s | signal->seen 3 s | seen->order 10 s | filled->stop 5 s.
   - Baseline December 2026 (22 log days 05-12 to 28-12, 161 entries), median / worst seconds, close->order | filled->stop:
     selling 37.9 / 58.7 | 2.9 / 12.3 · retire 29.8 / 63.3 | 3.2 / 12.0 · sell_index 23.1 / 39.3 | 2.9 / 21.8 ·
     nifty 24.1 / 45.0 | 3.8 / 26.5 · mod_rsi 26.8 / 46.0 | stop is part of the GTT.
     A median more than 5 s above its baseline is finding `ORDER_DELAY`.
   - For every slow entry name the step and the cause from the log lines at that time: download of history, option chain, waiting for
     the Breeze queue, freeze (silence of 5 s or more: check the VM RECORDER lines of step 5), restart, order replaced. No cause in the
     log -> UNEXPLAINED. Known 29-12-2026: selling signal->seen about 14 s instead of 1.6 s when `spot_rsi_entry` loads 16 days first.
   - A bot or day without log lines is a coverage gap, never "no delay".

OUTPUT FORMAT (per Section 6 — diagram first):
1. Compact scope/coverage diagram showing resolved dates and evidence gaps.
2. Summary table: Bot | Date | Coverage | Errors | Quota Hits | INV-1..4 | Pending Status
   Use UNVERIFIED where an invariant cannot be assessed from available evidence.
3. Breeze Account-Wise Quota Table:
   Date | Account / VM | Counter Time / Scope | Split / Limit | Calls Used / Basis | Remaining / % | 429s / Notes
4. Scheduled Tasks & Historical VM Health Table:
   Task / VM | Expected Schedule | Last Observed Run / Time | Session / Memory Evidence | Gaps
5. Per-bot findings table (only for bots with findings):
   ID | Date / Time | Bot | Severity | Confidence | Pattern / Count | Observed Impact | Evidence | Next Verification
   Evidence must include absolute file path + line number/timestamp.
6. For any live-trading-impacting bug found: the 3-diagram treatment
   (A. Sequence of events, B. Built-in decision flow, C. Intended vs actual) + real-value table.
   Mark unknown branches/values explicitly; do not invent a broker state or code path.
7. `## PENDING` triage list (grouped by the 4 statuses above).
8. Coverage limitations, followed by "No issues observed in available evidence"
   for adequately covered bots only; no padding or claims of overall safety.
9. Backtest regime table (step 10): Engine | Master script:line of the index cut | Per-date (Y/N) | Option-side
   check | Latest exit R0 / R1 / R2 | Status (OK | BACKTEST_REGIME_DRIFT -> user asked)
10. Unified Live vs Backtester (`best12` engines) & `OPT5TO1` Slippage tables (for single day or `<START_DATE> -> <END_DATE>`):
   - Engine Summary: Engine (`best12` script) | Qty (`Live` vs `best12`) | Live Closed Net | Live Open MTM | BT (period) Net | `best12` Typical Month & Latest Month
   - Trade-Level Drift & Slippage: Bot | Date/Contract | Live Ent->Ext | `OPT5TO1` Ent->Ext | Entry Slip | Exit Slip | Per-Leg Slip | Live Net | BT (`0.5/leg`) Net | Diff | Factor Tag
   - Range Roll-up (when multi-day): Bot | Live/Priced | Entry Slip Med/Mean | Exit Slip Med/Mean | Per-Leg Med/Mean | Matched Live vs BT Net | Top Unknown Factors
11. Signal -> order delay table (step 11): Bot | Entries | Close->Signal | Signal->Seen | Seen->Order | Order->Filled | Filled->Stop |
   Close->Order (median / worst seconds, against the baseline), then the slow entries: Bot | Time | Contract | Slow step | Seconds | Cause

READ-ONLY BOUNDARY:
- Inspect existing local evidence and use connected read-only sources only
  when needed. Do not run syncs, scheduled jobs, authentication refreshes,
  broker initialization, bot imports, tests, or remote commands in this pass.
- Allowed local script: `order_delay_report.py` (step 11). It only reads log files.
- Do not modify code, configuration, sheets, memory, documentation, or git state.
- Present required diagrams inline. If a finding triggers the saved-PNG
  requirement in /Users/vivek/ICICI_Direct/AGENTS.md Section 6.5, identify the
  required documentation follow-up and request approval before creating files.
- Never print credentials, tokens, or authentication payloads.

CONSTRAINTS:
- Read-only. No code changes, no VM commands, no deploys in this pass.
- Derived copies (`selling_1`, `vinay`, `algo_suresh`, `sensex_suresh`, `weekly suresh`):
  per Section 5.2, do NOT audit and do NOT list in tables or summaries (note only if a
  copy has genuinely diverged from its master in a way sync won't resolve).
- `sensex` / `sensex_suresh`: per /Users/vivek/ICICI_Direct/memory/feedback-sensex-out-of-radar-30-11.md,
  exclude `sensex`'s own errors from flagging (user request).
- `straddle` is NOT a derived copy of `whatsapp`: it is a separate live bot in its own tmux session on
  Oracle2 sharing the whatsapp folder. Always audit it as its own row.
- Use real values/timestamps from cited logs, code, or configuration only — no illustrative numbers.
  Use N/A or UNVERIFIED when evidence is unavailable.

VERIFICATION:
- Every finding must cite an exact log file path + line number/timestamp.
- Cross-reference /Users/vivek/ICICI_Direct/memory/MEMORY.md before declaring anything "new".

APPROVAL:
  This is read-only analysis — proceeding is itself the "safe inspection" allowed
  without prior approval per /Users/vivek/ICICI_Direct/AGENTS.md Section 0.3.
  Follow READ-ONLY BOUNDARY throughout. Any remediation or saved documentation
  requires a separate explicit approval step.
