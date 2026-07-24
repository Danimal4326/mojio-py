"""Manual live smoke test against the real Audi/moj.io API.

Not run by pytest - this hits the live service with real credentials.
Reads everything from the environment so nothing ever gets hardcoded
or committed:

    export MOJIO_AUDI_CLIENT_ID=...
    export MOJIO_AUDI_CLIENT_SECRET=...
    export MOJIO_AUDI_USERNAME=...   # your Audi connect account email
    export MOJIO_AUDI_PASSWORD=...
    python examples/audi_smoke_test.py
"""
import os
import sys

from mojio_sdk.api import API
from mojio_sdk.trip import Trip

REQUIRED_VARS = [
    'MOJIO_AUDI_CLIENT_ID',
    'MOJIO_AUDI_CLIENT_SECRET',
    'MOJIO_AUDI_USERNAME',
    'MOJIO_AUDI_PASSWORD',
]


def main():
    missing = [v for v in REQUIRED_VARS if not os.environ.get(v)]
    if missing:
        print("Missing required environment variables: %s" % ', '.join(missing))
        sys.exit(1)

    api = API(
        'audi',
        os.environ['MOJIO_AUDI_CLIENT_ID'],
        os.environ['MOJIO_AUDI_CLIENT_SECRET'],
        os.environ['MOJIO_AUDI_USERNAME'],
        os.environ['MOJIO_AUDI_PASSWORD'],
    )

    print("Logging in...")
    if not api.login():
        print("Login failed.")
        sys.exit(1)
    print("Login OK.")

    vehicles = api.get_vehicles()
    print("Found %d vehicle(s)" % len(vehicles))
    for vehicle in vehicles:
        print("- %s (id=%s, mojio_id=%s, alt_mojio_id=%s, vin=%s)" % (
            vehicle.name, vehicle.id, vehicle.mojio_id, vehicle.alt_mojio_id, vehicle.vin,
        ))

    trips = api.get_trips()
    print("Found %d trip(s)" % len(trips))
    for vehicle in vehicles:
        matched = Trip.get_trips(trips, vehicle.mojio_id)
        print("  trips matched for %s: %d" % (vehicle.name, len(matched)))
        if trips and not matched:
            print("  WARNING: no trips matched vehicle.mojio_id (%s). Sample "
                  "trip.vehicle_id=%s" % (vehicle.mojio_id, trips[0].vehicle_id))

        for trip in matched:
            distance_mi = trip.getattribute('distance_mi', None)
            print("    trip %s dur=%s distance_mi=%s%s" % (
                trip.id[:8],
                trip.getattribute('duration'),
                round(distance_mi, 2) if distance_mi is not None else None,
                ' (derived from polyline)' if trip.distance_is_derived else '',
            ))


if __name__ == '__main__':
    main()
