import json
import os

from mojio_sdk.vehicle import Vehicle

FIXTURE_PATH = os.path.join(os.path.dirname(__file__), 'fixtures', 'audi_vehicles_response.json')


def load_audi_vehicle():
    with open(FIXTURE_PATH) as f:
        payload = json.load(f)
    return Vehicle(payload['Data'][0])


def test_parses_identifiers():
    vehicle = load_audi_vehicle()
    assert vehicle.vin == 'WA1AAAAA0AA000001'
    assert vehicle.licence_plate == 'TEST 001'
    assert vehicle.id == 'TEST_001'
    assert vehicle.mojio_id == '00000000-0000-0000-0000-000000000001'
    assert vehicle.alt_mojio_id == '00000000-0000-0000-0000-000000000002'


def test_parses_name_from_vin_details():
    vehicle = load_audi_vehicle()
    assert vehicle.name == '2017 Audi Q7'


def test_parses_speed_and_rpm_when_ignition_off():
    vehicle = load_audi_vehicle()
    # Audi fixture has IgnitionState.Value == False, so speed/rpm stay unset
    # even though the API returned non-null Speed/RPM blocks.
    assert vehicle.ignition_state is False
    assert vehicle.current_rpm is None
    assert vehicle.current_speed_kph is None
    assert vehicle.current_speed_mph is None


def test_parses_speed_and_rpm_when_ignition_on():
    with open(FIXTURE_PATH) as f:
        payload = json.load(f)
    payload['Data'][0]['IgnitionState']['Value'] = True
    payload['Data'][0]['Speed']['Value'] = 50.0
    payload['Data'][0]['RPM']['Value'] = 1500.0
    vehicle = Vehicle(payload['Data'][0])

    assert vehicle.current_speed_kph == 50.0
    assert round(vehicle.current_speed_mph, 2) == round(50.0 / 1.609, 2)
    assert vehicle.current_rpm == 1500.0


def test_parked_and_status():
    vehicle = load_audi_vehicle()
    assert vehicle.parked is True
    assert vehicle.status == 'Stopped'


def test_missing_speed_rpm_parked_status_does_not_crash():
    with open(FIXTURE_PATH) as f:
        payload = json.load(f)
    del payload['Data'][0]['Speed']
    del payload['Data'][0]['RPM']
    del payload['Data'][0]['ParkedState']
    del payload['Data'][0]['VehicleStatus']

    vehicle = Vehicle(payload['Data'][0])

    assert vehicle.current_speed_kph is None
    assert vehicle.current_rpm is None
    assert vehicle.parked == 'unknown'
    assert vehicle.status == 'unknown'


def test_absent_optional_sections_are_handled():
    vehicle = load_audi_vehicle()
    # Audi payload has no 'TirePressure', 'Seatbelt', 'Address', or
    # 'VirtualFuelLevel'/'FuelCapacity' keys at all.
    assert vehicle.tires.has_data is False
    assert vehicle.location.formatted_address == ''
    assert vehicle.fuel.fuel_level == 38.82
    assert not hasattr(vehicle.fuel, 'virtual_fuel_level')
    assert vehicle.dtc.has_data is False
    assert vehicle.dtc.count == 0


def test_location_and_battery():
    vehicle = load_audi_vehicle()
    assert vehicle.location.latitude == 0.0
    assert vehicle.location.longitude == 0.0
    assert vehicle.battery.value == 12.2
    assert vehicle.battery.unit == 'Volts'
