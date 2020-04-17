import requests
from requests.exceptions import HTTPError
from typing import Union


GATEWAY_SERVER = 'https://data-hub.eglobalmark.com'
AUTH_URL = 'https://data-hub.eglobalmark.com/auth/realms/datahub/protocol/openid-connect/token'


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
        'Content-Type': 'application/json',
        'Accept': 'application/ld+json'
        }
    if access_token:
        headers['Authorization'] = 'Bearer {}'.format(access_token)
    session = requests.Session()
    session.headers.update(headers)
    return session


def create_entities(access_token: str, data: list):
    session = initialise_session(access_token)
    for entity_data in data:
        create_entity(session, entity_data)


def create_entity(
        session: requests.sessions.Session, entity_data: dict):
    url = '{}/ngsi-ld/v1/entities'.format(GATEWAY_SERVER)
    try:
        session.post(url, json=entity_data)
    except HTTPError as http_err:
        if 'Conflict for url' in str(http_err):
            pass
        else:
            raise RuntimeError('HTTP error occurred: {}'.format(http_err))
    except Exception as err:
        raise RuntimeError('Other error occurred: {}'.format(err))
#     print('Entity created')
#     print('using ', entity_data)
    return


def delete_entity(session: requests.sessions.Session, entity_id: str):
    url = '{}/ngsi-ld/v1/entities/{}/'.format(GATEWAY_SERVER, entity_id)
    try:
        session.delete(url)
    except HTTPError as http_err:
        print('HTTP error occurred: {}'.format(http_err))
        return
    except Exception as err:
        print('Other error occurred deleting {}: {}'.format(entity_id, err))
        return
    # print('{} deleted'.format(entity_id))
    return


def delete_network(access_token: str):
    print('Deleting previously stored network entities')
    for entity_type in ['Junction', 'Reservoir', 'Tank', 'Pipe', 'Pump',
                        'Valve', 'Pattern', 'Curve']:
        delete_entities(access_token, entity_type)


def delete_entities(access_token: str, entity_type: str):
    entities = retrieve_entities(access_token, entity_type)
    session = initialise_session(access_token)
    for entity in entities:
        entity_id = entity['id']
        delete_entity(session, entity_id)


def retrieve_entity(access_token: str, entity_id: str) -> list:
    session = initialise_session(access_token)
    url = '{}/ngsi-ld/v1/entities/{}'.format(GATEWAY_SERVER, entity_id)
    try:
        response = session.get(url)
        response.raise_for_status()
    except HTTPError as http_err:
        print('HTTP error occurred: {}'.format(http_err))
        return None
    except Exception as err:
        print('Other error occurred: {}'.format(err))
        return None
    # print('{} retrieved'.format(entity_id))
    return response.json()


def retrieve_entities(access_token: str, entity_type: str) -> list:
    session = initialise_session(access_token)
    url = '{}/ngsi-ld/v1/entities'.format(GATEWAY_SERVER)
    try:
        response = session.get(
            # 'GET',
            url,
            params={'type': entity_type}
        )
        response.raise_for_status()
    except HTTPError as http_err:
        print('HTTP error occurred: {}'.format(http_err))
        return None
    except Exception as err:
        print('Other error occurred: {}'.format(err))
        return None
    # print('{}s retrieved'.format(entity_type))
    return response.json()
