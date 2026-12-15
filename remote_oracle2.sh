#!/bin/bash

# --- Configuration for Oracle 2 VM ---
REMOTE_CONN="ubuntu@155.248.244.211"
KEY_FILE="$HOME/ICICI_Direct/Key/oracle2/ssh-key-2026-02-11.key"
REMOTE_BASE_DIR="/home/ubuntu"
KILL_WHATSAPP="$REMOTE_BASE_DIR/kill_whatsapp_google.sh"
SESSIONS_LIST="whatsapp rokde line_break straddle ngrok"

# --- TMUX HEALTH SCRIPT ---
TMUX_HEALTH_CMD=' 
sessions="'"$SESSIONS_LIST"'"

echo "================ TMUX PROCESS HEALTH (ORACLE 2) ================"
for s in $sessions; do
  if tmux has-session -t "$s" 2>/dev/null; then
    echo "Session: $s"

    tmux list-panes -t "$s" -F "#{pane_index} #{pane_pid}" | \
    while read -r pane ppid; do

      child=$(pgrep -P "$ppid" | head -n 1)

      if [[ -z "$child" ]]; then
        echo "  Pane $pane | PID $ppid"
        echo "    ⚠ DEAD or IDLE (shell only)"
      else
        cmd=$(ps -o cmd= -p "$child")
        echo "  Pane $pane | Shell PID $ppid"
        echo "    ▶ Program PID $child"
        echo "    ▶ Program CMD: $cmd"
      fi

    done
  else
    echo "Session: $s ❌ NOT RUNNING"
  fi
done

echo ""
echo "--- LOG FILE SIZES ---"
find whatsapp -maxdepth 2 -name "*.log" -exec ls -lh {} + 2>/dev/null | awk "{print \$5, \$9}"
echo "============================================================"
'

usage() {
    echo "Usage: $0 [command] [args]"
    echo "Commands:"
    echo "  status               Check running processes and tmux sessions"
    echo "  restart wa [y|n]     Restart WhatsApp Bot"
    echo "  kill <session|all>   Kill specific tmux session or all"
    exit 1
}

if [ -z "$1" ]; then usage; fi

COMMAND=$1
ARG2=$2
ARG3=$3

execute_remote() {
    local remote_command="$1"
    ssh -i "$KEY_FILE" "$REMOTE_CONN" "$remote_command"
}

case "$COMMAND" in
    "status")
        echo "🔍 Checking STATUS on Oracle 2 VM..."
        execute_remote "$TMUX_HEALTH_CMD"
        ;;
    "restart")
        CLEAR_LOGS=${ARG3:-n}
        if [[ "$ARG2" == "wa" || "$ARG2" == "whatsapp" ]]; then
            echo "🔄 Restarting WhatsApp Bot on Oracle 2 VM..."
            execute_remote "printf '$CLEAR_LOGS\ny\ny\ny\ny\n' | bash $KILL_WHATSAPP"
        elif [[ "$ARG2" == "rok" || "$ARG2" == "rokde" ]]; then
            echo "🔄 Restarting Rokde (Executor Controller) on Oracle 2 VM..."
            execute_remote "pkill -9 -f 'vivek_rokde.py' || true; \
                tmux has-session -t rokde 2>/dev/null || tmux new-session -d -s rokde; \
                tmux send-keys -t rokde 'clear' Enter; \
                tmux send-keys -t rokde 'cd /home/ubuntu/whatsapp' Enter; \
                tmux send-keys -t rokde 'source ~/myenv/bin/activate' Enter; \
                tmux send-keys -t rokde '/home/ubuntu/myenv/bin/python vivek_rokde.py' Enter"
        elif [[ "$ARG2" == "lb" || "$ARG2" == "line_break" ]]; then
            echo "🔄 Restarting Line Break Monitor on Oracle 2 VM..."
            CLEAR_CMD=""
            if [[ "$CLEAR_LOGS" =~ ^[Yy]$ ]]; then
                CLEAR_CMD="> /home/ubuntu/whatsapp/line_break_monitor.log && echo 'Cleared line_break_monitor.log' &&"
            fi
            execute_remote "pkill -9 -f 'line_break_nifty_monitor.py' || true; \
                $CLEAR_CMD \
                tmux has-session -t line_break 2>/dev/null || tmux new-session -d -s line_break; \
                tmux send-keys -t line_break 'clear' Enter; \
                tmux send-keys -t line_break 'cd /home/ubuntu/whatsapp' Enter; \
                tmux send-keys -t line_break 'source ~/myenv/bin/activate' Enter; \
                tmux send-keys -t line_break '/home/ubuntu/myenv/bin/python3 line_break_nifty_monitor.py' Enter"
        elif [[ "$ARG2" == "straddle" || "$ARG2" == "str" ]]; then
            echo "🔄 Restarting Straddle Live Bot on Oracle 2 VM..."
            CLEAR_CMD=""
            if [[ "$CLEAR_LOGS" =~ ^[Yy]$ ]]; then
                CLEAR_CMD="> /home/ubuntu/whatsapp/straddle.log && echo 'Cleared straddle.log' &&"
            fi
            execute_remote "tmux kill-session -t straddle 2>/dev/null || true; \
                $CLEAR_CMD \
                tmux new-session -d -s straddle; \
                tmux send-keys -t straddle 'clear' Enter; \
                tmux send-keys -t straddle 'cd /home/ubuntu/whatsapp' Enter; \
                tmux send-keys -t straddle 'source ~/myenv/bin/activate' Enter; \
                tmux send-keys -t straddle '/home/ubuntu/myenv/bin/python3 straddle_live.py' Enter"
        elif [[ "$ARG2" == "all" ]]; then
            echo "🔄 Restarting ALL Bots (WhatsApp, Rokde, Line Break) on Oracle 2 VM..."
            execute_remote "printf '$CLEAR_LOGS\ny\ny\ny\ny\n' | bash $KILL_WHATSAPP"
        else
            echo "❌ Unknown project for restart: $ARG2"
            usage
        fi
        ;;
    "kill")
        SESSION_NAME=$ARG2
        if [ -z "$SESSION_NAME" ]; then
            echo "❌ Error: Please provide a session name or 'all'."
            usage
        fi

        if [ "$SESSION_NAME" == "all" ]; then
            echo "🔪 Killing ALL tmux sessions on Oracle 2 VM..."
            for s in $SESSIONS_LIST; do
                echo "   -> Killing $s"
                execute_remote "tmux kill-session -t $s 2>/dev/null || echo '      $s not found'"
            done
        else
            echo "🔪 Killing tmux session '$SESSION_NAME' on Oracle 2 VM..."
            execute_remote "tmux kill-session -t $SESSION_NAME"
        fi
        ;;
    *)
        usage
        ;;
esac
