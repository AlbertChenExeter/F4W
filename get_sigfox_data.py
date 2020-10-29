import sys
from typing import List
from datetime import datetime
import pandas as pd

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


def get_specified_consumer_temporal_dict(
        consumer_id: str,
        attrs: List,
        start_datetime: datetime) -> dict:
    start_datetime_str = start_datetime.strftime('%Y-%m-%dT%H:%M:%SZ')
    attrs_str = ','.join(attrs)
    query_dict = {
        'timerel': 'after',
        'time': start_datetime_str,
        # 'timeproperty': 'observedAt',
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


def get_specified_consumer_temporal_df(
        consumer_id: str,
        attrs: List,
        start_datetime: datetime = datetime(2000, 1, 1)
        ) -> pd.DataFrame:
    data_dict = get_specified_consumer_temporal_dict(
        consumer_id, attrs, start_datetime
    )
    attr_dfs = []
    for attr in attrs:
        if attr in data_dict:
            attr_dfs.append(temporal_df_from_dict(data_dict, attr))
    combined_data = pd.concat(attr_dfs, axis=1, sort=False)
    return combined_data


def temporal_df_from_dict(data: dict, attribute: str) -> pd.DataFrame:
    attribute_data = data[attribute]['values']
    attribute_data_df = pd.DataFrame(
        attribute_data, columns=[attribute, 'datetime'])
    attribute_data_df['datetime'] = attribute_data_df['datetime'].apply(
        lambda x: datetime.strptime(x, '%Y-%m-%dT%H:%M:%SZ'))
    attribute_data_df.set_index('datetime', inplace=True)
    return attribute_data_df


def main():
    # Sigfox data retrieval examples

    # # Retrieve all consumers
    # data_consumers = get_all_consumer_data()
    # print('data_consumers = \n{}'.format(data_consumers))

    # # Retrieve specified consumers
    # consumer_id = 'urn:ngsi-ld:Consumer:Consumer139E643'
    # data_consumer = get_specified_consumer_data(consumer_id)
    # print('data_consumer = \n{}'.format(data_consumer))

    # Retrieve specified temporal data for a consumer
    consumer_id = 'urn:ngsi-ld:Consumer:Consumer139E643'
    attrs = [
        # 'https://ontology.eglobalmark.com/WaterSmartMeter#acquisitionStageFailure',
        # 'acquisitionStageFailure',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter#alarmFlowPersistence',
        # 'alarmFlowPersistence',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter#alarmInProgress',
        # 'alarmInProgress',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter#alarmMetrology',
        # 'alarmMetrology',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter#alarmStopsLeaks',
        # 'alarmStopsLeaks',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter#alarmSystem',
        # 'alarmSystem',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter#alarmTamper',
        # 'alarmTamper',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter#alarmWaterQuality',
        # 'alarmWaterQuality',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter#moduleTampered',
        # 'moduleTampered',
        'persistenceFlowDuration',
        'maxFlow',
        'minFlow',
        'waterConsumption'
        ]

    data_consumer_temporal = get_specified_consumer_temporal_df(
        consumer_id,
        attrs=attrs,
        start_datetime=datetime(2000, 1, 1)
    )
    pd.options.display.max_columns = None
    print('data_consumer_temporal = \n{}'.format(data_consumer_temporal))


if __name__ == "__main__":
    main()
