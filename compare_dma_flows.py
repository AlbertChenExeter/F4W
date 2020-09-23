# Compare metered and modelled flows into the DMA
# Uses EPANET model from .inp file
import sys
import pandas as pd
# import matplotlib.pyplot as plt
from datetime import datetime
from typing import List

sys.path.insert(0, './epanet-fiware/epanet-fiware')
from epanetmodel import EPAnetModel, SimStatus
import enumerations as enu
from ngsi_ld_writer import CoordinateSystem
import device_locator as dl


def main(filename_inp: str, filename_devices: str,
         filenmae_devices_data: str,
         device_coordinate_system: CoordinateSystem):
    network_name = 'name'

    pd.set_option('display.max_rows', None)
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', 1000)

    inlet_pipe_id = 'Moortown_SR.3092019_7230.1'

    sim_inlet_flows_lps = []
    sim_inlet_flows_cmd = []
    sim_times = []

    # Get simulation results from project generated from inp file
    required_duration = 24 * 60 * 60  # In seconds
    model = EPAnetModel(
        network_name=network_name,
        filename=filename_inp,
        inp_coordinate_system=CoordinateSystem.osgb)
    model.set_time_param(enu.TimeParams.Duration, required_duration)

    model.simulate_init()
    while model.simulation_status in [
            SimStatus.initialised, SimStatus.started]:
        model.simulate_step(clear_previous_data=True)
        time_seconds = model.get_time_param(enu.TimeParams.HTime)
        time_days = round(time_seconds / (60 * 60 * 24), 5)
        inlet_flow_lps = model.get_link_property(
            inlet_pipe_id, enu.PipeProperties.Flow)
        inlet_flow_cmd = 60 * 60 * 24 * inlet_flow_lps / 1000
        sim_inlet_flows_lps.append(inlet_flow_lps)
        sim_inlet_flows_cmd.append(inlet_flow_cmd)

        sim_times.append(time_days)

    inlet_df = pd.DataFrame(
        {'Time(d)': sim_times,
        'Flow (l/s)': sim_inlet_flows_lps,
        'Flow (m3/d)': sim_inlet_flows_cmd})

    print(inlet_df)

    # # Get locations of juctions with demand
    # junction_df = dl.node_location_data(model, True)

    # # Get device location data
    # devices_df = dl.device_location_data(
    #     device_coordinate_system, filename_devices,
    #     model.inp_coordinate_system)

    # # For each device, find closest junction
    # devices_df[
    #     ['ClosestJunctionID', 'ClosestJunctionDistance',
    #      'ClosestJunctionX', 'ClosestJunctionY',
    #      'ClosestJunctionBaseDemand']] = devices_df.apply(
    #     lambda x: dl.closest_junction(
    #         x['X'], x['Y'], junction_df),
    #     axis=1, result_type='expand'
    # )

    # # Remove devices without a nearby junction
    # distance_limit = 100
    # devices_df = devices_df[
    #     devices_df.ClosestJunctionDistance <= distance_limit]

    # # Get device readings (all devices)
    # readings_df = pd.read_csv(filenmae_devices_data)
    # readings_df['Time'] = readings_df.apply(
    #     lambda x: timestamp_to_datetime(x['Timestamp']),
    #     axis=1, result_type='expand'
    # )

    # # For each junction with one or more devices, calculate total demand
    # # measured by device(s) and compare with modelled demand
    # junctions_with_devices = devices_df.ClosestJunctionID.unique()
    # daily_demand_comparison = pd.DataFrame(
    #     junctions_with_devices, columns=['Junction'])
    # daily_demand_comparison['ModelledDaily_L'] = daily_demand_comparison.apply(
    #     lambda x: daily_modelled_demand(
    #         model.result.HydraulicNodes, x['Junction']
    #     ),
    #     axis=1, result_type='expand'
    # )
    # daily_demand_comparison['Devices'] = daily_demand_comparison.apply(
    #     lambda x: devices_at_junction(
    #         x['Junction'], devices_df
    #     ),
    #     axis=1, result_type='expand'
    # )
    # daily_demand_comparison[
    #     ['DeviceDailyDemands_L', 'DevicesTotalDailyDemand_L']
    #     ] = daily_demand_comparison.apply(
    #     lambda x: daily_demands(
    #         x['Devices'], readings_df
    #     ),
    #     axis=1, result_type='expand'
    # )
    # daily_demand_comparison['ModelledVsDeviceDifference_L'
    #                         ] = daily_demand_comparison.apply(
    #     lambda x: x['ModelledDaily_L'] - x['DevicesTotalDailyDemand_L'],
    #     axis=1, result_type='expand'
    # )
    # daily_demand_comparison['DeviceVsModelled_%'
    #                         ] = daily_demand_comparison.apply(
    #     lambda x: 100 * x['DevicesTotalDailyDemand_L'] / x['ModelledDaily_L'],
    #     axis=1, result_type='expand'
    # )
    # print('\ndaily_demand_comparison = \n{}\n\n'.format(
    #     daily_demand_comparison))

    # # Calculate total demand at junctions with devices
    # total_demand_modelled = daily_demand_comparison[
    #     'ModelledDaily_L'].sum()
    # total_demand_measured = daily_demand_comparison[
    #     'DevicesTotalDailyDemand_L'].sum()

    # print('\n\nTotal daily demand across all junctions with meters')
    # print('   Modelled: {} litres'.format(round(total_demand_modelled, 1)))
    # print('   Measured: {} litres\n'.format(round(total_demand_measured, 1)))


def devices_at_junction(
        junction: str, devices_df: pd.DataFrame) -> List[str]:
    rows = devices_df.loc[devices_df['ClosestJunctionID'] == junction]
    return [rows['device_id'].tolist()]


def daily_demands(devices: List[str], readings_df: pd.DataFrame) -> List:
    daily_measured_demand = 0
    demands = []
    for device in devices:
        demand = daily_recorded_demand(readings_df, device)
        daily_measured_demand += demand
        demands.append(demand)
    return [[demands], daily_measured_demand]


def daily_modelled_demand(result_nodes, junction_id: str) -> float:
    # Calculate mean daily demand (volume)
    # Assumes input demand units are volume/second
    # Assumes input time series is for a discrete number of days
    times = [time for time in result_nodes]
    total_demand_volume = 0
    time_previous = 0
    time_total = 0
    for time in times:
        time_step = time - time_previous
        time_total += time_step
        demand_rate = result_nodes[time][junction_id]['demand']
        total_demand_volume += demand_rate * time_step
    daily_demand_rate = total_demand_volume / time_total
    daily_demand_volume = daily_demand_rate * 24 * 60 * 60
    return daily_demand_volume


def daily_recorded_demand(readings_df: pd.DataFrame, device_id) -> float:
    # Calculate mean daily demand (volume)
    readings_device = readings_df[readings_df['DeviceID'] == device_id]
    if readings_device.empty:
        return 0
    datetime_first = readings_device['Time'].min()
    datetime_last = readings_device['Time'].max()
    volume_first = readings_device[
        readings_device['Time'] == datetime_first]['L_consumed'].iloc[0]
    volume_last = readings_device[
        readings_device['Time'] == datetime_last]['L_consumed'].iloc[0]
    volume_change = volume_last - volume_first
    time_change = (datetime_last - datetime_first).total_seconds()
    daily_demand_mean = 24 * 60 * 60 * volume_change / time_change
    return daily_demand_mean


def timestamp_to_datetime(timstamp: str):
    return datetime.strptime(timstamp, '%Y-%m-%dT%H:%M:%S')


if __name__ == "__main__":
    filename_inp = './inputs/309D07_DMA.inp'
    filename_devices = \
        './inputs/device_locations/device_locations_smart_meter.csv'
    filenmae_devices_data = \
        './inputs/temp_data/smart_meter_data_2020_june.csv'
    device_coordinate_system = CoordinateSystem.wgs84
    main(filename_inp, filename_devices, filenmae_devices_data,
         device_coordinate_system)
