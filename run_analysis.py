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
    model = EPAnetModel(network_name, epanet_inp_file, output_path)
    # model.simulate_from_inp()
    print('\n\nModel name = {}'.format(model.name))
    print('result from inp = \n{}'.format(model.inp_proj_result))

    model.simulate_from_generated_model()
    # print('result from generated model = \n{}'.format(
    #     model.generated_proj_result))


if __name__ == "__main__":
    main()
