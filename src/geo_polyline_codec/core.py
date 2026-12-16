"""Google Encoded Polyline codec and Douglas-Peucker simplification."""

from __future__ import annotations

import math


def _encode_value(value):
    value = ~(value << 1) if value < 0 else value << 1
    out = []
    while value >= 0x20:
        out.append(chr((0x20 | (value & 0x1F)) + 63))
        value >>= 5
    out.append(chr(value + 63))
    return "".join(out)


def _decode_value(text, index):
    result = 0
    shift = 0
    while True:
        byte = ord(text[index]) - 63
        index += 1
        result |= (byte & 0x1F) << shift
        shift += 5
        if byte < 0x20:
            break
    if result & 1:
        result = ~(result >> 1)
    else:
        result >>= 1
    return result, index


def encode_polyline(points, precision=5):
    factor = 10**precision
    prev_lat = prev_lng = 0
    out = []
    for lat, lng in points or []:
        ilat = int(round(float(lat) * factor))
        ilng = int(round(float(lng) * factor))
        out.append(_encode_value(ilat - prev_lat))
        out.append(_encode_value(ilng - prev_lng))
        prev_lat, prev_lng = ilat, ilng
    return "".join(out)


def decode_polyline(encoded, precision=5):
    factor = 10**precision
    points = []
    index = 0
    lat = lng = 0
    text = str(encoded)
    while index < len(text):
        dlat, index = _decode_value(text, index)
        dlng, index = _decode_value(text, index)
        lat += dlat
        lng += dlng
        points.append((lat / factor, lng / factor))
    return points


def _point_segment_distance(point, start, end):
    px, py = point
    x1, y1 = start
    x2, y2 = end
    dx, dy = x2 - x1, y2 - y1
    if dx == 0 and dy == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    proj_x, proj_y = x1 + t * dx, y1 + t * dy
    return math.hypot(px - proj_x, py - proj_y)


def simplify(points, epsilon):
    """Douglas-Peucker simplification in raw coordinate units."""
    pts = [(float(x), float(y)) for x, y in points or []]
    if len(pts) <= 2:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        first, last = stack.pop()
        if last - first < 2:
            continue
        start, end = pts[first], pts[last]
        farthest, farthest_dist = -1, -1.0
        for i in range(first + 1, last):
            dist = _point_segment_distance(pts[i], start, end)
            if dist > farthest_dist:
                farthest, farthest_dist = i, dist
        if farthest_dist > epsilon:
            keep[farthest] = True
            stack.append((first, farthest))
            stack.append((farthest, last))
    return [p for p, kept in zip(pts, keep, strict=True) if kept]


def route_length_m(points):
    total = 0.0
    pts = list(points or [])
    for (lat1, lon1), (lat2, lon2) in zip(pts, pts[1:], strict=False):
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (
            math.sin(dlat / 2) ** 2
            + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
        )
        total += 2 * 6371008.8 * math.asin(min(1.0, math.sqrt(a)))
    return total
