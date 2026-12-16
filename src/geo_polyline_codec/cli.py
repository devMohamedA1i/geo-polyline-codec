"""CLI for geo-polyline-codec."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import decode_polyline, encode_polyline, route_length_m, simplify


def build_parser():
    p = argparse.ArgumentParser(
        prog="geo-polyline-codec", description="Google polyline encode/decode and simplification."
    )
    sub = p.add_subparsers(dest="command", required=True)
    enc = sub.add_parser("encode", help="encode lat,lon points file (JSONL or demo)")
    enc.add_argument("points", nargs="?", default="-")
    enc.add_argument("--precision", type=int, default=5)
    dec = sub.add_parser("decode", help="decode a polyline string")
    dec.add_argument("encoded")
    dec.add_argument("--precision", type=int, default=5)
    simp = sub.add_parser("simplify", help="Douglas-Peucker simplify points")
    simp.add_argument("points", nargs="?", default="-")
    simp.add_argument("--epsilon", type=float, required=True)
    for cmd in (enc, dec, simp):
        cmd.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _load_points(text):
    points = []
    for line in str(text).splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("["):
            points.append(tuple(json.loads(line)))
        else:
            lat, _, lon = line.partition(",")
            points.append((float(lat), float(lon)))
    return points


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "decode":
            points = decode_polyline(args.encoded, precision=args.precision)
            result = {"points": points, "length_m": round(route_length_m(points), 2)}
        else:
            text = (
                sys.stdin.read()
                if str(args.points) == "-"
                else Path(args.points).read_text(encoding="utf-8")
            )
            points = _load_points(text) or [(38.5, -120.2), (40.7, -120.95), (43.252, -126.453)]
            if args.command == "encode":
                result = {"encoded": encode_polyline(points, precision=args.precision)}
            else:
                simplified = simplify(points, args.epsilon)
                result = {
                    "points": simplified,
                    "count": len(simplified),
                    "original_count": len(points),
                }
        print(json.dumps(result, indent=2) if args.json else result)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
