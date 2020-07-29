import requests
# import json
from requests.exceptions import HTTPError
from typing import Union, Optional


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


def _initialise_session(
        access_token: Union[str, None]
        ) -> requests.sessions.Session:
    headers = {
        'Content-Type': 'application/ld+json',
        'Accept': 'application/ld+json',
        'NGSILD-Tenant': 'epanetmodel'
        # 'NGSILD-Tenant': network_name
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
                    data: list, gateway_server: str,
                    subnetwork_id: Optional[str] = None):
    session = _initialise_session(access_token)
    for entity_data in data:
        create_entity(session, entity_data, gateway_server)
        if subnetwork_id:
            component_id = entity_data['id']
            subnetwork_data = retrieve_entity(access_token, subnetwork_id,
                                              gateway_server)
            try:
                parts = subnetwork_data['hasPart']
                if not isinstance(parts, list):
                    parts = [parts]
            except Exception:
                parts = []
            # print('\n\nretrieved parts = {}\n\n'.format(parts))
            parts.append({
                    'type': 'Relationship',
                    'object': component_id,
                    'datasetId': 'urn:ngsi-ld:SubNetwork:{}'.format(
                        component_id)
                })
            subnetwork_data['hasPart'] = parts
            create_entity(session, subnetwork_data, gateway_server)
            # component_type = entity_data['type']
            # patch_data = {
            #     'id': subnetwork_id,
            #     'reservoirHead': {
            #         'value': 200,
            #     }

            #     # 'hasPart': {
            #     #     'type': 'Relationship',
            #     #     'object': component_id,
            #     #     # 'datasetId': 'urn:ngsi-ld:dataset:{}-{}'.format(
            #     #     #     component_type, component_id)
            #     # }
            # }
            # patch_entity(session, gateway_server, subnetwork_id, patch_data)


# def patch_entity(session: requests.sessions.Session,
#                  gateway_server: str, target_id: str,
#                  patch_data: str):
#     # url = '{}/v2/entities/{}/attrs'.format(gateway_server, target_id)
#     # url = '{}/v2/entities/{}'.format(gateway_server, target_id)
#     url = '{}/ngsi-ld/v1/entities/{}'.format(gateway_server, target_id)  # Gives 405 error (method not allowed)
#     # url = '{}/ngsi-ld/v1/entities/{}/attrs'.format(gateway_server, target_id)   # Gives 400 error (entity not found)
#     # url = '{}/ngsi-ld/v1/entities'.format(gateway_server)
#     print('adding component to subnetwork \n  {}, \nusing patch \n  {}\n  and url {}\n\n'.format(target_id, patch_data, url))
#     try:
#         response = session.patch(url, data=patch_data)
#         response.raise_for_status()
#     except HTTPError as http_err:
#         raise RuntimeError('HTTP error occurred: {}'.format(http_err))
#     except Exception as err:
#         raise RuntimeError('Other error occurred: {}'.format(err))


def create_entity(session: requests.sessions.Session,
                  entity_data: dict,
                  gateway_server: str):
    print('\nCreating entity {}'.format(entity_data['id']))
    # print('using {}\n'.format(json.dumps(entity_data)))
    url = '{}/ngsi-ld/v1/entities'.format(gateway_server)
    try:
        delete_entity(session, entity_data['id'], gateway_server)
    except Exception:
        pass
    try:
        response = session.post(url, json=entity_data)
        response.raise_for_status()
    except HTTPError as http_err:
        raise RuntimeError('HTTP error occurred: {}'.format(http_err))
    except Exception as err:
        raise RuntimeError('Other error occurred: {}'.format(err))
    # print('Entity {} created'.format(entity_data['id']))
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


# def delete_network(access_token: Union[str, None], gateway_server: str,
#                    network_name: str):
#     print('Deleting previously stored subnetwork and component entities '
#           '(if exist)')
#     try:
#         session = _initialise_session(access_token)
#         network_id = 'urn:ngsi-ld:SubNetwork:{}'.format(network_name)
#         delete_entity(session, network_id, gateway_server)
#         print('SubNetwork entity {} deleted'.format(network_id))
#     except Exception:
#         print('No SubNetwork entity {} found to delete'.format(network_id))
#         pass
#     # Temporarily delete all network parts stored (irrespective of whether they are in the current network)
#     for entity_type in ['Junction', 'Reservoir', 'Tank', 'Pipe', 'Pump',
#                         'Valve', 'Pattern', 'Curve']:
#         _delete_entities(
#             access_token, entity_type, gateway_server)


# def _delete_entities(access_token: Union[str, None], entity_type: str,
#                      gateway_server: str):
#     entities = retrieve_entities(access_token, entity_type,
#                                  gateway_server)
#     session = _initialise_session(access_token)
#     for entity in entities:
#         entity_id = entity['id']
#         delete_entity(session, entity_id, gateway_server)


def retrieve_entity(access_token: Union[str, None], entity_id: str,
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
    # print('{} retrieved'.format(entity_id))
    return response.json()


# def retrieve_entities(access_token: Union[str, None],
#                       entity_type: str, gateway_server: str,
#                       ) -> list:
#     session = _initialise_session(access_token)
#     url = '{}/ngsi-ld/v1/entities'.format(gateway_server)
#     batch_num = 0
#     batch_size = 20
#     responses_json = []
#     retrieved_all = False
#     while retrieved_all is False:
#         entity_first = batch_num * batch_size
#         try:
#             response = session.get(
#                 url,
#                 params={
#                     'type': entity_type,
#                     'offset': entity_first,
#                     'limit': batch_size
#                 }
#             )
#             response.raise_for_status()
#         except HTTPError as http_err:
#             raise RuntimeError('HTTP error occurred: {}'.format(http_err))
#         except Exception as err:
#             raise RuntimeError('Other error occurred: {}'.format(err))
#         response_json = response.json()
#         responses_json += response_json
#         if len(response_json) == 0:
#             print('{}s retrieved'.format(entity_type))
#             # print('responses_json = ', responses_json)
#             retrieved_all = True
#         else:
#             print('batch {} of {}s retrieved'.format(batch_num, entity_type))
#             # print('batch results = ', response_json)
#             batch_num += 1
#             # time.sleep(10)
#     return responses_json
