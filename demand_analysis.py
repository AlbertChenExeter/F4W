import sys
import pandas as pd
# import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from typing import List
import epanet.toolkit as en

import get_sigfox_data as gsd

from epanet_fiware.epanetmodel import EPAnetModel
import epanet_fiware.enumerations as enu
from epanet_fiware.epanet_outfile_handler import NodeResultLabels


def demands_comparison(model: EPAnetModel,
                       consumers_junctions: pd.DataFrame) -> pd.DataFrame:
    # Get daily simulated demand at all junctions with meters
    demand_junction_ids = (
        consumers_junctions['ClosestJunctionID'].unique()).tolist()
    demands_daily = _modelled_daily_demands(model, demand_junction_ids)

    # Get ID(s) of consumer(s) at each junction
    demands_daily['ConsumerIDs'] = demands_daily.apply(
        lambda x: devices_at_junction(
            x['Junction'], consumers_junctions
        ),
        axis=1, result_type='expand'
    )

    # Get number of consumer(s) at each junction
    demands_daily['NumConsumers'] = demands_daily.apply(
        lambda x: len(x['ConsumerIDs']),
        axis=1, result_type='expand'
    )

    # # Temporarily restrict to first five junctions to speed up testing
    # demands_daily = demands_daily.iloc[0:5]

    # # Get meter data for consumer(s) at each junction
    # demands_daily[
    #     ['ConsumersDailyConsumption_L', 'ConsumersTotalDailyConsumption_L']
    #     ] = demands_daily.apply(
    #     lambda x: _daily_consumptions(x['ConsumerIDs']),
    #     axis=1, result_type='expand'
    # )

    # demands_daily['ModelledVsConsumerDifference_L'
    #                         ] = demands_daily.apply(
    #     lambda x: x['ModelledDaily_L'] - x['ConsumersTotalDailyConsumption_L'],
    #     axis=1, result_type='expand'
    # )
    # demands_daily['ConsumerVsModelled_%'
    #                         ] = demands_daily.apply(
    #     lambda x: 100 * x['ConsumersTotalDailyConsumption_L'] / x['ModelledDaily_L'],
    #     axis=1, result_type='expand'
    # )
    return demands_daily
    # a) at junctions with meters

    # b) in whole network


def _get_consumer_consumption(consumer_id: str):
    data_temporal = gsd.get_specified_consumer_temporal_df(
        consumer_id,
        attrs=['waterConsumption'],
        start_datetime=datetime(2000, 1, 1)
    )
    consumption_daily_mean = _consumption_daily_mean(data_temporal)
    return consumption_daily_mean


def _consumption_daily_mean(data_temporal: pd.DataFrame) -> float:
    date_start = data_temporal.index[-1]
    date_end = data_temporal.index[0]
    duration = date_end - date_start
    duration_days = duration / timedelta(days=1)
    if duration_days == 0:
        print('   WARNING: Insufficient data to calculate daily consumption')
        return 0
    consumption_start = data_temporal.iloc[-1].at['waterConsumption']
    consumption_end = data_temporal.iloc[0].at['waterConsumption']
    consumption_total = consumption_end - consumption_start
    return consumption_total / duration_days


def _daily_consumptions(consumer_ids: List[str]) -> List:
    consumption_mean_daily_total = 0
    consumptions = []
    for consumer_id in consumer_ids:
        consumption_mean_daily = _get_consumer_consumption(consumer_id)
        consumptions.append(consumption_mean_daily)
        consumption_mean_daily_total += consumption_mean_daily
    return [consumptions, consumption_mean_daily_total]


def devices_at_junction(
        junction_id: str, consumers_junctions: pd.DataFrame) -> List[str]:
    rows = consumers_junctions.loc[
        consumers_junctions['ClosestJunctionID'] == junction_id]
    return [rows.index.tolist()]


def _modelled_daily_demands(model: EPAnetModel, junction_ids: List[str]):
    unit_conversion_factor = _unit_conversion_factor_to_lps(model)
    required_duration = 24 * 60 * 60  # In seconds
    model.set_time_param(enu.TimeParams.Duration, required_duration)
    model.simulate_full()
    daily_demands = pd.DataFrame(
        junction_ids, columns=['Junction']
    )
    daily_demands['ModelledDaily_L'] = daily_demands.apply(
        lambda x: _junction_daily_modelled_demand(
            model, x['Junction']
        ) * unit_conversion_factor,
        axis=1, result_type='expand'
    )
    return daily_demands


def _unit_conversion_factor_to_lps(model: EPAnetModel) -> float:
    units = en.getflowunits(model.proj_for_simulation)
    if units == 0:
        return 2446.575545549 / 86.4
    if units == 1:
        return 5.450992969 / 86.4
    if units == 2:
        return 3785.411784028 / 86.4
    if units == 3:
        return 4546.09 / 86.4
    if units == 4:
        return 1233.481837547 / 86.4
    if units == 5:
        return 1
    if units == 6:
        return 1.44 / 86.4
    if units == 7:
        return 0.00000144 / 86.4
    if units == 8:
        return 24 / 86.4
    if units == 9:
        return 1 / 86.4
    raise Exception('Invalid units in model')


def _junction_daily_modelled_demand(model: EPAnetModel, junction_id: str) -> float:
    # Calculate mean daily demand (volume)
    # Assumes input demand units are volume/second
    # Assumes input time series is for a discrete number of days
    total_demand_volume = 0
    time_total = 0
    time_step = model.get_time_param(enu.TimeParams.ReportStep)
    for period in range (0, model.reporting_periods()):
        demand_rate = model.get_node_result(
            period, NodeResultLabels.Supply, junction_id)
        time_total += time_step
        total_demand_volume += demand_rate * time_step
    mean_demand_rate = total_demand_volume / time_total    # Volume per second
    daily_demand_volume = mean_demand_rate * 24 * 60 * 60  # Volume per day
    return daily_demand_volume
