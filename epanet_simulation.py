from collections import namedtuple
import pandas as pd
import epanet.toolkit as en

import epanet_project_reader as epr
import time
from valuerange import *

OutputsDynamic = namedtuple('OutputsDynamic', [
    'HydraulicNodes',
    'QualityNodes',
    'HydraulicLinks',
    'QualityLinks',
    'Range'])


def simulate_rpt(epanet_proj) -> None:
    # Set to pressure driven model
    en.setdemandmodel(ph=epanet_proj, type=en.PDA, pmin=0, 
                      preq=0.1, pexp=0.5)
    en.solveH(ph=epanet_proj)
    en.solveQ(ph=epanet_proj)
    en.setreport(ph=epanet_proj, format='SUMMARY YES')
    en.setreport(ph=epanet_proj, format='NODES ALL')
    en.setreport(ph=epanet_proj, format='LINKS ALL')
    en.report(ph=epanet_proj)
    return None


def simulate_df(epanet_proj) -> OutputsDynamic:

    profile_time = time.time()

    count = epr.get_component_count(epanet_proj)

    # Initialise results storage
    hydraulic_nodes = pd.DataFrame(columns=[
        'time', 'nodeId', 'pressure', 'demand', 'demandDeficit', 'head',
        'tankLevel', 'tankVolume'])
    quality_nodes = pd.DataFrame(columns=[
        'time', 'nodeId', 'quality'])
    hydraulic_links = pd.DataFrame(columns=[
        'time', 'linkId', 'status', 'velocity', 'flow', 'pumpState'])
    quality_links = pd.DataFrame(columns=[
        'time', 'linkId', 'quality'])

    hydraulic_node_dict = {}
    quality_node_dict = {}
    hydraulic_link_dict = {}
    quality_link_dict = {}

    simulation_ranges = {}
    simulation_ranges['node_quality'] = ValueRange()

    simulation_ranges['junction_pressure'] = ValueRange()
    simulation_ranges['junction_demand_deficit'] = ValueRange()

    simulation_ranges['tank_level'] = ValueRange()
    simulation_ranges['tank_volume'] = ValueRange()

    simulation_ranges['link_flow'] = ValueRange()
    simulation_ranges['link_velocity'] = ValueRange()
    simulation_ranges['link_quality'] = ValueRange()

    simulation_ranges['valve_status'] = ValueRange()

    simulation_ranges['pump_state'] = ValueRange()

    # Set to pressure driven model
    en.setdemandmodel(ph=epanet_proj, type=en.PDA, pmin=0, 
                      preq=0.1, pexp=0.5)

    # Run hydraulic simulation
    en.openH(ph=epanet_proj)
    en.initH(ph=epanet_proj, initFlag=1)

    while True:
        en.runH(ph=epanet_proj)
        time_step = en.gettimeparam(epanet_proj, en.HTIME)

        hydraulic_node_dict[time_step] = {}

        for i in range(count.Nodes):
            node_id = en.getnodeid(ph=epanet_proj, index=i + 1)
            pressure = en.getnodevalue(
                ph=epanet_proj, index=i + 1, property=en.PRESSURE)
            demand = en.getnodevalue(
                ph=epanet_proj, index=i + 1, property=en.DEMAND)
            demand_deficit = en.getnodevalue(
                ph=epanet_proj, index=i + 1,
                property=en.DEMANDDEFICIT)
            head = en.getnodevalue(
                ph=epanet_proj, index=i + 1, property=en.HEAD)
            tank_level = en.getnodevalue(
                ph=epanet_proj, index=i + 1, property=en.TANKLEVEL)
            tank_volume = en.getnodevalue(
                ph=epanet_proj, index=i + 1, property=en.TANKVOLUME)

            if True:
                hydraulic_node_dict[time_step][node_id] = {}
                hydraulic_node_dict[time_step][node_id]['pressure'] = pressure
                hydraulic_node_dict[time_step][node_id]['demand'] = demand
                hydraulic_node_dict[time_step][node_id]['demandDeficit'] = demand_deficit
                hydraulic_node_dict[time_step][node_id]['head'] = head
                hydraulic_node_dict[time_step][node_id]['tankLevel'] = tank_level
                hydraulic_node_dict[time_step][node_id]['tankVolume'] = tank_volume

                simulation_ranges['junction_pressure'].add(pressure)
                simulation_ranges['junction_demand_deficit'].add(demand_deficit)

                simulation_ranges['tank_level'].add(tank_level)
                simulation_ranges['tank_volume'].add(tank_volume)


            else:
                hydraulic_nodes = hydraulic_nodes.append(
                    {'time': time_step,
                        'nodeId': node_id,
                        'pressure': pressure,
                        'demand': demand,
                        'demandDeficit': demand_deficit,
                        'head': head,
                        'tankLevel': tank_level,
                        'tankVolume': tank_volume},
                    ignore_index=True)

        hydraulic_link_dict[time_step] = {}

        for i in range(count.Links):
            link_id = en.getlinkid(ph=epanet_proj, index=i + 1)
            status = en.getlinkvalue(
                ph=epanet_proj, index=i + 1, property=en.STATUS)
            velocity = en.getlinkvalue(
                ph=epanet_proj, index=i + 1, property=en.VELOCITY)
            flow = en.getlinkvalue(
                ph=epanet_proj, index=i + 1, property=en.FLOW)
            pump_state = en.getlinkvalue(
                ph=epanet_proj, index=i + 1, property=en.PUMP_STATE)
            quality = en.getlinkvalue(
                ph=epanet_proj, index=i + 1, property=en.LINKQUAL)

            if True:
                hydraulic_link_dict[time_step][link_id] = {}

                hydraulic_link_dict[time_step][link_id]['status'] = status,
                hydraulic_link_dict[time_step][link_id]['velocity'] = velocity
                hydraulic_link_dict[time_step][link_id]['flow'] = flow
                hydraulic_link_dict[time_step][link_id]['pumpState'] = pump_state

                simulation_ranges['link_flow'].add(flow)
                simulation_ranges['link_velocity'].add(velocity)
                simulation_ranges['valve_status'].add(status)
                simulation_ranges['pump_state'].add(pump_state)

            else:
                hydraulic_links = hydraulic_links.append(
                    {'time': time_step,
                        'linkId': link_id,
                        'status': status,
                        'velocity': velocity,
                        'flow': flow,
                        'pumpState': pump_state},
                    ignore_index=True)
        t = en.nextH(ph=epanet_proj)
        if t <= 0:
            break
    en.closeH(ph=epanet_proj)

    # Run quality simulation
    en.openQ(ph=epanet_proj)
    en.initQ(ph=epanet_proj, saveFlag=0)
    while True:
        en.runQ(ph=epanet_proj)
        time_step = en.gettimeparam(epanet_proj, en.QTIME)

        quality_node_dict[time_step] = {}

        for i in range(count.Nodes):
            node_id = en.getnodeid(ph=epanet_proj, index=i + 1)
            quality = en.getnodevalue(
                ph=epanet_proj, index=i + 1, property=en.QUALITY)

            if True:
                quality_node_dict[time_step][node_id] = {}
                quality_node_dict[time_step][node_id]['quality'] = quality

                simulation_ranges['node_quality'].add(quality)
            else:
                quality_nodes = quality_nodes.append(
                    {'time': time_step,
                        'nodeId': node_id,
                        'quality': quality},
                    ignore_index=True)

        quality_link_dict[time_step] = {}

        for i in range(count.Links):
            link_id = en.getlinkid(ph=epanet_proj, index=i + 1)
            quality = en.getlinkvalue(
                ph=epanet_proj, index=i + 1, property=en.LINKQUAL)

            if True:
                quality_link_dict[time_step][link_id] = {}
                quality_link_dict[time_step][link_id]['quality'] = quality
            else:
                quality_links = quality_links.append(
                    {'time': time_step,
                        'linkId': link_id,
                        'quality': quality},
                    ignore_index=True)

        t = en.nextQ(ph=epanet_proj)
        if t <= 0:
            break
    en.closeQ(ph=epanet_proj)

    print('Sim. time: ' + str(time.time() - profile_time))

    return OutputsDynamic(
        HydraulicNodes=hydraulic_node_dict,
        HydraulicLinks=hydraulic_link_dict,
        QualityNodes=quality_node_dict,
        QualityLinks=quality_link_dict,
        Range=simulation_ranges,

    )