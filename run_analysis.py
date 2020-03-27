import os
import click
import time

from epanetmodel import EPAnetModel, SimStatus

@click.command()
@click.argument('epanet-inp-file', type=click.Path(exists=True))
@click.argument('output-path')
@click.option('--df/--no-df', default=False)
def main(epanet_inp_file: str, output_path: str, df: bool):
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

    # 1. Generate python dictionaries from .inp file
    network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
    model = EPAnetModel(network_name, epanet_inp_file, output_path)

    # 2. Run simulation with .inp file
    model.simulate_from_inp(df)

    # # Alternatively, run step by step hydraulic simulation with .inp file
    # model.init_hyd_from_inp()
    # while model.inp_proj_hyd_status in [
    #         SimStatus.initialised, SimStatus.started]:
    #     model.simulate_hyd_step_from_inp()

    print('result from inp file = \n{}'.format(
        model.inp_proj_result))

    # 3. Generate network in EPANET project using data from Python dictionaries
    model.populate_project()

    # 4. Run simulation using network generated from Python dictionaries
    model.simulate_from_generated_model()
    print('result from generated model = \n{}'.format(
        model.generated_proj_result))


if __name__ == "__main__":
    main()
