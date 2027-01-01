#!/bin/bash

# ==============================================================================
# 🚀 MASTER SYNC SCRIPT (Bash 3.2 Compatible for macOS)
# Unified controller for all file transfers (Uploads & Downloads)
# ==============================================================================

# --- ⚙️ Configuration ---
# Define project root on your local machine
LOCAL_ROOT="$HOME/ICICI_Direct"
KEY_BASE_PATH="$LOCAL_ROOT/Key/"

# --- 📝 File Type Globals ---
# Uploads are restrictive (Code + Config only)
UPLOAD_OPTS="--exclude=backtest_ha_ema34/ --exclude=backtest_ha_ema34_selling/ --exclude=FONSEScripMaster.csv --exclude=parameters_cache*.json --exclude=*.sheet_read.json --exclude=fast.json --exclude=index_daily_ha_bias_cache.json --exclude=*state*.json --exclude=calculated_greeks*.json --exclude=option_chain_cache.json --exclude=*_daily_losses.json --exclude=.claude/ --exclude=__pycache__/ --exclude=.git/ --include=*.py --include=*.json --include=*.sh --include=*.csv --include=requirements.txt --exclude=*"

# weekly: an explicit file list. The weekly folder is also the research folder (backtests,
# downloaders) and holds the mod_rsi seed files (RSI_trade.py, kill_rsi.sh, ...); none of
# those may reach ~/weekly on the VM, where running one by mistake could hit a live bot.
WEEKLY_UPLOAD_OPTS="--include=weekly_trade.py --include=weekly_bot.py --include=entry_lock.py --include=breeze_connect_API.py --include=read_function.py --include=sheets_parameter_cache.py --include=google_sheet_utils.py --include=api_coordinator.py --include=api_limit_state.py --include=ws_dead_alert.py --include=funds_snapshot.py --include=funds_advisor.py --include=account_book.py --include=loging_utilities.py --include=para.json --include=holidays.json --include=service_account.json --exclude=*"

# silver_priya: Priya's SILVERM bot on the Oracle VM. There is no Mac folder of that name: its code IS the whatsapp folder,
# sent as an explicit file list. silver_account.json and silver_paper/ live only on the VM and are never uploaded.
SILVER_PRIYA_UPLOAD_OPTS="--include=silver_only.py --include=silver_live.py --include=silver_rule.py --include=silver_ledger.py --include=silver_gates.py --include=telegram_notify.py --include=credentials_telegram.json --include=silver_tape.py --include=silver_extension.py --include=silver_limits.py --include=silver_sheet.py --include=fyers_silver_trade.py --include=whatsapp_scanner.py --include=scanner_signal.py --include=nifty_paper.py --include=nifty_rule.py --include=nifty_sheet.py --include=log_format.py --include=loging_utilities.py --include=read_function.py --include=sheets_parameter_cache.py --include=google_sheet_utils.py --include=breeze_connect_API.py --include=api_coordinator.py --include=api_limit_state.py --include=para.json --include=service_account.json --include=silver_seed_candles.csv --include=mcx_sessions.json --include=market_calendar.py --include=holidays.json --include=silver_gates_passed.json --include=silver_priya_run.sh --include=silver_priya_requirements.txt --exclude=*"

# Downloads are permissive (Get everything except junk)
# We exclude .git and __pycache__ to keep it clean, but get all logs/txt/etc.
# We also exclude apiLogs* (verbose Breeze SDK debug logs). They are large, grow
# unbounded, and are never needed on the Mac — excluding them removes the bulk of
# our egress cost.
# Note: logs are downloaded with plain rsync, NOT --append. rsync's own delta
# transfer already sends only the newly-appended bytes, and unlike --append it
# stays correct when a VM restart truncates app.log (remote smaller than local).
# clean.nosync = the BTC paper bot's trimmed price history on the Oracle VM (25 MB, a copy of a Mac file): never pulled back.
DOWNLOAD_OPTS="--exclude=.git --exclude=__pycache__ --exclude=.DS_Store --exclude=apiLogs* --exclude=clean.nosync"

# stocks_live (weekly stock lists of Ajay and Vivek, runs on Oracle2): only the program and the two settings files go up.
# The VM makes the lists and logs, so the Mac's older copies must never replace them.
STOCKS_LIVE_UPLOAD_OPTS="--exclude=__pycache__ --include=common/ --include=common/*.py --include=common/*.service --include=common/*.timer --include=common/*.path --include=common/holidays.json --include=common/reference/ --include=common/reference/*.py --include=tests/ --include=tests/*.py --include=ajay/ --include=ajay/settings.json --include=vivek/ --include=vivek/settings.json --exclude=*"

# ==============================================================================
# 🛠️ Configuration Lookup Function (Replaces Associative Arrays)
# ==============================================================================
get_target_config() {
    local target=$1
    
    # Defaults
    REMOTE_CONN=""
    KEY_FILE=""
    FOLDER_LIST=""
    DL_BASE=""
    # systemd unit for the restart agent on this target, or "" if it does not run one.
    # NOTE the names are program-restart-google/oracle/suresh/oracle2 - NOT the agent's
    # internal VM ids (google_vm, oracle_vm, ...). The two vocabularies differ.
    RESTART_AGENT_SERVICE=""

    case "$target" in
        "vivek")
            REMOTE_CONN="deshpande_vivek@34.26.75.26:/home/deshpande_vivek"
            KEY_FILE="$HOME/.ssh/gcp_key"
            FOLDER_LIST="retire:retire selling:selling nifty:nifty sell_index:sell_index Program_restart:Program_restart shared_state:shared_state MAC/create_TMS_google_root.sh:create_TMS.sh"
            RESTART_AGENT_SERVICE="program-restart-google.service"
            DL_BASE="$HOME/ICICI_Direct/Google"
            ;;
        "suresh")
            REMOTE_CONN="ubuntu@140.245.15.195:/home/ubuntu"
            KEY_FILE="$LOCAL_ROOT/Key/suresh_oracle/ssh_suresh_oracle.key"
            FOLDER_LIST="algo_suresh:mod_rsi sensex_suresh:sensex_suresh weekly_suresh:weekly_suresh nifty:nifty engine_a:engine_a Program_restart:Program_restart shared_state:shared_state"
            RESTART_AGENT_SERVICE="program-restart-suresh.service"
            DL_BASE="$HOME/ICICI_Direct/Ubentu/suresh"
            ;;
        "sensex_suresh")
            REMOTE_CONN="suresh@server.com"
            KEY_FILE="$KEY_BASE_PATH/suresh_oracle/ssh_suresh_oracle.key"
            FOLDER_LIST="sensex_suresh/"
            DL_BASE="$LOCAL_ROOT/sensex_suresh/"
            ;;
        "sensex")
            REMOTE_CONN=""
            KEY_FILE=""
            FOLDER_LIST="sensex/"
            DL_BASE=""
            ;;
        "bandu")
            REMOTE_CONN="vivek@35.196.102.57:/home/vivek"
            KEY_FILE="$HOME/.ssh/gcp_key"
            FOLDER_LIST="vinay:mod_rsi selling_1:selling_1"
            DL_BASE="$HOME/ICICI_Direct/Google/Bandu"
            ;;
        "oracle_binance")
            REMOTE_CONN="ubuntu@80.225.215.187:/home/ubuntu"
            KEY_FILE="$LOCAL_ROOT/Key/oracle/ssh-key-2026-02-11.key"
            FOLDER_LIST="binance:binance mod_rsi:mod_rsi selling_1:selling_1 sensex:sensex weekly:weekly silver_priya:silver_priya nifty:nifty engine_a:engine_a Program_restart:Program_restart shared_state:shared_state MAC/kill_run_oracle.sh:kill_run_oracle.sh mod_rsi/create_TMS_oracle.sh:create_TMS_oracle.sh"
            RESTART_AGENT_SERVICE="program-restart-oracle.service"
            DL_BASE="$LOCAL_ROOT/Google"
            ;;
        "oracle_silver")
            get_target_config "oracle_binance"
            FOLDER_LIST="silver_priya:silver_priya"
            RESTART_AGENT_SERVICE=""
            ;;
        "oracle2_silver")
            get_target_config "oracle2"
            FOLDER_LIST="whatsapp/silver_extension.py:whatsapp/silver_extension.py whatsapp/silver_live.py:whatsapp/silver_live.py whatsapp/silver_ledger.py:whatsapp/silver_ledger.py whatsapp/mcx_sessions.json:whatsapp/mcx_sessions.json"
            RESTART_AGENT_SERVICE=""
            ;;
        "oracle2")
            REMOTE_CONN="ubuntu@155.248.244.211:/home/ubuntu"
            KEY_FILE="$LOCAL_ROOT/Key/oracle2/ssh-key-2026-02-11.key"
            FOLDER_LIST="whatsapp:whatsapp ngrok:ngrok Program_restart:Program_restart session_manager:session_manager shared_state:shared_state stocks_live:stocks_live MAC/create_TMS_oracle2.sh:create_TMS.sh"
            RESTART_AGENT_SERVICE="program-restart-oracle2.service"
            DL_BASE="$LOCAL_ROOT/Google"
            ;;
        *)
            echo "❌ Unknown target: $target"
            exit 1
            ;;
    esac
}

usage() {
    echo "Usage: $0 [target|command] [action]"
    echo ""
    echo "Standard Usage:"
    echo "  $0 vivek up      # Upload to Vivek"
    echo "  $0 suresh down   # Download from Suresh"
    echo "  $0 sensex up/down # Upload/Download sensex (Master Bot)"
    echo "  $0 senx_suresh  # Copy sensex → senx_suresh"
    echo ""
    echo "Batch Commands:"
    echo "  $0 all           # Upload AND Download for ALL targets"
    echo "  $0 all_u         # Upload to ALL targets"
    echo "  $0 all_d         # Download from ALL targets"
    exit 1
}

# --- 🔄 Copy Function for sensex → sensex_suresh ---
copy_sensex_to_sensex_suresh() {
    echo "🔄 Syncing changed root-level sensex → sensex_suresh (*.py, *.sh, holidays.json only)..."

    SRC_DIR="$LOCAL_ROOT/sensex"
    DEST_DIR="$LOCAL_ROOT/sensex_suresh"

    mkdir -p "$DEST_DIR"

    echo "📁 Copying only changed root-level Python, shell and holidays.json files..."
    find "$SRC_DIR" -maxdepth 1 -type f \( -name '*.py' -o -name '*.sh' -o -name 'holidays.json' \) | while IFS= read -r src_file; do
        dest_file="$DEST_DIR/$(basename "$src_file")"

        if [ ! -f "$dest_file" ] || ! cmp -s "$src_file" "$dest_file"; then
            cp -f "$src_file" "$dest_file"
            echo "    Updated: $(basename "$src_file")"
        fi
    done

    echo "✅ Copy completed: sensex → sensex_suresh"
}

# --- 🔄 Copy Function for weekly → weekly_suresh (code + holidays only; never credentials) ---
copy_weekly_to_weekly_suresh() {
    echo "🔄 Syncing changed weekly → weekly_suresh (12 .py files + holidays.json only)..."

    SRC_DIR="$LOCAL_ROOT/weekly"
    DEST_DIR="$LOCAL_ROOT/weekly_suresh"

    mkdir -p "$DEST_DIR"

    for fname in weekly_trade.py weekly_bot.py entry_lock.py breeze_connect_API.py read_function.py google_sheet_utils.py api_coordinator.py api_limit_state.py ws_dead_alert.py funds_snapshot.py funds_advisor.py account_book.py loging_utilities.py holidays.json; do
        src_file="$SRC_DIR/$fname"
        dest_file="$DEST_DIR/$fname"
        if [ -f "$src_file" ] && { [ ! -f "$dest_file" ] || ! cmp -s "$src_file" "$dest_file"; }; then
            cp -f "$src_file" "$dest_file"
            echo "    Updated: $fname"
        fi
    done

    echo "✅ Copy completed: weekly → weekly_suresh"
}

# --- Rename Logs by Date ---
# Renames rolling logs (app.log, app_single.log, etc.) to include today's date
# so each calendar day has its own file (app_23Jun26.log). This ensures:
# 1. --append-verify works (same filename all day, new bytes only next time)
# 2. No truncation caveat (different filename = fresh file tomorrow)
# Only renames files that don't already have a date suffix.
rename_logs_by_date() {
    local target_dir="$1"
    local today=$(date +%d%b%y)  # e.g., "23Jun26"
    echo "  📅 Renaming logs to date-stamped names (today: $today)"

    shopt -s nullglob
    for log_file in "$target_dir"/*.log; do
        filename=$(basename "$log_file")
        # Skip if already date-stamped (ends with _DDMonYY.log or _##########.log)
        if [[ "$filename" =~ _[0-9]{2}[A-Za-z]{3}[0-9]{2}\.log$ ]] || [[ "$filename" =~ _[0-9]{10}\.log$ ]]; then
            continue
        fi

        base_name="${filename%.log}"
        new_name="${base_name}_${today}.log"

        if [ "$filename" != "$new_name" ]; then
            mv "$log_file" "$target_dir/$new_name"
            echo "    ✅ Renamed: $filename → $new_name"
        fi
    done
    shopt -u nullglob
}

# --- Log Date-Split Function ---
# Splits each "live" rolling log (e.g. app.log) into per-date files named
# <base>_DDMonYY.log (e.g. app_23Jun26.log), where the date is taken from the
# "YYYY-MM-DD ..." prefix on each log line.
#
# WHY: the bots use a plain logging.FileHandler, so app.log is NOT rotated at
# midnight. Splitting on the Mac by the in-line date guarantees each day file
# holds only that calendar date's lines (split exactly at 00:00), even if
# app.log happens to span more than one day.
#
# The original live log is left IN PLACE (not renamed/moved) so the next rsync
# transfers only the newly-appended bytes (delta) instead of the whole file.
#
# Each run REGENERATES the day file for every date present in the current log
# (the awk '>' truncates on first write, then appends), so an incomplete
# previous-day file is rebuilt/completed as long as that data is still present
# in app.log. Dates no longer present in app.log are left untouched (their
# existing day files are preserved).
split_logs_by_date() {
    local target_dir="$1"
    local folder_name
    folder_name=$(basename "$target_dir")

    # Skip utility, state, and watchdog daemon folders — they are not trading bots
    case "$folder_name" in
        Program_restart|shared_state|ngrok|session_manager)
            return 0
            ;;
    esac

    local files_split=0
    # Only split actual trading bot rolling logs (never touch daemon or system logs)
    for filename in app.log app_single.log vivek.log bin_trade.log line_break_monitor.log silverm.log fyers_margin.log straddle.log; do
        local LOG_FILE="$target_dir/$filename"
        [ -f "$LOG_FILE" ] || continue

        if [ "$files_split" -eq 0 ]; then
            echo "  🗂  Splitting logs by date in: $target_dir"
            files_split=1
        fi

        local BASE_NAME="${filename%.log}"
        echo "    ↳ splitting $filename"
        # If a rotated .log.1 exists, pass it first so chronological history is preserved
        local LOG_INPUTS=()
        [ -f "${LOG_FILE}.1" ] && LOG_INPUTS+=("${LOG_FILE}.1")
        LOG_INPUTS+=("$LOG_FILE")

        # Character classes (not {n} intervals) are used so this works with the
        # default macOS awk, which lacks interval-expression support.
        # Filters each day's stacked log to market hours: 09:00:00 to 15:45:00 inclusive (or 23:59:59 for whatsapp and silver_priya; engine_a keeps its whole day).
        awk -v dir="$target_dir" -v base="$BASE_NAME" -v folder="$folder_name" '
            BEGIN {
                split("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec", mon, " ")
                # whatsapp (MCX silver commodity) trades until 23:30/23:55; all other bots stop at 15:45:00
                end_time = (folder == "whatsapp" || folder == "silver_priya") ? "23:59:59" : "15:45:00";
            }
            # engine_a writes "DD-MM-YYYY HH:MM:SS [..." and already works before 09:00 (login, start at 08:40).
            folder == "engine_a" && substr($0, 1, 21) ~ /^[0-3][0-9]-[01][0-9]-[0-9][0-9][0-9][0-9] [0-9][0-9]:[0-9][0-9]:[0-9][0-9] \[/ {
                out = dir "/" base "_" substr($0, 1, 2) mon[substr($0, 4, 2) + 0] substr($0, 9, 2) ".log";
                in_range = 1;
            }
            {
                # A log record "YYYY-MM-DD HH:MM:SS,mmm" checks date and market session time window.
                # The comma at column 20 is required: a printed table row such as
                # "2026-12-08 15:35:00  80.00" (selling candle dump) also starts with a date, and
                # treating it as a record reopened an older day file with ">" and truncated it.
                if (substr($0, 1, 10) ~ /^[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]$/ && substr($0, 20, 1) == ",") {
                    yy = substr($0, 3, 2);
                    mm = substr($0, 6, 2) + 0;
                    dd = substr($0, 9, 2);
                    out = dir "/" base "_" dd mon[mm] yy ".log";
                    time_str = substr($0, 12, 8);
                    if (time_str >= "09:00:00" && time_str <= end_time) {
                        in_range = 1;
                    } else {
                        in_range = 0;
                    }
                }
                # Lines within the market window (and multi-line tracebacks)
                # are written to the current date file.
                if (in_range && out != "") print > out;
            }
        ' "${LOG_INPUTS[@]}"
        # Show which day-files were created/updated by this split.
        find "$target_dir" -maxdepth 1 -name "${BASE_NAME}_[0-9][0-9][A-Za-z][a-z][a-z][0-9][0-9].log" -newer "$LOG_FILE" 2>/dev/null | while read f; do
            echo "      → $(basename "$f") ($(ls -lh "$f" | awk '{print $5}'))"
        done
    done
}

# --- Sync Function ---
run_sync() {
    local target=$1
    local direction=$2
    
    # Load configuration for this target
    get_target_config "$target"
    
    # Set source directory for copy function
    SRC_DIR="$LOCAL_ROOT/sensex/"
    
    # Pre-flight checks
    if [ ! -f "$KEY_FILE" ]; then echo "❌ Key file not found: $KEY_FILE"; exit 1; fi
    
    # Debug output
    echo "🔑 DEBUG: KEY_FILE=$KEY_FILE"
    echo "🔑 DEBUG: KEY_BASE_PATH=$KEY_BASE_PATH"
    echo "🔑 DEBUG: LOCAL_ROOT=$LOCAL_ROOT"

    echo "🚀 Starting $direction for TARGET: $target"
    echo "🔑 Using Key: $KEY_FILE"

    # Iterate over defined folders (Space separated string in Bash 3.2)
    for mapping in $FOLDER_LIST; do
        local local_sub=$(echo $mapping | cut -d':' -f1)
        local remote_sub=$(echo $mapping | cut -d':' -f2)
        
        local local_path="$LOCAL_ROOT/$local_sub"
        [ "$local_sub" == "silver_priya" ] && local_path="$LOCAL_ROOT/whatsapp"   # code source only; downloads still go to $DL_BASE/silver_priya
        
        # Determine remote path parts
        local remote_user_host=$(echo $REMOTE_CONN | cut -d':' -f1)
        local remote_base=$(echo $REMOTE_CONN | cut -d':' -f2)
        local remote_path="$remote_base/$remote_sub"

        # Determine source and destination with proper trailing slashes for directories
        local local_src="$local_path"
        local remote_dest="$remote_user_host:$remote_path"

        # If it's a directory, add trailing slash to sync contents
        if [ -d "$local_path" ]; then
            local_src="$local_path/"
            remote_dest="$remote_user_host:$remote_path/"
            local is_directory=1
        else
            local is_directory=0
        fi

        # Skip download-only runtime state folders during uploads
        if [ "$direction" == "up" ] && [ "$local_sub" == "shared_state" ]; then
            continue
        fi

        if [ "$direction" == "up" ]; then
            echo "  📤 UPLOADING: $local_path -> $remote_path"

            # Special case for Suresh
            if [ "$target" == "suresh" ] && [ "$local_sub" == "algo_suresh" ]; then
                echo "    Note: Syncing mod_rsi/*.py + holidays.json to algo_suresh/ first..."
                rsync -avu --include='*.py' --include=holidays.json --exclude='*' "$LOCAL_ROOT/mod_rsi/" "$LOCAL_ROOT/algo_suresh/"
            fi

            # Ensure sensex_suresh is refreshed from sensex before upload
            if [ "$target" == "suresh" ] && [ "$local_sub" == "sensex_suresh" ]; then
                copy_sensex_to_sensex_suresh
            fi

            # Ensure weekly_suresh is refreshed from weekly before upload (never touches para.json / service_account.json)
            if [ "$target" == "suresh" ] && [ "$local_sub" == "weekly_suresh" ]; then
                copy_weekly_to_weekly_suresh
            fi

            # Special case for Bandu
            if [ "$target" == "bandu" ]; then
                echo "    Note: Syncing mod_rsi/*.py to vinay/ first..."
                rsync -avu --include='*.py' --exclude='*' "$LOCAL_ROOT/mod_rsi/" "$LOCAL_ROOT/vinay/"
                echo "    Note: Syncing selling/*.py to selling_1/ first..."
                rsync -avu --include='*.py' --exclude='*' "$LOCAL_ROOT/selling/" "$LOCAL_ROOT/selling_1/"
            fi

            # Special case for Oracle
            if [ "$target" == "oracle_binance" ] && [ "$local_sub" == "selling_1" ]; then
                echo "    Note: Syncing selling/*.py + holidays.json to selling_1/ first..."
                rsync -avu --include='*.py' --include=holidays.json --exclude='*' "$LOCAL_ROOT/selling/" "$LOCAL_ROOT/selling_1/"
            fi

            # mod_rsi only, a guard: UPLOAD_OPTS ends with --exclude=* and has no --include=*/, so rsync
            # already skips every subfolder. These keep data_cache/ (the VM's own rolling NIFTY 1-min CSV,
            # LB+HA) and Results_LB_HA_STRATEGY_ENABLED/ (Mac-only backtest output) off the VM even if an
            # --include=*/ is ever added. Other bots keep plain UPLOAD_OPTS.
            local upload_extra_opts=""
            if [ "$local_sub" == "mod_rsi" ]; then
                upload_extra_opts="--exclude=data_cache/ --exclude=Results_LB_HA_STRATEGY_ENABLED/"
            fi

            if [ "$local_sub" == "weekly" ] || [ "$local_sub" == "weekly_suresh" ]; then
                rsync -avz -e "ssh -i $KEY_FILE" \
                    $WEEKLY_UPLOAD_OPTS \
                    "$local_src" "$remote_dest"
            elif [ "$local_sub" == "silver_priya" ]; then
                rsync -avz -e "ssh -i $KEY_FILE" \
                    $SILVER_PRIYA_UPLOAD_OPTS \
                    "$local_src" "$remote_dest"
            elif [ "$local_sub" == "stocks_live" ]; then
                rsync -avz -e "ssh -i $KEY_FILE" \
                    $STOCKS_LIVE_UPLOAD_OPTS \
                    "$local_src" "$remote_dest"
                # The timer and the yellow boxes start run.py fresh each time; only the unit files stay loaded.
                # Nothing is switched on here: a unit that is not installed on the VM stays off.
                ssh -i "$KEY_FILE" -o ConnectTimeout=8 "$remote_user_host" '
                  cd "$HOME/stocks_live/common" || exit 1
                  units="$HOME/.config/systemd/user"; changed=0
                  for f in stocks_live.service stocks_live.timer stocks_live_refresh@.path stocks_live_refresh@.service; do
                    [ -f "$units/$f" ] && ! cmp -s "$f" "$units/$f" && cp "$f" "$units/" && changed=1
                  done
                  [ "$changed" = 1 ] && systemctl --user daemon-reload && systemctl --user try-restart stocks_live.timer stocks_live_refresh@ajay.path stocks_live_refresh@vivek.path
                  echo "  ✅ stocks_live: timer $(systemctl --user is-active stocks_live.timer), yellow boxes $(systemctl --user is-active stocks_live_refresh@ajay.path stocks_live_refresh@vivek.path | tr "\n" " ")"'
            else
                rsync -avz -e "ssh -i $KEY_FILE" \
                    $upload_extra_opts $UPLOAD_OPTS \
                    "$local_src" "$remote_dest"
            fi

            # BTC options paper bot (binance folder on the Oracle VM): UPLOAD_OPTS skips every subfolder, so also send the
            # two rule-engine files the bot imports. The 105 MB price history (data/) and the VM's state (btc_opt_paper/) stay put.
            if [ "$target" == "oracle_binance" ] && [ "$local_sub" == "binance" ]; then
                rsync -avz -e "ssh -i $KEY_FILE" \
                    --include=BTC_backtesting/ --include=BTC_backtesting/code/ --include=btc_rule.py --include=btc_data.py --exclude='*' \
                    "$local_src" "$remote_dest"
            fi

        elif [ "$direction" == "down" ]; then
            # Use configured download base
            if [ "$is_directory" -eq 1 ]; then
                local dl_final_path="$DL_BASE/$local_sub"
                mkdir -p "$dl_final_path"

                echo "  📥 DOWNLOADING: $remote_path -> $dl_final_path"

                if [ "$local_sub" == "stocks_live" ]; then      # its logs sit in subfolders, which the two steps below skip
                    rsync -avz -e "ssh -i $KEY_FILE" $DOWNLOAD_OPTS "$remote_user_host:$remote_path/" "$dl_final_path/"
                    continue
                fi

                # First, download all non-log files (JSON, .py, CSV) so they overwrite cleanly
                rsync -avz -e "ssh -i $KEY_FILE" \
                    $DOWNLOAD_OPTS --exclude="*.log" \
                    "$remote_user_host:$remote_path/" "$dl_final_path/"

                # Second, download ONLY .log files. Plain rsync: delta transfer sends
                # just the new tail, and survives a VM-side log truncation.
                rsync -avz -e "ssh -i $KEY_FILE" \
                    $DOWNLOAD_OPTS --include="*.log" --exclude="*" \
                    "$remote_user_host:$remote_path/" "$dl_final_path/"

                # Split downloaded logs into per-date files (app_DDMonYY.log).
                # Note: rolling logs (app.log) are left in place so incremental rsync
                # delta transfers work and pending previous-day logs are completed.
                split_logs_by_date "$dl_final_path"
            else
                local dl_parent
                dl_parent=$(dirname "$DL_BASE/$local_sub")
                mkdir -p "$dl_parent"

                echo "  📥 DOWNLOADING: $remote_path -> $DL_BASE/$local_sub"

                rsync -avz -e "ssh -i $KEY_FILE" \
                    $DOWNLOAD_OPTS --exclude="*.log" \
                    "$remote_user_host:$remote_path" "$DL_BASE/$local_sub"

                rsync -avz -e "ssh -i $KEY_FILE" \
                    $DOWNLOAD_OPTS --include="*.log" --exclude="*" \
                    "$remote_user_host:$remote_path" "$DL_BASE/$local_sub"
            fi
        fi
    done

    # Batch upload all kill_*.sh scripts for vivek/oracle2 in one rsync call
    if [ "$direction" == "up" ]; then
        if [ "$target" == "vivek" ]; then
            echo "  📤 UPLOADING: MAC/kill_*.sh -> /home/deshpande_vivek/ (batched)"
            rsync -avz -e "ssh -i $KEY_FILE" \
                --include='kill_retire_google.sh' \
                --include='kill_selling_google.sh' \
                --include='kill_whatsapp_google.sh' \
                --include='kill_nifty_google.sh' \
                --include='kill_index_sell_google.sh' \
                --exclude='*' \
                "$LOCAL_ROOT/MAC/" "$remote_user_host:/home/deshpande_vivek/"
        elif [ "$target" == "oracle2" ]; then
            echo "  📤 UPLOADING: MAC/kill_*.sh -> /home/ubuntu/ (batched)"
            rsync -avz -e "ssh -i $KEY_FILE" \
                --include='kill_whatsapp_google.sh' \
                --exclude='*' \
                "$LOCAL_ROOT/MAC/" "$remote_user_host:/home/ubuntu/"
        fi

        # If we uploaded Program_restart, automatically apply it to the home directory
        # and restart the subscriber service - but ONLY if a file changed or the service
        # is not running.
        #
        # WHY: this block used to restart on EVERY upload that contained Program_restart.
        # On 05-10-2026 a `v.u` with both files unchanged since 07-09-2026 restarted the
        # Vivek VM subscriber, the old process hung 79s after "Subscriber closed", and the
        # sync sat waiting for systemd's 90s stop timeout. The ~/ copy is the "last
        # deployed" marker: on oracle2 the unit runs ~/Program_restart directly, and the
        # cmp still detects a new upload there. A crash is already restarted by systemd
        # (Restart=always, 5s, on all 4 VMs); the is-active check covers a service that
        # was stopped by hand or gave up after a crash loop.
        # INVARIANT: restart <=> subscriber files changed OR service not active
        if [[ "$FOLDER_LIST" == *"Program_restart"* ]]; then
            echo "  🔄 POST-SYNC: Updating fast-param-subscriber on $target..."
            ssh -i "$KEY_FILE" -o ConnectTimeout=8 "$remote_user_host" '
              changed=0
              for f in fast_parameter_handler.py fast_param_subscriber.py; do
                [ -f "$HOME/Program_restart/$f" ] || continue
                cmp -s "$HOME/Program_restart/$f" "$HOME/$f" || { cp "$HOME/Program_restart/$f" "$HOME/" && changed=1; }
              done
              systemctl is-active --quiet icici-fast-param-subscriber.service || changed=1
              if [ "$changed" = 1 ]; then
                sudo systemctl restart icici-fast-param-subscriber.service && echo "  ✅ fast-param-subscriber restarted (code changed or service was down)"
              else
                echo "  ⏭️  fast-param-subscriber unchanged and running, not restarted"
              fi'

            # ALSO restart the command/restart agent.
            #
            # WHY THIS IS NOT OPTIONAL: restart_agent.py reads agent_config.py ONCE, at
            # process start. Syncing the file changes nothing for a service that is already
            # running - it keeps serving the copy it loaded, with no warning anywhere. That
            # is a silent, open-ended stale-config window: on 06-Sep-2026 index_sell had been
            # registered in agent_config.py and pushed, the "setup" command picked up its new
            # tmux session because setup runs a script ON the VM, and yet "all_vms / all"
            # kept reporting "selling:DONE, retire:DONE, nifty:DONE" because the agent
            # process still held the pre-index_sell program list in memory.
            #
            # Restarting is safe at any time: the agent is a stateless poller of the Commands
            # sheet, holds no position and owns no order. It is NOT the trading bots - those
            # are restarted only by an explicit command row.
            #
            # WHY ONLY ON CHANGE: until 05-10-2026 this restarted on every upload and printed
            # "restarted with the new agent_config.py" even when nothing had changed (suresh,
            # 05-10-2026 14:09:24: agent_config.py last changed 06-09-2026). The agent loads
            # restart_agent.py, agent_config.py, sheet_support.py, para.json,
            # service_account.json and (on oracle2) session_manager/session_engine.py at start.
            # A checksum of those files is kept in
            # ~/.agent_deployed.sha256 (checksums, not copies: service_account.json is a
            # credential) and written only AFTER a successful restart, so a failed restart
            # is retried on the next upload. File mtimes are not used: rsync keeps the Mac's
            # mtime, so an old-dated file uploaded after the agent started would be missed.
            # INVARIANT: restart agent <=> any of its monitored files (including session_manager/session_engine.py if present) changed OR service not active
            if [[ -n "$RESTART_AGENT_SERVICE" ]]; then
                echo "  🔄 POST-SYNC: Checking $RESTART_AGENT_SERVICE on $target..."
                agent_result=$(ssh -i "$KEY_FILE" -o ConnectTimeout=8 "$remote_user_host" '
                  svc='"$RESTART_AGENT_SERVICE"'
                  cd "$HOME/Program_restart" || exit 1
                  new=$(sha256sum restart_agent.py agent_config.py sheet_support.py para.json service_account.json "$HOME/session_manager/session_engine.py" 2>/dev/null)
                  old=$(cat "$HOME/.agent_deployed.sha256" 2>/dev/null)
                  if [ "$new" = "$old" ] && systemctl is-active --quiet "$svc"; then
                    echo UNCHANGED; exit 0
                  fi
                  sudo systemctl restart "$svc" && sleep 2 && systemctl is-active --quiet "$svc" || exit 1
                  printf "%s\n" "$new" > "$HOME/.agent_deployed.sha256"
                  echo RESTARTED')
                case "$agent_result" in
                  *RESTARTED*) echo "  ✅ $RESTART_AGENT_SERVICE restarted (agent code/config changed or service was down)" ;;
                  *UNCHANGED*) echo "  ⏭️  $RESTART_AGENT_SERVICE unchanged and running, not restarted" ;;
                  *) echo "  ⚠️  Could not restart $RESTART_AGENT_SERVICE on $target - the agent may be RUNNING OLD CONFIG. Restart it by hand before relying on any command row." ;;
                esac
            else
                echo "  ℹ️  No restart agent configured for $target, skipping."
            fi
        fi
    fi

    echo "✅ Operation complete."
}

# ==============================================================================
# 🚀 Execution Logic
# ==============================================================================

COMMAND=$1
ACTION=$2

case "$COMMAND" in
    "all")
        echo "🌐 MASTER BATCH: Doing EVERYTHING (Down first, then Up for ALL)..."
        for t in "vivek" "oracle_binance" "oracle2" "suresh"; do
            echo "---------------------------------------------------"
            run_sync "$t" "down"
            run_sync "$t" "up"
        done
        ;;
    "all_u")
        echo "🌐 MASTER BATCH: Uploading to ALL..."
        copy_sensex_to_sensex_suresh
        copy_weekly_to_weekly_suresh
        for t in "vivek" "oracle_binance" "oracle2" "suresh"; do
            echo "---------------------------------------------------"
            run_sync "$t" "up"
        done
        ;;
    "all_d")
        echo "🌐 MASTER BATCH: Downloading from ALL..."
        for t in "vivek" "oracle_binance" "oracle2" "suresh"; do
            echo "---------------------------------------------------"
            run_sync "$t" "down"
        done
        ;;
    "sensex_suresh")
        copy_sensex_to_sensex_suresh
        ;;
    "sensex")
        echo "🎯 Maintaining sensex as master bot"
        # Use existing sensex sync logic
        run_sync "$COMMAND" "$ACTION"
        ;;
    *)
        # Standard Usage: ./script.sh vivek up
        if [ -z "$COMMAND" ] || [ -z "$ACTION" ]; then
            usage
        fi
        run_sync "$COMMAND" "$ACTION"
        ;;
esac
