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


def get_all_consumer_data() -> dict:
    # query_dict = {
    #     # 'q': 'maxFlow>1200'     # To get consumers with maxFlow > 1200
    #     'q': 'alarmInProgress==1'
    #     }
    return fc.retrieve_entities(
        access_token=ACCESS_TOKEN,
        entity_type='Consumer',
        gateway_server=GATEWAY_SERVER,
        header_link=HEADER_LINK
    )


# def get_all_consumer_temporal_data(
#         start_datetime: datetime = datetime(2020, 6, 4),
#         attr: str = None) -> dict:
#     start_datetime_str = start_datetime.strftime('%Y-%m-%dT%H:%M:%SZ')
#     query_dict = {
#         'timerel': 'after',
#         'time': start_datetime_str,
#         # 'time': '2020-07-08T07:00:00Z',
#         'timeproperty': 'observedAt',
#         'options': 'temporalValues'
#         }
#     if attr:
#         query_dict.update({'attrs': attr})
#     return fc.retrieve_entities(
#         access_token=ACCESS_TOKEN,
#         entity_type='Consumer',
#         gateway_server=GATEWAY_SERVER,
#         queries=query_dict,
#         temporal=True,
#         header_link=HEADER_LINK)


def get_all_meter_data() -> dict:
    return fc.retrieve_entities(
        access_token=ACCESS_TOKEN,
        entity_type='Device',
        gateway_server=GATEWAY_SERVER,
        header_link=HEADER_LINK
    )


def get_specified_consumer_data(consumer_id: str, attr: str = None) -> dict:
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
        attrs: List,
        start_datetime: datetime = datetime(2000, 1, 1)) -> dict:
    start_datetime_str = start_datetime.strftime('%Y-%m-%dT%H:%M:%SZ')
    attrs_str = ','.join(attrs)
    query_dict = {
        'timerel': 'after',
        'time': start_datetime_str,
        'timeproperty': 'observedAt',
        'options': 'temporalValues',
        'attrs': attrs_str
        }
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
    # data_consumer = get_specified_consumer_data(
    #     consumer_id,
    #     attr='persistenceFlowDuration')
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

    # Retrieve specified temporal data for a consumer
    consumer_id = 'urn:ngsi-ld:Consumer:Consumer139E643'
    attrs = ['persistenceFlowDuration', 'maxFlow', 'waterConsumption']
    data_consumer_temporal = get_specified_consumer_temporal_data(
        consumer_id,
        attrs=attrs,
        start_datetime=datetime(2000, 1, 1)
    )
    print('\nSpecific consumer temporal data:\n{}'.format(
        data_consumer_temporal))


if __name__ == "__main__":
    main()
