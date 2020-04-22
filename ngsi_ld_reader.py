from typing import Union, Optional
import math
import numpy as np

import fiware_connection as fc
import epanet_project_reader as epr
import ngsi_ld_writer as nlw


def volume(diameter: float, level: float,
           volume_curve: Optional[np.array] = None):
    # Need to update to use volume curve if provided
    radius = diameter / 2
    area = math.pi * radius**2
    return area * level


def init_volume(tank_ngsi_ld: list) -> float:
    # Need to update to use volume curve if provided
    diameter = tank_ngsi_ld['nominalDiameter']['value']
    init_level = tank_ngsi_ld['initLevel']['value']
    return volume(diameter, init_level)


def name_from_id(entity_id: list) -> str:
    return entity_id.split(':')[4]


def type_from_id(entity_id: list) -> str:
    return entity_id.split(':')[2]


def pipe_type_from_entity(pipe_ngsi_ld: list) -> list:
    init_status = pipe_ngsi_ld['initialStatus']['value']
    if init_status == 2:
        return [0, 'CheckValvePipe']
    return [1, 'Pipe']


def link_status_from_entity(link_ngsi_ld: list) -> list:
    status_ngsi_ld = link_ngsi_ld['initialStatus']['value']
    statuses_ngsi_ld_rev = {v: k for k, v in nlw.STATUSES.items()}
    status_index = statuses_ngsi_ld_rev[status_ngsi_ld]
    return status_index


def valve_type_from_entity(valve_ngsi_ld: list) -> list:
    type_ngsi_ld = valve_ngsi_ld['valveType']['value']
    types_ngsi_ld_rev = {v: k for k, v in nlw.VALVE_TYPES.items()}
    type_index = types_ngsi_ld_rev[type_ngsi_ld]
    type_name = epr.LINK_TYPES[type_index]
    return [type_index, type_name]


def source_type_from_entity(node_ngsi_ld: list) -> Union[int, None]:
    type_ngsi_ld = value_if_exists(
            node_ngsi_ld, 'SourceType', 'sourceCategory')
    if type_ngsi_ld:
        types_ngsi_ld_rev = {v: k for k, v in nlw.SOURCE_TYPES.items()}
        type_index = types_ngsi_ld_rev[type_ngsi_ld]
        return type_index
    else:
        return type_ngsi_ld


def mix_model_from_entity(tank_ngsi_ld: list) -> int:
    model_ngsi_ld = tank_ngsi_ld['mixingModel']['value']
    models_ngsi_ld_rev = {v: k for k, v in nlw.MIXING_MODELS.items()}
    model_index = models_ngsi_ld_rev[model_ngsi_ld]
    return model_index


def object_name_if_exists(
        entity: dict, name: str, category: Union[None, str] = None
        ) -> Union[None, 'str']:
    if category and category in entity:
        data = entity[category]
    else:
        data = entity
    if name in data:
        object_id = data[name]['object']
        return name_from_id(object_id)
    return None


def value_if_exists(
        entity: dict, name: str, category: Union[None, str] = None
        ) -> Union[None, 'str']:
    if category and category in entity:
        data = entity[category]
    else:
        data = entity
    if name in data:
        return data[name]['value']
    return None


def pattern_dict(pattern_ngsi_ld: dict) -> dict:
    values = pattern_ngsi_ld['multipliers']['value']
    return {
        'Name': name_from_id(pattern_ngsi_ld['id']),
        'Length': len(values),
        'Values': values,
        'PatternStep': pattern_ngsi_ld['timeStep']['value']
    }


def curve_dict(curve_ngsi_ld: dict) -> dict:
    x_values = curve_ngsi_ld['xData']['value']
    y_values = curve_ngsi_ld['yData']['value']
    try:
        length = len(x_values)
    except TypeError:
        x_values = [x_values]
        y_values = [y_values]
        length = len(x_values)
    curve_type = curve_ngsi_ld['curveType']['value']
    curve_types_ngsi_ld_rev = {v: k for k, v in nlw.CURVE_TYPES.items()}
    return {
        # 'IndexNew': None,
        'Name': name_from_id(curve_ngsi_ld['id']),
        'Length': length,
        'XValues': x_values,
        'YValues': y_values,
        'Type': curve_types_ngsi_ld_rev[curve_type]
    }


def pipe_dict(pipe_ngsi_ld: dict) -> dict:
    start_node_id = pipe_ngsi_ld['startsAt']['object']
    end_node_id = pipe_ngsi_ld['endsAt']['object']
    try:
        length = pipe_ngsi_ld['length']['value']
    except KeyError:
        length = pipe_ngsi_ld[
            'https://uri.fiware.org/ns/data-models#length']['value']
    return {
        # 'IndexNew': None,
        'Name': name_from_id(pipe_ngsi_ld['id']),
        # 'StartNodeIndex': None,     # Don't know before nodes created
        # 'EndNodeIndex': None,       # Don't know before nodes created
        'StartNodeID': name_from_id(start_node_id),
        'EndNodeID': name_from_id(end_node_id),
        'StartNodeType': type_from_id(start_node_id),
        'EndNodeType': type_from_id(end_node_id),
        'InitStatus': link_status_from_entity(pipe_ngsi_ld),
        'KBulk': pipe_ngsi_ld['bulkCoeff']['value'],
        'KWall': pipe_ngsi_ld['wallCoeff']['value'],
        'Length': length,
        'Diameter': pipe_ngsi_ld['diameter']['value'],
        'Roughness': pipe_ngsi_ld['roughness']['value'],
        'MinorLossCoeff': pipe_ngsi_ld['minorLoss']['value'],
        'LinkType': pipe_type_from_entity(pipe_ngsi_ld)[0]
    }


def pump_dict(pump_ngsi_ld: dict) -> dict:
    start_node_id = pump_ngsi_ld['startsAt']['object']
    end_node_id = pump_ngsi_ld['endsAt']['object']
    try:
        speed = pump_ngsi_ld['speed']['value']
    except KeyError:
        speed = pump_ngsi_ld[
            'https://uri.fiware.org/ns/data-models#speed']['value']
    return {
        # 'IndexNew': None,
        'Name': name_from_id(pump_ngsi_ld['id']),
        # 'StartNodeIndex': None,     # Don't know before nodes created
        # 'EndNodeIndex': None,     # Don't know before nodes created
        'StartNodeID': name_from_id(start_node_id),
        'EndNodeID': name_from_id(end_node_id),
        'StartNodeType': type_from_id(start_node_id),
        'EndNodeType': type_from_id(end_node_id),
        'InitStatus': link_status_from_entity(pump_ngsi_ld),
        # 'KBulk': None,
        # 'KWall': None,
        'InitSetting': speed,
        # 'Pattern': None,   # Don't pattern index before paterns created
        'PatternName': object_name_if_exists(pump_ngsi_ld, 'pumpPattern'),
        'PowerRating': value_if_exists(pump_ngsi_ld, 'power'),
        # 'HCurveIndex': None,   # Don't pattern index before paterns reated
        'HCurveName': object_name_if_exists(pump_ngsi_ld, 'pumpCurve'),
        # 'ECurveIndex': None,   # Don't pattern index before paterns created
        'ECurveName': object_name_if_exists(pump_ngsi_ld, 'efficCurve'),
        'ECost': pump_ngsi_ld['energyPrice']['value'],
        # 'EPattern': None,   # Don't know pattern index before patterns created
        'EPatternName': object_name_if_exists(pump_ngsi_ld, 'energyPattern'),
        'LinkType': type_from_id(pump_ngsi_ld['id'])[0]
    }


def valve_dict(valve_ngsi_ld: dict) -> dict:
    start_node_id = valve_ngsi_ld['startsAt']['object']
    end_node_id = valve_ngsi_ld['endsAt']['object']
    valve_type = valve_type_from_entity(valve_ngsi_ld)
    return {
        # 'IndexNew': None,
        'Name': name_from_id(valve_ngsi_ld['id']),
        # 'StartNodeIndex':  None,     # Don't know before nodes created
        # 'EndNodeIndex':  None,     # Don't know before nodes created
        'StartNodeID': name_from_id(start_node_id),
        'EndNodeID': name_from_id(end_node_id),
        'StartNodeType': type_from_id(start_node_id),
        'EndNodeType': type_from_id(end_node_id),
        'InitStatus': link_status_from_entity(valve_ngsi_ld),
        # 'KBulk': None,  # only used for pipes
        # 'KWall': None,  # only used for pipes
        # 'Length': None,  # only used for pipes
        'Diameter': valve_ngsi_ld['diameter']['value'],
        # 'Roughness': None,
        'MinorLossCoeff':  valve_ngsi_ld['minorLoss']['value'],
        'InitSetting': valve_ngsi_ld['setting']['value'],
        'LinkType': valve_type[0]
    }


def reservoir_dict(reservoir_ngsi_ld: dict) -> dict:
    return {
        # 'IndexNew': None,
        'Name': name_from_id(reservoir_ngsi_ld['id']),
        'Position': reservoir_ngsi_ld['location']['value']['coordinates'],
        'Elevation': reservoir_ngsi_ld['reservoirHead']['value'],
        'InitQuality': reservoir_ngsi_ld['initialQuality']['value'],
        'SourceQuality': value_if_exists(
            reservoir_ngsi_ld, 'sourceQuality', 'sourceCategory'),
        # 'SourcePattern': None,
        'SourcePatternName': object_name_if_exists(
            reservoir_ngsi_ld, 'SourcePatternName', 'sourceCategory'),
        'SourceType': source_type_from_entity(reservoir_ngsi_ld)
    }


def tank_dict(tank_ngsi_ld: dict) -> dict:
    return {
        # 'IndexNew': None,
        'Name': name_from_id(tank_ngsi_ld['id']),
        'Position': tank_ngsi_ld['location']['value']['coordinates'],
        'Elevation': tank_ngsi_ld['elevation']['value'],
        'InitQuality': tank_ngsi_ld['initialQuality']['value'],
        'SourceQuality': value_if_exists(
            tank_ngsi_ld, 'sourceQuality', 'sourceCategory'),
        # 'SourcePattern': None,
        'SourcePatternName': object_name_if_exists(
            tank_ngsi_ld, 'SourcePatternName', 'sourceCategory'),
        'SourceType': source_type_from_entity(tank_ngsi_ld),
        'InitLevel': tank_ngsi_ld['initLevel']['value'],
        'InitVolume': init_volume(tank_ngsi_ld),
        # 'MaxVolume': None,
        'MinLevel': tank_ngsi_ld['minLevel']['value'],
        'MaxLevel': tank_ngsi_ld['maxLevel']['value'],
        'Diameter': tank_ngsi_ld['nominalDiameter']['value'],
        'MinVolume': tank_ngsi_ld['minVolume']['value'],
        # 'VolumeCurveIndex': None,
        'VolumeCurveName': object_name_if_exists(tank_ngsi_ld, 'volumeCurve'),
        # 'CanOverflow': None,
        'MixModel': mix_model_from_entity(tank_ngsi_ld),
        # 'MixZoneVolume': None,
        'MixFraction': tank_ngsi_ld['mixingFraction']['value'],
        'KBulk': tank_ngsi_ld['bulkReactionCoefficient']['value']
    }


def junction_dict(junction_ngsi_ld: dict) -> dict:
    return {
        # 'IndexNew': None,
        'Name': name_from_id(junction_ngsi_ld['id']),
        'Position': junction_ngsi_ld['location']['value']['coordinates'],
        'Elevation': junction_ngsi_ld['elevation']['value'],
        'InitQuality': junction_ngsi_ld['initialQuality']['value'],
        'SourceQuality': value_if_exists(
            junction_ngsi_ld, 'sourceQuality', 'sourceCategory'),
        # 'SourcePattern': None,
        'SourcePatternName': object_name_if_exists(
            junction_ngsi_ld, 'sourcePattern', 'sourceCategory'),
        'SourceType': source_type_from_entity(junction_ngsi_ld),
        'BaseDemand': junction_ngsi_ld[
            'demandCategory']['baseDemand']['value'],
        # 'DemandPattern': None,
        'DemandPatternName': object_name_if_exists(
            junction_ngsi_ld, 'demandPattern', 'demandCategory'),
        'Emitter': junction_ngsi_ld['emitterCoefficient']['value']
    }


def headloss_type_from_pipe(pipe_ngsi_ld: dict) -> int:
    roughness_units = pipe_ngsi_ld['roughness']['unitCode']
    if roughness_units == 'MMT':
        return 1    # EN_DW (Darcy-Weisbach)
    else:
        # Could be 0 (EN_HW) or 2 (EN_CM), but can't distinguish
        return 0    # EN_HW (Hazen-Williams)


def wall_order_from_pipe(pipe_ngsi_ld: dict) -> int:
    wall_coeff_units = pipe_ngsi_ld['wallCoeff']['unitCode']
    if wall_coeff_units == 'RRC':
        return 0
    else:
        return 1


def options_from_pipe(pipe_ngsi_ld: dict) -> dict:
    return {
        'FlowUnits': 9,    # All flows converted to EN_CMD (Cubic meters per day)
        'Trials': None,
        'Accuracy': None,
        'Tolerance': None,
        'EmitterExponent': None,
        'GlobalDemandMultiplier': None,
        'HeadError': None,
        'FlowChange': None,
        'HeadLossFormula': headloss_type_from_pipe(pipe_ngsi_ld),
        'GlobalEfficiency': None,
        'GlobalEnergyPrice': None,
        'GlobalEnergyPatternIndex': None,
        'DemandCharge': None,
        'SpecificGravity': None,
        'SpecificViscosity': None,
        'Unbalanced': None,
        'CheckFreq': None,
        'MaxCheck': None,
        'DampLimit': None,
        'SpecificDiffusivity': None,
        'BulkOrder': None,
        'WallOrder': wall_order_from_pipe(pipe_ngsi_ld),
        'TankOrder': None,
        'ConcenLimit': None,
        'QualityType': None,
        'ChemName': None,
        'ChemUnits': None,
        'TraceNodeIndex': None,
    }


def model_from_fiware(client_id: str, client_secret: str,
                      auth_url: str, gateway_server: str) -> dict:
    print('Reading network data from FIWARE')

    access_token = fc.get_access_token(client_id, client_secret, auth_url)
    model = epr.empty_model_dict()

    # Get patterns
    pattern_count = 0
    patterns = fc.retrieve_entities(access_token, 'Pattern', gateway_server)
    for pattern in patterns:
        pattern_count += 1
        model['Pattern'][pattern_count] = pattern_dict(pattern)

    # Get curves
    curve_count = 0
    curves = fc.retrieve_entities(access_token, 'Curve', gateway_server)
    for curve in curves:
        curve_count += 1
        model['Curve'][curve_count] = curve_dict(curve)

    # Get links
    link_count = 0
    pipes = fc.retrieve_entities(access_token, 'Pipe', gateway_server)
    for pipe in pipes:
        link_count += 1
        # Need to determine whether it's a pipe or check valve pipe
        pipe_type = pipe_type_from_entity(pipe)[1]
        model[pipe_type][link_count] = pipe_dict(pipe)
    pumps = fc.retrieve_entities(access_token, 'Pump', gateway_server)
    for pump in pumps:
        # Initialise
        link_count += 1
        model['Pump'][link_count] = pump_dict(pump)
    valves = fc.retrieve_entities(access_token, 'Valve', gateway_server)
    for valve in valves:
        link_count += 1
        valve_type = valve_type_from_entity(valve)
        model[valve_type[1]][link_count] = valve_dict(valve)

    # Get nodes
    node_count = 0
    reservoirs = fc.retrieve_entities(access_token, 'Reservoir', gateway_server)
    for reservoir in reservoirs:
        node_count += 1
        model['Reservoir'][node_count] = reservoir_dict(reservoir)
    tanks = fc.retrieve_entities(access_token, 'Tank', gateway_server)
    for tank in tanks:
        node_count += 1
        model['Tank'][node_count] = tank_dict(tank)
        # print('Tank ngsi-ld data model (retrieved) =', tank)
        # print('\nTank data dict (generated) =', model['Tank'][node_count])
    junctions = fc.retrieve_entities(access_token, 'Junction', gateway_server)
    for junction in junctions:
        node_count += 1
        model['Junction'][node_count] = junction_dict(junction)

    # Determine options from units etc.
    model['Options'] = options_from_pipe(pipes[0])
    return model
