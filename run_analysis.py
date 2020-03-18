import os
import click
from typing import Union

from epanetmodel import EPAnetModel


@click.command()
@click.argument('epanet-inp-file', type=click.Path(exists=True))
@click.argument('output-path')
def main(epanet_inp_file: str, output_path: str):
    """
    1. Run simulation using .inp file, EPANET_INP_FILENAME
    2. Generate python dictionaries from .inp file,
    EPANET_INP_FILENAME
    3. Generate network in EPANET project using data from
    Python dictionaries
    4. Run simulation using network generated from Python
    dictionaries.
    Save all results in specified OUTPUT_PATH"""

    network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]

    # Generate model from .inp file
    model_from_inp = EPAnetModel(network_name, epanet_inp_file, output_path)
    model_from_inp.simulate_from_inp()
    print('\n\nModel name = {}'.format(model_from_inp.name))
    print('simulationResult = \n{}'.format(model_from_inp.simulationResult))

    empty_model = EPAnetModel(network_name)
    print('\n\nModel name = {}'.format(empty_model.name))
    print('simulationResult = \n{}'.format(empty_model.simulationResult))

    # if simulation:
    #     epanet_model.run_original_inp(output_path)
    #     epanet_model.write_components_to_json_with_timeseries(
    #         output_path, epanet_model.original_inp_output)


if __name__ == "__main__":
    main()
