"""Encoded polyline codec and path simplification."""

from .core import decode_polyline, encode_polyline, route_length_m, simplify

__version__ = "0.1.0"
__all__ = ["decode_polyline", "encode_polyline", "route_length_m", "simplify"]
