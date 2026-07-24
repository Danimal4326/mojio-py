import pytest
import requests

from mojio_sdk.api import API


def make_api(tenant='some-tenant', **kwargs):
    return API(tenant, 'client-id', 'client-secret', 'user', 'pass', **kwargs)


def test_audi_preset_resolves_to_full_tenant():
    api = make_api('audi')
    assert api._get_auth_endpoint() == 'https://audi-us-phoenix-production-identity.moj.io/oauth2/token'
    assert api._get_api_endpoint('vehicles') == 'https://audi-us-phoenix-production-api.moj.io/v2/vehicles'


def test_full_audi_tenant_string_still_works_directly():
    api = make_api('audi-us-phoenix-production')
    assert api._get_auth_endpoint() == 'https://audi-us-phoenix-production-identity.moj.io/oauth2/token'


def test_non_audi_tenant_unaffected():
    api = make_api('some-tenant')
    assert api._get_auth_endpoint() == 'https://some-tenant-identity.moj.io/oauth2/token'
    assert api._extra_headers == {}


def test_audi_tenant_gets_default_user_agent_header():
    api = make_api('audi')
    assert api._extra_headers.get('User-Agent') == 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)'


def test_extra_headers_override_default():
    api = make_api('audi', extra_headers={'User-Agent': 'custom-ua'})
    assert api._extra_headers == {'User-Agent': 'custom-ua'}


def test_login_sends_headers_and_parses_token(requests_mock):
    api = make_api('audi')
    requests_mock.post(
        'https://audi-us-phoenix-production-identity.moj.io/oauth2/token',
        json={'access_token': 'abc', 'refresh_token': 'def', 'expires_in': 3600},
    )

    assert api.login() is True
    assert requests_mock.last_request.headers['User-Agent'] == 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)'
    assert requests_mock.last_request.body is not None
    assert 'grant_type=password' in requests_mock.last_request.body


def test_login_raises_on_http_error(requests_mock):
    api = make_api('audi')
    requests_mock.post(
        'https://audi-us-phoenix-production-identity.moj.io/oauth2/token',
        status_code=401,
        json={'error': 'invalid_grant'},
    )

    with pytest.raises(requests.exceptions.HTTPError):
        api.login()


def test_get_vehicles_sends_auth_and_extra_headers(requests_mock):
    api = make_api('audi')
    requests_mock.post(
        'https://audi-us-phoenix-production-identity.moj.io/oauth2/token',
        json={'access_token': 'abc', 'refresh_token': 'def', 'expires_in': 3600},
    )
    requests_mock.get(
        'https://audi-us-phoenix-production-api.moj.io/v2/vehicles',
        json={'Data': [], 'Results': 0},
    )

    vehicles = api.get_vehicles()

    assert vehicles == []
    vehicles_request = requests_mock.request_history[-1]
    assert vehicles_request.headers['Authorization'] == 'Bearer abc'
    assert vehicles_request.headers['User-Agent'] == 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)'
