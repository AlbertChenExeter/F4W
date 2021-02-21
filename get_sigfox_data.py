import sys
from typing import List
from datetime import datetime, timedelta
import pandas as pd
import matplotlib.pyplot as plt

import epanet_fiware.fiware_connection as fc  # noqa: E402


CLIENT_ID = 'sww'
CLIENT_SECRET = '249e1b04-8c62-4f56-b869-8481db6f2c10'
GATEWAY_SERVER = 'https://sww.stellio.io'
AUTH_URL = 'https://sso.eglobalmark.com/auth/realms/sww/protocol/openid-connect/token'  # noqa: E501
HEADER_LINK = '<https://raw.githubusercontent.com/easy-global-market/ngsild-api-data-models/master/WaterSmartMeter/jsonld-contexts/waterSmartMeter-compound.jsonld; rel=\"http://www.w3.org/ns/json-ld#context\"; type=\"application/ld+json\"'    # noqa: E501
ACCESS_TOKEN = fc.get_access_token(CLIENT_ID, CLIENT_SECRET, AUTH_URL)

# # Update to temporarily use  data from EGM's integration platform (where
# # up-to-date meter readings are available) instead of Stellio
# CLIENT_ID = 'f4w-unexe-cs'
# CLIENT_SECRET = '29583d22-df05-417a-8950-03f524dad40e'
# GATEWAY_SERVER = 'https://data-hub.eglobalmark.com'
# AUTH_URL = 'https://sso.eglobalmark.com/auth/realms/stellio/protocol/openid-connect/token'  # noqa: E501
# HEADER_LINK = '<https://gist.githubusercontent.com/bobeal/a77076046d076497eaee70508745fd5d/raw/6cdf03b20858e8e159292b6cd3db20e946e58774/waterSmartMeter-compound-old.jsonld; rel=\"http://www.w3.org/ns/json-ld#context\"; type=\"application/ld+json\"'    # noqa: E501
# ACCESS_TOKEN = fc.get_access_token(CLIENT_ID, CLIENT_SECRET, AUTH_URL)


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
        'attrs': attrs_str,
        'options': 'temporalValues'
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
        attr = attr.replace('%23', '#')
        if attr in data_dict:
            attr_dfs.append(temporal_df_from_dict(data_dict, attr))
    combined_data = pd.concat(attr_dfs, axis=1, sort=False)
    return combined_data


def temporal_df_from_dict(data: dict, attribute: str) -> pd.DataFrame:
    attribute_data = data[attribute]['values']
    attribute_data_df = pd.DataFrame(
        attribute_data, columns=[attribute, 'datetime'])
    attribute_data_df['datetime'] = attribute_data_df['datetime'].apply(
        lambda x: datetime.strptime(x, '%Y-%m-%dT%H:%M:%S.%fZ'))
    attribute_data_df.set_index('datetime', inplace=True)
    return attribute_data_df


def fill_missing_days(
        data: pd.DataFrame, columns_to_fill: List[str]) -> pd.DataFrame:
    columns = list(data.columns)
    data = data.reset_index()
    data['Date'] = data['datetime'].apply(lambda x: x.date())
    data = data.set_index('Date').copy()
    first_datetime = data.index.tolist()[-1]
    last_datetime = data.index.tolist()[0]
    dates = pd.date_range(
        start=first_datetime,
        end=last_datetime,
        freq='D')
    filled_data = pd.DataFrame({'Date': dates})
    for column in columns:
        filled_data[column] = filled_data['Date'].apply(
            lambda x: _lookup_date_data(x, data, column))
    filled_data = filled_data.set_index('Date').copy()
    for column_to_fill in columns_to_fill:
        filled_data[column_to_fill + '_filled'] = filled_data[
            column_to_fill].interpolate(method='time')
        filled_data = filled_data.drop(column_to_fill, axis=1)
    return filled_data


def add_non_cumulative_values_from_cumulative(
        data: pd.DataFrame, cumulative_columns: List[str]) -> pd.DataFrame:
    datetimes_end = data[1:].index.tolist()
    datetimes_start = data[0:-1].index.tolist()
    data = data.iloc[1:]
    data['Timestep_start'] = datetimes_start
    timestep_durations_days = []
    zip_object = zip(datetimes_end, datetimes_start)
    for end, start in zip_object:
        duration_time_delta = end - start
        days = duration_time_delta.days
        seconds = duration_time_delta.seconds
        timestep_durations_days.append(days + seconds / (60 * 60 * 24))
    data['Timestep_Days'] = timestep_durations_days
    for column in cumulative_columns:
        # data[column + '_previous'] = data[column].shift(1)
        data[column + '_not_cumulative'] = data[column].diff()
    return data.iloc[1:]


def _lookup_date_data(
        date: datetime, data: pd.DataFrame, column: str):
    try:
        return data.loc[date.date(), column]
    except Exception:
        return float('NaN')


def main():
    # Sigfox data retrieval examples

    # # Retrieve all consumers
    # data_consumers = get_all_consumer_data()
    # print('data_consumers = \n{}'.format(data_consumers))

    # # Retrieve specified consumers
    # consumer_id = 'urn:ngsi-ld:Consumer:Consumer139E03A'
    # data_consumer = get_specified_consumer_data(consumer_id)
    # print('data_consumer = \n{}'.format(data_consumer))

    # Retrieve specified temporal data for a consumer
    consumer_id = 'urn:ngsi-ld:Consumer:Consumer139E03A'
    attrs = [
        # 'https://ontology.eglobalmark.com/WaterSmartMeter%23acquisitionStageFailure',
        # 'acquisitionStageFailure',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter%23alarmFlowPersistence',
        # 'alarmFlowPersistence',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter%23alarmInProgress',
        # 'alarmInProgress',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter%23alarmMetrology',
        # 'alarmMetrology',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter%23alarmStopsLeaks',
        # 'alarmStopsLeaks',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter%23alarmSystem',
        # 'alarmSystem',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter%23alarmTamper',
        # 'alarmTamper',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter%23alarmWaterQuality',
        # 'alarmWaterQuality',
        # 'https://ontology.eglobalmark.com/WaterSmartMeter%23moduleTampered',
        # 'moduleTampered',
        # 'persistenceFlowDuration',
        'maxFlow',
        'minFlow',
        'waterConsumption'
        ]

    data_consumer_temporal = get_specified_consumer_temporal_df(
        consumer_id,
        attrs=attrs,
        start_datetime=datetime(2000, 10, 7, 7)
    )
    print('data_consumer_temporal = \n{}\n'.format(data_consumer_temporal))
    data_consumer_temporal.plot(use_index=True, y=['waterConsumption'])
    plt.show()

    # Fill gaps by interpolation
    data_filled = fill_missing_days(
        data_consumer_temporal, ['waterConsumption'])
    print('data_filled = \n{}\n'.format(data_filled))
    data_filled.plot(use_index=True, y=['waterConsumption_filled'])
    plt.show()

    data_filled_timesteps = add_non_cumulative_values_from_cumulative(
        data_filled, ['waterConsumption_filled'])
    print('data_filled_timesteps = \n{}\n'.format(data_filled_timesteps))
    data_filled_timesteps.plot(
        use_index=True, y=['waterConsumption_filled_not_cumulative'])
    plt.show()


if __name__ == "__main__":
    main()
