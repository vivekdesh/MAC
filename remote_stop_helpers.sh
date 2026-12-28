#!/bin/bash
# Shared by remote_oracle2.sh, remote_oracle.sh, remote_vivek.sh and remote_suresh.sh (sourced, not run).

# --- STOP HELPERS (run on the VM, put in front of a remote command) ---
# WHY (28-12-2026): vivek_rokde.py, vivek_whatsapp.py and the *_single controllers start their
# worker in its own process session (os.setsid), so closing the tmux session stops the
# controller but NOT the worker. A `restart rok` at 09:40 left the old executor.py running
# beside the new one: two copies can send the same order twice. So: note every process under
# the session first, close the session, then stop whatever is still alive (forced after 7 s).
# stop_* return 1 if something could not be stopped. No single quote may appear below.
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
stop_all_or_refuse() {   # stop_all_or_refuse "<sessions>" "<worker paths>": ends the remote command if a copy survives
    local s ok=1
    for s in $1; do stop_session "$s" || ok=0; done
    for s in $2; do stop_program "$s" || ok=0; done
    [ "$ok" = 1 ] && return 0
    echo "❌ $1 NOT started: an old copy is still running."
    exit 1
}
stop_program() {   # left over from an earlier restart; ^python keeps this very shell out of the match
    local left
    left=$(pgrep -f "^[^ ]*python[0-9.]* $1\$")
    [ -z "$left" ] && return 0
    echo "Stopping a leftover copy of $1: "$left
    stop_pids $left
}
'
