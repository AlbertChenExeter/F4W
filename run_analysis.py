import os
import click

from epanetmodel import EPAnetModel, SimStatus
from ngsi_ld_writer import CoordinateSystem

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

    # 2. Run simulation with .inp file
    model.simulate_from_inp(df)

    # # Alternatively, run step by step hydraulic simulation with .inp file
    # model.init_hyd_from_inp()
    # while model.inp_proj_hyd_status in [
    #         SimStatus.initialised, SimStatus.started]:
    #     model.simulate_hyd_step_from_inp()

    # print('result from inp file = \n{}'.format(
    #     model.inp_proj_result))

    # # 3. Generate network in EPANET project using data from Python dictionaries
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
