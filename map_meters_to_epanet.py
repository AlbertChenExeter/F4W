import sys
import os
import pandas as pd

import device_locator as dl
import demand_analysis as da

sys.path.insert(0, './epanet-fiware/epanet-fiware')   # noqa: E402
from epanetmodel import EPAnetModel
from ngsi_ld_writer import CoordinateSystem

pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)


def main():
    # Specify input model and settings for mapping meters to model
    epanet_inp_file = 'inputs/309D07_DMA_wgs84.inp'
    output_path = 'outputs'
    demand_nodes_only = True
    inp_coordinate_system = CoordinateSystem.wgs84

    # Generate EPAnetModel
    network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
    model = EPAnetModel(network_name=network_name,
                        filename=epanet_inp_file,
                        output_path=output_path,
                        inp_coordinate_system=inp_coordinate_system)

    # Get consumers and closest junctions
    consumers_df = dl.devices_with_closest_junctions(model, demand_nodes_only)

    # Display consumers and closest junctions
    print('\n\nconsumers_df =\n{}\n\n'.format(consumers_df))

    # Compare daily demands at junctions with consumers
    comparison = da.demands_comparison(model, consumers_df)
    print('\n\ncomparison =\n{}\n\n'.format(comparison))


if __name__ == "__main__":
    main()
