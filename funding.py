#!/usr/bin/env python3
"""funding-calc: what holding a perpetual futures position costs in funding.

Convention: with a positive funding rate longs pay shorts, with a negative
rate shorts pay longs. Rates are given in percent per funding interval.
"""
import argparse
import sys

HOURS_PER_YEAR = 24 * 365


def funding_payment(notional, rate_percent, periods, side="long"):
    """Signed funding for the whole holding time: positive = you pay,
    negative = you receive."""
    if notional <= 0:
        raise ValueError("notional must be greater than 0")
    if periods < 0:
        raise ValueError("periods must be >= 0")
    if side not in ("long", "short"):
        raise ValueError("side must be 'long' or 'short'")
    direction = 1 if side == "long" else -1
    return direction * notional * rate_percent / 100 * periods


def apr(rate_percent, interval_hours):
    """Simple (non-compounded) yearly rate in percent for a funding rate."""
    if interval_hours <= 0:
        raise ValueError("interval must be greater than 0")
    return rate_percent * HOURS_PER_YEAR / interval_hours


def analyze(notional, rate_percent, interval_hours, hours, side="long", leverage=None):
    """Return a dict with the funding cost over `hours` of holding."""
    if interval_hours <= 0:
        raise ValueError("interval must be greater than 0")
    if hours < 0:
        raise ValueError("hours must be >= 0")
    periods = hours / interval_hours
    payment = funding_payment(notional, rate_percent, periods, side)
    direction = 1 if side == "long" else -1
    result = {
        "periods": periods,
        "payment": payment,
        "percent_of_notional": payment / notional * 100,
        "apr": direction * apr(rate_percent, interval_hours),
    }
    if leverage is not None:
        if leverage <= 0:
            raise ValueError("leverage must be greater than 0")
        margin = notional / leverage
        result["margin"] = margin
        result["percent_of_margin"] = payment / margin * 100
    return result


def format_result(r, side):
    verb = "PAY" if r["payment"] > 0 else "RECEIVE" if r["payment"] < 0 else "pay nothing"
    lines = [
        f"Side:               {side.upper()}",
        f"Funding periods:    {r['periods']:.2f}",
        f"Funding:            you {verb} ${abs(r['payment']):,.2f}"
        if r["payment"] != 0
        else "Funding:            you pay nothing",
        f"As % of notional:   {r['percent_of_notional']:+.4f}%",
        f"Annualized (APR):   {r['apr']:+.2f}% (positive = cost to you)",
    ]
    if "margin" in r:
        lines.insert(4, f"As % of margin:     {r['percent_of_margin']:+.2f}% (margin ${r['margin']:,.2f})")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Perpetual futures funding calculator")
    parser.add_argument("--notional", type=float, required=True, help="position size in USD")
    parser.add_argument("--rate", type=float, required=True,
                        help="funding rate in percent per interval (e.g. 0.01)")
    parser.add_argument("--interval", type=float, default=8, help="funding interval in hours (default 8)")
    parser.add_argument("--hours", type=float, required=True, help="how long you hold the position, in hours")
    parser.add_argument("--side", choices=["long", "short"], default="long")
    parser.add_argument("--leverage", type=float, help="optional, shows funding as % of margin")
    args = parser.parse_args(argv)
    try:
        result = analyze(args.notional, args.rate, args.interval, args.hours, args.side, args.leverage)
    except ValueError as exc:
        parser.error(str(exc))
    print(format_result(result, args.side))


if __name__ == "__main__":
    main(sys.argv[1:])
