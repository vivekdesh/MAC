#!/usr/bin/env python3
"""Signal-to-order delay of every real entry, read from the downloaded VM logs. Read-only.

    python3 /Users/vivek/ICICI_Direct/MAC/order_delay_report.py 01-12-2026 28-12-2026 [--all] [--csv out.csv]

Per entry: candle close -> signal -> trade bot sees it -> first order sent -> filled -> stop accepted. An entry counts only
when an order was really sent. The candle close is known only for a signal within CANDLE_SIGNAL_SECONDS of a 5-minute mark (3-minute for LB3);
other signals (re-entry, hand switch) have no candle step.
"""
import argparse
import csv
import datetime as dt
import pathlib
import re
import statistics

LOGS = pathlib.Path("/Users/vivek/ICICI_Direct/Google")
BOTS = ("selling", "retire", "sell_index", "nifty", "mod_rsi")
CANDLE_SECONDS = 300
LB3_CANDLE_SECONDS = 180            # the line-break strategy runs on 3-minute candles
CANDLE_SIGNAL_SECONDS = 120        # a later signal is not taken for a candle signal
SIGNAL_LOOKBACK_SECONDS = 60       # signal process -> trade bot
ORDER_WINDOW_SECONDS = 120         # trade bot sees the signal -> first order
FILL_WINDOW_SECONDS = 300
SILENCE_SECONDS = 5.0              # a silent stretch this long before the order is listed
SLOW_SECONDS = {"signal": 30, "seen": 3, "order": 10, "stop": 5}     # limits of the summary: close->signal, signal->seen, seen->order, fill->stop

SIGNAL = {"selling": r"SELL signal for (CE|PE) (\d+) CONFIRMED", "retire": r"\[SL_ENTRY_SIGNAL\] SELL (CE|PE) (\d+)",
          "sell_index": r"Logged event to log_single: \[(?:TTM5|LB3)\].*\bARMED (CE|PE) (\d+)", "mod_rsi": r"Data written to sheet: single_result -> "}
SEEN = {"selling": r"SELL signal received for (CE|PE) (\d+)", "retire": r"SELL placement armed for (CE|PE) (\d+)",
        "sell_index": r"SELL signal received for (CE|PE) (\d+)", "nifty": r"- \[NIFTY-TRADE\] New (LONG|SHORT) signal detected",
        "mod_rsi": r"- BUY: No existing (CE|PE) position\. Placing GTT order for (?:CE|PE) (\d+)"}
SENT = {"nifty": r"ORDER PLACE: Sending options order: .*'action': 'Sell'", "mod_rsi": r"GTT: 3-leg order \d+ placed"}
SENT_DEFAULT = r"Endpoint: order_place \| Params: .*action=Sell"
ACCEPTED = r"(?:Order placement request successful\. Order ID: |ORDER SUCCESS: Order ID: )(\w+)"
STEPS = ("signal", "seen", "order", "fill", "stop", "total")


def read(path):
    """[(time, line)] of the time-stamped lines."""
    out = []
    if path.exists():
        with open(path, errors="replace") as f:
            for line in f:
                try:
                    out.append((dt.datetime.strptime(line[:23], "%Y-%m-%d %H:%M:%S,%f"), line.rstrip()))
                except ValueError:
                    continue
    return out


def day_lines(bot, day, name):
    """The day's rotated file, or the running file when it was not rotated yet."""
    lines = read(LOGS / bot / f"{name}_{day:%d%b%y}.log") or read(LOGS / bot / f"{name}.log")
    return [x for x in lines if x[0].date() == day]


def first(lines, pattern, start, seconds):
    for when, line in lines:
        if start <= when <= start + dt.timedelta(seconds=seconds) and (hit := re.search(pattern, line)):
            return when, hit
    return None, None


def entries(bot, day):
    """(finished entries, signals the trade bot saw without sending an order)."""
    trade, found, unsent = day_lines(bot, day, "app"), [], 0
    signals = trade if bot in ("sell_index", "nifty") else day_lines(bot, day, "app_single")
    looks = [(when, hit) for when, line in trade if (hit := re.search(SEEN[bot], line)) and "Message logged" not in line and "Data written" not in line]
    for n, (seen, hit) in enumerate(looks):
        sent, _ = first(trade, SENT.get(bot, SENT_DEFAULT), seen, ORDER_WINDOW_SECONDS)
        if sent is None or (n + 1 < len(looks) and sent >= looks[n + 1][0]):      # refused, or the order belongs to the next signal
            unsent += 1
            continue
        if bot == "nifty":
            signal, candle, name = seen, CANDLE_SECONDS, hit.group(1)
        else:
            name = " ".join(hit.groups())
            signal, candle = None, CANDLE_SECONDS
            for when, text in signals:
                if seen - dt.timedelta(seconds=SIGNAL_LOOKBACK_SECONDS) <= when <= seen and (s := re.search(SIGNAL[bot], text)) and (
                        not s.groups() or s.groups() == hit.groups()):
                    signal, candle = when, LB3_CANDLE_SECONDS if "[LB3" in text else CANDLE_SECONDS
        row = {"bot": bot, "day": day, "name": name, "seen_at": seen, "sent": sent}
        if signal:
            close = signal - dt.timedelta(seconds=(signal - dt.datetime.combine(day, dt.time())).total_seconds() % candle)
            if (signal - close).total_seconds() <= CANDLE_SIGNAL_SECONDS:
                row["signal"], row["total"] = (signal - close).total_seconds(), (sent - close).total_seconds()
            row["seen"] = (seen - signal).total_seconds()
        row["order"] = (sent - seen).total_seconds()
        stamps = [when for when, _ in trade if seen <= when <= sent]
        gaps = [((b - a).total_seconds(), a) for a, b in zip(stamps, stamps[1:])]
        if gaps and max(gaps)[0] >= SILENCE_SECONDS:
            row["silent"], row["silent_from"] = max(gaps)
        if bot != "mod_rsi":                # its stop is part of the GTT order
            filled, stop, at = None, None, sent
            for _ in range(6):              # an unfilled order is replaced
                at, order = first(trade, ACCEPTED, at, ORDER_WINDOW_SECONDS)
                if at is None:
                    break
                filled, _ = first(trade, rf"WS: Order {order.group(1)} status updated to Executed", sent, FILL_WINDOW_SECONDS)
                if filled:
                    stop, _ = first(trade, ACCEPTED, max(filled, at + dt.timedelta(milliseconds=1)), ORDER_WINDOW_SECONDS)
                    row["fill"] = (filled - sent).total_seconds()
                    if stop:
                        row["stop"] = (stop - filled).total_seconds()
                    break
                at += dt.timedelta(milliseconds=1)
        found.append(row)
    return found, unsent


def text(value):
    return f"{value:6.1f}" if value is not None else "     -"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("start")
    parser.add_argument("end", nargs="?")
    parser.add_argument("--all", action="store_true", help="list every entry, not only the slow ones")
    parser.add_argument("--csv")
    args = parser.parse_args()
    start = dt.datetime.strptime(args.start, "%d-%m-%Y").date()
    end = dt.datetime.strptime(args.end or args.start, "%d-%m-%Y").date()
    rows, days = [], [start + dt.timedelta(days=n) for n in range((end - start).days + 1)]
    head = "close->signal  signal->seen  seen->order  order->fill  fill->stop  close->order".split("  ")
    print(f"Seconds, {start:%d-%m-%Y} to {end:%d-%m-%Y}: median / worst (entries measured)")
    print(f"{'bot':<11}{'days':>5}{'entries':>8}{'no order':>9}  " + "".join(f"{h:>21}" for h in head))
    for bot in BOTS:
        have = [d for d in days if day_lines(bot, d, "app")]
        results = [entries(bot, d) for d in have]
        mine, unsent = [r for found, _ in results for r in found], sum(n for _, n in results)
        rows += mine
        cells = []
        for step in STEPS:
            values = [r[step] for r in mine if step in r]
            cells.append(f"{statistics.median(values):.1f} / {max(values):.1f} ({len(values)})" if values else "-")
        print(f"{bot:<11}{len(have):>5}{len(mine):>8}{unsent:>9}  " + "".join(f"{c:>21}" for c in cells))
        missing = [f"{d:%d-%m}" for d in days if d.weekday() < 5 and d not in have]
        if missing:
            print(f"{'':<11} no log lines on weekdays: {', '.join(missing)}")
    slow = [r for r in rows if args.all or any(r.get(k, 0) > limit for k, limit in SLOW_SECONDS.items())]
    print(f"\n{'All' if args.all else 'Slow'} entries ({len(slow)} of {len(rows)}); limits in seconds: {SLOW_SECONDS}")
    print(f"{'bot':<11}{'signal seen at':<20}{'':<11}" + "".join(f"{s:>7}" for s in STEPS) + "   longest silence before the order")
    for r in slow:
        silence = f"{r['silent']:.1f} s from {r['silent_from']:%H:%M:%S}" if "silent" in r else ""
        print(f"{r['bot']:<11}{r['seen_at']:%d-%m-%Y %H:%M:%S} {r['name']:<11}" + "".join(" " + text(r.get(s)) for s in STEPS) + "   " + silence)
    if args.csv:
        with open(args.csv, "w", newline="") as f:
            out = csv.DictWriter(f, ["bot", "day", "name", "seen_at", "sent", *STEPS, "silent", "silent_from"])
            out.writeheader()
            out.writerows(rows)


if __name__ == "__main__":
    main()
