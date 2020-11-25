import sys
import pandas as pd
# import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from typing import List
import epanet.toolkit as en

from get_sigfox_data import get_specified_consumer_temporal_df

sys.path.insert(0, './epanet-fiware/epanet-fiware')   # noqa: E402
from epanetmodel import EPAnetModel
import enumerations as enu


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

    # # Get meter data for consumer(s) at each junction
    # demands_daily[
    #     ['ConsumerDailyConsumption_L', 'ConsumersTotalDailyConsumption_L']
    #     ] = demands_daily.apply(
    #     lambda x: daily_consumptions(x['ConsumerIDs']),
    #     axis=1, result_type='expand'
    # )
    # print('\n\n\ndemands_comparison =\n\n', demands_daily)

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


def get_consumer_consumption(consumer_id: str):
    data_temporal = get_specified_consumer_temporal_df(
        consumer_id,
        ['waterConsumption'],
        start_datetime=datetime(2000, 1, 1)
    )
    # date_start = data_temporal.index[-1].value
    # date_end = data_temporal.index[0].value
    # duration = date_end - date_start
    # duration_days = duration / (24 * 60 * 60)

    date_start = data_temporal.index[-1]
    date_end = data_temporal.index[0]
    duration = date_end - date_start
    duration_days = duration / timedelta(days=1)

    # print('duration_days = {} for for customer {}'.format(duration_days, consumer_id))

    if duration_days == 0:
        print('   WARNING: Insufficient data to calculate daily consumption for customer {}'.format(consumer_id))
        print('   date_start = {}, date_end = {}'.format(date_start, date_end))
        # print('data_temporal.index[-1] = {}'.format(data_temporal.index[-1]))
        # print('type(data_temporal.index[-1]) = {}'.format(type(data_temporal.index[-1])))
        # print('data_temporal.index[0] - data_temporal.index[-1] = {}'.format(data_temporal.index[0] - data_temporal.index[-1]))
        # print('type(data_temporal.index[0] - data_temporal.index[-1]) = {}'.format(type(data_temporal.index[0] - data_temporal.index[-1])))

        return 0

    consumption_start = data_temporal.get_value(date_start, 'waterConsumption').item()
    consumption_end = data_temporal.get_value(date_end, 'waterConsumption').item()
    print('consumption_start = ', consumption_start)

    consumption_total = consumption_end - consumption_start
    consumption_mean_daily = consumption_total / duration_days
    # return 50
    return consumption_mean_daily


def daily_consumptions(consumer_ids: List[str]) -> List:
    consumption_mean_daily_total = 0
    consumptions = []
    for consumer_id in consumer_ids:
        consumption_mean_daily = get_consumer_consumption(consumer_id)
        consumption_mean_daily_total += consumption_mean_daily
        consumptions.append(consumption_mean_daily)
    return [[consumptions], consumption_mean_daily_total]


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
            model.result.HydraulicNodes, x['Junction']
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


def _junction_daily_modelled_demand(result_nodes, junction_id: str) -> float:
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
    mean_demand_rate = total_demand_volume / time_total    # Volume per second
    daily_demand_volume = mean_demand_rate * 24 * 60 * 60  # Volume per day
    return daily_demand_volume
