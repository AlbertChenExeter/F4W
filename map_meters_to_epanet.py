import sys
import os
from typing import Union, List
import pandas as pd

from get_sigfox_data import get_all_consumer_data

sys.path.insert(0, './epanet-fiware/epanet-fiware')   # noqa: E402
from epanetmodel import EPAnetModel
import enumerations as enu
from ngsi_ld_writer import CoordinateSystem


def main():
    pd.set_option('display.width', 1000)
    pd.options.display.max_columns = None

    # Specify input model and settings for mapping meters to model
    epanet_inp_file = 'inputs/309D07_DMA_wgs84.inp'
    output_path = 'outputs'
    demand_node_restriction = True
    inp_coordinate_system = CoordinateSystem.wgs84

    # Generate EPAnetModel
    network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
    model = EPAnetModel(network_name=network_name,
                        filename=epanet_inp_file,
                        output_path=output_path,
                        inp_coordinate_system=inp_coordinate_system)

    # Get junction data
    node_ids = model.get_node_ids(enu.NodeTypes.Junction)
    node_data = [
        [node_id,
         model.get_node_property(
            node_id, enu.JunctionProperties.Position)[1],
         model.get_node_property(
            node_id, enu.JunctionProperties.Position)[0],
         model.get_node_property(
            node_id, enu.JunctionProperties.BaseDemand)
         ] for node_id in node_ids]
    junctions_df = pd.DataFrame(
        node_data, columns=['JunctionID', 'JunctionLat',
                            'JunctionLong', 'BaseDemand']
    )
    print('Number of junctions = {}'.format(junctions_df.shape[0]))

    # Filter out junctions with no demand
    if demand_node_restriction:
        junctions_df = junctions_df[junctions_df['BaseDemand'] > 0]
        print('Number of junctions with demand = {}'.format(
            junctions_df.shape[0]))

    print('\njunctions_df = \n{}\n'.format(junctions_df))

    # Get consumer names and locations
    consumers_df = pd.DataFrame(columns=[
        'ConsumerID', 'ConsumerLat', 'ConsumerLong'])
    data_consumers = get_all_consumer_data()
    for consumer in data_consumers:
        consumer_location = get_location(consumer)
        if consumer_location:
            consumers_df = consumers_df.append(
                consumer_location, ignore_index=True)
    consumers_df.set_index('ConsumerID', inplace=True)
    print('\nconsumers_df = \n{}\n'.format(consumers_df))

    # Get closest junction to each consumer
    consumers_df[
        ['ClosestJunctionID', 'ClosestJunctionDistance',
         'ClosestJunctionLat', 'ClosestJunctionLong',
         'ClosestJunctionBaseDemand']] = consumers_df.apply(
        lambda x: closest_junction(
            x['ConsumerLat'], x['ConsumerLong'], junctions_df),
        axis=1, result_type='expand'
    )
    print('\nconsumers_df updated = \n{}\n'.format(consumers_df))

    # Get daily simulated demand:
    # a) at junctions with meters
    # b) in whole network


def get_location(consumer_data: dict) -> Union[dict, None]:
    lat_range = [49, 52]
    long_range = [-5, -4]
    consumer_location = consumer_data['location']['value']['coordinates']
    consumer_lat = consumer_location[1]
    consumer_long = consumer_location[0]
    if all([consumer_lat >= lat_range[0],
            consumer_lat <= lat_range[1],
            consumer_long >= long_range[0],
            consumer_long <= long_range[1]
            ]):
        consumer_id = consumer_data['id']
        return {'ConsumerID': consumer_id,
                'ConsumerLat': consumer_lat,
                'ConsumerLong': consumer_long}
    return None


def closest_junction(lat_device: float, long_device: float,
                     junctions_df: pd.DataFrame) -> List:
    junctions = junctions_df
    junctions['Distance'] = junctions.apply(
        lambda x: distance(lat_device, x['JunctionLat'],
                           long_device, x['JunctionLong']),
        axis=1, result_type='expand')
    closest = junctions[junctions.Distance == junctions.Distance.min()]
    return [closest.iloc[0]['JunctionID'],
            closest.iloc[0]['Distance'],
            closest.iloc[0]['JunctionLat'],
            closest.iloc[0]['JunctionLong'],
            closest.iloc[0]['BaseDemand']]


def distance(x1: float, x2: float, y1: float, y2: float) -> float:
    # Approximation if not using square grid (e.g. osgb)
    x = abs(x1 - x2)
    y = abs(y1 - y2)
    return (x**2 + y**2)**0.5


if __name__ == "__main__":
    main()
