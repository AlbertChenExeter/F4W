from typing import Union, Optional
import math
import numpy as np
import epanet.toolkit as en

import fiware_connection as fc
import epanet_project_reader as epr
import epanet_project_writer as epw
import ngsi_ld_writer as nlw
from enumerations import LinkTypes, NodeTypes
import enumerations as enu


def get_model(network_name: str,
              gateway_server: str,
              client_id: Optional[str] = None,
              client_secret: Optional[str] = None,
              auth_url: Optional[str] = None):
    print('\nGetting model with name {}\n\n'.format(network_name))
    model = model_from_fiware(
            client_id, client_secret, auth_url, gateway_server, network_name)
    # Provide some times (need to update)
    model['Times'] = {
        'Duration': 86400,
        'HydraulicStep': 3600,
        'QualityStep': 300,
        'PatternStart': 0,
        'ReportStep': 3600,
        'ReportStart': 0,
        'RuleStep': 360,
        'Statistic': 0,
        'StartTime': 0,
    }
    return model


def _volume(diameter: float, level: float,
            volume_curve: Optional[np.array] = None):
    # Need to update to use volume curve if provided
    radius = diameter / 2
    area = math.pi * radius**2
    return area * level


def _init_volume(tank_ngsi_ld: list) -> float:
    # Need to update to use volume curve if provided
    diameter = tank_ngsi_ld['nominalDiameter']['value']
    init_level = tank_ngsi_ld['initLevel']['value']
    return _volume(diameter, init_level)


def _name_from_id(entity_id: list) -> str:
    return entity_id.split(':')[3]


def _type_from_id(entity_id: list) -> str:
    return entity_id.split(':')[2]


def _pipe_type_from_entity(pipe_ngsi_ld: list) -> list:
    init_status = pipe_ngsi_ld['initialStatus']['value']
    if init_status == 'CV':
        return [0, 'CheckValvePipe']
    return [1, 'Pipe']


def _link_status_from_entity(link_ngsi_ld: list) -> list:
    status_ngsi_ld = link_ngsi_ld['initialStatus']['value']
    statuses_ngsi_ld_rev = {v: k for k, v in nlw.STATUSES.items()}
    status_index = statuses_ngsi_ld_rev[status_ngsi_ld]
    return status_index


def _valve_type_from_entity(valve_ngsi_ld: list) -> list:
    type_ngsi_ld = valve_ngsi_ld['valveType']['value']
    types_ngsi_ld_rev = {v: k for k, v in nlw.VALVE_TYPES.items()}
    type_index = types_ngsi_ld_rev[type_ngsi_ld]
    type_name = LinkTypes(type_index).name
    return [type_index, type_name]


def _source_type_from_entity(node_ngsi_ld: list) -> Union[int, None]:
    type_ngsi_ld = _value_if_exists(
            node_ngsi_ld, 'sourceType', 'sourceCategory')
    if type_ngsi_ld:
        return getattr(enu.SourceTypes, type_ngsi_ld).value
    else:
        return type_ngsi_ld


def _mix_model_from_entity(tank_ngsi_ld: list) -> int:
    model_ngsi_ld = tank_ngsi_ld['mixingModel']['value']
    models_ngsi_ld_rev = {v: k for k, v in nlw.MIXING_MODELS.items()}
    model_index = models_ngsi_ld_rev[model_ngsi_ld]
    return model_index


def _object_name_if_exists(
        entity: dict, name: str, category: Union[None, str] = None
        ) -> Union[None, 'str']:
    if category and category in entity:
        data = entity[category]
    else:
        data = entity
    if name in data:
        object_id = data[name]['object']
        return _name_from_id(object_id)
    return None


def _value_if_exists(
        entity: dict, name: str, category: Union[None, str] = None
        ) -> Union[None, 'str']:
    if category and (category in entity):
        data = entity[category]
    else:
        data = entity
    if name in data:
        return data[name]['value']
    return None


def _pattern_dict(pattern_ngsi_ld: dict) -> dict:
    values = pattern_ngsi_ld['multipliers']['value']
    return {
        'Name': _name_from_id(pattern_ngsi_ld['id']),
        'Length': len(values),
        'Values': values,
        'PatternStep': pattern_ngsi_ld['timeStep']['value']
    }


def _curve_dict(curve_ngsi_ld: dict) -> dict:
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
        'Name': _name_from_id(curve_ngsi_ld['id']),
        'Length': length,
        'XValues': x_values,
        'YValues': y_values,
        'Type': curve_types_ngsi_ld_rev[curve_type]
    }


def _pipe_dict(pipe_ngsi_ld: dict) -> dict:
    start_node_id = pipe_ngsi_ld['startsAt']['object']
    end_node_id = pipe_ngsi_ld['endsAt']['object']
    try:
        length = pipe_ngsi_ld['length']['value']
    except KeyError:
        length = pipe_ngsi_ld[
            'https://uri.fiware.org/ns/data-models#length']['value']
    return {
        # 'IndexNew': None,
        'Name': _name_from_id(pipe_ngsi_ld['id']),
        # 'StartNodeIndex': None,     # Don't know before nodes created
        # 'EndNodeIndex': None,       # Don't know before nodes created
        'StartNodeID': _name_from_id(start_node_id),
        'EndNodeID': _name_from_id(end_node_id),
        'StartNodeType': _type_from_id(start_node_id),
        'EndNodeType': _type_from_id(end_node_id),
        'InitStatus': _link_status_from_entity(pipe_ngsi_ld),
        'KBulk': pipe_ngsi_ld['bulkCoeff']['value'],
        'KWall': pipe_ngsi_ld['wallCoeff']['value'],
        'Length': length,
        'Diameter': pipe_ngsi_ld['diameter']['value'],
        'Roughness': pipe_ngsi_ld['roughness']['value'],
        'MinorLossCoeff': pipe_ngsi_ld['minorLoss']['value'],
        'LinkType': _pipe_type_from_entity(pipe_ngsi_ld)[0],
        'VerticesX': [],    # Not currently stored in data model
        'VerticesY': []    # Not currently stored in data model
    }


def _pump_dict(pump_ngsi_ld: dict) -> dict:
    start_node_id = pump_ngsi_ld['startsAt']['object']
    end_node_id = pump_ngsi_ld['endsAt']['object']
    try:
        speed = pump_ngsi_ld['speed']['value']
    except KeyError:
        speed = pump_ngsi_ld[
            'https://uri.fiware.org/ns/data-models#speed']['value']
    return {
        # 'IndexNew': None,
        'Name': _name_from_id(pump_ngsi_ld['id']),
        # 'StartNodeIndex': None,     # Don't know before nodes created
        # 'EndNodeIndex': None,     # Don't know before nodes created
        'StartNodeID': _name_from_id(start_node_id),
        'EndNodeID': _name_from_id(end_node_id),
        'StartNodeType': _type_from_id(start_node_id),
        'EndNodeType': _type_from_id(end_node_id),
        'InitStatus': _link_status_from_entity(pump_ngsi_ld),
        # 'KBulk': None,
        # 'KWall': None,
        'InitSetting': speed,
        # 'Pattern': None,   # Don't pattern index before paterns created
        'PatternName': _object_name_if_exists(pump_ngsi_ld, 'pumpPattern'),
        'PowerRating': _value_if_exists(pump_ngsi_ld, 'power'),
        # 'HCurveIndex': None,   # Don't pattern index before paterns reated
        'HCurveName': _object_name_if_exists(pump_ngsi_ld, 'pumpCurve'),
        # 'ECurveIndex': None,   # Don't pattern index before paterns created
        'ECurveName': _object_name_if_exists(pump_ngsi_ld, 'efficCurve'),
        'ECost': pump_ngsi_ld['energyPrice']['value'],
        # 'EPattern': None,   # Don't know pattern index before patterns created
        'EPatternName': _object_name_if_exists(pump_ngsi_ld, 'energyPattern'),
        'LinkType': _type_from_id(pump_ngsi_ld['id'])[0],
        'VerticesX': [],    # Not currently stored in data model
        'VerticesY': []    # Not currently stored in data model
    }


def _valve_dict(valve_ngsi_ld: dict) -> dict:
    start_node_id = valve_ngsi_ld['startsAt']['object']
    end_node_id = valve_ngsi_ld['endsAt']['object']
    valve_type = _valve_type_from_entity(valve_ngsi_ld)
    return {
        # 'IndexNew': None,
        'Name': _name_from_id(valve_ngsi_ld['id']),
        # 'StartNodeIndex':  None,     # Don't know before nodes created
        # 'EndNodeIndex':  None,     # Don't know before nodes created
        'StartNodeID': _name_from_id(start_node_id),
        'EndNodeID': _name_from_id(end_node_id),
        'StartNodeType': _type_from_id(start_node_id),
        'EndNodeType': _type_from_id(end_node_id),
        'InitStatus': _link_status_from_entity(valve_ngsi_ld),
        # 'KBulk': None,  # only used for pipes
        # 'KWall': None,  # only used for pipes
        # 'Length': None,  # only used for pipes
        'Diameter': valve_ngsi_ld['diameter']['value'],
        # 'Roughness': None,
        'MinorLossCoeff':  valve_ngsi_ld['minorLoss']['value'],
        'InitSetting': valve_ngsi_ld['setting']['value'],
        'LinkType': valve_type[0],
        'VerticesX': [],    # Not currently stored in data model
        'VerticesY': []    # Not currently stored in data model
    }


def _reservoir_dict(reservoir_ngsi_ld: dict) -> dict:
    return {
        # 'IndexNew': None,
        'Name': _name_from_id(reservoir_ngsi_ld['id']),
        'Position': reservoir_ngsi_ld['location']['value']['coordinates'],
        'Elevation': reservoir_ngsi_ld['reservoirHead']['value'],
        'InitQuality': reservoir_ngsi_ld['initialQuality']['value'],
        'SourceQuality': _value_if_exists(
            reservoir_ngsi_ld, 'sourceQuality', 'sourceCategory'),
        # 'SourcePattern': None,
        'SourcePatternName': _object_name_if_exists(
            reservoir_ngsi_ld, 'sourcePattern', 'sourceCategory'),
        'SourceType': _source_type_from_entity(reservoir_ngsi_ld),
        'NodeType': NodeTypes.Reservoir.value
    }


def _tank_dict(tank_ngsi_ld: dict) -> dict:
    return {
        # 'IndexNew': None,
        'Name': _name_from_id(tank_ngsi_ld['id']),
        'Position': tank_ngsi_ld['location']['value']['coordinates'],
        'Elevation': tank_ngsi_ld['elevation']['value'],
        'InitQuality': tank_ngsi_ld['initialQuality']['value'],
        'SourceQuality': _value_if_exists(
            tank_ngsi_ld, 'sourceQuality', 'sourceCategory'),
        # 'SourcePattern': None,
        'SourcePatternName': _object_name_if_exists(
            tank_ngsi_ld, 'sourcePattern', 'sourceCategory'),
        'SourceType': _source_type_from_entity(tank_ngsi_ld),
        'InitLevel': tank_ngsi_ld['initLevel']['value'],
        'InitVolume': _init_volume(tank_ngsi_ld),
        # 'MaxVolume': None,
        'MinLevel': tank_ngsi_ld['minLevel']['value'],
        'MaxLevel': tank_ngsi_ld['maxLevel']['value'],
        'Diameter': tank_ngsi_ld['nominalDiameter']['value'],
        'MinVolume': tank_ngsi_ld['minVolume']['value'],
        # 'VolumeCurveIndex': None,
        'VolumeCurveName': _object_name_if_exists(tank_ngsi_ld, 'volumeCurve'),
        # 'CanOverflow': None,
        'MixModel': _mix_model_from_entity(tank_ngsi_ld),
        # 'MixZoneVolume': None,
        'MixFraction': tank_ngsi_ld['mixingFraction']['value'],
        'KBulk': tank_ngsi_ld['bulkReactionCoefficient']['value'],
        'NodeType': NodeTypes.Tank.value
    }


def _junction_dict(junction_ngsi_ld: dict) -> dict:
    return {
        # 'IndexNew': None,
        'Name': _name_from_id(junction_ngsi_ld['id']),
        'Position': junction_ngsi_ld['location']['value']['coordinates'],
        'Elevation': junction_ngsi_ld['elevation']['value'],
        'InitQuality': junction_ngsi_ld['initialQuality']['value'],
        'SourceQuality': _value_if_exists(
            junction_ngsi_ld, 'sourceQuality', 'sourceCategory'),
        # 'SourcePattern': None,
        'SourcePatternName': _object_name_if_exists(
            junction_ngsi_ld, 'sourcePattern', 'sourceCategory'),
        'SourceType': _source_type_from_entity(junction_ngsi_ld),
        'BaseDemand': junction_ngsi_ld[
            'demandCategory']['baseDemand']['value'],
        # 'DemandPattern': None,
        'DemandPatternName': _object_name_if_exists(
            junction_ngsi_ld, 'demandPattern', 'demandCategory'),
        'Emitter': junction_ngsi_ld['emitterCoefficient']['value'],
        'NodeType': NodeTypes.Junction.value
    }


def _headloss_type_from_pipe(pipe_ngsi_ld: dict) -> int:
    roughness_units = pipe_ngsi_ld['roughness']['unitCode']
    if roughness_units == 'MMT':
        return en.DW    # EN_DW (Darcy-Weisbach)
    else:
        # Could be 0 (EN_HW) or 2 (EN_CM), but can't distinguish
        return en.HW    # EN_HW (Hazen-Williams)


def _wall_order_from_pipe(pipe_ngsi_ld: dict) -> int:
    wall_coeff_units = pipe_ngsi_ld['wallCoeff']['unitCode']
    if wall_coeff_units == 'RRC':
        return 0
    else:
        return 1


def _options_from_pipe(pipe_ngsi_ld: dict) -> dict:
    return {
        'FlowUnits': 9,  # All flows converted to EN_CMD (Cubic meters per day)
        'Trials': None,
        'Accuracy': None,
        'Tolerance': None,
        'EmitterExponent': None,
        'GlobalDemandMultiplier': None,
        'HeadError': None,
        'FlowChange': None,
        'HeadLossFormula': _headloss_type_from_pipe(pipe_ngsi_ld),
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
        'WallOrder': _wall_order_from_pipe(pipe_ngsi_ld),
        'TankOrder': None,
        'ConcenLimit': None,
        'QualityType': None,
        'ChemName': None,
        'ChemUnits': None,
        'TraceNodeIndex': None,
    }


def project_from_fiware(network_name: str,
                        rpt_file: str,
                        gateway_server: str,
                        client_id: Optional[str] = None,
                        client_secret: Optional[str] = None,
                        auth_url: Optional[str] = None):
    print('Reading NGSI-LD network data from FIWARE')
    access_token = fc.get_access_token(client_id, client_secret, auth_url)
    ngsi_ld_data = {}

    ngsi_ld_data['Patterns'] = fc.retrieve_entities(
        access_token, 'Pattern', gateway_server, network_name)
    ngsi_ld_data['Curves'] = fc.retrieve_entities(
        access_token, 'Curve', gateway_server, network_name)
    ngsi_ld_data['Pipes'] = fc.retrieve_entities(
        access_token, 'Pipe', gateway_server, network_name)
    ngsi_ld_data['Pumps'] = fc.retrieve_entities(
        access_token, 'Pump', gateway_server, network_name)
    ngsi_ld_data['Valves'] = fc.retrieve_entities(
        access_token, 'Valve', gateway_server, network_name)
    ngsi_ld_data['Reservoirs'] = fc.retrieve_entities(
        access_token, 'Reservoir', gateway_server, network_name)
    ngsi_ld_data['Tanks'] = fc.retrieve_entities(
        access_token, 'Tank', gateway_server, network_name)
    ngsi_ld_data['Junctions'] = fc.retrieve_entities(
        access_token, 'Junction', gateway_server, network_name)

    print('Generating EPANET project from NGSI-LD data')
    units_type = en.CMD  # All flows converted to EN_CMD (Cubic meters per day)
    head_loss_type = _headloss_type_from_pipe(ngsi_ld_data['Pipes'][0])
    proj = en.createproject()
    en.init(ph=proj,
            rptFile=rpt_file, outFile='',
            unitsType=units_type, headLossType=head_loss_type)
    en.setqualtype(ph=proj,
                   qualType=en.CHEM,
                   chemName='chemical',
                   chemUnits='chemical units',
                   traceNode='')  # Default to a 'chemical' quality analysis
    for component_type in ['Patterns', 'Curves', 'Junctions', 'Reservoirs',
                           'Tanks', 'Pipes', 'Pumps', 'Valves']:
        proj = _generate_components(proj, component_type, ngsi_ld_data)
    return proj


def _generate_components(proj, component_type: str, ngsi_ld_data: dict):
    method_names = {
        # 'Times': '_set_times',
        # 'Options': '_set_options',
        'Junctions': '_generate_junctions',
        'Reservoirs': '_generate_reservoirs',
        'Tanks': '_generate_tanks',
        'Pipes': '_generate_pipes',
        'Pumps': '_generate_pumps',
        'Valves': '_generate_valves',
        'Patterns': '_generate_patterns',
        'Curves': '_generate_curves'
    }
    method_name = method_names.get(component_type)
    if method_name:
        method = globals()[method_name]
        proj = method(proj, ngsi_ld_data[component_type])
    return proj


def _generate_patterns(proj, ngsi_ld_data: dict):
    for pattern in ngsi_ld_data:
        name = _name_from_id(pattern['id'])
        values = pattern['multipliers']['value']
        length = len(values)
        pattern_step = pattern['timeStep']['value']
        en.addpattern(ph=proj, id=name)
        index = en.getpatternindex(ph=proj, id=name)
        en.setpattern(
            ph=proj,
            index=index,
            values=make_array(values),
            len=length
        )
        en.settimeparam(proj, en.PATTERNSTEP, pattern_step)
    return proj


def _generate_curves(proj, ngsi_ld_data: dict):
    for curve in ngsi_ld_data:
        name = _name_from_id(curve['id'])
        x_values = curve['xData']['value']
        y_values = curve['yData']['value']
        try:
            length = len(x_values)
        except TypeError:
            x_values = [x_values]
            y_values = [y_values]
            length = len(x_values)
        en.addcurve(ph=proj, id=name)
        index = en.getcurveindex(ph=proj, id=name)
        en.setcurve(
            ph=proj,
            index=index,
            xValues=make_array(x_values),
            yValues=make_array(y_values),
            nPoints=length
        )
    return proj


def _set_source(proj, source_pattern_name: Union[str, None], node_index: int,
                source_quality: Union[float, None],
                source_type: Union[float, None]):
    if source_pattern_name:
        source_pattern_id = source_pattern_name
        index_source_pattern = en.getpatternindex(
            ph=proj,
            id=source_pattern_id
        )
        en.setnodevalue(
            ph=proj,
            index=node_index,
            property=en.SOURCEPAT,
            value=index_source_pattern
        )
    if source_quality is not None:
        en.setnodevalue(
            ph=proj,
            index=node_index,
            property=en.SOURCEQUAL,
            value=source_quality
        )
    if source_type is not None:
        en.setnodevalue(
            ph=proj,
            index=node_index,
            property=en.SOURCETYPE,
            value=source_type
        )
    return proj


def _generate_junctions(proj, ngsi_ld_data: dict):
    for junction in ngsi_ld_data:
        name = _name_from_id(junction['id'])
        en.addnode(ph=proj, id=name, nodeType=en.JUNCTION)
        index = en.getnodeindex(ph=proj, id=name)
        en.setnodevalue(
            ph=proj,
            index=index,
            property=en.INITQUAL,
            value=junction['initialQuality']['value']
        )
        position = junction['location']['value']['coordinates']
        en.setcoord(
            ph=proj,
            index=index,
            x=position[0],
            y=position[1]
        )
        demand_pattern_name = _object_name_if_exists(
            junction, 'demandPattern', 'demandCategory')
        if demand_pattern_name:
            pattern_id = demand_pattern_name
        else:
            pattern_id = ''
        en.setjuncdata(
            ph=proj,
            index=index,
            elev=junction['elevation']['value'],
            dmnd=junction['demandCategory']['baseDemand']['value'],
            dmndpat=pattern_id
        )
        en.setnodevalue(
            ph=proj,
            index=index,
            property=en.EMITTER,
            value=junction['emitterCoefficient']['value']
        )
        source_quality = _value_if_exists(
            junction, 'sourceQuality', 'sourceCategory')
        source_pattern_name = _object_name_if_exists(
            junction, 'sourcePattern', 'sourceCategory')
        source_type = _source_type_from_entity(junction)
        proj = _set_source(proj, source_pattern_name, index,
                           source_quality, source_type)
    return proj


def _generate_reservoirs(proj, ngsi_ld_data: dict):
    for reservoir in ngsi_ld_data:
        name = _name_from_id(reservoir['id'])
        en.addnode(ph=proj, id=name, nodeType=en.RESERVOIR)
        index = en.getnodeindex(ph=proj, id=name)
        en.setnodevalue(
            ph=proj,
            index=index,
            property=en.INITQUAL,
            value=reservoir['initialQuality']['value']
        )
        position = reservoir['location']['value']['coordinates']
        en.setcoord(
            ph=proj,
            index=index,
            x=position[0],
            y=position[1]
        )
        en.setnodevalue(
            ph=proj,
            index=index,
            property=en.ELEVATION,
            value=reservoir['reservoirHead']['value']
        )
        # Head pattern not extracted from .inp file or included in data model
        source_quality = _value_if_exists(
            reservoir, 'sourceQuality', 'sourceCategory')
        source_pattern_name = _object_name_if_exists(
            reservoir, 'sourcePattern', 'sourceCategory')
        source_type = _source_type_from_entity(reservoir)
        proj = _set_source(proj, source_pattern_name, index,
                           source_quality, source_type)
    return proj


def _generate_tanks(proj, ngsi_ld_data: dict):
    for tank in ngsi_ld_data:
        name = _name_from_id(tank['id'])
        en.addnode(ph=proj, id=name, nodeType=en.TANK)
        index = en.getnodeindex(ph=proj, id=name)
        en.setnodevalue(
            ph=proj,
            index=index,
            property=en.INITQUAL,
            value=tank['initialQuality']['value']
        )
        position = tank['location']['value']['coordinates']
        en.setcoord(
            ph=proj,
            index=index,
            x=position[0],
            y=position[1]
        )
        volume_curve_name = _object_name_if_exists(tank, 'volumeCurve')
        if volume_curve_name is None:
            volume_curve_name = ''
        en.settankdata(
            ph=proj,
            index=index,
            elev=tank['elevation']['value'],
            initlvl=tank['initLevel']['value'],
            minlvl=tank['minLevel']['value'],
            maxlvl=tank['maxLevel']['value'],
            diam=tank['nominalDiameter']['value'],
            minvol=tank['minVolume']['value'],
            volcurve=volume_curve_name
        )
        # EPANET source code does not deal with elevation and levels correctly
        # in settankdata, so set again with setnodevalue.
        en.setnodevalue(
            ph=proj,
            index=index,
            property=en.ELEVATION,
            value=tank['elevation']['value']
        )
        en.setnodevalue(
            ph=proj,
            index=index,
            property=en.MINLEVEL,
            value=tank['minLevel']['value']
        )
        en.setnodevalue(
            ph=proj,
            index=index,
            property=en.MAXLEVEL,
            value=tank['maxLevel']['value']
        )
        mix_fraction = tank['mixingFraction']['value']
        if mix_fraction is not None:
            en.setnodevalue(
                ph=proj,
                index=index,
                property=en.MIXFRACTION,
                value=mix_fraction
            )
        else:
            en.setnodevalue(
                ph=proj,
                index=index,
                property=en.MIXFRACTION,
                value=1
            )
        en.setnodevalue(
                ph=proj,
                index=index,
                property=en.TANK_KBULK,
                value=tank['bulkReactionCoefficient']['value']
            )
        en.setnodevalue(
                ph=proj,
                index=index,
                property=en.MIXMODEL,
                value=_mix_model_from_entity(tank)
            )
        source_quality = _value_if_exists(
            tank, 'sourceQuality', 'sourceCategory')
        source_pattern_name = _object_name_if_exists(
            tank, 'sourcePattern', 'sourceCategory')
        source_type = _source_type_from_entity(tank)
        proj = _set_source(proj, source_pattern_name, index,
                           source_quality, source_type)
    return proj


def _generate_pipes(proj, ngsi_ld_data: dict):
    for pipe in ngsi_ld_data:
        name = _name_from_id(pipe['id'])
        link_type = _pipe_type_from_entity(pipe)[0]
        en.addlink(
            ph=proj,
            id=name,
            linkType=link_type,
            fromNode=_name_from_id(pipe['startsAt']['object']),
            toNode=_name_from_id(pipe['endsAt']['object'])
        )
        index = en.getlinkindex(proj, name)
        en.setlinkvalue(
            ph=proj,
            index=index,
            property=en.KBULK,
            value=pipe['bulkCoeff']['value']
        )
        en.setlinkvalue(
            ph=proj,
            index=index,
            property=en.KWALL,
            value=pipe['wallCoeff']['value']
        )
        try:
            length = pipe['length']['value']
        except KeyError:
            length = pipe[
                'https://uri.fiware.org/ns/data-models#length']['value']
        en.setpipedata(
            ph=proj,
            index=index,
            length=length,
            diam=pipe['diameter']['value'],
            rough=pipe['roughness']['value'],
            mloss=pipe['minorLoss']['value']
        )
        # Set initial status if not a check valve pipe
        if link_type == 1:
            en.setlinkvalue(
                ph=proj,
                index=index,
                property=en.INITSTATUS,
                value=_link_status_from_entity(pipe)
            )
        # # Add code to set vertices once included in data model
        # vertices_x: []    # Not currently stored in data model
        # vertices_y: []    # Not currently stored in data model
    return proj


def _generate_pumps(proj, ngsi_ld_data: dict):
    for pump in ngsi_ld_data:
        name = _name_from_id(pump['id'])
        en.addlink(
            ph=proj,
            id=name,
            linkType=en.PUMP,
            fromNode=_name_from_id(pump['startsAt']['object']),
            toNode=_name_from_id(pump['endsAt']['object'])
        )
        index = en.getlinkindex(proj, name)
        en.setlinkvalue(
            ph=proj,
            index=index,
            property=en.INITSTATUS,
            value=_link_status_from_entity(pump)
        )
        try:
            speed = pump['speed']['value']
        except KeyError:
            speed = pump[
                'https://uri.fiware.org/ns/data-models#speed']['value']
        en.setlinkvalue(
            ph=proj,
            index=index,
            property=en.INITSETTING,
            value=speed
        )
        h_curve_name = _object_name_if_exists(pump, 'pumpCurve')
        if h_curve_name:
            index_h_curve = en.getcurveindex(
                ph=proj,
                id=h_curve_name)
            en.setheadcurveindex(
                ph=proj,
                linkIndex=index,
                curveIndex=index_h_curve
            )
        else:
            en.setlinkvalue(
                ph=proj,
                index=index,
                property=en.PUMP_POWER,
                value=_value_if_exists(pump, 'power')
            )
        e_curve_name = _object_name_if_exists(pump, 'efficCurve')
        if e_curve_name:
            index_e_curve = en.getcurveindex(
                ph=proj,
                id=e_curve_name)
            en.setlinkvalue(
                ph=proj,
                index=index,
                property=en.PUMP_ECURVE,
                value=index_e_curve
            )
        e_cost = pump['energyPrice']['value']
        if e_cost:
            en.setlinkvalue(
                ph=proj,
                index=index,
                property=en.PUMP_ECOST,
                value=e_cost
            )
        e_pattern_name = _object_name_if_exists(pump, 'energyPattern')
        if e_pattern_name:
            index_e_pattern = en.getpatternindex(
                ph=proj,
                id=e_pattern_name)
            en.setlinkvalue(
                ph=proj,
                index=index,
                property=en.PUMP_EPAT,
                value=index_e_pattern
            )
        # # Add code to set vertices once included in data model
        # vertices_x: []    # Not currently stored in data model
        # vertices_y: []    # Not currently stored in data model
    return proj


def _generate_valves(proj, ngsi_ld_data: dict):
    for valve in ngsi_ld_data:
        name = _name_from_id(valve['id'])
        link_type = _valve_type_from_entity(valve)[0]
        if link_type == 8:
            # InitSetting cannot be set for GPVs (link type 8). Instead, a head
            # loss curve ID needs to be set, but there is no toolkit function
            # for this at present.
            raise RuntimeError(
                """ERROR: Model contains a general purpose valve, but the """
                """EPANET toolkit has no functionality at present to set """
                """the head curve for these""")
        en.addlink(
            ph=proj,
            id=name,
            linkType=link_type,
            fromNode=_name_from_id(valve['startsAt']['object']),
            toNode=_name_from_id(valve['endsAt']['object'])
        )
        index = en.getlinkindex(proj, name)
        en.setlinkvalue(
            ph=proj,
            index=index,
            property=en.DIAMETER,
            value=valve['diameter']['value']
        )
        minor_loss_coeff = valve['minorLoss']['value']
        if minor_loss_coeff != 0:
            en.setlinkvalue(
                ph=proj,
                index=index,
                property=en.MINORLOSS,
                value=minor_loss_coeff
            )
        en.setlinkvalue(
            ph=proj,
            index=index,
            property=en.INITSETTING,
            value=valve['setting']['value']
        )
        # # Add code to set vertices once included in data model
        # vertices_x: []    # Not currently stored in data model
        # vertices_y: []    # Not currently stored in data model
    return proj


def make_array(values):
    dbl_arr = en.doubleArray(len(values))
    for i in range(len(values)):
        dbl_arr[i] = values[i]
    return dbl_arr






def model_from_fiware(client_id: str, client_secret: str,
                      auth_url: str, gateway_server: str,
                      network_name: str) -> dict:
    print('Reading network data from FIWARE')

    access_token = fc.get_access_token(client_id, client_secret, auth_url)
    model = epr.empty_model_dict()

    # Get patterns
    pattern_count = 0
    patterns = fc.retrieve_entities(
        access_token, 'Pattern', gateway_server, network_name)
    for pattern in patterns:
        pattern_count += 1
        model['Pattern'][pattern_count] = _pattern_dict(pattern)

    # Get curves
    curve_count = 0
    curves = fc.retrieve_entities(
        access_token, 'Curve', gateway_server, network_name)
    for curve in curves:
        curve_count += 1
        model['Curve'][curve_count] = _curve_dict(curve)

    # Get links
    link_count = 0
    pipes = fc.retrieve_entities(
        access_token, 'Pipe', gateway_server, network_name)
    for pipe in pipes:
        link_count += 1
        # Need to determine whether it's a pipe or check valve pipe
        pipe_type = _pipe_type_from_entity(pipe)[1]
        model[pipe_type][link_count] = _pipe_dict(pipe)
    pumps = fc.retrieve_entities(
        access_token, 'Pump', gateway_server, network_name)
    for pump in pumps:
        # Initialise
        link_count += 1
        model['Pump'][link_count] = _pump_dict(pump)
    valves = fc.retrieve_entities(
        access_token, 'Valve', gateway_server, network_name)
    for valve in valves:
        link_count += 1
        valve_type = _valve_type_from_entity(valve)
        model[valve_type[1]][link_count] = _valve_dict(valve)

    # Get nodes
    node_count = 0
    reservoirs = fc.retrieve_entities(
        access_token, 'Reservoir', gateway_server, network_name)
    for reservoir in reservoirs:
        node_count += 1
        model['Reservoir'][node_count] = _reservoir_dict(reservoir)
    tanks = fc.retrieve_entities(
        access_token, 'Tank', gateway_server, network_name)
    for tank in tanks:
        node_count += 1
        model['Tank'][node_count] = _tank_dict(tank)
    junctions = fc.retrieve_entities(
        access_token, 'Junction', gateway_server, network_name)
    for junction in junctions:
        node_count += 1
        model['Junction'][node_count] = _junction_dict(junction)

    # Determine options from units etc.
    model['Options'] = _options_from_pipe(pipes[0])
    return model
