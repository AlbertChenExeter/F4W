from typing import NamedTuple
import pandas as pd
import epanet.toolkit as en

import epanet_project_reader as epr


OutputsDynamic = NamedTuple('OutputsDynamic', [
    ('Nodes', pd.DataFrame),
    ('Links', pd.DataFrame)
])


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
    count = epr.get_component_count(epanet_proj)

    # Initialise results storage
    hydraulic_nodes = pd.DataFrame(columns=[
        'time', 'nodeId', 'pressure', 'demand', 'demandDeficit', 'head',
        'tankLevel', 'tankVolume'])
    quality_nodes = pd.DataFrame(columns=[
        'time', 'nodeId', 'quality'])
    hydraulic_links = pd.DataFrame(columns=[
        'time', 'linkId', 'status', 'velocity', 'flow', 'pumpState'])

    # Set to pressure driven model
    en.setdemandmodel(ph=epanet_proj, type=en.PDA, pmin=0, 
                      preq=0.1, pexp=0.5)
    
    # Run hydraulic simulation
    en.openH(ph=epanet_proj)
    en.initH(ph=epanet_proj, initFlag=1)

    while True:
        en.runH(ph=epanet_proj)
        time = en.gettimeparam(epanet_proj, en.HTIME)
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

            hydraulic_nodes = hydraulic_nodes.append(
                {'time': time,
                    'nodeId': node_id,
                    'pressure': pressure,
                    'demand': demand,
                    'demandDeficit': demand_deficit,
                    'head': head,
                    'tankLevel': tank_level,
                    'tankVolume': tank_volume},
                ignore_index=True)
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
            hydraulic_links = hydraulic_links.append(
                {'time': time,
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
        time = en.gettimeparam(epanet_proj, en.QTIME)
        for i in range(count.Nodes):
            node_id = en.getnodeid(ph=epanet_proj, index=i + 1)
            quality = en.getnodevalue(
                ph=epanet_proj, index=i + 1, property=en.QUALITY)
            quality_nodes = quality_nodes.append(
                {'time': time,
                    'nodeId': node_id,
                    'quality': quality},
                ignore_index=True)
        t = en.nextQ(ph=epanet_proj)
        if t <= 0:
            break
    en.closeQ(ph=epanet_proj)

    # Combine hydraulic and quality results
    result_nodes = pd.concat([hydraulic_nodes, quality_nodes], axis=1)
    result_nodes = result_nodes.loc[:, ~result_nodes.columns.duplicated()]

    return OutputsDynamic(result_nodes, hydraulic_links)
