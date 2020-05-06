import os
import click

from epanetmodel import EPAnetModel, SimStatus
from ngsi_ld_writer import CoordinateSystem
# import epanet_project_reader as epr
import enumerations as enu


@click.command()
@click.argument('epanet-inp-file', type=click.Path(exists=True))
@click.argument('output-path')
@click.option('--df/--no-df', default=False)
@click.option('--fiware/--no-fiware', default=False)
def main(epanet_inp_file: str, output_path: str, df: bool, fiware: bool):
    """
    1. Generate python dictionaries from .inp file,
    EPANET_INP_FILENAME
    2. Run simulation using .inp file, EPANET_INP_FILENAME,
    extracting all results into dataframe if --df specified.
    3. Generate network in EPANET project using data from
    Python dictionaries
    4. Run simulation using network generated from Python
    dictionaries.
    Save all results in specified OUTPUT_PATH"""

    inp_coordinate_system = CoordinateSystem.osgb

    # 1. Generate python dictionaries from .inp file
    network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
    model = EPAnetModel(network_name, epanet_inp_file,
                        output_path, inp_coordinate_system)

    # # 2. Run simulation with .inp file
    # model.simulate_from_inp(df)

    # Alternatively, run step by step hydraulic simulation with .inp file
    model.init_from_inp()
    while model.inp_proj_status in [
            SimStatus.initialised, SimStatus.started]:
        model.simulate_step_from_inp()

    # print('result from inp file = \n{}'.format(
    #     model.inp_proj_result))

    # Get IDs
    junction_ids = model.get_node_ids(enu.NodeTypes.Junction)
    print('junction_ids = {}'.format(junction_ids))
    reservoir_ids = model.get_node_ids(enu.NodeTypes.Reservoir)
    print('reservoir_ids = {}'.format(reservoir_ids))
    tank_ids = model.get_node_ids(enu.NodeTypes.Tank)
    print('tank_ids = {}'.format(tank_ids))
    pipe_ids = model.get_node_ids(enu.LinkTypes.Pipe)
    print('pipe_ids = {}'.format(pipe_ids))
    cv_pipe_ids = model.get_node_ids(enu.LinkTypes.CheckValvePipe)
    print('cv_pipe_ids = {}'.format(cv_pipe_ids))
    pump_ids = model.get_node_ids(enu.LinkTypes.Pump)
    print('pump_ids = {}'.format(pump_ids))
    prv_ids = model.get_node_ids(enu.LinkTypes.PRValve)
    print('prv_ids = {}'.format(prv_ids))
    psv_ids = model.get_node_ids(enu.LinkTypes.PSValve)
    print('psv_ids = {}'.format(psv_ids))
    pbv_ids = model.get_node_ids(enu.LinkTypes.PBValve)
    print('pbv_ids = {}'.format(pbv_ids))
    fcv_ids = model.get_node_ids(enu.LinkTypes.FCValve)
    print('fcv_ids = {}'.format(fcv_ids))
    tcv_ids = model.get_node_ids(enu.LinkTypes.TCValve)
    print('tcv_ids = {}'.format(tcv_ids))
    gpv_ids = model.get_node_ids(enu.LinkTypes.GPValve)
    print('gpv_ids = {}'.format(gpv_ids))

    # Get some properties
    # a) All pipe diameters
    pipe_diameters = [
        model.get_pipe_property(pipe_id, enu.PipeProperties.Diameter) for
        pipe_id in pipe_ids]
    print('pipe_diameters =', pipe_diameters)
    # b) All junction diameters
    junction_base_demands = [
        model.get_junction_property(
            junction_id, enu.JunctionProperties.BaseDemand) for
        junction_id in junction_ids]
    print('junction_base_demands =', junction_base_demands)
    # c) All pipe vertex x coordinates
    pipe_vertices_x = [
        model.get_pipe_property(pipe_id, enu.PipeProperties.VerticesX) for
        pipe_id in pipe_ids]
    print('pipe_vertices_x =', pipe_vertices_x)
    # d) All pipe vertex y coordinates
    pipe_vertices_y = [
        model.get_pipe_property(pipe_id, enu.PipeProperties.VerticesY) for
        pipe_id in pipe_ids]
    print('pipe_vertices_y =', pipe_vertices_y)
    # e) All junction positions
    junction_position = [
        model.get_junction_property(
            junction_id, enu.JunctionProperties.Position) for
        junction_id in junction_ids]
    print('junction_position =', junction_position)
    # f) All junction types
    junction_types = [
        model.get_junction_property(
            junction_id, enu.JunctionProperties.NodeType) for
        junction_id in junction_ids]
    print('junction_types =', junction_types)
    # g) All tank types
    tank_types = [
        model.get_tank_property(
            tank_id, enu.TankProperties.NodeType) for
        tank_id in tank_ids]
    print('tank_types =', tank_types)

    # # 3. Generate network in EPANET project using data from Python
    # dictionaries
    # model.populate_project_from_inp()

    # # 4. Run simulation using network generated from Python dictionaries
    # model.simulate_from_generated_model_from_inp()
    # # print('result from generated model = \n{}'.format(
    # #     model.epanet_model_proj_result))

    # 5. Create JSON-LD, store entities, retrieve entities, convert JSON-LD
    # back to Python dictionaries, run simulation using network generated
    # from Python dictionaries
    if fiware:
        # 5a. Get client ID and secret for FIWARE connection
        # client_id = click.prompt('Enter client id', type=str)
        # client_secret = click.prompt('Enter client secret', type=str)

        gateway_server = 'http://52.209.14.104:1026'
        client_id = None
        client_secret = None
        auth_url = None

        # 5b. Create JSON-LD and store entities
        model.post_network_model(gateway_server, client_id,
                                 client_secret, auth_url)

        # 5c. Retrieve entities and populate EPANET project
        model.populate_project_from_fiware(
            gateway_server, client_id, client_secret, auth_url)

        # 5d. Run simulation
        model.simulate_from_generated_model_from_fiware()


if __name__ == "__main__":
    main()
