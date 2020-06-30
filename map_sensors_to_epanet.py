import os
import click
from typing import List
# import epanet.toolkit as en

from epanetmodel import EPAnetModel
import enumerations as enu
from ngsi_ld_writer import _coordinates_to_wgs84, CoordinateSystem


@click.command()
@click.argument('epanet-inp-file', type=click.Path(exists=True))
@click.argument('output-path')
def main(epanet_inp_file: str, output_path: str):
    """
    Find closest junctions in EPANET model to smart meters
    """
    print('Mapping sensors to epanet model')

    inp_coordinate_system = CoordinateSystem.osgb

    # Generate python dictionaries and EPANET projects from .inp file
    network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
    model = EPAnetModel(network_name=network_name,
                        filename=epanet_inp_file,
                        output_path=output_path,
                        inp_coordinate_system=inp_coordinate_system)

    # Get junction coordinates
    junction_ids = model.get_node_ids(enu.NodeTypes.Junction)
    junction_coordinates = [
        coordinates_wgs84(model, junction_id, inp_coordinate_system) for
        junction_id in junction_ids]
    print('\njunction_coordinates = \n{}'.format(junction_coordinates))


def coordinates_wgs84(model: EPAnetModel, node_id: str,
                      coordinate_system: CoordinateSystem) -> List[float]:
    coordinates = model.get_node_property(
            node_id, enu.JunctionProperties.Position)
    return _coordinates_to_wgs84(coordinates, coordinate_system)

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
