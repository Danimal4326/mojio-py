from mojio_sdk.polyline import path_distance_meters
from mojio_sdk.trip import Trip

# Canonical example from Google's encoded polyline reference. Synthetic on
# purpose - real trip polylines are the owner's GPS history.
SAMPLE_POLYLINE = r'_p~iF~ps|U_ulLnnqC_mqNvxq`@'


def make_trip(trip_id, vehicle_id, completed=True, **extra):
    payload = {
        'Id': trip_id,
        'VehicleId': vehicle_id,
        'Completed': completed,
        'StartTimestamp': '2026-07-24T00:00:00Z',
        'EndTimestamp': '2026-07-24T01:00:00Z',
        'Duration': '1:00:00.000000',
    }
    payload.update(extra)
    return Trip(payload)


def test_get_trips_matches_single_id():
    trips = [make_trip('t1', 'v1'), make_trip('t2', 'v2')]
    result = Trip.get_trips(trips, 'v1')
    assert [t.id for t in result] == ['t1']


def test_get_trips_matches_any_candidate_id():
    trips = [make_trip('t1', 'mojio-id'), make_trip('t2', 'alt-id'), make_trip('t3', 'other')]
    result = Trip.get_trips(trips, ['mojio-id', 'alt-id'])
    assert sorted(t.id for t in result) == ['t1', 't2']


def test_get_last_trip_matches_alt_id():
    trips = [make_trip('t1', 'alt-id')]
    last_trip = Trip.get_last_trip(trips, ['mojio-id', 'alt-id'], True)
    assert last_trip.id == 't1'


def test_get_last_trip_no_match_returns_empty_trip():
    trips = [make_trip('t1', 'other')]
    last_trip = Trip.get_last_trip(trips, ['mojio-id', 'alt-id'], True)
    assert last_trip.has_data is False


def test_reported_distance_is_used_and_not_marked_derived():
    trip = make_trip('t1', 'v1', Distance={'Unit': 'Meters', 'Value': 5000.0},
                     Polyline=SAMPLE_POLYLINE)
    assert trip.distance_km == 5.0
    assert trip.distance_is_derived is False


def test_zero_distance_falls_back_to_polyline():
    # The Audi case: API reports a flat 0 but the GPS path is present.
    trip = make_trip('t1', 'v1', Distance={'Unit': 'Meters', 'Value': 0.0},
                     Polyline=SAMPLE_POLYLINE)
    expected_km = path_distance_meters(SAMPLE_POLYLINE) / 1000

    assert trip.distance_is_derived is True
    assert abs(trip.distance_km - expected_km) < 1e-6
    assert abs(trip.distance_mi - (expected_km * 1000 / 1609.344)) < 1e-6


def test_missing_distance_falls_back_to_polyline():
    trip = make_trip('t1', 'v1', Polyline=SAMPLE_POLYLINE)
    assert trip.distance_is_derived is True
    assert trip.distance_km > 0


def test_zero_distance_without_polyline_stays_zero():
    trip = make_trip('t1', 'v1', Distance={'Unit': 'Meters', 'Value': 0.0})
    assert trip.distance_km == 0
    assert trip.distance_is_derived is False


def test_incomplete_trip_does_not_derive_distance():
    trip = make_trip('t1', 'v1', completed=False, Polyline=SAMPLE_POLYLINE)
    assert trip.distance_is_derived is False
    assert trip.getattribute('distance_km', None) is None
