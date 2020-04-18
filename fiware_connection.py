import requests
from requests.exceptions import HTTPError
from typing import Union
import time
import json


MAX_RETRIES = 20
# APIC_LINK = 'https://raw.githubusercontent.com/easy-global-market/ngsild-api-data-models/master/apic/jsonld-contexts/apic-compound.jsonld'


def get_access_token(
        client_id: str, client_secret: str, auth_url: str) -> str:
    if not client_id or not client_secret or not auth_url:
        return None
    data_post = {'grant_type': 'client_credentials'}
    try:
        response = requests.post(
            auth_url,
            auth=(client_id, client_secret),
            data=data_post
            )
        response.raise_for_status()
    except HTTPError as http_err:
        raise RuntimeError('HTTP error occurred: {}'.format(http_err))
    except Exception as err:
        raise RuntimeError('Other error occurred: {}'.format(err))
    return response.json()['access_token']


def initialise_session(
        access_token: Union[str, None]) -> requests.sessions.Session:
    headers = {
        'Content-Type': 'application/ld+json',
        'Accept': 'application/ld+json',
        # 'Link': '<{}>; rel="http://www.w3.org/ns/json-ld#context"; type="application/ld+json"'.format(APIC_LINK),
        }
    if access_token:
        headers['Authorization'] = 'Bearer {}'.format(access_token)
    session = requests.Session()
    session.headers.update(headers)
    adapter = requests.adapters.HTTPAdapter(max_retries=MAX_RETRIES)
    session.mount('https://', adapter)
    session.mount('http://', adapter)
    return session


def create_entities(access_token: Union[str, None],
                    data: list, gateway_server: str):
    session = initialise_session(access_token)
    for entity_data in data:
        create_entity(session, entity_data, gateway_server)


def create_entity(session: requests.sessions.Session,
                  entity_data: dict,
                  gateway_server: str):
    url = '{}/ngsi-ld/v1/entities'.format(gateway_server)
    try:
        response = session.post(url, json=entity_data)
        response.raise_for_status()
    except HTTPError as http_err:
        if 'Conflict for url' in str(http_err):
            pass
        else:
            raise RuntimeError('HTTP error occurred: {}'.format(http_err))
    except Exception as err:
        raise RuntimeError('Other error occurred: {}'.format(err))
    print('\nEntity {} created'.format(entity_data['id']))
    print('using ', json.dumps(entity_data))

    # Check entity can be retrieved
    retrieved_entity = retrieve_entity(
        None, entity_data['id'], gateway_server)
    print('retrieved_entity =', retrieved_entity)
    return


def delete_entity(session: requests.sessions.Session, entity_id: str,
                  gateway_server: str):
    url = '{}/ngsi-ld/v1/entities/{}/'.format(gateway_server, entity_id)
    try:
        session.delete(url)
    except HTTPError as http_err:
        raise RuntimeError('HTTP error occurred: {}'.format(http_err))
    except Exception as err:
        raise RuntimeError(
            'Other error occurred deleting {}: {}'.format(entity_id, err))
    # print('{} deleted'.format(entity_id))
    return


def delete_network(access_token: Union[str, None], gateway_server: str):
    print('Deleting previously stored network entities')
    for entity_type in ['Junction', 'Reservoir', 'Tank', 'Pipe', 'Pump',
                        'Valve', 'Pattern', 'Curve']:
        delete_entities(access_token, entity_type, gateway_server)


def delete_entities(access_token: Union[str, None], entity_type: str,
                    gateway_server: str):
    entities = retrieve_entities(access_token, entity_type, gateway_server)
    session = initialise_session(access_token)
    for entity in entities:
        entity_id = entity['id']
        delete_entity(session, entity_id, gateway_server)


def retrieve_entity(access_token: Union[str, None], entity_id: str,
                    gateway_server: str) -> list:
    session = initialise_session(access_token)
    url = '{}/ngsi-ld/v1/entities/{}'.format(gateway_server, entity_id)
    try:
        response = session.get(url)
        response.raise_for_status()
    except HTTPError as http_err:
        raise RuntimeError('HTTP error occurred: {}'.format(http_err))
    except Exception as err:
        raise RuntimeError('Other error occurred: {}'.format(err))
    # print('{} retrieved'.format(entity_id))
    return response.json()


def retrieve_entities(access_token: Union[str, None],
                      entity_type: str, gateway_server: str) -> list:
    session = initialise_session(access_token)
    url = '{}/ngsi-ld/v1/entities'.format(gateway_server)
    batch_num = 0
    batch_size = 10
    retrieved_all = False
    responses_json = []
    while retrieved_all is False:
        time.sleep(1)
        entity_first = batch_num * batch_size + 1
        entity_last = (batch_num + 1) * batch_size
        try:
            response = session.get(
                url,
                params={
                    'type': entity_type,
                    'offset': entity_first,
                    'limit': entity_last
                }
            )
            response.raise_for_status()
        except HTTPError as http_err:
            raise RuntimeError('HTTP error occurred: {}'.format(http_err))
        except Exception as err:
            raise RuntimeError('Other error occurred: {}'.format(err))
        response_json = response.json()
        responses_json += response_json
        if len(response_json) == 0:
            retrieved_all = True
        batch_num += 1
    print('\n{}s retrieved'.format(entity_type))
    print('responses_json = ', responses_json)
    return responses_json
