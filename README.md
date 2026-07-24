# mojio-py
Moj.io API Python SDK

## Usage

```python
from mojio_sdk.api import API

# Generic tenant
api = API("some-tenant", client_id, client_secret, username, password)

# Audi (moj.io-backed Audi connect) - "audi" is a shortcut for the full
# "audi-us-phoenix-production" tenant, and automatically sends the
# User-Agent header Audi's API requires.
api = API("audi", client_id, client_secret, username, password)

api.login()
vehicles = api.get_vehicles()
```

Pass `extra_headers={...}` to `API(...)` to override the default headers sent
with every request (e.g. to change the User-Agent).

Note: some tenants (Audi included) expose a `MojioId` field on `Vehicle` that
differs from `Id`; it identifies the Mojio device rather than the vehicle, and
is available as `vehicle.alt_mojio_id`. Trips are keyed against `Id`
(`vehicle.mojio_id`) - verified against the live Audi tenant - so use that for
trip matching. `Trip.get_trips`/`Trip.get_last_trip` also accept an iterable of
candidate ids if a tenant ever needs it.

### Trip distance

Some tenants (Audi confirmed) return a flat `Distance` of `0` on every trip and
a stale odometer, but do populate the trip `Polyline`. When a completed trip has
no usable reported distance, `Trip` recovers it from the GPS path and sets
`trip.distance_is_derived = True`. Derived values are GPS-sampled and read
slightly short of a true odometer, so check the flag if that distinction matters.

Tenants that report a real distance are unaffected - the reported value always
wins and `distance_is_derived` stays `False`.

Also absent on the Audi tenant: `FuelEfficiency` (so `mpg`/`kpl` never populate),
`HarshAcclCount`, and `IdlingCount`.

## Running tests

```bash
python -m venv .venv
.venv/bin/pip install -e .[test]
.venv/bin/pytest
```
