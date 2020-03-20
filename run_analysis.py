import os
import click
import time

from epanetmodel import EPAnetModel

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

    # Generate python dictionaries from .inp file
    network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
    model = EPAnetModel(network_name, epanet_inp_file, output_path)

    # Run simulation with .inp file
    start_time = time.time()
    model.simulate_from_inp(df)
    end_time = time.time()
    print('\nSimulation time = {} s'.format(end_time - start_time))

    # model.simulate_from_generated_model()
    # print('result from generated model = \n{}'.format(
    #     model.generated_proj_result))


if __name__ == "__main__":
    main()
