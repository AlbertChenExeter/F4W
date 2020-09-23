import sys

sys.path.insert(0, './epanet-fiware/epanet-fiware')
import fiware_connection as fc  # noqa: E402


def main():
    # Sigfox data retrieval examples

    client_id = 'sww'
    client_secret = '249e1b04-8c62-4f56-b869-8481db6f2c10'
    gateway_server = 'https://sww.stellio.io'
    auth_url = 'https://sso.eglobalmark.com/auth/realms/sww/protocol/openid-connect/token'  # noqa: E501
    header_link = '<https://raw.githubusercontent.com/easy-global-market/ngsild-api-data-models/master/WaterSmartMeter/jsonld-contexts/waterSmartMeter-compound.jsonld; rel=\"http://www.w3.org/ns/json-ld#context\"; type=\"application/ld+json\"'    # noqa: E501
    access_token = fc.get_access_token(client_id, client_secret, auth_url)

    # Retrieve all consumers
    data_consumers = fc.retrieve_entities(
        access_token=access_token,
        entity_type='Consumer',
        gateway_server=gateway_server,
        header_link=header_link
    )
    print('\nAll consumer data:\n{}'.format(data_consumers))

    # Retrieve specific consumer
    consumer_id = 'urn:ngsi-ld:Consumer:Consumer139E643'
    data_consumer = fc.retrieve_entity(
        access_token=access_token,
        entity_id=consumer_id,
        gateway_server=gateway_server,
        header_link=header_link)
    print('\nSpecific consumer data:\n{}'.format(data_consumer))

    # Retrieve specific smart meter
    meter_id = 'urn:ngsi-ld:Device:139E0B5'
    data_meter = fc.retrieve_entity(
        access_token=access_token,
        entity_id=meter_id,
        gateway_server=gateway_server,
        header_link=header_link)
    print('\nSpecific smart meter data:\n{}'.format(data_meter))

    # Retrieve specific device model
    device_id = 'urn:ngsi-ld:DeviceModel:smartMeterModel01'
    data_device = fc.retrieve_entity(
        access_token=access_token,
        entity_id=device_id,
        gateway_server=gateway_server,
        header_link=header_link)
    print('\nSpecific device model data:\n{}'.format(data_device))

    # Retrieve all temporal data for a consumer
    consumer_id = 'urn:ngsi-ld:Consumer:Consumer139E643'
    query_dict = {
        'timerel': 'after',
        'time': '2020-07-08T07:00:00Z'
        }
    data_consumer_temporal = fc.retrieve_entity(
        access_token=access_token,
        entity_id=consumer_id,
        gateway_server=gateway_server,
        queries=query_dict,
        temporal=True,
        header_link=header_link)
    print('\nSpecific consumer data:\n{}'.format(data_consumer_temporal))


if __name__ == "__main__":
    main()
