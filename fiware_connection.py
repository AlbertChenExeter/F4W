import requests
from requests.exceptions import HTTPError
import json


GATEWAY_SERVER = 'https://data-hub.eglobalmark.com'
AUTH_URL = 'https://data-hub.eglobalmark.com/auth/realms/datahub/protocol/openid-connect/token'
APIC_LINK = 'https://raw.githubusercontent.com/easy-global-market/ngsild-api-data-models/master/apic/jsonld-contexts/apic-compound.jsonld'


def get_access_token(client_id: str, client_secret: str) -> str:
    data_post = {'grant_type': 'client_credentials'}
    try:
        response = requests.post(
            AUTH_URL,
            auth=(client_id, client_secret),
            data=data_post
            )
        response.raise_for_status()
    except HTTPError as http_err:
        raise RuntimeError('HTTP error occurred: {}'.format(http_err))
    except Exception as err:
        raise RuntimeError('Other error occurred: {}'.format(err))
    else:
        return response.json()['access_token']


def create_entity(access_token: str, data: str, replace_existing: bool):
    if replace_existing:
        # Delete entity if already exists
        delete_entity(access_token, json.loads(data)['id'])
    url = '{}/ngsi-ld/v1/entities'.format(GATEWAY_SERVER)
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/ld+json',
        'Link': '<{}>; rel="http://www.w3.org/ns/json-ld#context"; type="application/ld+json"'.format(APIC_LINK),
        'Authorization': 'Bearer {}'.format(access_token)
        }
    try:
        response = requests.request(
            'POST',
            url,
            headers=headers,
            data=data
            )
        response.raise_for_status()
    except HTTPError as http_err:
        if 'Conflict for url' in str(http_err):
            pass
        else:
            raise RuntimeError('HTTP error occurred: {}'.format(http_err))
    except Exception as err:
        raise RuntimeError('Other error occurred: {}'.format(err))
    else:
        print('{} created'.format(json.loads(data)['id']))
        # print('using ', data)


def delete_entity(access_token: str, entity_id: str):
    url = '{}/ngsi-ld/v1/entities/{}/'.format(GATEWAY_SERVER, entity_id)
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/ld+json',
        'Authorization': 'Bearer {}'.format(access_token)
        }
    try:
        response = requests.request(
            'DELETE',
            url,
            headers=headers
            )
        response.raise_for_status()
    except HTTPError as http_err:
        # print('HTTP error occurred: {}'.format(http_err))
        return
    except Exception as err:
        print('Other error occurred deleting {}: {}'.format(entity_id, err))
        return
    else:
        # print('{} deleted'.format(entity_id))
        return


def delete_network(access_token: str):
    print('Deleting previously stored network entities')
    for entity_type in ['Junction', 'Reservoir', 'Tank', 'Pipe', 'Pump',
                           'Valve', 'Pattern', 'Curve']:
        delete_entities(access_token, entity_type)


def delete_entities(access_token: str, entity_type: str):
    entities = retrieve_entities(access_token, entity_type)
    for entity in entities:
        entity_id = entity['id']
        delete_entity(access_token, entity_id)


def retrieve_entity(access_token: str, entity_id: str) -> list:
    url = '{}/ngsi-ld/v1/entities/{}'.format(GATEWAY_SERVER, entity_id)
    try:
        response = requests.get(
            url,
            headers={
                'Accept': 'application/ld+json',
                'Content-Type': 'application/ld+json',
                # 'Link': '<{}>; rel="http://www.w3.org/ns/json-ld#context"; type="application/ld+json"'.format(APIC_LINK),
                'Authorization': 'Bearer {}'.format(access_token),
            },
            # params={'options': "keyValues"}
        )
        response.raise_for_status()
    except HTTPError as http_err:
        print('HTTP error occurred: {}'.format(http_err))
        return None
    except Exception as err:
        print('Other error occurred: {}'.format(err))
        return None
    print('{} retrieved'.format(entity_id))
    return response.json()


def retrieve_entities(access_token: str, entity_type: str) -> list:
    # url = '{}/ngsi-ld/v1/entities/?type=Beekeeper'.format(GATEWAY_SERVER)
    url = '{}/ngsi-ld/v1/entities'.format(GATEWAY_SERVER)
    try:
        response = requests.request(
            'GET',
            url,
            headers={
                'Accept': 'application/ld+json',
                'Content-Type': 'application/ld+json',
                'Link': '<{}>; rel="http://www.w3.org/ns/json-ld#context"; type="application/ld+json"'.format(APIC_LINK),
                'Authorization': 'Bearer {}'.format(access_token)
            },
            params={'type': entity_type}
        )
        response.raise_for_status()
    except HTTPError as http_err:
        print('HTTP error occurred: {}'.format(http_err))
        return None
    except Exception as err:
        print('Other error occurred: {}'.format(err))
        return None
    print('{}s retrieved'.format(entity_type))
    return response.json()
