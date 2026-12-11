# Suresh Weekly Bot Setup & Multi-Account Bot Cloning Guide

**Created:** 2026-11-27  
**Reference Implementation:** `/Users/vivek/ICICI_Direct/weekly_suresh/` (cloned from `/Users/vivek/ICICI_Direct/weekly/` for Suresh VM `ubuntu@140.245.15.195`)

---

## Part 1: What Was Done for `suresh_weekly`

1. **New Local & Remote Bot Folder (Keeping `sensex_suresh` Untouched)**
   - Created `/Users/vivek/ICICI_Direct/weekly_suresh/` and `/home/ubuntu/weekly_suresh/` on Suresh VM.
   - Copied only the 12 Weekly `.py` files + `holidays.json` from `/Users/vivek/ICICI_Direct/weekly/`.
   - Copied Suresh's `/Users/vivek/ICICI_Direct/sensex_suresh/service_account.json` (`suresh021071@sochexcellence.iam.gserviceaccount.com`) into `/Users/vivek/ICICI_Direct/weekly_suresh/service_account.json`.
   - Created `/Users/vivek/ICICI_Direct/weekly_suresh/para.json` with:
     - `"SPREADSHEET_KEY": "1PJsCVq1ZvzfaU-8fvS1O1DTZ0mKm6xT4iok8w223nUw"`
     - `"Symbol": "NIFTY"`
     - `"BOT_ACCOUNT_SCOPE": "suresh"`
     - `"BOT_ACCOUNT_SLICE_NAME": "weekly"`

2. **Shared Account Book Across Suresh's Bots (`account_book.py`)**
   - Updated `/Users/vivek/ICICI_Direct/algo_suresh/para.json` with `"BOT_ACCOUNT_SCOPE": "suresh"` and `"BOT_ACCOUNT_SLICE_NAME": "mod_rsi"`.
   - Updated `/Users/vivek/ICICI_Direct/sensex_suresh/para.json` from `"account2"` to `"BOT_ACCOUNT_SCOPE": "suresh"` (`"BOT_ACCOUNT_SLICE_NAME": "sensex"`).
   - All 3 bots on Suresh VM now share `/home/ubuntu/shared_state/suresh_shared_account_book.json` under their own slices (`mod_rsi`, `sensex`, `weekly`).

3. **Google Sheet & Ownership (`suresh_weekly`)**
   - Sheet `1PJsCVq1ZvzfaU-8fvS1O1DTZ0mKm6xT4iok8w223nUw` (`suresh_weekly`) created under Suresh's Google account (so Suresh is the owner), shared with `suresh021071@sochexcellence.iam.gserviceaccount.com` and Vivek as **Editor**.
   - Updated `Parameters` tab cells `(38, 2)` (`api_key`) and `(39, 2)` (`api_secret`) to Suresh's ICICI Breeze credentials.
   - Added `SONIweekly` (`1PJsCVq1ZvzfaU-8fvS1O1DTZ0mKm6xT4iok8w223nUw`) to `/Users/vivek/ICICI_Direct/session_manager/auto_login_suresh.py` so daily `session_token` updates automatically.

4. **Apps Script (`.gs`) & Fast Parameters**
   - Created `/Users/vivek/ICICI_Direct/weekly_suresh/Google_scripts/` containing `weekly_fast_parameters.gs` and `weekly_Nightly.gs` (updated with `SPREADSHEET_ID = "1PJsCVq1ZvzfaU-8fvS1O1DTZ0mKm6xT4iok8w223nUw"`), plus `weekly_ResultsFill.gs` and `weekly_Triggers.gs`.
   - Pasted `weekly_fast_parameters.gs` into `suresh_weekly` **Extensions -> Apps Script** and added the installable **`On edit`** trigger for `onFastParameterEdit`.
   - Verified end-to-end delivery to `icici-fast-param-subscriber.service` on Suresh VM (`force_buy=0`, `Dry_mode=0`).

5. **Sync, Tmux, & Remote Management (`MAC/` & `Program_restart/`)**
   - `/Users/vivek/ICICI_Direct/MAC/sync_master.sh`: Added `weekly_suresh:weekly_suresh` to `suresh` `FOLDER_LIST`, added `copy_weekly_to_weekly_suresh()` (copies only the 12 `.py` files + `holidays.json`, never overwriting `para.json` or `service_account.json`) to `s.u` and `all_u`, and `all.d` / `s.d` automatically download & date-split `app.log` into `/Users/vivek/ICICI_Direct/Ubentu/suresh/weekly_suresh/`.
   - `/Users/vivek/ICICI_Direct/MAC/remote_suresh.sh`, `/Users/vivek/ICICI_Direct/MAC/aliases.md`, `/Users/vivek/ICICI_Direct/algo_suresh/create_TMX_sur.sh`, `/Users/vivek/ICICI_Direct/algo_suresh/kill_rsi_sur.sh`: Added `wk_trade` tmux session and `s.wk` / `s.wk.y` / `s.wk.u` / `s.wk.d` / `s.wk.ur` commands.
   - Added `alias 5='tmux_ wk_trade'` to `/home/ubuntu/.bashrc` on Suresh VM.
   - `/Users/vivek/ICICI_Direct/weekly/read_function.py` & `/Users/vivek/ICICI_Direct/Program_restart/` (`agent_config.py`, `restart_agent.py`, `fast_parameter_handler.py`, `Status.gs`, `cloud_control/main.py`): Registered `("suresh_vm", "weekly")`.
   - Master Sheet (`1vtvyqnWmt8ealS_XW8X2o5xM-CXXR6apyknfF8UP3MA`): Added `suresh_weekly` rows in `Status_VM` (Row 21), `Commands` (Rows 47-48), `Status` (Row 32), `Targets` (Row 13 updated + Row 26 added), `Stops` (Row 19), and pasted updated `Status.gs`.

---

## Part 2: Reusable Playbook for Cloning a Bot to Another Account

Use this checklist whenever cloning a master bot (e.g. `weekly`, `mod_rsi`, `sensex`, `selling`) to another user/VM:

### 1. Google Sheet & Ownership
1. **Owner makes the copy:** Log into the target account's Google Drive -> open the template sheet -> **File -> Make a copy** (so the target user is the owner, not Vivek).
   - *Tip:* If **Make a copy** is disabled for viewers, open **Share -> Settings (gear icon)** on the template sheet and enable *"Viewers and commenters can see the option to download, print, and copy"*.
2. **Share permissions:** Share the new copy with:
   - Target account's `service_account.json` `client_email` as **Editor**.
   - Operator/Vivek Gmail as **Editor**.
3. **Credentials in `Parameters`:**
   - Replace `api_key` and `api_secret` with the target account's ICICI Breeze keys.
   - Clear any leftover `session_token` or trade state (`Trade_State = FLAT`).
   - *Note on `IMPORTRANGE`:* If using `=IFERROR(VLOOKUP("session_token", IMPORTRANGE(...)), "1")`, temporarily remove `IFERROR(...)` so Google Sheets shows the **Allow access** prompt; click **Allow access**, then re-wrap with `IFERROR` if desired.

### 2. Session Manager (`session_manager/`)
1. Add the new sheet (`{"name": "...", "key": "<NEW_SHEET_ID>", "gid": 0}`) to `TARGET_SHEETS` in the target account's auto-login script (e.g. `/Users/vivek/ICICI_Direct/session_manager/auto_login_suresh.py`).

### 3. Local Folder, `para.json`, & Account Sharing
1. Create a new local folder (e.g. `/Users/vivek/ICICI_Direct/<bot>_<user>/`).
2. Copy **only** code files (`.py`, `holidays.json`) from the master bot folder.
3. Place the target user's `service_account.json` in the new folder.
4. Create `para.json` with:
   - `"SPREADSHEET_KEY": "<NEW_SHEET_ID>"`
   - `"BOT_ACCOUNT_SCOPE": "<user>"` (must match across all bots trading the same broker account)
   - `"BOT_ACCOUNT_SLICE_NAME": "<bot_slice>"` (must be **unique** per bot on that account, e.g. `"mod_rsi"`, `"sensex"`, `"weekly"`)
5. Verify all other bots on that same VM/account also have the same `BOT_ACCOUNT_SCOPE` and distinct `BOT_ACCOUNT_SLICE_NAME`s so `account_book.py` tracks each bot's quantities separately in `/home/ubuntu/shared_state/<scope>_shared_account_book.json`.

### 4. Apps Script (`.gs`) & Fast Parameters
1. Copy the master bot's `Google_scripts/*.gs` into `<new_bot_folder>/Google_scripts/`.
2. Update `SPREADSHEET_ID` (and header comments) in `*_fast_parameters.gs` and `*_Nightly.gs` to `<NEW_SHEET_ID>`.
3. In the new Google Sheet -> **Extensions -> Apps Script**:
   - Paste the updated `*_fast_parameters.gs` (and other `.gs` scripts).
   - **Critical:** Open **Triggers (clock icon) -> + Add Trigger** -> choose `onFastParameterEdit`, `From spreadsheet`, `On edit`, and save/authorize. *(Installable triggers are NOT copied by "Make a copy".)*

### 5. Sync, Tmux, & Remote Scripts (`/Users/vivek/ICICI_Direct/MAC/`)
1. `/Users/vivek/ICICI_Direct/MAC/sync_master.sh`:
   - Add a `copy_<master>_to_<new>()` helper that copies **only** code files + `holidays.json` (never `para.json` or `service_account.json`).
   - Add `<new_local>:<new_remote>` to the VM's `FOLDER_LIST` and call the copy helper on upload (`<vm>.u` and `all_u`).
2. Update the VM's `remote_<vm>.sh`, `aliases.md`, `create_TMX*.sh`, and `kill_*.sh` with the new tmux session name and start/kill commands.
3. Add a quick attach alias in `~/.bashrc` on the VM if desired (e.g. `alias 5='tmux_ wk_trade'`).

### 6. `Program_restart`, Master Sheet, & Cloud Run
1. Update `<master_bot>/read_function.py` `STOP_CONTROL_BY_SPREADSHEET_KEY` with `"<NEW_SHEET_ID>": ("<vm>", "<bot>", "<account>", ("Program_stop",))`.
2. Update `/Users/vivek/ICICI_Direct/Program_restart/`:
   - `agent_config.py` (`<VM>_PROGRAMS`, `VM_STATUS_SESSIONS`, `VM_STATUS_LOG_DIRS`, `LOG_FILE_PATHS`)
   - `restart_agent.py` (setup + restart step builder)
   - `fast_parameter_handler.py` (`<NEW_SHEET_ID>` mapping + `allowed_params`)
   - `Status.gs` (new target row)
   - `cloud_control/main.py` (`DEFAULT_CONTROL_KEYS`)
3. Add matching rows in the Master Sheet (`1vtvyqnWmt8ealS_XW8X2o5xM-CXXR6apyknfF8UP3MA`): `Status_VM`, `Commands`, `Status`, `Targets`, `Stops`, and paste updated `Status.gs`.
4. **Cloud Run (`icici-stop-control`):** Redeploy if you need `/control` (`Stops` tab) for the new `Control_Key` (`cd /Users/vivek/ICICI_Direct/Program_restart/cloud_control && gcloud run deploy icici-stop-control ...`).

### 7. Verification Checklist
1. `bash -n` on modified `.sh` scripts; `python3 -m py_compile` & `python3 -m pyflakes` (0 `F821`) on modified `.py` files.
2. Offline check: `account_book.py` resolves the shared `<scope>_shared_account_book.json`.
3. Run `all.u` -> verify `para.json` and `service_account.json` were not overwritten by master.
4. Run `auto_login_<user>.py` -> confirm `session_token` populates in the new sheet.
5. Start the bot in its tmux session -> confirm `Breeze Connect initialized successfully` and `log_single` / `Parameters` sync.
6. Edit a fast parameter (e.g. `Dry_mode`) -> confirm `icici-fast-param-subscriber.service` logs `Cache update verified ✅`.
