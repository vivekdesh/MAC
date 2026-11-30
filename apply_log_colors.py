#!/usr/bin/env python3
"""Colour the bots' log tabs (Logs + log_single) with Google Sheets conditional-format rules.

One-time setup, safe to re-run. The rules live inside each spreadsheet, so Google colours
every row (old and new) by its text with ZERO API calls from the running bots and no bot
code change. Idea taken from the funds advisor's coloured [FUNDS-*] rows (30-11-2026).

Usage:
    python3 /Users/vivek/ICICI_Direct/MAC/apply_log_colors.py nifty            # one bot
    python3 /Users/vivek/ICICI_Direct/MAC/apply_log_colors.py nifty retire     # several
    python3 /Users/vivek/ICICI_Direct/MAC/apply_log_colors.py --all
    python3 /Users/vivek/ICICI_Direct/MAC/apply_log_colors.py --dry-run nifty  # read only
    python3 /Users/vivek/ICICI_Direct/MAC/apply_log_colors.py --remove nifty   # undo
    python3 /Users/vivek/ICICI_Direct/MAC/apply_log_colors.py --clear-paint weekly   # + reset old row paint

API cost per bot: 1 metadata read + 1 batch_update write (all tabs in one request).

WHY a marker inside the formula: conditional-format rules carry no name. Every rule this
script adds contains N("logcolor-v1") (always 0), so a re-run or --remove finds and replaces
ONLY its own rules and never touches rules someone else added.
"""
import argparse
import json
import os
import sys

ROOT_DIR = "/Users/vivek/ICICI_Direct"
BOTS = ("selling", "sell_index", "retire", "nifty", "mod_rsi", "weekly", "sensex", "whatsapp",
        "weekly_suresh", "algo_suresh")      # Suresh's own sheets (their para.json + service_account.json)
CLEAR_PAINT_TAB = "log_single"               # --clear-paint resets fixed colour here only
LOG_TABS = ("Logs", "log_single")
RULE_MARKER = 'N("logcolor-v1")'
# Columns coloured per tab. log_single = A:D, the same block the night Cleaning.gs script cuts
# (processSheetData(..., 'log_single', 2, 1, 4, ...)), so colour never sits outside the log rows.
TAB_COLUMNS = {"Logs": 5, "log_single": 4}      # Logs A:E, log_single A:D
MESSAGE_COLUMN = "B"

# Same tints as funds_advisor.LOG_ROW_COLORS so funds rows look unchanged.
STYLE_RED = {"bg": (0.988, 0.886, 0.882), "fg": (0.65, 0.08, 0.08), "bold": True}
STYLE_GREEN = {"bg": (0.886, 0.961, 0.902), "fg": (0.08, 0.42, 0.16), "bold": False}
STYLE_AMBER = {"bg": (1.0, 0.957, 0.800), "fg": (0.45, 0.30, 0.0), "bold": True}
STYLE_BLUE = {"bg": (0.878, 0.922, 0.988), "fg": (0.10, 0.25, 0.55), "bold": False}
STYLE_GRAY = {"bg": (0.93, 0.93, 0.93), "fg": (0.35, 0.35, 0.35), "bold": False}

# First match wins (top to bottom). RE2 regex, case-insensitive. Funds tags come first so a
# funds row is never re-coloured by a word inside its text.
COLOR_RULES = (
    ("FUNDS-RED", r"\[FUNDS-RED\]", STYLE_RED),
    ("FUNDS-GREEN", r"\[FUNDS-GREEN\]", STYLE_GREEN),
    ("FUNDS-YELLOW", r"\[FUNDS-YELLOW\]", STYLE_AMBER),
    ("FUNDS-GRAY", r"\[FUNDS-GRAY\]", STYLE_GRAY),
    # Routine morning/pre-entry funds line: its "blocked 47,549.62" field would otherwise hit AMBER BLOCKED.
    ("FUNDS-SNAPSHOT", r"FUNDS SNAPSHOT", STYLE_GRAY),
    ("RED", r"P&L=-|EMERGENCY|BROKER SL EXECUTED|ERROR|FAILED|REJECT|EXPIRED|WS-DEAD|NAKED", STYLE_RED),
    ("GREEN", r"P&L=\+?[1-9]|ENTRY CONFIRMED|TARGET HIT", STYLE_GREEN),
    ("AMBER", r"TRAIL SL|DELTA ROLL|SQ OFF|SQUARE-OFF|EXIT_PENDING|WARNING|ENTRY CUTOFF|RETRY|BLOCKED", STYLE_AMBER),
    ("BLUE", r"SIGNAL|CONFIRMED", STYLE_BLUE),
    ("GRAY", r"\[HOLD\]|STARTED|INITIALIZED|TIME CHECK OK|DIAGNOSTICS|OUTSIDE TRADING|MARKET IS CLOSED", STYLE_GRAY),
)


def _rgb(t):
    return {"red": t[0], "green": t[1], "blue": t[2]}


def rule_formula(regex):
    """Custom formula for row 1 of the range; Sheets shifts it per row."""
    return f'=AND({RULE_MARKER}=0, REGEXMATCH(TO_TEXT(${MESSAGE_COLUMN}1), "(?i){regex}"))'


def build_add_requests(sheet_id, start_index, num_columns):
    """addConditionalFormatRule requests for one tab, appended after existing rules."""
    reqs = []
    for i, (_name, regex, style) in enumerate(COLOR_RULES):
        reqs.append({"addConditionalFormatRule": {"index": start_index + i, "rule": {
            "ranges": [{"sheetId": sheet_id, "startColumnIndex": 0, "endColumnIndex": num_columns}],
            "booleanRule": {
                "condition": {"type": "CUSTOM_FORMULA", "values": [{"userEnteredValue": rule_formula(regex)}]},
                "format": {"backgroundColor": _rgb(style["bg"]),
                           "textFormat": {"bold": style["bold"], "foregroundColor": _rgb(style["fg"])}},
            }}}})
    return reqs


def build_clear_paint_request(sheet_id):
    """Reset fixed background/text colour on log_single A:D from row 2 (old funds_advisor paint).

    WHY (30-11-2026): funds_advisor painted each [FUNDS-*] row; the night script clears only the
    text, so the paint stayed and the next day's unrelated message in that row showed a stale colour.
    """
    return {"repeatCell": {
        "range": {"sheetId": sheet_id, "startRowIndex": 1, "startColumnIndex": 0,
                  "endColumnIndex": TAB_COLUMNS[CLEAR_PAINT_TAB]},
        "cell": {"userEnteredFormat": {}},
        "fields": "userEnteredFormat(backgroundColor,textFormat(bold,foregroundColor))"}}


def _is_ours(rule):
    vals = (((rule.get("booleanRule") or {}).get("condition") or {}).get("values") or [])
    return any(RULE_MARKER in str(v.get("userEnteredValue", "")) for v in vals)


def plan_requests(metadata, remove_only=False, clear_paint=False):
    """Return (requests, report_lines) for one spreadsheet's metadata dict."""
    reqs, report = [], []
    found = {}
    for sh in metadata.get("sheets", []):
        title = sh.get("properties", {}).get("title")
        if title in LOG_TABS:
            found[title] = sh
    for tab in LOG_TABS:
        sh = found.get(tab)
        if sh is None:
            report.append(f"  {tab}: tab not found, skipped")
            continue
        sid = sh["properties"]["sheetId"]
        rules = sh.get("conditionalFormats", []) or []
        ours = [i for i, r in enumerate(rules) if _is_ours(r)]
        others = len(rules) - len(ours)
        for i in sorted(ours, reverse=True):          # delete from the bottom so indexes stay valid
            reqs.append({"deleteConditionalFormatRule": {"sheetId": sid, "index": i}})
        if remove_only:
            report.append(f"  {tab}: remove {len(ours)} colour rules (other rules kept: {others})")
        else:
            reqs.extend(build_add_requests(sid, others, TAB_COLUMNS[tab]))
            report.append(f"  {tab}: replace {len(ours)} -> add {len(COLOR_RULES)} colour rules "
                          f"(other rules kept: {others})")
        if clear_paint and tab == CLEAR_PAINT_TAB:
            reqs.append(build_clear_paint_request(sid))
            report.append(f"  {tab}: clear fixed paint A:D from row 2")
    return reqs, report


def _spreadsheet_key(bot):
    with open(os.path.join(ROOT_DIR, bot, "para.json")) as fh:
        return json.load(fh)["SPREADSHEET_KEY"]


def run_bot(gc, bot, dry_run=False, remove_only=False, clear_paint=False):
    sh = gc.open_by_key(_spreadsheet_key(bot))
    meta = sh.fetch_sheet_metadata(params={
        "fields": "sheets(properties(sheetId,title),conditionalFormats)"})
    reqs, report = plan_requests(meta, remove_only=remove_only, clear_paint=clear_paint)
    print(f"[{bot}] {sh.title}")
    for line in report:
        print(line)
    if dry_run or not reqs:
        print("  (dry run, nothing written)" if dry_run else "  nothing to do")
        return reqs
    sh.batch_update({"requests": reqs})
    print(f"  written: {len(reqs)} requests in 1 batch_update")
    return reqs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("bots", nargs="*", help=f"any of: {' '.join(BOTS)}")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--remove", action="store_true")
    ap.add_argument("--clear-paint", action="store_true", help="also reset fixed colour on log_single A:D")
    args = ap.parse_args(argv)
    bots = list(BOTS) if args.all else args.bots
    bad = [b for b in bots if b not in BOTS]
    if not bots or bad:
        ap.error(f"choose bots from {BOTS} or --all (bad: {bad})")
    import gspread
    rc = 0
    for bot in bots:
        try:
            # Each bot's own service account: the sheets are shared per bot, not globally.
            gc = gspread.service_account(filename=os.path.join(ROOT_DIR, bot, "service_account.json"))
            run_bot(gc, bot, dry_run=args.dry_run, remove_only=args.remove, clear_paint=args.clear_paint)
        except Exception as exc:                       # one bad sheet must not stop the rest
            print(f"[{bot}] FAILED: {exc}")
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
