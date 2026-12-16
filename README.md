# geo-polyline-codec

Google Encoded Polyline encoder/decoder (precision 5/6) plus Douglas–Peucker path simplification. A Python package for geospatial geometry, spatial indexing, and routing that runs locally, with a test suite designed to pass completely offline.

## Problem

Route polylines compress coordinates into ASCII deltas. This codec implements Google's algorithm exactly and simplifies paths with guaranteed endpoints.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Decode Google's example:

```bash
geo-polyline-codec decode "_p~iF~ps|U_ulLnnqC_mqNvxq`@" --json
```

3. Simplify a points file:

```bash
geo-polyline-codec simplify points.txt --epsilon 0.001 --json
```

## Architecture

Encoding zigzag-deltas each coordinate at 10^precision; decoding inverts it. Douglas–Peucker iteratively keeps the farthest point from each segment while its distance exceeds epsilon.

## Usage

```python
from geo_polyline_codec import encode_polyline, decode_polyline

encoded = encode_polyline([(38.5, -120.2)])
print(decode_polyline(encoded))
```

CLI commands: `encode [POINTS] [--precision]`, `decode ENCODED [--precision]`, and `simplify [POINTS] --epsilon E`, each with `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
