import os
import click
from typing import List
import pandas as pd
from pyproj import Transformer

from epanetmodel import EPAnetModel
import enumerations as enu
from ngsi_ld_writer import CoordinateSystem


@click.command()
@click.argument('epanet-inp-file', type=click.Path(exists=True))
@click.argument('output-path')
@click.argument('device-location-file', type=click.Path(exists=True))
@click.option('--demand-node-restriction/--no-demand-node-restriction',
              default=False)
def main(epanet_inp_file: str, output_path: str, device_location_file: str,
         demand_node_restriction: bool):
    """
    Find closest junctions in EPANET model to smart meters.
    Use --demand-node-restriction to limit search to nodes with demand in model
    """
    print('Mapping sensors to epanet model')

    inp_coordinate_system = CoordinateSystem.osgb
    device_coordinate_system = CoordinateSystem.wgs84

    # Generate python dictionaries and EPANET projects from .inp file
    network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
    model = EPAnetModel(network_name=network_name,
                        filename=epanet_inp_file,
                        output_path=output_path,
                        inp_coordinate_system=inp_coordinate_system)

    # Get junction id, coordinates and base demand
    junction_ids = model.get_node_ids(enu.NodeTypes.Junction)
    junction_data = [
        [junction_id,
         model.get_node_property(
            junction_id, enu.JunctionProperties.Position)[0],
         model.get_node_property(
            junction_id, enu.JunctionProperties.Position)[1],
         model.get_node_property(
            junction_id, enu.JunctionProperties.BaseDemand)
         ] for junction_id in junction_ids]
    junction_df = pd.DataFrame(
        junction_data, columns=['ID', 'X', 'Y', 'BaseDemand']
    )
    print('Number of junctions = {}'.format(junction_df.shape[0]))

    # Filter out junctions with no demand
    if demand_node_restriction:
        junction_df = junction_df[junction_df['BaseDemand'] > 0]
        print('Number of junctions with demand = {}'.format(
            junction_df.shape[0]))
    print('\nJunction data = \n{}'.format(junction_df))

    # Get device location data and convert to same coordinate system as in
    # .inp file
    devices_df = pd.read_csv(device_location_file)
    devices_df[['X', 'Y']] = devices_df.apply(
        lambda x: convert_coordinates(
            x['latitude'], x['longitude'],
            device_coordinate_system,
            inp_coordinate_system),
        axis=1, result_type='expand'
    )

    # For each device, find closest junction
    devices_df[
        ['ClosestJunctionID', 'ClosestJunctionDistance',
         'ClosestJunctionX', 'ClosestJunctionY',
         'ClosestJunctionBaseDemand']] = devices_df.apply(
        lambda x: closest_junction(
            x['X'], x['Y'], junction_df),
        axis=1, result_type='expand'
    )
    pd.set_option('display.max_rows', None)
    pd.set_option('display.max_columns', None)
    print('\ndevices_df = \n{}'.format(devices_df))


def closest_junction(x_device: float, y_device: float,
                     junction_df: pd.DataFrame) -> List:
    junctions = junction_df.copy()
    junctions['Distance'] = junctions.apply(
        lambda x: distance(x_device, x['X'], y_device, x['Y']),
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


def convert_coordinates(x_in: float, y_in: float,
                        system_in: CoordinateSystem,
                        system_target: CoordinateSystem) -> List[float]:
    system_in_name = system_in.value
    system_target_name = system_target.value
    transformer = Transformer.from_crs(system_in_name, system_target_name)
    x_target, y_target = transformer.transform(
        x_in, y_in)
    return [x_target, y_target]

    # # Get node ids
    # reservoir_ids = model.get_node_ids(enu.NodeTypes.Reservoir)
    # tank_ids = model.get_node_ids(enu.NodeTypes.Tank)

    # # Get link ids
    # pipe_ids = model.get_link_ids(enu.LinkTypes.Pipe)
    # cv_pipe_ids = model.get_node_ids(enu.LinkTypes.CheckValvePipe)
    # pump_ids = model.get_node_ids(enu.LinkTypes.Pump)
    # prv_ids = model.get_node_ids(enu.LinkTypes.PRValve)
    # psv_ids = model.get_node_ids(enu.LinkTypes.PSValve)
    # pbv_ids = model.get_node_ids(enu.LinkTypes.PBValve)
    # fcv_ids = model.get_node_ids(enu.LinkTypes.FCValve)
    # tcv_ids = model.get_node_ids(enu.LinkTypes.TCValve)
    # gpv_ids = model.get_node_ids(enu.LinkTypes.GPValve)


if __name__ == "__main__":
    main()
