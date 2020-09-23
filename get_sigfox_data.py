import sys
import requests
from requests.exceptions import HTTPError
from typing import Union

sys.path.insert(0, './epanet-fiware/epanet-fiware')
import fiware_connection as fc


MAX_RETRIES = 20


def main():
    client_id = 'sww'
    client_secret = '249e1b04-8c62-4f56-b869-8481db6f2c10'
    gateway_server = 'https://sww.stellio.io'
    auth_url = 'https://sso.eglobalmark.com/auth/realms/sww/protocol/openid-connect/token'
    access_token = fc.get_access_token(client_id, client_secret, auth_url)

    # Retrieve all consumers
    data_consumers = _retrieve_entities(
        access_token, 'Consumer', gateway_server)
    print('\nAll consumer data:\n{}'.format(data_consumers))

    # Retrieve specific consumer
    consumer_id = 'urn:ngsi-ld:Consumer:Consumer139E643'
    data_consumer = _retrieve_entity(
        access_token, consumer_id, gateway_server)
    print('\nSpecific consumer data:\n{}'.format(data_consumer))

    # Retrieve specific smart meter
    meter_id = 'urn:ngsi-ld:Device:139E0B5'
    data_meter = _retrieve_entity(
        access_token, meter_id, gateway_server)
    print('\nSpecific smart meter data:\n{}'.format(data_meter))

    # Retrieve specific device model
    device_id = 'urn:ngsi-ld:DeviceModel:smartMeterModel01'
    data_device = _retrieve_entity(
        access_token, device_id, gateway_server)
    print('\nSpecific device model data:\n{}'.format(data_device))


def _retrieve_entity(access_token: Union[str, None], entity_id: str,
                     gateway_server: str) -> list:
    session = _initialise_session(access_token)
    url = '{}/ngsi-ld/v1/entities/{}'.format(gateway_server, entity_id)
    try:
        response = session.get(url)
        response.raise_for_status()
    except HTTPError as http_err:
        raise RuntimeError('HTTP error occurred: {}'.format(http_err))
    except Exception as err:
        raise RuntimeError('Other error occurred: {}'.format(err))
    return response.json()


def _retrieve_entities(access_token: Union[str, None],
                       entity_type: str, gateway_server: str
                       ) -> list:
    session = _initialise_session(access_token)
    url = '{}/ngsi-ld/v1/entities'.format(gateway_server)
    try:
        response = session.get(
            url,
            params={'type': entity_type}
        )
        response.raise_for_status()
    except HTTPError as http_err:
        raise RuntimeError('HTTP error occurred: {}'.format(http_err))
    except Exception as err:
        raise RuntimeError('Other error occurred: {}'.format(err))
    return response.json()


def _initialise_session(
        access_token: Union[str, None]) -> requests.sessions.Session:
    headers = {
        'Content-Type': 'application/ld+json',
        'Accept': 'application/ld+json',
        'Link': '<https://raw.githubusercontent.com/easy-global-market/ngsild-api-data-models/master/WaterSmartMeter/jsonld-contexts/waterSmartMeter-compound.jsonld; rel=\"http://www.w3.org/ns/json-ld#context\"; type=\"application/ld+json\"'
        }
    if access_token:
        headers['Authorization'] = 'Bearer {}'.format(access_token)
    session = requests.Session()
    session.headers.update(headers)
    adapter = requests.adapters.HTTPAdapter(max_retries=MAX_RETRIES)
    session.mount('https://', adapter)
    session.mount('http://', adapter)
    return session


if __name__ == "__main__":
    main()
