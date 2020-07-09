import pandas as pd
from pyproj import Transformer
from typing import List

from epanetmodel import EPAnetModel
from ngsi_ld_writer import CoordinateSystem
import enumerations as enu


def device_location_data(
        device_coordinate_system: CoordinateSystem,
        device_location_file: str,
        inp_coordinate_system: CoordinateSystem) -> pd.DataFrame:
    devices_df = pd.read_csv(device_location_file)
    devices_df[['X', 'Y']] = devices_df.apply(
        lambda x: convert_coordinates(
            x['latitude'], x['longitude'],
            device_coordinate_system,
            inp_coordinate_system),
        axis=1, result_type='expand'
    )
    return devices_df


def convert_coordinates(x_in: float, y_in: float,
                        system_in: CoordinateSystem,
                        system_target: CoordinateSystem) -> List[float]:
    system_in_name = system_in.value
    system_target_name = system_target.value
    transformer = Transformer.from_crs(system_in_name, system_target_name)
    x_target, y_target = transformer.transform(
        x_in, y_in)
    return [x_target, y_target]


def closest_junction(device_x: float, device_y: float,
                     nodes_df: pd.DataFrame) -> pd.DataFrame:
    junctions = nodes_df.copy()
    junctions['Distance'] = junctions.apply(
        lambda x: distance(device_x, x['X'], device_y, x['Y']),
        axis=1, result_type='expand'
    )
    closest = junctions[junctions.Distance == junctions.Distance.min()]
    return [closest.iloc[0]['ID'],
            closest.iloc[0]['Distance'],
            closest.iloc[0]['X'],
            closest.iloc[0]['Y'],
            closest.iloc[0]['BaseDemand']]


def distance(x1: float, x2: float, y1: float, y2: float) -> float:
    # Units of coordinates (meters if using osgb)
    x = abs(x1 - x2)
    y = abs(y1 - y2)
    return (x**2 + y**2)**0.5


def node_location_data(
        model: EPAnetModel, demand_nodes_only: bool) -> pd.DataFrame:
    node_ids = model.get_node_ids(enu.NodeTypes.Junction)
    data = [
        [node_id,
         model.get_node_property(
            node_id, enu.JunctionProperties.Position)[0],
         model.get_node_property(
            node_id, enu.JunctionProperties.Position)[1],
         model.get_node_property(
            node_id, enu.JunctionProperties.BaseDemand)
         ] for node_id in node_ids]
    data_df = pd.DataFrame(
        data, columns=['ID', 'X', 'Y', 'BaseDemand']
    )
    if demand_nodes_only:
        # Filter out junctions with no demand
        data_df = data_df[data_df['BaseDemand'] > 0]
    return data_df
