import json

from geo_polyline_codec import decode_polyline, encode_polyline, route_length_m, simplify
from geo_polyline_codec.cli import main

# Google's documented example
POINTS = [(38.5, -120.2), (40.7, -120.95), (43.252, -126.453)]
ENCODED = "_p~iF~ps|U_ulLnnqC_mqNvxq`@"


def test_google_example_roundtrip():
    assert encode_polyline(POINTS) == ENCODED
    decoded = decode_polyline(ENCODED)
    for (lat, lon), (elat, elon) in zip(decoded, POINTS, strict=True):
        assert abs(lat - elat) < 1e-4 and abs(lon - elon) < 1e-4


def test_simplify_keeps_endpoints():
    line = [(0, 0), (1, 0.05), (2, 0), (3, 0.4), (4, 0)]
    simplified = simplify(line, epsilon=0.2)
    assert simplified[0] == (0, 0) and simplified[-1] == (4, 0)
    assert (3, 0.4) in simplified
    assert route_length_m([(0, 0), (0, 1)]) > 100000


def test_cli(capsys):
    assert main(["decode", ENCODED, "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert len(payload["points"]) == 3
