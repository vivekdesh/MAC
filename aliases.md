# ==============================================================================
# 🚀 TRADING INFRASTRUCTURE: MASTER CONTROL GUIDE
# ==============================================================================
# This file contains aliases for syncing code and managing remote VMs.
# Ensure SCRIPT_DIR is exported in your shell config:
# export SCRIPT_DIR="$HOME/ICICI_Direct/MAC"
# ==============================================================================

# === 🛰️ MASTER SYNC SYSTEM (sync_master.sh) ===
# Centralized controller for rsync-powered Smart Syncing.
#
# | Alias   | Command                | Purpose                                         |
# | :---    | :---                   | :---                                            |
# | sm      | sm <target> <up/down>  | Smart Sync (e.g. sm vivek up)                   |
# | all     | all                    | Smart Sync: Download (Logs, Data, Code) -> Upload |
# | all_u   | all_u                  | Batch Upload: Push code/configs to all servers  |
# | all_d   | all_d                  | Batch Download: Pull all logs, data, and code   |
# | all.st  | all.st                 | Check health of ALL remote servers              |
# | all.r   | all.r                  | Restart ALL projects on ALL servers             |
# | all.r.y | all.r.y                | Hard Restart (Clear Logs) ALL projects on ALL   |
# echo 'alias ssh_o="ssh -i /Users/vivek/icici_direct/key/oracle/ssh-key-2026-02-11.key ubuntu@80.225.215.187"' >> ~/.zshrc
# source ~/.zshrc

alias sm='bash "$SCRIPT_DIR/sync_master.sh"'      
alias all='bash "$SCRIPT_DIR/sync_master.sh" all'
alias all_u='bash "$SCRIPT_DIR/sync_master.sh" all_u'
alias all_d='bash "$SCRIPT_DIR/sync_master.sh" all_d'
alias all.d='all_d'
alias all.u='all_u'
alias all.st='v.st && s.st && o.st'
alias all.r='v.all && o.r'
alias all.r.y='v.all.y && o.r.y'

# === 🔄 INDIVIDUAL SERVER SYNC ===
alias v.u='bash "$SCRIPT_DIR/sync_master.sh" vivek up'
alias v.d='bash "$SCRIPT_DIR/sync_master.sh" vivek down'
alias s.u='bash "$SCRIPT_DIR/sync_master.sh" suresh up'
alias s.d='bash "$SCRIPT_DIR/sync_master.sh" suresh down'
alias b.u='bash "$SCRIPT_DIR/bandu_vivekmac.sh"'      # Custom Upload to Bandu
alias b.d='bash "$SCRIPT_DIR/sync_master.sh" bandu down'
alias o.u='bash "$SCRIPT_DIR/sync_master.sh" oracle_binance up'
alias o.d='bash "$SCRIPT_DIR/sync_master.sh" oracle_binance down'

# === 🕹️ REMOTE OPERATIONS (Smart Aliases) ===
# Direct, specific control for each algorithm and server.
# Format: <server>.<action>

# --- VIVEK (GCP) ---
alias v.st='bash "$SCRIPT_DIR/remote_vivek.sh" status'            # Check Health
alias v.setup='bash "$SCRIPT_DIR/remote_vivek.sh" setup'          # Run Setup

# Vivek Restarts (Default: Keep Logs)
alias v.ret='bash "$SCRIPT_DIR/remote_vivek.sh" restart ret'     # Restart Retire
alias v.sell='bash "$SCRIPT_DIR/remote_vivek.sh" restart sell'   # Restart Selling
alias v.sell_1='bash "$SCRIPT_DIR/remote_oracle.sh" restart selling_1' # Convenience forwarder to Oracle Selling_1
alias v.sen='bash "$SCRIPT_DIR/remote_oracle.sh" restart sensex' # Convenience forwarder to Oracle Sensex
alias v.nifty='bash "$SCRIPT_DIR/remote_vivek.sh" restart nifty' # Restart Nifty
alias v.idx='bash "$SCRIPT_DIR/remote_vivek.sh" restart idx'     # Restart index_sell (NIFTY/SENSEX option selling)
alias v.all='bash "$SCRIPT_DIR/remote_vivek.sh" restart all'     # Restart EVERYTHING

# Vivek Hard Restarts (Clear Logs) - Add '.y'
alias v.ret.y='bash "$SCRIPT_DIR/remote_vivek.sh" restart ret y'
alias v.sell.y='bash "$SCRIPT_DIR/remote_vivek.sh" restart sell y'
alias v.sell_1.y='bash "$SCRIPT_DIR/remote_oracle.sh" restart selling_1 y'
alias v.sen.y='bash "$SCRIPT_DIR/remote_oracle.sh" restart sensex y'
alias v.nifty.y='bash "$SCRIPT_DIR/remote_vivek.sh" restart nifty y'
alias v.idx.y='bash "$SCRIPT_DIR/remote_vivek.sh" restart idx y'
alias v.all.y='bash "$SCRIPT_DIR/remote_vivek.sh" restart all y'

# Vivek Single Bot Sync
alias v.ret.u="rsync -avz -e \"ssh -i \$HOME/.ssh/gcp_key\" --exclude=FONSEScripMaster.csv --exclude=parameters_cache.json --exclude=index_daily_ha_bias_cache.json --exclude='*state*.json' --exclude='calculated_greeks*.json' --exclude=option_chain_cache.json --exclude='*_daily_losses.json' --include='*.py' --include='*.json' --include='*.sh' --include='*.csv' --include=requirements.txt --exclude='*' \$HOME/ICICI_Direct/retire/ deshpande_vivek@34.26.75.26:/home/deshpande_vivek/retire/"
alias v.ret.d='rsync -avz -e "ssh -i $HOME/.ssh/gcp_key" --exclude=.git --exclude=__pycache__ --exclude=.DS_Store deshpande_vivek@34.26.75.26:/home/deshpande_vivek/retire/ $HOME/ICICI_Direct/Google/retire/'
alias v.sell.u="rsync -avz -e \"ssh -i \$HOME/.ssh/gcp_key\" --exclude=FONSEScripMaster.csv --exclude=parameters_cache.json --exclude=index_daily_ha_bias_cache.json --exclude='*state*.json' --exclude='calculated_greeks*.json' --exclude=option_chain_cache.json --exclude='*_daily_losses.json' --include='*.py' --include='*.json' --include='*.sh' --include='*.csv' --include=requirements.txt --exclude='*' \$HOME/ICICI_Direct/selling/ deshpande_vivek@34.26.75.26:/home/deshpande_vivek/selling/"
alias v.sell.d='rsync -avz -e "ssh -i $HOME/.ssh/gcp_key" --exclude=.git --exclude=__pycache__ --exclude=.DS_Store deshpande_vivek@34.26.75.26:/home/deshpande_vivek/selling/ $HOME/ICICI_Direct/Google/selling/'
alias v.nifty.u="rsync -avz -e \"ssh -i \$HOME/.ssh/gcp_key\" --exclude=FONSEScripMaster.csv --exclude=parameters_cache.json --exclude=index_daily_ha_bias_cache.json --exclude='*state*.json' --exclude='calculated_greeks*.json' --exclude=option_chain_cache.json --exclude='*_daily_losses.json' --include='*.py' --include='*.json' --include='*.sh' --include='*.csv' --exclude='*' \$HOME/ICICI_Direct/nifty/ deshpande_vivek@34.26.75.26:/home/deshpande_vivek/nifty/"
alias v.nifty.d='rsync -avz -e "ssh -i $HOME/.ssh/gcp_key" --exclude=.git --exclude=__pycache__ --exclude=.DS_Store deshpande_vivek@34.26.75.26:/home/deshpande_vivek/nifty/ $HOME/ICICI_Direct/Google/nifty/'
# index_sell. The FOLDER is sell_index at both ends; the bot, tmux session and kill script
# are index_sell. Both spellings are correct in their own place - do not "fix" either.
alias v.idx.u="rsync -avz -e \"ssh -i \$HOME/.ssh/gcp_key\" --exclude=FONSEScripMaster.csv --exclude=parameters_cache.json --exclude=index_daily_ha_bias_cache.json --exclude='*state*.json' --exclude='calculated_greeks*.json' --exclude=option_chain_cache.json --exclude='*_daily_losses.json' --include='*.py' --include='*.json' --include='*.sh' --include='*.csv' --include=requirements.txt --exclude='*' \$HOME/ICICI_Direct/sell_index/ deshpande_vivek@34.26.75.26:/home/deshpande_vivek/sell_index/"
alias v.idx.d='rsync -avz -e "ssh -i $HOME/.ssh/gcp_key" --exclude=.git --exclude=__pycache__ --exclude=.DS_Store deshpande_vivek@34.26.75.26:/home/deshpande_vivek/sell_index/ $HOME/ICICI_Direct/Google/sell_index/'

# Upload then restart only if upload succeeds
alias v.ret.ur='v.ret.u && v.ret'
alias v.sell.ur='v.sell.u && v.sell'
alias v.nifty.ur='v.nifty.u && v.nifty'
alias v.idx.ur='v.idx.u && v.idx'

alias s.rsi.ur='s.rsi.u && s.rsi'
alias s.sen.ur='s.sen.u && s.sen'

alias o.rsi.ur='o.rsi.u && o.rsi'
alias o.sell_1.ur='o.sell_1.u && o.sell_1'
alias o.sen.ur='o.sen.u && o.sen'
alias o.wk.ur='o.wk.u && o.wk'
alias o.btc.ur='o.btc.u && o.btc'
alias o.wa.ur='o.wa.u && o.wa'

alias o2.wa.ur='o2.u && o2.wa'
alias o2.str.ur='o2.u && o2.str'

# --- SURESH (AWS) ---
alias s.st='bash "$SCRIPT_DIR/remote_suresh.sh" status'
alias s.rsi='bash "$SCRIPT_DIR/remote_suresh.sh" restart'         # Restart mod_rsi
alias s.rsi.y='bash "$SCRIPT_DIR/remote_suresh.sh" restart y'     # Restart mod_rsi + Clear Logs
alias s.rs='s.rsi'        # old name, kept so muscle memory still works
alias s.rs.y='s.rsi.y'    # old name
alias s.sen='bash "$SCRIPT_DIR/remote_suresh.sh" restart sensex'  # Restart Sensex
alias s.sen.y='bash "$SCRIPT_DIR/remote_suresh.sh" restart sensex y'
alias s.wk='bash "$SCRIPT_DIR/remote_suresh.sh" restart weekly'   # Restart Weekly
alias s.wk.y='bash "$SCRIPT_DIR/remote_suresh.sh" restart weekly y'
alias s.wk.ur='s.wk.u && s.wk'

# SOCH Engine A v3.1 (PAPER bot, tmux engine_a). No .y form: the saved position is always kept.
alias s.eng='ssh -i "$HOME/ICICI_Direct/Key/suresh_oracle/ssh_suresh_oracle.key" ubuntu@140.245.15.195 "tmux kill-session -t engine_a 2>/dev/null; sleep 2; bash /home/ubuntu/engine_a/start_engine_a.sh"'
alias s.eng.u="rsync -avz -e \"ssh -i \$HOME/ICICI_Direct/Key/suresh_oracle/ssh_suresh_oracle.key\" --include='*.py' --include=engine_a_daily_closes.json --include=holidays.json --include=start_engine_a.sh --exclude='*' \$HOME/ICICI_Direct/engine_a/ ubuntu@140.245.15.195:/home/ubuntu/engine_a/"
alias s.eng.ur='s.eng.u && s.eng'
alias s.eng.d='rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/suresh_oracle/ssh_suresh_oracle.key" --include="*.log" --include="*state*.json" --include="*.corrupt" --exclude="*" ubuntu@140.245.15.195:/home/ubuntu/engine_a/ $HOME/ICICI_Direct/Ubentu/suresh/engine_a/'
alias s.setup='bash "$SCRIPT_DIR/remote_suresh.sh" setup'

# Suresh Single Bot Sync
alias s.rsi.u="rsync -avz -e \"ssh -i \$HOME/ICICI_Direct/Key/suresh_oracle/ssh_suresh_oracle.key\" --exclude=FONSEScripMaster.csv --include='*.py' --include=holidays.json --exclude='*' \$HOME/ICICI_Direct/mod_rsi/ ubuntu@140.245.15.195:/home/ubuntu/mod_rsi/"
alias s.rsi.d='rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/suresh_oracle/ssh_suresh_oracle.key" --exclude=.git --exclude=__pycache__ --exclude=.DS_Store ubuntu@140.245.15.195:/home/ubuntu/mod_rsi/ $HOME/ICICI_Direct/Ubentu/suresh/algo_suresh/'
alias s.sen.u="rsync -avz -e \"ssh -i \$HOME/ICICI_Direct/Key/suresh_oracle/ssh_suresh_oracle.key\" --exclude=FONSEScripMaster.csv --exclude=parameters_cache.json --exclude=index_daily_ha_bias_cache.json --exclude='*state*.json' --exclude='calculated_greeks*.json' --exclude=option_chain_cache.json --include='*.py' --include='*.json' --include='*.sh' --include='*.csv' --include=requirements.txt --exclude='*' \$HOME/ICICI_Direct/sensex_suresh/ ubuntu@140.245.15.195:/home/ubuntu/sensex_suresh/"
alias s.sen.d='rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/suresh_oracle/ssh_suresh_oracle.key" --exclude=.git --exclude=__pycache__ --exclude=.DS_Store ubuntu@140.245.15.195:/home/ubuntu/sensex_suresh/ $HOME/ICICI_Direct/Ubentu/suresh/sensex_suresh/'
alias s.wk.u="rsync -avz -e \"ssh -i \$HOME/ICICI_Direct/Key/suresh_oracle/ssh_suresh_oracle.key\" --include=weekly_trade.py --include=weekly_bot.py --include=entry_lock.py --include=breeze_connect_API.py --include=read_function.py --include=google_sheet_utils.py --include=api_coordinator.py --include=api_limit_state.py --include=ws_dead_alert.py --include=funds_snapshot.py --include=funds_advisor.py --include=account_book.py --include=loging_utilities.py --include=para.json --include=holidays.json --include=service_account.json --exclude='*' \$HOME/ICICI_Direct/weekly_suresh/ ubuntu@140.245.15.195:/home/ubuntu/weekly_suresh/"
alias s.wk.d='rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/suresh_oracle/ssh_suresh_oracle.key" --exclude=.git --exclude=__pycache__ --exclude=.DS_Store ubuntu@140.245.15.195:/home/ubuntu/weekly_suresh/ $HOME/ICICI_Direct/Ubentu/suresh/weekly_suresh/'

# Oracle Single Bot Sync
alias o.bin.u="rsync -avz -e \"ssh -i \$HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key\" --exclude=FONSEScripMaster.csv --exclude=parameters_cache.json --exclude=index_daily_ha_bias_cache.json --exclude='*state*.json' --exclude='calculated_greeks*.json' --exclude=option_chain_cache.json --include='*.py' --include='*.json' --include='*.sh' --include='*.csv' --include=requirements.txt --exclude='*' \$HOME/ICICI_Direct/binance/ ubuntu@80.225.215.187:/home/ubuntu/binance/"
alias o.bin.d='rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key" --exclude=.git --exclude=__pycache__ --exclude=.DS_Store ubuntu@80.225.215.187:/home/ubuntu/binance/ $HOME/ICICI_Direct/Google/binance/'
alias o.rsi.u="rsync -avz -e \"ssh -i \$HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key\" --exclude=FONSEScripMaster.csv --include='*.py' --include=holidays.json --include=vm_recorder.sh --exclude='*' \$HOME/ICICI_Direct/mod_rsi/ ubuntu@80.225.215.187:/home/ubuntu/mod_rsi/"
alias o.rsi.d='rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key" --exclude=.git --exclude=__pycache__ --exclude=.DS_Store ubuntu@80.225.215.187:/home/ubuntu/mod_rsi/ $HOME/ICICI_Direct/Google/mod_rsi/'
alias o.sell_1.u="rsync -avz -e \"ssh -i \$HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key\" --exclude=FONSEScripMaster.csv --exclude=parameters_cache.json --exclude=index_daily_ha_bias_cache.json --exclude='*state*.json' --exclude='calculated_greeks*.json' --exclude=option_chain_cache.json --include='*.py' --include='*.json' --include='*.sh' --include='*.csv' --include=requirements.txt --exclude='*' \$HOME/ICICI_Direct/selling_1/ ubuntu@80.225.215.187:/home/ubuntu/selling_1/"
alias o.sell_1.d='rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key" --exclude=.git --exclude=__pycache__ --exclude=.DS_Store ubuntu@80.225.215.187:/home/ubuntu/selling_1/ $HOME/ICICI_Direct/Google/selling_1/'
alias o.sen.u="rsync -avz -e \"ssh -i \$HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key\" --exclude=FONSEScripMaster.csv --exclude=parameters_cache.json --exclude=index_daily_ha_bias_cache.json --exclude='*state*.json' --exclude='calculated_greeks*.json' --exclude=option_chain_cache.json --include='*.py' --include='*.json' --include='*.sh' --include='*.csv' --include=requirements.txt --exclude='*' \$HOME/ICICI_Direct/sensex/ ubuntu@80.225.215.187:/home/ubuntu/sensex/"
alias o.sen.d='rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key" --exclude=.git --exclude=__pycache__ --exclude=.DS_Store ubuntu@80.225.215.187:/home/ubuntu/sensex/ $HOME/ICICI_Direct/Google/sensex/'
alias o.wk.u="rsync -avz -e \"ssh -i \$HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key\" --include=weekly_trade.py --include=weekly_bot.py --include=entry_lock.py --include=breeze_connect_API.py --include=read_function.py --include=google_sheet_utils.py --include=api_coordinator.py --include=api_limit_state.py --include=ws_dead_alert.py --include=funds_snapshot.py --include=funds_advisor.py --include=account_book.py --include=loging_utilities.py --include=para.json --include=holidays.json --include=service_account.json --exclude='*' \$HOME/ICICI_Direct/weekly/ ubuntu@80.225.215.187:/home/ubuntu/weekly/"
alias o.btc.u="rsync -avz -e \"ssh -i \$HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key\" --include='btc_opt_*.py' --include=btc_opt_run.sh --include=BTC_backtesting/ --include=BTC_backtesting/code/ --include=btc_rule.py --include=btc_data.py --include=tests/ --include=test_btc_opt_paper.py --exclude='*' \$HOME/ICICI_Direct/binance/ ubuntu@80.225.215.187:/home/ubuntu/binance/"
alias o.btc.d="rsync -avz -e \"ssh -i \$HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key\" --include=btc_opt_paper/ --include='btc_opt_paper/***' --include='btc_opt_paper_*.log' --include=app.log --exclude='*' ubuntu@80.225.215.187:/home/ubuntu/binance/ \$HOME/ICICI_Direct/Google/binance/"
# Priya's SILVERM bot: code comes from the whatsapp folder, downloads go to Google/silver_priya
alias o.wa.u='bash "$SCRIPT_DIR/sync_master.sh" oracle_silver up'
alias o.wa.d='bash "$SCRIPT_DIR/sync_master.sh" oracle_silver down'
alias o.wk.d='rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key" --exclude=.git --exclude=__pycache__ --exclude=.DS_Store ubuntu@80.225.215.187:/home/ubuntu/weekly/ $HOME/ICICI_Direct/Google/weekly/'

# --- BANDU (GCP) ---
alias b.st='bash "$SCRIPT_DIR/remote_bandu.sh" status'
alias b.setup='bash "$SCRIPT_DIR/remote_bandu.sh" setup'
# NOTE: Restart aliases for Bandu are in the 'RECENTLY ADDED' section at the end of this file.

# === ⚡ QUICK ACCESS & KILL ===
alias v='bash "$SCRIPT_DIR/remote_vivek.sh"'
alias b='bash "$SCRIPT_DIR/remote_bandu.sh"'
alias s='bash "$SCRIPT_DIR/remote_suresh.sh"'
alias o='bash "$SCRIPT_DIR/remote_oracle.sh"'

alias v.k='bash "$SCRIPT_DIR/remote_vivek.sh" kill'
alias v.k.all='bash "$SCRIPT_DIR/remote_vivek.sh" kill all'

alias b.k='bash "$SCRIPT_DIR/remote_bandu.sh" kill'
alias b.k.all='bash "$SCRIPT_DIR/remote_bandu.sh" kill all'

alias s.k='bash "$SCRIPT_DIR/remote_suresh.sh" kill'
alias s.k.all='bash "$SCRIPT_DIR/remote_suresh.sh" kill all'

alias o.k='bash "$SCRIPT_DIR/remote_oracle.sh" kill'
alias o.k.all='bash "$SCRIPT_DIR/remote_oracle.sh" kill all'

# Base Commands (for manual args)
alias rvivek='bash "$SCRIPT_DIR/remote_vivek.sh"'
alias rsuresh='bash "$SCRIPT_DIR/remote_suresh.sh"'
alias rbandu='bash "$SCRIPT_DIR/remote_bandu.sh"'

# === 🛠️ MAINTENANCE & LEGACY ===
alias cleanhist='bash "$SCRIPT_DIR/remove_duplicate.sh"'

# Legacy Syncs (For reference)
alias syncgemini='bash "$SCRIPT_DIR/sync_gemini.sh"'
alias syncgdrive='bash "$SCRIPT_DIR/syn_vivek.sh"'
alias sync.gdrive='bash "$SCRIPT_DIR/syn_vivek.sh"'
alias syncbandu='bash "$SCRIPT_DIR/bandu_vivekmac.sh"'
alias syncsuresh='bash "$SCRIPT_DIR/suresh_vivekmac.sh"'
alias syncvivek='bash "$SCRIPT_DIR/vivek_vivekmac.sh"'

# Google/AWS Direct Uploads
alias to_vivek='bash "$SCRIPT_DIR/to_google.sh"'
alias to_bandu='bash "$SCRIPT_DIR/to_google_bandu.sh"'
alias to_suresh='bash "$SCRIPT_DIR/ToAWS_suresh.sh"'

# === 🆕 RECENTLY ADDED ALIASES (for Bandu) ===
# Refactored aliases to support multiple projects on the Bandu remote.

# Bandu Restarts (Default: Keep Logs)
alias b.rsi='bash "$SCRIPT_DIR/remote_bandu.sh" restart rsi'
alias b.sell_1='bash "$SCRIPT_DIR/remote_bandu.sh" restart sell_1'
alias b.all='bash "$SCRIPT_DIR/remote_bandu.sh" restart all'

# Bandu Hard Restarts (Clear Logs) - Add '.y'
alias b.rsi.y='bash "$SCRIPT_DIR/remote_bandu.sh" restart rsi y'
alias b.sell_1.y='bash "$SCRIPT_DIR/remote_bandu.sh" restart sell_1 y'
alias b.all.y='bash "$SCRIPT_DIR/remote_bandu.sh" restart all y'

# === 🖥️ DIRECT SSH CONNECTIONS ===
alias ssh_o='ssh oracle' # Oracle VM via ~/.ssh/config
alias ssh_s_o='ssh suresh_oracle' # Suresh Oracle VM via ~/.ssh/config
alias ssh_o2='ssh -i /Users/vivek/icici_direct/key/oracle2/ssh-key-2026-02-11.key ubuntu@155.248.244.211' # second oracle VM instantance

# --- ORACLE (GCP) ---
alias o.st='bash "$SCRIPT_DIR/remote_oracle.sh" status'            # Check Health
alias o.setup='bash "$SCRIPT_DIR/remote_oracle.sh" setup'

# Oracle Restarts (Default: Keep Logs)
alias o.rsi='bash "$SCRIPT_DIR/remote_oracle.sh" restart rsi'        # Restart mod_rsi
alias o.sell_1='bash "$SCRIPT_DIR/remote_oracle.sh" restart selling_1' # Restart Selling_1
alias o.sen='bash "$SCRIPT_DIR/remote_oracle.sh" restart sensex'     # Restart Sensex
alias o.wk='bash "$SCRIPT_DIR/remote_oracle.sh" restart weekly'      # Restart weekly
alias o.btc='bash "$SCRIPT_DIR/remote_oracle.sh" restart btc_opt'     # Restart BTC options PAPER bot (tmux btc_opt)
alias o.wa='bash "$SCRIPT_DIR/remote_oracle.sh" restart silver_priya'   # Restart Priya's SILVERM bot (tmux silver_priya). o2.wa = Vivek's

# Oracle Hard Restarts (Clear Logs) - Add '.y'
alias o.rsi.y='bash "$SCRIPT_DIR/remote_oracle.sh" restart rsi y'
alias o.sell_1.y='bash "$SCRIPT_DIR/remote_oracle.sh" restart selling_1 y'
alias o.sen.y='bash "$SCRIPT_DIR/remote_oracle.sh" restart sensex y'
alias o.wk.y='bash "$SCRIPT_DIR/remote_oracle.sh" restart weekly y'

# SOCH Engine A v3.1 (PAPER bot, tmux engine_a). No .y form: the saved position is always kept.
alias o.eng='ssh -i "$HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key" ubuntu@80.225.215.187 "tmux kill-session -t engine_a 2>/dev/null; sleep 2; bash /home/ubuntu/engine_a/start_engine_a.sh"'
alias o.eng.u="rsync -avz -e \"ssh -i \$HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key\" --include='*.py' --include=engine_a_daily_closes.json --include=holidays.json --include=start_engine_a.sh --exclude='*' \$HOME/ICICI_Direct/engine_a/ ubuntu@80.225.215.187:/home/ubuntu/engine_a/"
alias o.eng.ur='o.eng.u && o.eng'
alias o.eng.d='rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key" --include="*.log" --include="*state*.json" --include="*.corrupt" --exclude="*" ubuntu@80.225.215.187:/home/ubuntu/engine_a/ $HOME/ICICI_Direct/Google/engine_a/'

# Oracle Combined Restarts (mod_rsi + Selling_1 + Sensex + Weekly + BTC paper)
# o.btc and o.wa have no .y form: both always keep their saved position (o.wa keeps two days of logs).
alias o.r='o.rsi && o.sell_1 && o.sen && o.wk && o.btc && o.wa && o.eng'
alias o.r.y='o.rsi.y && o.sell_1.y && o.sen.y && o.wk.y && o.btc && o.wa && o.eng'

# --- ORACLE 2 (GCP) ---
alias o2.st='bash "$SCRIPT_DIR/remote_oracle2.sh" status'
alias o2.wa='bash "$SCRIPT_DIR/remote_oracle2.sh" restart wa'
alias o2.wa.y='bash "$SCRIPT_DIR/remote_oracle2.sh" restart wa y'
alias o2.rok='bash "$SCRIPT_DIR/remote_oracle2.sh" restart rok'
alias o2.rok.y='bash "$SCRIPT_DIR/remote_oracle2.sh" restart rok y'
alias o2.lb='bash "$SCRIPT_DIR/remote_oracle2.sh" restart lb'
alias o2.lb.y='bash "$SCRIPT_DIR/remote_oracle2.sh" restart lb y'
alias o2.str='bash "$SCRIPT_DIR/remote_oracle2.sh" restart str'
alias o2.str.y='bash "$SCRIPT_DIR/remote_oracle2.sh" restart str y'
alias o2.all='bash "$SCRIPT_DIR/remote_oracle2.sh" restart all'
alias o2.all.y='bash "$SCRIPT_DIR/remote_oracle2.sh" restart all y'
alias o2.u='bash "$SCRIPT_DIR/sync_master.sh" oracle2 up'
alias o2.d='bash "$SCRIPT_DIR/sync_master.sh" oracle2 down'

# === 📦 MANUAL INDIVIDUAL BOT SYNC COMMANDS ===
# Use these when you want to sync only one bot, without changing existing aliases like `v.d`.

# --- Vivek GCP: RETIRE only ---
# Download only RETIRE
# rsync -avz -e "ssh -i $HOME/.ssh/gcp_key" \
#   --exclude=.git --exclude=__pycache__ --exclude=.DS_Store \
#   deshpande_vivek@34.26.75.26:/home/deshpande_vivek/retire/ \
#   $HOME/ICICI_Direct/Google/retire/

# Upload only RETIRE
# rsync -avz -e "ssh -i $HOME/.ssh/gcp_key" \
#   --exclude=FONSEScripMaster.csv \
#   --include='*.py' --include='*.json' --include='*.sh' --include='*.csv' \
#   --exclude='*' \
#   $HOME/ICICI_Direct/retire/ \
#   deshpande_vivek@34.26.75.26:/home/deshpande_vivek/retire/

# --- Suresh Oracle: mod_rsi only ---
# Download only mod_rsi
# rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/suresh_oracle/ssh_suresh_oracle.key" \
#   --exclude=.git --exclude=__pycache__ --exclude=.DS_Store \
#   ubuntu@80.225.197.254:/home/ubuntu/mod_rsi/ \
#   $HOME/ICICI_Direct/Ubentu/suresh/algo_suresh/

# Upload only mod_rsi
# rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/suresh_oracle/ssh_suresh_oracle.key" \
#   --exclude=FONSEScripMaster.csv \
#   --include='*.py' --include='*.json' --include='*.sh' --include='*.csv' \
#   --exclude='*' \
#   $HOME/ICICI_Direct/algo_suresh/ \
#   ubuntu@80.225.197.254:/home/ubuntu/mod_rsi/

# --- Oracle: mod_rsi only ---
# Download only mod_rsi
# rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key" \
#   --exclude=.git --exclude=__pycache__ --exclude=.DS_Store \
#   ubuntu@80.225.215.187:/home/ubuntu/mod_rsi/ \
#   $HOME/ICICI_Direct/Google/mod_rsi/

# Upload only mod_rsi
# rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key" \
#   --exclude=FONSEScripMaster.csv \
#   --include='*.py' --include='*.json' --include='*.sh' --include='*.csv' \
#   --exclude='*' \
#   $HOME/ICICI_Direct/mod_rsi/ \
#   ubuntu@80.225.215.187:/home/ubuntu/mod_rsi/

# --- Oracle: selling_1 only ---
# Download only selling_1
# rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key" \
#   --exclude=.git --exclude=__pycache__ --exclude=.DS_Store \
#   ubuntu@80.225.215.187:/home/ubuntu/selling_1/ \
#   $HOME/ICICI_Direct/Google/selling_1/

# Upload only selling_1
# rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key" \
#   --exclude=FONSEScripMaster.csv \
#   --include='*.py' --include='*.json' --include='*.sh' --include='*.csv' \
#   --exclude='*' \
#   $HOME/ICICI_Direct/selling_1/ \
#   ubuntu@80.225.215.187:/home/ubuntu/selling_1/

# --- Oracle: binance only ---
# Download only binance
# rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key" \
#   --exclude=.git --exclude=__pycache__ --exclude=.DS_Store \
#   ubuntu@80.225.215.187:/home/ubuntu/binance/ \
#   $HOME/ICICI_Direct/Google/binance/

# Upload only binance
# rsync -avz -e "ssh -i $HOME/ICICI_Direct/Key/oracle/ssh-key-2026-02-11.key" \
#   --exclude=FONSEScripMaster.csv \
#   --include='*.py' --include='*.json' --include='*.sh' --include='*.csv' \
#   --exclude='*' \
#   $HOME/ICICI_Direct/binance/ \
#   ubuntu@80.225.215.187:/home/ubuntu/binance/



# --- CODEX MODEL SWITCHERS (VERSIONED BACKUP + VALIDATE + AUTO-RESTART) ---
_codex_switch_model() {
  emulate -L zsh

  local to="$1"
  local model="$2"
  local provider="$3"
  local effort="$4"
  local preset="$5"
  local display_name="$6"
  local cfg="/Users/vivek/.codex/config.toml"
  local backup_dir="/Users/vivek/.codex/config-backups"
  local cli="/Applications/ChatGPT.app/Contents/Resources/codex"
  local current_model from stamp backup top

  if [[ ! -r "$cfg" ]]; then
    echo "Switch failed: cannot read $cfg"
    return 1
  fi

  current_model="$(sed -n '1,/^\[/s/^model = "\(.*\)"$/\1/p' "$cfg")"
  case "$current_model" in
    "gpt-5.5") from="codex" ;;
    "z-ai/glm-5.2") from="glm" ;;
    "moonshotai/kimi-k2.7-code") from="kimi" ;;
    "anthropic/claude-sonnet-4.6") from="claude" ;;
    *) from="unknown" ;;
  esac

  stamp="$(LC_ALL=C date +%d%b%y_%H%M | tr '[:upper:]' '[:lower:]')"

  if ! mkdir -p "$backup_dir"; then
    echo "Switch failed: cannot create $backup_dir"
    return 1
  fi

  backup="$(mktemp "$backup_dir/config.toml.${from}_${to}_${stamp}.XXXXXX")" || {
    echo "Switch failed: cannot create versioned backup"
    return 1
  }

  if ! cp -p "$cfg" "$backup"; then
    rm -f "$backup"
    echo "Switch failed: cannot copy config backup"
    return 1
  fi

  if ! sed -i "" \
    -e '1,/^\[/s/^model = /# model = /' \
    -e '1,/^\[/s/^model_provider = /# model_provider = /' \
    -e '1,/^\[/s/^model_reasoning_effort = /# model_reasoning_effort = /' \
    -e "/^# PRESET: ${preset}$/,/^$/s/^# model = /model = /" \
    -e "/^# PRESET: ${preset}$/,/^$/s/^# model_provider = /model_provider = /" \
    -e "/^# PRESET: ${preset}$/,/^$/s/^# model_reasoning_effort = /model_reasoning_effort = /" \
    "$cfg"
  then
    cp -p "$backup" "$cfg"
    echo "Switch failed; config restored from $backup"
    return 1
  fi

  top="$(sed -n '1,/^\[/p' "$cfg")"

  if [[ "$(printf '%s\n' "$top" | grep -c '^model = ')" -ne 1 ]] ||
     [[ "$(printf '%s\n' "$top" | grep -c '^model_provider = ')" -ne 1 ]] ||
     [[ "$(printf '%s\n' "$top" | grep -c '^model_reasoning_effort = ')" -ne 1 ]] ||
     ! grep -Fqx "model = \"$model\"" "$cfg" ||
     ! grep -Fqx "model_provider = \"$provider\"" "$cfg" ||
     ! grep -Fqx "model_reasoning_effort = \"$effort\"" "$cfg" ||
     ! "$cli" features list >/dev/null
  then
    cp -p "$backup" "$cfg"
    echo "Switch validation failed; config restored from $backup"
    return 1
  fi

  echo "Backup: $backup"
  echo "Switched from $from to $display_name. Restarting Codex..."
  killall Codex 2>/dev/null || true
  sleep 1
  open -a Codex
}

alias use-codex='_codex_switch_model codex "gpt-5.5" "openai" "medium" "ChatGPT GPT-5.5" "ChatGPT GPT-5.5"'
alias use-glm='_codex_switch_model glm "z-ai/glm-5.2" "zenmux" "high" "ZenMux GLM 5.2" "GLM 5.2"'
alias use-kimi='_codex_switch_model kimi "moonshotai/kimi-k2.7-code" "zenmux" "high" "ZenMux Kimi K2.7 Code" "Kimi K2.7 Code"'
alias use-claude='_codex_switch_model claude "anthropic/claude-sonnet-4.6" "zenmux" "high" "ZenMux Claude Sonnet 4.6" "Claude Sonnet 4.6"'

# === 🚨 DIAGNOSTICS & SYSTEM CHECKS ===
alias check_log='python3 "$HOME/ICICI_Direct/MAC/check_cache.py"'

# === 🧹 LOG CLEANUP ===
alias wipe.r='bash "$HOME/ICICI_Direct/MAC/wipe_restart_logs.sh"'

# run news routine
alias news='python3 "/Users/vivek/Documents/files/news_agent_mac_ready/run_morning_pipeline.py"'

# Moves .log files older than a specified number of days to the Trash.
# Usage: clean_logs [days] (Defaults to 5 days)
clean_logs() {
  local days="${1:-5}"
  find /Users/vivek/ICICI_Direct/Google /Users/vivek/ICICI_Direct/Ubentu -name "*.log" -type f -mtime +"$days" -exec mv {} ~/.Trash/ \;
  echo "Moved logs older than $days days to Trash."
}

# === 📈 MARKET DATA BOT (NIFTY & INDICES) ===
alias md.nb='bash /Users/vivek/Documents/nifty/market_data_bot/run_market_data_bot_background.sh'
alias md.yb='bash /Users/vivek/Documents/nifty/market_data_bot/run_market_data_bot_foreground.sh'
alias md.stop='pkill -f "/Users/vivek/Documents/nifty/market_data_bot/market_data_bot.py"'

# === 📊 WEEKLY ALL-BOT REPORT (Results/dashboard/build_bot_report.py) ===
# Run after 15:45 IST (or any time on a weekend / holiday). Downloads missing index / option /
# SilverM data on the spare account, re-runs each bot's backtest at 0 slippage, writes
# Results/dashboard/reports/YYYY/<date>_week.html + .pdf and latest.html / latest.pdf.
#   rpt                 # normal run
#   rpt --dry-run       # list downloads only, report to snapshots/
#   rpt --edition month # first Saturday of the month
#   rpt.d               # one-page daily check only
alias rpt='python3 /Users/vivek/ICICI_Direct/Results/dashboard/build_bot_report.py'
alias rpt.d='python3 /Users/vivek/ICICI_Direct/Results/dashboard/build_bot_report.py --edition day'

# === 📈 MARKET DATA BOT (BINANCE CRYPTO: BTC & ETH) ===
alias md.bb='bash /Users/vivek/ICICI_Direct/binance/market_data_bot/run_binance_market_data_bot_background.sh --backup'
alias md.bb_nb='bash /Users/vivek/ICICI_Direct/binance/market_data_bot/run_binance_market_data_bot_background.sh --no-backup'
alias md.by='bash /Users/vivek/ICICI_Direct/binance/market_data_bot/run_binance_market_data_bot_foreground.sh --backup'
alias md.by_nb='bash /Users/vivek/ICICI_Direct/binance/market_data_bot/run_binance_market_data_bot_foreground.sh --no-backup'
alias md.blog='tail -f /Users/vivek/ICICI_Direct/binance/logs/binance_market_data_bot_background.log'
alias md.bstop='pkill -f "/Users/vivek/ICICI_Direct/binance/market_data_bot/binance_market_data_bot.py"'

# === 📊 OPTION DATA EXTRACTION (extract_option_data.py) ===
# Pulls Log_backup + log_single for mod_rsi, sensex, selling; appends new
# rows to data_extraction/output/<bot>_quotes.csv. No date args = auto-detect
# gap since the last saved row (dd-mm-yy format for from/to).
#
# | Alias        | Usage                                   | Backup first? |
# | :---         | :---                                    | :---          |
# | fetchopt     | fetchopt [bot] [from] [to]              | No            |
# | fetchopt_bk  | fetchopt_bk [bot] [from] [to]           | Yes           |
#
# Examples:
#   fetchopt                                # all 3 bots, auto-detect gap
#   fetchopt mod_rsi 15-07-26 20-07-26      # one bot, explicit range
#   fetchopt_bk selling                     # backup selling's CSV, then append
fetchopt() {
  bot="${1:-mod_rsi,sensex,selling}"
  args=(--bot "$bot")
  [ -n "$2" ] && args+=(--from "$2")
  [ -n "$3" ] && args+=(--to "$3")
  python3 "$HOME/ICICI_Direct/data_extraction/extract_option_data.py" "${args[@]}"
}
fetchopt_bk() {
  bot="${1:-mod_rsi,sensex,selling}"
  args=(--bot "$bot" --backup)
  [ -n "$2" ] && args+=(--from "$2")
  [ -n "$3" ] && args+=(--to "$3")
  python3 "$HOME/ICICI_Direct/data_extraction/extract_option_data.py" "${args[@]}"
}

# === 🔑 SPARE CREDENTIALS TOKEN UPDATE ===
# Copies latest session token from Status_VM cell G13 to spare_credentials.json
alias spare_token='python3 /Users/vivek/Documents/nifty/data/index_options/credentials.nosync/update_spare_credentials.py'
alias sp_token='spare_token'
