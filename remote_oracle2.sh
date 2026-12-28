#!/bin/bash

# --- Configuration for Oracle 2 VM ---
REMOTE_CONN="ubuntu@155.248.244.211"
KEY_FILE="$HOME/ICICI_Direct/Key/oracle2/ssh-key-2026-02-11.key"
REMOTE_BASE_DIR="/home/ubuntu"
KILL_WHATSAPP="$REMOTE_BASE_DIR/kill_whatsapp_google.sh"
SESSIONS_LIST="whatsapp rokde line_break straddle ngrok"
EXECUTOR_PATH="$REMOTE_BASE_DIR/whatsapp/executor.py"

# --- STOP HELPERS (run on the VM, put in front of a remote command) ---
# WHY (28-12-2026): vivek_rokde.py and vivek_whatsapp.py start their worker in its own process
# session (os.setsid), so closing the tmux session stops the controller but NOT the worker. A
# `restart rok` at 09:40 left the old executor.py running beside the new one: two copies can
# send the same order twice. So: note every process under the session first, close the session,
# then stop whatever is still alive. Returns 1 if something could not be stopped.
STOP_HELPERS='
stop_pids() {
    local p i alive
    for p in "$@"; do kill "$p" 2>/dev/null; done
    for i in 1 2 3 4 5 6 7 8 9 10; do
        alive=""
        for p in "$@"; do kill -0 "$p" 2>/dev/null && alive="$alive $p"; done
        [ -z "$alive" ] && return 0
        [ "$i" = 8 ] && kill -9 $alive 2>/dev/null
        sleep 1
    done
    echo "❌ Still running:$alive"
    return 1
}
stop_session() {
    local all="" level p
    level=$(tmux list-panes -s -t "=$1" -F "#{pane_pid}" 2>/dev/null)
    [ -z "$level" ] && { echo "      $1 not found"; return 0; }
    while [ -n "$level" ]; do
        all="$all $level"
        level=$(for p in $level; do pgrep -P "$p"; done)
    done
    tmux kill-session -t "=$1" 2>/dev/null
    stop_pids $all
}
stop_program() {   # left over from an earlier restart; ^python keeps this very shell out of the match
    local left
    left=$(pgrep -f "^[^ ]*python[0-9.]* $1\$")
    [ -z "$left" ] && return 0
    echo "Stopping a leftover copy of $1: "$left
    stop_pids $left
}
'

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
    echo "  restart rok          Restart the executor only (125dayHIGH)"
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
            # WHY (16-12-2026): kill_whatsapp_google.sh KILLS 7 processes (app, executor,
            # vivek_whatsapp, vivek_rokde, whatsapp_scanner, line_break_nifty_monitor,
            # straddle_live) and then asks 6 questions with `read -n 1`, which consumes a
            # NEWLINE as its own empty answer. '$CLEAR_LOGS\ny\ny\ny\ny\n' therefore answered
            # only 3 of the 5 start prompts and left the other bots DEAD. One character per
            # prompt, no newlines: the clear-logs answer + 5 starts. Keep the 5 in step with
            # the `read` count in whatsapp/kill_whatsapp_google.sh.
            execute_remote "printf '%s' '${CLEAR_LOGS}yyyyy' | bash $KILL_WHATSAPP"
        elif [[ "$ARG2" == "rok" || "$ARG2" == "rokde" ]]; then
            echo "🔄 Restarting Rokde (Executor Controller) on Oracle 2 VM..."
            # WHY (16-12-2026): `pkill -f <file>` also matches the `bash -c` that sshd runs for
            # THIS very command, because the send-keys argument below names the same file. pkill
            # then kills its own shell and the send-keys never execute -- the bot dies and is
            # never restarted (line_break was down 21:19:11 -> 23:34:56 this way). A bracket
            # pattern does NOT help: the start command still carries the name unbracketed.
            # stop_program matches only a command line that STARTS with python, never that shell.
            # No new copy is started unless every old one is gone.
            execute_remote "$STOP_HELPERS
                { stop_session rokde && stop_program $EXECUTOR_PATH; } || { echo '❌ rokde NOT started: the old copy is still running.'; exit 1; }
                tmux new-session -d -s rokde; \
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
            # WHY (16-12-2026): `pkill -f <file>` also matches the `bash -c` that sshd runs for
            # THIS very command, because the send-keys argument below names the same file. pkill
            # then kills its own shell and the send-keys never execute -- the bot dies and is
            # never restarted (line_break was down 21:19:11 -> 23:34:56 this way). A bracket
            # pattern does NOT help: the start command still carries the name unbracketed.
            # tmux kill-session takes the pane's processes with it and matches no command line,
            # which is why the straddle branch below has never had this problem.
            execute_remote "tmux kill-session -t line_break 2>/dev/null || true; \
                $CLEAR_CMD \
                tmux new-session -d -s line_break; \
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
            echo "🔄 Restarting ALL Bots (WhatsApp, Scanner, Rokde, Line Break, Straddle) on Oracle 2 VM..."
            # WHY (16-12-2026): kill_whatsapp_google.sh KILLS 7 processes (app, executor,
            # vivek_whatsapp, vivek_rokde, whatsapp_scanner, line_break_nifty_monitor,
            # straddle_live) and then asks 6 questions with `read -n 1`, which consumes a
            # NEWLINE as its own empty answer. '$CLEAR_LOGS\ny\ny\ny\ny\n' therefore answered
            # only 3 of the 5 start prompts and left the other bots DEAD. One character per
            # prompt, no newlines: the clear-logs answer + 5 starts. Keep the 5 in step with
            # the `read` count in whatsapp/kill_whatsapp_google.sh.
            execute_remote "printf '%s' '${CLEAR_LOGS}yyyyy' | bash $KILL_WHATSAPP"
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
                execute_remote "$STOP_HELPERS
                    stop_session $s"
            done
        else
            echo "🔪 Killing tmux session '$SESSION_NAME' on Oracle 2 VM..."
            execute_remote "$STOP_HELPERS
                stop_session $SESSION_NAME"
        fi
        ;;
    *)
        usage
        ;;
esac
