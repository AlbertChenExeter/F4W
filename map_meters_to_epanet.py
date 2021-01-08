import sys
import os
import datetime
import pandas as pd
import pickle

import device_locator as dl
import demand_analysis as da

from epanet_fiware.epanetmodel import EPAnetModel
from epanet_fiware.ngsi_ld_writer import CoordinateSystem

pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)


def main():
    inp_name = '309D07_DMA_wgs84'
    output_path = 'outputs'
    date = datetime.date.today()

    # Specify input model and settings for mapping meters to model
    epanet_inp_file = 'inputs/{}.inp'.format(inp_name)
    demand_nodes_only = True
    inp_coordinate_system = CoordinateSystem.wgs84

    # Generate EPAnetModel
    network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
    model = EPAnetModel(network_name=network_name,
                        filename=epanet_inp_file,
                        output_path=output_path,
                        inp_coordinate_system=inp_coordinate_system)

    # Get consumers and closest junctions
    save_path_consumers_df = '{}/consumers_df_{}'.format(output_path, inp_name)
    try:
        consumers_df_file = open(save_path_consumers_df, 'rb')
        consumers_df = pickle.load(consumers_df_file)
        print('Consumers and closest junctions loaded from file')
    except Exception:
        consumers_df = dl.devices_with_closest_junctions(
            model, demand_nodes_only)
        consumers_df_file = open(save_path_consumers_df, 'wb')
        pickle.dump(consumers_df, consumers_df_file)
        consumers_df_file.close()
        print('Consumers and closest junctions calculated and saved')

    # Display consumers and closest junctions
    print('\n\nconsumers_df =\n{}\n\n'.format(consumers_df))

    # # Compare daily demands at junctions with consumers
    # comparison = da.demands_comparison(model, consumers_df)
    # print('\n\ncomparison =\n{}\n\n'.format(comparison))


if __name__ == "__main__":
    main()
