import sys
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
        print('HTTP error occurred: {}'.format(http_err))
    except Exception as err:
        print('Other error occurred: {}'.format(err))
    else:
        access_token = response.json()['access_token']
        print('Success! Access token acquired\n')
    return access_token


def create_entity(access_token: str, data: str):
    # Delete entity if already exists
    delete_entity(access_token, json.loads(data)['id'])
    # POST new entity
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
        print('HTTP error occurred: {}'.format(http_err))
    except Exception as err:
        print('Other error occurred: {}'.format(err))
    else:
        print('Success! Entity created\n')


def delete_entity(access_token: str, id: str):
    url = '{}/ngsi-ld/v1/entities/{}/'.format(GATEWAY_SERVER, id)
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
        print('Other error occurred: {}'.format(err))
    else:
        # print('Success! Entity deleted\n')
        return


def retrieve_entity(access_token: str, id: str) -> str:
    url = '{}/ngsi-ld/v1/entities/{}'.format(GATEWAY_SERVER, id)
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
    print('Success! Entity retrieved\n')
    return response.json()


def retrieve_entities(
        gateway_server: str, access_token: str, type: str) -> str:
    # url = '{}/ngsi-ld/v1/entities/?type=Beekeeper'.format(gateway_server)
    url = '{}/ngsi-ld/v1/entities'.format(gateway_server)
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
            params={'type': type},
        )
        response.raise_for_status()
    except HTTPError as http_err:
        print('HTTP error occurred: {}'.format(http_err))
        return None
    except Exception as err:
        print('Other error occurred: {}'.format(err))
        return None
    print('Success! Entities retrieved\n')
    return response.json()
