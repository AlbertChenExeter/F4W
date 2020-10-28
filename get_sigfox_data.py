import sys
from typing import List
from datetime import datetime

sys.path.insert(0, './epanet-fiware/epanet-fiware')
import fiware_connection as fc  # noqa: E402


CLIENT_ID = 'sww'
CLIENT_SECRET = '249e1b04-8c62-4f56-b869-8481db6f2c10'
GATEWAY_SERVER = 'https://sww.stellio.io'
AUTH_URL = 'https://sso.eglobalmark.com/auth/realms/sww/protocol/openid-connect/token'  # noqa: E501
HEADER_LINK = '<https://raw.githubusercontent.com/easy-global-market/ngsild-api-data-models/master/WaterSmartMeter/jsonld-contexts/waterSmartMeter-compound.jsonld; rel=\"http://www.w3.org/ns/json-ld#context\"; type=\"application/ld+json\"'    # noqa: E501
ACCESS_TOKEN = fc.get_access_token(CLIENT_ID, CLIENT_SECRET, AUTH_URL)


EXPIRES_IN_TIME = 3600000
OAUTH_TOKEN = 'eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJYU3djMXhiSllzVXYtYy0yZlVvUjhYS2FXdXZzTjNQNzktTlhpcmZTal9zIn0.eyJleHAiOjE2MDA4NDU4MTgsImlhdCI6MTYwMDg0MjIxOCwianRpIjoiNmNmMWJlOWQtNjc1Yy00ZGE3LTllM2EtYTQwOGIwZWYwZjg1IiwiaXNzIjoiaHR0cHM6Ly9zc28uZWdsb2JhbG1hcmsuY29tL2F1dGgvcmVhbG1zL3N3dyIsImF1ZCI6ImFjY291bnQiLCJzdWIiOiI3NDJiOWQyMS1iMjM4LTQyNzMtOGI3Yi1iNDRhYjUzODE4NjYiLCJ0eXAiOiJCZWFyZXIiLCJhenAiOiJzd3ciLCJzZXNzaW9uX3N0YXRlIjoiM2IxMWU4NDMtMTIyNC00NTVlLTg4M2MtMzRlMjZjMjk4YWQ2IiwiYWNyIjoiMSIsInJlYWxtX2FjY2VzcyI6eyJyb2xlcyI6WyJzdGVsbGlvLWFkbWluIiwib2ZmbGluZV9hY2Nlc3MiLCJ1bWFfYXV0aG9yaXphdGlvbiJdfSwicmVzb3VyY2VfYWNjZXNzIjp7InN3dyI6eyJyb2xlcyI6WyJ1bWFfcHJvdGVjdGlvbiJdfSwiYWNjb3VudCI6eyJyb2xlcyI6WyJtYW5hZ2UtYWNjb3VudCIsIm1hbmFnZS1hY2NvdW50LWxpbmtzIiwidmlldy1wcm9maWxlIl19fSwic2NvcGUiOiJwcm9maWxlIGVtYWlsIiwiY2xpZW50SWQiOiJzd3ciLCJlbWFpbF92ZXJpZmllZCI6ZmFsc2UsImNsaWVudEhvc3QiOiIxMC41LjEuMSIsInByZWZlcnJlZF91c2VybmFtZSI6InNlcnZpY2UtYWNjb3VudC1zd3ciLCJjbGllbnRBZGRyZXNzIjoiMTAuNS4xLjEifQ.xgl8ruL1zP-BEV1w4Lr7RFKMwfYS9AS4IcsATsPKmZcQbnYZX5FFKV6n-ewu__4c_7zs2QpW6iCPtvXVSD99a94mCEqyD_Q4Mq4z5d7laauy1E7iIGaFkfOyJb00KTStY-_-5igAlXftm-cByKF3_Ue75RVJMsvR8r98xaEyaGsE16FWKJG-i9fJcV12ZqxyDTT4GhSqq8ugRrf0tnQTsKudIi9amUNPUwuSdJu6QTfEBU37bntHv6X0uRjDytlX3ho7iTCJRasjx2E9lvdNPvklgzKZZcHKFTpDCGKW0RCEr02M_FnydpaMe9oI4OS_AMs-e0Hjv4l11isOvBfD1Q'

def properties_from_data(data: dict, required_properties: List) -> dict:
    data_required_properties = {}
    for prop in required_properties:
        data_required_properties[prop] = data[prop]
    return data_required_properties


# def property_value_from_data(data: dict, required_property: str):


def get_all_consumer_data(required_properties: List = None) -> dict:
    query_dict = {
        # 'q': 'maxFlow>1200'     # To get consumers with maxFlow > 1200
        'q': 'alarmInProgress==1'
        }
    return fc.retrieve_entities(
        access_token=ACCESS_TOKEN,
        entity_type='Consumer',
        gateway_server=GATEWAY_SERVER,
        queries=query_dict,
        header_link=HEADER_LINK
    )


def get_all_meter_data() -> dict:
    return fc.retrieve_entities(
        access_token=ACCESS_TOKEN,
        entity_type='Device',
        gateway_server=GATEWAY_SERVER,
        header_link=HEADER_LINK
    )


def get_specified_consumer_data(consumer_id: str) -> dict:
    return fc.retrieve_entity(
        access_token=ACCESS_TOKEN,
        entity_id=consumer_id,
        gateway_server=GATEWAY_SERVER,
        header_link=HEADER_LINK)


def get_specified_meter_data(meter_id: str) -> dict:
    return fc.retrieve_entity(
        access_token=ACCESS_TOKEN,
        entity_id=meter_id,
        gateway_server=GATEWAY_SERVER,
        header_link=HEADER_LINK)


def get_specified_consumer_temporal_data(
        consumer_id: str,
        start_datetime: datetime = datetime(2020, 6, 4),
        attr: str = None) -> dict:
    # start_datetime_str = start_datetime.strftime('%Y-%m-%dT%H:%M:%SZ')
    query_dict = {
        'timerel': 'after',
        'time': '2020-07-08T07:00:00Z',
        # 'timeproperty': 'observedAt',
        'options': 'temporalValues'
        }
    if attr:
        query_dict.update({'attrs': attr})
    return fc.retrieve_entity(
        access_token=ACCESS_TOKEN,
        entity_id=consumer_id,
        gateway_server=GATEWAY_SERVER,
        queries=query_dict,
        temporal=True,
        header_link=HEADER_LINK)


def main():
    # Sigfox data retrieval examples

    # # Retrieve all consumers
    # data_consumers = get_all_consumer_data()
    # print('\nAll consumer data:\n{}'.format(data_consumers))

    # # Retrieve specified attribute for specific consumer
    # consumer_id = 'urn:ngsi-ld:Consumer:Consumer139E643'
    # data_consumer = get_specified_consumer_data(consumer_id)
    # print('\nSpecific consumer data:\n{}'.format(data_consumer))

    # required_properties = ['https://uri.fiware.org/ns/data-models#waterConsumption']
    # data_consumer_selected = properties_from_data(
    #     data_consumer, required_properties
    # )
    # print('\nSpecific consumer selected data:\n{}'.format(data_consumer_selected))

    # # Retrieve all smart meters
    # data_meters = get_all_meter_data()
    # print('\nAll meter data:\n{}'.format(data_meters))

    # # Retrieve specific smart meter
    # meter_id = 'urn:ngsi-ld:Device:139E0B5'
    # data_meter = get_specified_meter_data(meter_id)
    # print('\nSpecific smart meter data:\n{}'.format(data_meter))

    # # Retrieve specific device model
    # device_id = 'urn:ngsi-ld:DeviceModel:smartMeterModel01'
    # data_device = fc.retrieve_entity(
    #     access_token=ACCESS_TOKEN,
    #     entity_id=device_id,
    #     gateway_server=GATEWAY_SERVER,
    #     header_link=HEADER_LINK)
    # print('\nSpecific device model data:\n{}'.format(data_device))

    # Retrieve all temporal data for a consumer
    consumer_id = 'urn:ngsi-ld:Consumer:Consumer139E643'
    data_consumer_temporal = get_specified_consumer_temporal_data(
        consumer_id,  attr='persistenceFlowDuration'
    )
    # print(data_consumer_temporal)
    print('\nSpecific consumer temporal data:\n{}'.format(data_consumer_temporal))

    # water_consumption = data_consumer_temporal['https://uri.fiware.org/ns/data-models#waterConsumption']
    # print('\nSpecific consumer water_consumption:\n{}'.format(water_consumption))


if __name__ == "__main__":
    main()
