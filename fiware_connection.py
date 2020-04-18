import requests
from requests.exceptions import HTTPError
from typing import Union


MAX_RETRIES = 20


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
        'Accept': 'application/ld+json'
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
    # print('\nEntity created')
    # print('using ', json.dumps(entity_data))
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
    # print('\n\n{}s retrieved'.format(entity_type))
    # print('response.json() =', response.json())
    return response.json()
