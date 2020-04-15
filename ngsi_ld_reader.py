from typing import Union

import fiware_connection as fc
import epanet_project_reader as epr
import ngsi_ld_writer as nlw


def name_from_id(entity_id: list) -> str:
    #  Change to count from start and combine elements in case id contains ':'
    return entity_id.split(':')[-1]


def type_from_id(entity_id: list) -> str:
    return entity_id.split(':')[2]


def pipe_type_from_entity(pipe: list) -> list:
    init_status = pipe['initialStatus']['value']
    if init_status == 2:
        return [0, 'CheckValvePipe']
    return [1, 'Pipe']


def valve_type_from_entity(valve: list) -> list:
    type_ngsi_ld = valve['valveType']['value']
    types_ngsi_ld_rev = {v: k for k, v in nlw.VALVE_TYPES.items()}
    type_index = types_ngsi_ld_rev[type_ngsi_ld]
    type_name = epr.LINK_TYPES[type_index]
    return [type_index, type_name]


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


def model_from_fiware(client_id: str, client_secret: str) -> dict:
    print('\n\nReading network data from FIWARE')

    access_token = fc.get_access_token(client_id, client_secret)
    model = epr.empty_model_dict()

    # Get patterns and store associated data
    pattern_count = 0
    patterns = fc.retrieve_entities(access_token, 'Pattern')
    for pattern in patterns:
        pattern_count += 1
        values = pattern['multipliers']['value']
        model['Pattern'][pattern_count] = {
            'Name': name_from_id(pattern['id']),
            'Length': len(values),
            'Values': values
        }

    # Get curves and store associated data
    curve_count = 0
    curves = fc.retrieve_entities(access_token, 'Curve')
    for curve in curves:
        curve_count += 1
        x_values = curve['xData']['value']
        y_values = curve['yData']['value']
        try:
            length = len(x_values)
        except TypeError:
            length = 1
        curve_type = curve['curveType']['value']
        curve_types_ngsi_ld_rev = {v: k for k, v in nlw.CURVE_TYPES.items()}
        model['Curve'][curve_count] = {
            'IndexNew': None,
            'Name': name_from_id(curve['id']),
            'Length': length,
            'XValues': x_values,
            'YValues': y_values,
            'Type': curve_types_ngsi_ld_rev[curve_type]
        }

    ## Get links
    link_count = 0
    # Get pipes and store associated data
    pipes = fc.retrieve_entities(access_token, 'Pipe')
    for pipe in pipes:
        # Initialise
        link_count += 1
        # Need to determine whether it's a pipe or check valve pipe
        pipe_type = pipe_type_from_entity(pipe)[1]
        start_node_id = pipe['startsAt']['object']
        end_node_id = pipe['endsAt']['object']
        model[pipe_type][link_count] = {
            'IndexNew': None,
            'Name': name_from_id(pipe['id']),
            'StartNodeIndex': None,     # Don't know before nodes have been created
            'EndNodeIndex': None,       # Don't know before nodes have been created
            'StartNodeID': name_from_id(start_node_id),
            'EndNodeID': name_from_id(end_node_id),
            'StartNodeType': type_from_id(start_node_id),
            'EndNodeType': type_from_id(end_node_id),
            'InitStatus': pipe['initialStatus']['value'],
            'KBulk': pipe['bulkCoeff']['value'],
            'KWall': pipe['wallCoeff']['value'],
            'Length': pipe['length']['value'],
            'Diameter': pipe['diameter']['value'],
            'Roughness': pipe['roughness']['value'],
            'MinorLossCoeff': pipe['minorLoss']['value'],
            'LinkType': pipe_type_from_entity(pipe)[0]
        }
    roughness_units = pipes[0]['roughness']['unitCode']
    if roughness_units == 'MMT':
        headloss_type = 2
    else:
        headloss_type = 1   # Could actually be 1 or 3, but can't distinguish from data model
    wall_coeff_units = pipes[0]['wallCoeff']['unitCode']
    if wall_coeff_units == 'RRC':
        wall_order = 0
    else:
        wall_order = 1
    # Get pumps and store associated data
    pumps = fc.retrieve_entities(access_token, 'Pump')
    for pump in pumps:
        # Initialise
        link_count += 1
        start_node_id = pump['startsAt']['object']
        end_node_id = pump['endsAt']['object']
        model['Pump'][link_count] = {
            'IndexNew': None,
            'Name': name_from_id(pump['id']),
            'StartNodeIndex': None,     # Don't know before nodes have been created
            'EndNodeIndex': None,     # Don't know before nodes have been created
            'StartNodeID': name_from_id(start_node_id),
            'EndNodeID': name_from_id(end_node_id),
            'StartNodeType': type_from_id(start_node_id),
            'EndNodeType': type_from_id(end_node_id),
            'InitStatus': pump['initialStatus']['value'],
            'KBulk': None,
            'KWall': None,
            'InitSetting': pump['speed']['value'],
            'Pattern': None,   # Don't pattern index before paterns have been created
            'PatternName': object_name_if_exists(pump, 'pumpPattern'),
            'PowerRating': value_if_exists(pump, 'power'),
            'HCurveIndex': None,   # Don't pattern index before paterns have been created
            'HCurveName': object_name_if_exists(pump, 'pumpCurve'),
            'ECurveIndex': None,   # Don't pattern index before paterns have been created
            'ECurveName': object_name_if_exists(pump, 'efficCurve'),
            'ECost': pump['energyPrice']['value'],
            'EPattern': None,   # Don't pattern index before paterns have been created
            'EPatternName': object_name_if_exists(pump, 'energyPattern'),
            'LinkType': type_from_id(pump['id'])[0]
        }
    # Get valves and store associated data
    valves = fc.retrieve_entities(access_token, 'Valve')
    # print('\nvalves = \n', valves)
    for valve in valves:
        # print('\nvalve = \n', valve)
        # Initialise
        link_count += 1
        start_node_id = valve['startsAt']['object']
        end_node_id = valve['endsAt']['object']
        valve_type = valve_type_from_entity(valve)
        model[valve_type[1]][link_count] = {
            'IndexNew': None,
            'Name': name_from_id(valve['id']),
            'StartNodeIndex':  None,     # Don't know before nodes have been created
            'EndNodeIndex':  None,     # Don't know before nodes have been created
            'StartNodeID': name_from_id(start_node_id),
            'EndNodeID': name_from_id(end_node_id),
            'StartNodeType': type_from_id(start_node_id),
            'EndNodeType': type_from_id(end_node_id),
            'InitStatus': valve['initialStatus']['value'],
            'KBulk': None,  # only used for pipes
            'KWall': None,  # only used for pipes
            'Length': None,  # only used for pipes
            'Diameter': valve['diameter']['value'],
            'Roughness': None,
            'MinorLossCoeff':  valve['minorLoss']['value'],
            'InitSetting': valve['setting']['value'],
            'LinkType': valve_type[0]
        }


    ## Get nodes
    node_count = 0
    # Get reservoirs and store associated data
    reservoirs = fc.retrieve_entities(access_token, 'Reservoir')
    print('\nreservoirs = \n', reservoirs)
    for reservoir in reservoirs:
        # Initialise
        print('\nreservoir = \n', reservoir)
        node_count += 1
        model['Reservoir'][node_count] = {
            'IndexNew': None,
            'Name': name_from_id(reservoir['id']),
            # 'Position': reservoir['location']['value']['coordinates'],
            'Elevation': reservoir['reservoirHead']['value'],
            'InitQuality': reservoir['initialQuality']['value'],
            'SourceQuality': value_if_exists(reservoir, 'sourceQuality', 'sourceCategory'),
            'SourcePattern': None,
            'SourcePatternName': object_name_if_exists(reservoir, 'SourcePatternName', 'sourceCategory'),
            'SourceType': value_if_exists(reservoir, 'SourceType', 'sourceCategory'),  # Need to convert
        }
    # Get tanks and store associated data
    tanks = fc.retrieve_entities(access_token, 'Tank')
    print('\ntanks = \n', tanks)
    for tank in tanks:
        # Initialise
        print('\ntank = \n', tank)
        node_count += 1
        model['Tank'][node_count] = {
            'IndexNew': None,
            'Name': name_from_id(tank['id']),
            # 'Position': tank['location']['value']['coordinates'],
            'Elevation': tank['elevation']['value'],
            'InitQuality': tank['initialQuality']['value'],
            'SourceQuality': value_if_exists(tank, 'sourceQuality', 'sourceCategory'),
            'SourcePattern': None,
            'SourcePatternName': object_name_if_exists(tank, 'SourcePatternName', 'sourceCategory'),
            'SourceType': value_if_exists(tank, 'SourceType', 'sourceCategory'),  # Need to convert
            'InitVolume': None,     # Need to determine from tank['initLevel']['value']
            'MaxVolume': None,
            'MinLevel': tank['minLevel']['value'],
            'MaxLevel': tank['maxLevel']['value'],
            'Diameter': tank['nominalDiameter']['value'],
            'MinVolume': tank['minVolume']['value'],
            'VolumeCurveIndex': None,
            'VolumeCurveName': object_name_if_exists(tank, 'volumeCurve'),
            'CanOverflow': None,
            'MixModel': tank['mixingModel']['value'],   # Need to convert to number
            'MixZoneVolume': None,
            'MixFraction': tank['mixingFraction']['value'],
            'KBulk': tank['bulkReactionCoefficient']['value']
        }
    # Get junctions and store associated data
    junctions = fc.retrieve_entities(access_token, 'Junction')
    print('\njunctions = \n', junctions)
    for junction in junctions:
        # Initialise
        print('\njunction = \n', junction)
        node_count += 1
        model['Junction'][node_count] = {
            'IndexNew': None,
            'Name': name_from_id(junction['id']),
            # 'Position': junction['location']['value']['coordinates'],
            'Elevation': junction['elevation']['value'],
            'InitQuality': junction['initialQuality']['value'],
            'SourceQuality': value_if_exists(junction, 'sourceQuality', 'sourceCategory'),
            'SourcePattern': None,
            'SourcePatternName': object_name_if_exists(junction, 'sourcePattern', 'sourceCategory'),
            'SourceType': value_if_exists(junction, 'SourceType', 'sourceCategory'),  # Need to convert
            'BaseDemand': junction['demandCategory']['baseDemand']['value'],
            'DemandPattern': None,
            'DemandPatternName': object_name_if_exists(junction, 'demandPattern', 'demandCategory'),
            'Emitter': junction['emitterCoefficient']['value']
        }

    # Determine from units etc.
    model['Options'] = epr.Options(
        FlowUnits=None,
        Trials=None,
        Accuracy=None,
        Tolerance=None,
        EmitterExponent=None,
        GlobalDemandMultiplier=None,
        HeadError=None,
        FlowChange=None,
        HeadLossFormula=headloss_type,
        GlobalEfficiency=None,
        GlobalEnergyPrice=None,
        GlobalEnergyPatternIndex=None,
        DemandCharge=None,
        SpecificGravity=None,
        SpecificViscosity=None,
        Unbalanced=None,
        CheckFreq=None,
        MaxCheck=None,
        DampLimit=None,
        SpecificDiffusivity=None,
        BulkOrder=None,
        WallOrder=wall_order,
        TankOrder=None,
        ConcenLimit=None,
        QualityType=None,
        ChemName=None,
        ChemUnits=None,
        TraceNodeIndex=None,
    )

    return model
