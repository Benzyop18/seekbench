"""Compare disk head movement for a single batch of requests."""
import argparse
import json
import sys
from itertools import pairwise


def compare(head, requests, *, summary=False):
    """Compare routes for an iterable of requests, omitting paths in summary mode."""
    requests = list(requests)
    if head < 0 or any(x < 0 for x in requests):
        raise ValueError("Track numbers must be nonnegative")
    if summary:
        # A LOOK sweep reaches its first extreme, then crosses the request span.
        first = min(requests, default=head)
        last = max(requests, default=head)
        span = last - first
        fcfs = abs(head - requests[0]) if requests else 0
        fcfs += sum(abs(a - b) for a, b in pairwise(requests))
        left = abs(head - first) + span
        right = abs(head - last) + span
        if first >= head or last <= head:
            # With requests on only one side, neither route reverses.
            left = right = max(last - head, head - first)
        return {
            "FCFS": {"tracks": fcfs},
            "LOOK-left": {"tracks": left},
            "LOOK-right": {"tracks": right},
        }

    low = sorted(x for x in requests if x < head)
    high = sorted(x for x in requests if x > head)
    here = [head] * requests.count(head)
    orders = {
        "FCFS": requests,
        "LOOK-left": here + low[::-1] + high,
        "LOOK-right": here + high + low[::-1],
    }
    results = {}
    for name, order in orders.items():
        path = [head, *order]
        distance = sum(abs(a - b) for a, b in pairwise(path))
        results[name] = {"tracks": distance, "path": path}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("head", type=int)
    parser.add_argument("requests", nargs="+", help="track numbers or - for standard input")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true", help="print routes as JSON")
    output.add_argument("--summary", action="store_true", help="show only ranked distances")
    args = parser.parse_args()
    try:
        tokens = sys.stdin.read().split() if args.requests == ["-"] else args.requests
        if not tokens:
            parser.error("expected at least one track on standard input")
        results = compare(args.head, map(int, tokens), summary=args.summary)
    except ValueError as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(results))
    else:
        for name, row in sorted(results.items(), key=lambda item: item[1]["tracks"]):
            route = "" if args.summary else "   " + " -> ".join(map(str, row["path"]))
            print(f"{name:12} {row['tracks']:6} tracks{route}")
