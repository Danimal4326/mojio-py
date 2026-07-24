from mojio_sdk.polyline import decode, haversine_meters, path_distance_meters

# Canonical example from Google's encoded polyline reference.
GOOGLE_EXAMPLE = r'_p~iF~ps|U_ulLnnqC_mqNvxq`@'
GOOGLE_EXAMPLE_POINTS = [(38.5, -120.2), (40.7, -120.95), (43.252, -126.453)]


def test_decode_known_polyline():
    assert decode(GOOGLE_EXAMPLE) == GOOGLE_EXAMPLE_POINTS


def test_decode_empty_and_none():
    assert decode('') == []
    assert decode(None) == []


def test_decode_truncated_payload_does_not_crash():
    # Chop the final chunk mid-coordinate; the partial point is discarded.
    truncated = GOOGLE_EXAMPLE[:-1]
    points = decode(truncated)
    assert points[:2] == GOOGLE_EXAMPLE_POINTS[:2]


def test_haversine_one_degree_of_longitude_at_equator():
    # ~111.19 km per degree of longitude at the equator.
    meters = haversine_meters((0.0, 0.0), (0.0, 1.0))
    assert abs(meters - 111195) < 50


def test_haversine_zero_for_identical_points():
    assert haversine_meters((41.9, -87.6), (41.9, -87.6)) == 0.0


def test_path_distance_sums_segments():
    expected = (haversine_meters(GOOGLE_EXAMPLE_POINTS[0], GOOGLE_EXAMPLE_POINTS[1])
                + haversine_meters(GOOGLE_EXAMPLE_POINTS[1], GOOGLE_EXAMPLE_POINTS[2]))
    assert abs(path_distance_meters(GOOGLE_EXAMPLE) - expected) < 1e-6


def test_path_distance_of_degenerate_paths_is_zero():
    assert path_distance_meters('') == 0.0
    assert path_distance_meters(None) == 0.0
    # Single point encodes to one coordinate - no segments to measure.
    assert path_distance_meters('_p~iF~ps|U') == 0.0
